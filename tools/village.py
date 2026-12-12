"""Blender 5.3. Run from repository root with blender -b -P tools/village.py."""
import bpy, bmesh, json, gzip, random
from math import sin,cos,pi,tau
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
from pathlib import Path
from collections import defaultdict
bpy.ops.wm.read_factory_settings(use_empty=True)
random.seed(72)
U=random.uniform
parts=defaultdict(lambda:[[],[]])
pack={}
mats={}
def put(points,faces,c,rough=.8,metal=0,b='root',mode='',flat=False):
    vs,fs=parts[(b,c,rough,metal,mode,flat)]
    start=len(vs)
    vs.extend(map(tuple,points))
    fs.extend([[start+i for i in f] for f in faces])
def box(p,d,c,rot=(0,0,0),**kw):
    from mathutils import Euler
    m=Euler(rot).to_matrix()
    vs=[V(p)+m@V((x*d[0]/2,y*d[1]/2,z*d[2]/2)) for z in (-1,1) for y in (-1,1) for x in (-1,1)]
    put(vs,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],c,flat=True,**kw)
def rings(rows,c,n=12,axis=2,**kw):
    vs=[]
    for h,u,v,r,s in rows:
        for i in range(n):
            angle=tau*i/n
            a=[u+r*cos(angle),v+s*sin(angle),h]
            vs.append(a[2-axis:]+a[:2-axis])
    sides=[(j+i,j+(i+1)%n,j+(i+1)%n+n,j+i+n) for j in range(0,len(vs)-n,n) for i in range(n)]
    put(vs,sides+[list(reversed(range(n))),list(range(len(vs)-n,len(vs)))],c,**kw)
def oval(p,d,c,n=10,**kw):
    x,y,z=p
    rings([(z+d[2]*sin(i*pi/6),x,y,d[0]*max(.035,cos(i*pi/6)),d[1]*max(.035,cos(i*pi/6))) for i in range(-3,4)],c,n,**kw)
def rod(a,b2,r,c,end=None,n=7,**kw):
    direction=(V(b2)-V(a)).normalized()
    u=direction.orthogonal().normalized()
    v=direction.cross(u)
    pts=[V(p)+(cos(i*tau/n)*u+sin(i*tau/n)*v)*w for p,w in [(a,r),(b2,end or r)] for i in range(n)]
    put(pts,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[list(reversed(range(n))),list(range(n,n*2))],c,**kw)
def finish(name,offset,pivots={}):
    collection=bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(collection)
    entries=[]
    for (bone,color,rough,metal,mode,flat),(vs,fs) in parts.items():
        mesh=bpy.data.meshes.new(bone)
        mesh.from_pydata(vs,[],fs)
        bm=bmesh.new()
        bm.from_mesh(mesh)
        if flat and mode!='masonry':
            bmesh.ops.bevel(bm,geom=list(bm.edges),offset=.006,segments=1,affect='EDGES',clamp_overlap=True)
        bmesh.ops.triangulate(bm,faces=list(bm.faces))
        bm.to_mesh(mesh)
        bm.free()
        for f in mesh.polygons: f.use_smooth=not flat
        mesh.update()
        obj=bpy.data.objects.new(bone+' '+color,mesh)
        collection.objects.link(obj)
        p,angle=pivots.get(bone,((0,0,0),0))
        obj.matrix_world=Matrix.Translation(offset)@Matrix.Rotation(pi/2,4,'X')@Matrix.Translation(p)@Matrix.Rotation(angle,4,'X')
        key=(color,rough,metal)
        if key not in mats:
            m=bpy.data.materials.new(color)
            rgb='426554' if color=='paint' else color
            m.diffuse_color=tuple((int(rgb[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
            m.roughness=rough
            m.metallic=metal
            mats[key]=m
        mesh.materials.append(mats[key])
        entries.append((obj,bone,color,rough,metal,mode))
    allv,allf=[],[]
    for obj,*_ in entries:
        base=len(allv)
        allv.extend([obj.matrix_world@v.co for v in obj.data.vertices])
        allf.extend([[base+i for i in f.vertices] for f in obj.data.polygons])
    tree=BVHTree.FromPolygons(allv,allf,all_triangles=True)
    pack[name]=[]
    for obj,bone,color,rough,metal,mode in entries:
        mesh=obj.data
        verts,indices,lookup=[],[],{}
        for loop in mesh.loops:
            idx=loop.vertex_index
            normal=mesh.corner_normals[loop.index].vector
            key=(idx,*[round(x,3) for x in normal])
            if key not in lookup:
                lookup[key]=len(verts)//7
                co=mesh.vertices[idx].co
                wn=obj.matrix_world.to_3x3()@normal
                origin=obj.matrix_world@co+wn*.002
                light=1
                for i in range(8):
                    ray=V((sin(i*2.4),cos(i*2.4),i*.25-.875)).normalized()
                    if ray.dot(wn)<0: ray.negate()
                    dist=tree.ray_cast(origin,ray,.22)[3]
                    if dist is not None: light-=.068*(1-dist/.22)
                verts.extend([round(x*10000) for x in co]+[round(x*127) for x in normal]+[round(light*255)])
            indices.append(lookup[key])
        pack[name].append([bone,color,rough,metal,mode,verts,indices])
    parts.clear()

# Roe deer and reindeer. Every limb section is local to the game's joint.
for reindeer in (False,True):
    H,L,R=(.95,.54,.26) if reindeer else (.78,.48,.21)
    coat='766353' if reindeer else '985734'
    cream='e2d5bf'
    umber='533b2c'
    piv={'neck':((0,H+.22,L*.72),.52),'head':((0,H+.654,L*.72+.248),.28)}
    rings([(z*L,0,H+y*R,w*R,h*R) for z,y,w,h in [(-1,.62,.18,.4),(-.87,.63,.74,.92),(-.58,.64,.97,1.08),(-.24,.72,.84,.86),(.08,.57,.87,1.04),(.44,.55,1,1.24),(.71,.61,.92,1.22),(.97,.64,.49,.79),(1,.7,.1,.25)]],coat,18,b='body',rough=.93)
    oval((0,H+.14,-L*.95),(.105,.128,.045),cream,b='body')
    oval((0,H+.23,-L),(.041,.045,.086),coat,b='body')
    rings([(h,z,0,r*1.14,r) for h,z,r in [(-.12,0,.178),(.02,.015,.154),(.17,.072,.118),(.35,.059,.089),(.48,.015,.082),(.54,0,.06)]],cream if reindeer else coat,14,1,b='neck',rough=.91)
    rings([(z,0,y,w,h) for z,y,w,h in [(-.12,.02,.036,.053),(-.057,.012,.102,.11),(.025,0,.108,.103),(.096,-.019,.084,.085),(.165,-.05,.061,.059),(.226,-.064,.052,.04),(.24,-.064,.024,.022)]],coat,16,b='head',rough=.92)
    oval((0,-.093,.165),(.054,.031,.081),cream,b='head')
    oval((0,-.056,.231),(.054,.033,.031),'241e1b',b='head',rough=.28)
    for side in (-1,1):
        for inner in (False,True):
            rings([(y,z+(.014 if inner else 0),side*x,w*(.65 if inner else 1),r*(.72 if inner else 1)) for y,z,x,w,r in [(.047,-.044,.053,.019,.022),(.112,-.069,.107,.026,.046),(.179,-.099,.16,.017,.041),(.224,-.111,.184,.003,.003)]], 'cea18a' if inner else coat,10,1,b='head')
        for x,y,z,w,h,d,c in [(.092,.014,.046,.017,.029,.035,'b6885c'),(.102,.019,.049,.014,.018,.022,'201914'),(.114,.026,.056,.003,.004,.004,'faf9eb'),(.035,-.054,.253,.011,.007,.007,'100f0e')]:
            oval((x*side,y,z),(w,h,d),c,8,b='head',rough=.19)
        # Cream orbital line and a dark border along the outer ear.
        rod((side*.099,.036,.017),(side*.09,.039,.073),.008,cream,.003,b='head')
        rod((side*.137,.099,-.069),(side*.185,.212,-.108),.009,umber,.002,b='head')
        if reindeer:
            a=(side*.05,.08,-.05)
            for x,y,z,r in [(.135,.28,-.17,.022),(.226,.49,-.13,.016),(.2,.68,.105,.004)]:
                t=(side*x,y,z)
                rod(a,t,r+.01,'bba383',r,b='head')
                if y<.6: rod(t,(side*(x+.07),y+.136,z+.2),.016,'d7c7aa',.002,b='head')
                a=t
        for rear in (0,1):
            j=side+1+rear
            h=H+(.07 if rear else .03)
            z=L*.62*(-1 if rear else 1)
            up=((.45,.5) if reindeer else (.38,.42))[rear]
            piv['hip'+str(j)]=((side*R*.55,h,z),0)
            piv['knee'+str(j)]=((side*R*.55,h-up,z),-.08 if rear else .05)
            rings([(-up*t,d if rear else -.48*d,0,r*1.24,r) for t,d,r in [(1.08,0,.026),(.97,0,.04),(.72,.04,.043),(.48,.058,.068),(.15,.021,.097),(-.19,0,.095),(-.43,0,.042)]],coat,10,1,b='hip'+str(j))
            low=h-up
            rings([(-low*t,d if rear else d*.35,0,r,r*.87) for t,d,r in [(.94,.018,.024),(.83,-.008,.031),(.42,-.036,.022),(.23,-.047,.032),(.08,-.012,.035),(-.065,0,.029)]],umber,10,1,b='knee'+str(j))
            for s in (-1,1): oval((s*.014,-low+.029,.034),(.018,.031,.049),'2f2721',7,b='knee'+str(j))
    finish('briedis' if reindeer else 'stirna',(3*reindeer,0,0),piv)

# Open four-seat utility vehicle. Wheel asset is shared by all four pivots.
dark='252a2b'
steel='9ea5a4'
def panel(p,d,c='paint',rot=(0,0,0)):
    box(p,d,c,rot,b='shell',rough=.29 if c=='paint' else .5,metal=.62 if c==steel else .18)
panel((0,.565,0),(1.54,.21,3.21),dark)
panel((0,.741,0),(1.49,.22,3.14))
panel((0,.92,1.04),(1.39,.47,1.15))
panel((0,1.19,1.025),(1.43,.09,1.2),'paint',(.06,0,0))
panel((0,.887,1.625),(1.21,.36,.065),dark)
for i in range(-4,5): panel((i*.094,.89,1.669),(.023,.321,.023),steel)
for z in (-1.68,1.72):
    panel((0,.553,z),(1.91,.158,.158),dark)
    panel((0,.513,z*1.044),(.86,.082,.042),steel)
panel((0,.944,-1.59),(1.53,.61,.112))
panel((0,1.098,.383),(1.5,.21,.157),dark)
panel((0,1.52,.263),(1.51,.704,.023),'83999b',(-.34,0,0))
# Keep the windscreen transparent.
for key in list(parts):
    if key[1]=='83999b':
        parts[('shell','b1d3e2',.08,0,'glass',True)]=parts.pop(key)
for y,z in [(1.862,.147),(1.208,.379)]:
    panel((0,y,z),(1.61,.059,.068),dark)
for s in (-1,1):
    x=s*.775
    panel((x,1.525,.265),(.071,.737,.071),dark,(-.34,0,0))
    panel((x,.866,-.538),(.088,.346,1.975))
    panel((x,.591,0),(.28,.071,1.13),steel)
    panel((x,1.045,-1.181),(.225,.18,.87))
    panel((x,1.04,1.068),(.364,.077,1.11))
    for z in (-1.05,1.05):
        for i in range(10):
            a=pi*(i+.5)/10
            panel((s*.872,.418+.515*sin(a),z+.515*cos(a)),(.32,.069,.175),dark,(pi/2-a,0,0))
    for y,r,z,c in [(.92,.146,1.64,dark),(.92,.118,1.682,steel),(.92,.098,1.708,'f6efdb'),(.708,.055,1.7,'de8b31'),(.93,.09,-1.673,'a32218')]:
        rod((s*.577,y,z-.05),(s*.577,y,z),r,c,n=18,b='shell',rough=.17)
    for z in (-.25,-1.15):
        panel((s*.376,.936,z),(.621,.155,.57),'654632')
        panel((s*.376,1.226,z-.263),(.602,.563,.126),'594032',(.13,0,0))
        for i in (-1,0,1):
            panel((s*.376+.127*i,1.236,z-.203),(.12,.463,.045),'79543b',(.13,0,0))
        panel((s*.376,1.57,z-.31),(.368,.17,.108),'604230')
    for z in (-.558,-1.49):
        rod((x,.985,z),(x,1.878,z),.038,dark,b='shell')
        rod((x,1.875,z),(0,1.875,z),.038,dark,b='shell')
    rod((x,1.87,-1.49),(x,1.87,.14),.036,dark,b='shell')
    panel((x,1.323,.343),(.092,.082,.095),dark)
    panel((x,1.281,.72),(.025,.013,.012),dark)
    for i in range(5): panel((s*.574,1.257-.004*i,.62+i*.064),(.071,.018,.036),dark,(.06,0,0))
    rod((x,1.32,.335),(s*1.014,1.422,.285),.017,dark,b='shell')
    panel((s*1.02,1.45,.29),(.173,.121,.049),dark)
    panel((s*1.02,1.45,.263),(.152,.1,.012),steel)
for i in range(16):
    def rim(t): return (-.38+.175*cos(t),1.25+.175*sin(t),.11+.067*sin(t))
    rod(rim(i*tau/16),rim((i+1)*tau/16),.017,dark,b='shell')
rod((-.38,1.25,.11),(-.38,1.078,.412),.031,dark,b='shell')
for i in range(3): rod((-.38,1.25,.11),rim(tau*i/3),.015,dark,b='shell')
finish('car',(0,4,0))
rings([(x,0,0,r,r) for x,r in [(-.135,.239),(-.153,.35),(-.12,.405),(.12,.405),(.153,.35),(.135,.239)]],'202125',24,0,b='wheel',rough=.77)
for i in range(26):
    a=tau*i/26
    box((0,.399*cos(a),.399*sin(a)),(.291,.038,.075),'262726',(a,.12*(-1)**i,0),b='wheel')
rod((-.159,0,0),(.159,0,0),.243,'434548',n=24,b='wheel',metal=.65,rough=.39)
for s in (-1,1):
    for i in range(6):
        a=tau*i/6
        box((s*.162,.133*cos(a),.133*sin(a)),(.022,.195,.054),steel,(a,0,0),b='wheel',metal=.71,rough=.3)
        rod((s*.172,.059*cos(a),.059*sin(a)),(s*.189,.059*cos(a),.059*sin(a)),.013,steel,b='wheel',metal=.72)
    rod((s*.161,0,0),(s*.18,0,0),.085,dark,b='wheel')
finish('wheel',(2,4,.42))

# Timber shelter with standing-seam roof, braces and a slatted bench.
wood=['865738','9b6742','ae784f','946241']
for x in (-1.71,1.71):
    for z in (-.71,.66):
        box((x,1.21,z),(.133,2.4,.133),wood[1])
        box((x,.163,z),(.149,.238,.149),dark,metal=.4)
        box((x*.885,2.081,z),(.103,.625,.102),wood[2],(0,0,-.76 if x>0 else .76))
    for i in range(7): box((x,.374+i*.114,-.01),(.052,.105,1.29),random.choice(wood))
for i in range(29):
    box(((i-14)*.112,1.193,-.712),(.106,2.19,.056),random.choice(wood))
for z in (-.721,.694): box((0,2.31,z),(3.897,.182,.161),wood[0])
for s in (-1,1):
    box((0,2.614,s*.523),(3.99,.062,1.154),'37494a',(s*.365,0,0),metal=.51,rough=.45)
    for i in range(-7,8): box((i*.276,2.655,s*.523),(.024,.043,1.158),'586966',(s*.365,0,0),metal=.58)
    box((0,2.412,s*1.041),(4.03,.111,.061),'384649')
    for x in (-1.81,1.81): box((x,2.545,s*.509),(.109,.13,1.134),wood[2],(s*.365,0,0))
for i in range(4): box((0,.493,-.55+i*.117),(3.03,.055,.11),wood[i])
for i in range(3): box((0,.661+i*.114,-.55-i*.016),(3.03,.108,.042),wood[2],(.14,0,0))
for x in (-1.29,1.29):
    for z in (-.49,-.231): box((x,.288,z),(.082,.42,.081),dark,metal=.62)
    box((x,.427,-.369),(.088,.07,.45),dark)
    box((x,.698,-.608),(.06,.537,.053),dark,(.14,0,0))
for i in range(8):
    for j in range(4): box(((i-3.5)*.49,.037,(j-1.5)*.49),(.484,.082,.484),random.choice(['88857b','918d81','a29e94']),rough=.96)
rod((2.3,0,.55),(2.3,2.29,.55),.038,steel,metal=.75)
rod((2.3,2.62,.514),(2.3,2.62,.58),.327,'224887',n=24)
# A relief bus symbol remains readable without emoji fonts.
for side in [-1,1]:
    def badge(x,y,w,h,t,c):
        box((2.3+x,2.62+y,.547+side*t),(w,h,.009),c)
    badge(0,0,.313,.348,.039,'f1f0e2')
    badge(0,.026,.267,.151,.046,'16365a')
    badge(0,.135,.17,.026,.046,'16365a')
    for s in (-1,1):
        badge(s*.102,-.106,.054,.037,.046,'16365a')
        badge(s*.102,-.184,.058,.062,.04,'f1f0e2')
finish('busstop',(5,4,0))

# Distinct branching habits. Berry centres are attached to a twig node.
for idx,kind in enumerate(['mellene','avene','dzervene']):
    radius=[.36,.41,.47][idx]
    height=[.46,1.14,.122][idx]
    length=[.121,.209,.081][idx]
    palette=[['527447','6c903e','395e32'],['457038','789344','536f2c'],['324f31','45612e','718442']][idx]
    fruit=[]
    for j in range([11,8,13][idx]):
        angle=j*2.399
        r=radius*U(.48,1.08)
        h=height*U(.59,1.1)
        p=V((0,0,0))
        for level in range(1,5):
            t=level/4
            q=V((r*sin(angle)*t,h*(t+.14*sin(t*pi)),r*cos(angle)*t))
            rod(p,q,(.009 if idx==1 else .005)*(1.3-.6*t),'745031',n=4)
            for s in (-1,0,1):
                a=angle+s*U(.85,2.22)
                u=V((sin(a),0,cos(a)))*length*U(.69,1.14)
                v=V((cos(a),0,-sin(a)))*length*[.246,.31,.234][idx]
                lift=V((0,length*U(.18,.49),0))
                mid=q+u*.48+lift
                tip=q+u+lift*.47
                points=[q,mid-v-lift*.27,mid,mid+v-lift*.27,tip]
                for f in (.24,.77):
                    center=q+u*f+lift*.48
                    points.extend([center-v*.62,center+v*.62])
                put(points,[(0,5,2),(5,1,2),(0,2,6),(6,2,3),(1,7,2),(7,4,2),(2,4,8),(2,8,3)],random.choice(palette),.68,mode='leaf')
            if level>=3: fruit.append(q)
            p=q
    finish('bush-'+kind,(idx*1.6,-3,0))
    for p in fruit:
        if idx==1:
            for i in range(6):
                a=tau*i/6
                center=p+V((sin(a)*.019,-.028,cos(a)*.019))
                rings([(center.z+z,center.x,center.y,w,w*1.3) for z,w in [(-.017,.003),(0,.018),(.017,.003)]],random.choice(['a62135','c63642']),5,rough=.44)
            oval(p+V((0,-.05,0)),(.021,.017,.021),'b12736',6,rough=.4)
        else:
            c='39466b' if idx==0 else 'ae2230'
            size=.029 if idx==0 else .024
            rings([(p.z+z*size,p.x,p.y-.016,size*w,size*w) for z,w in [(-1,.16),(-.57,.82),(.16,1),(.78,.68),(1,.19)]],c,7,rough=.52 if idx==0 else .29)
            if idx==0: rod((p.x,p.y+.009,p.z),(p.x,p.y+.016,p.z),.011,'20233a',n=5)
    finish('fruit-'+kind,(idx*1.6,-3,0))
bpy.context.preferences.filepaths.save_version=0
# Kitchen greenhouse. A clear 1.4 metre doorway and the game's two bed runs.
sage='496154'
sill='6f8974'
def frame(p,d,angle=0,c=sage):
    box(p,d,c,(0,0,angle),rough=.46,metal=.26)
def pane(points):
    put(points,[list(range(len(points)))],'c6d9cd',.13,mode='glass',flat=False)
def slab(p,d,c):
    x,y,z=p
    a,b,h=d
    vs=[(x+i*a/2,y+j*b/2,z+k*h/2) for k in (-1,1) for j in (-1,1) for i in (-1,1)]
    put(vs,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],c,.92,mode='masonry',flat=True)
def bricks(x,z,count,along):
    for row in range(3):
        for i in range(count):
            t=.396*(i-(count-1)/2)+(.074 if row==1 else 0)
            slab((x if along else x+t,.061+.125*row,z+t if along else z),
                 (.17,.118,.388) if along else (.388,.118,.17),random.choice(['90563f','a36041','89553e','9e6148']))
for s in (-1,1):
    bricks(2.7*s,0,26,True)
    bricks(s*1.71,5.2,5,False)
    x=s*2.7
    pane([(x,.37,-5.2),(x,.37,5.2),(x,2.1,5.2),(x,2.1,-5.2)])
    pane([(x,2.1,-5.2),(x,2.1,5.2),(0,3.1,5.2),(0,3.1,-5.2)])
    for y in [.39,1.14,2.1]: frame((x,y,0),(.099,.082,10.56))
    frame((s*1.35,2.6,0),(.076,.063,10.47),-.355*s)
    for i in range(9):
        z=-5.2+i*1.3
        frame((x,1.25,z),(.076,1.76,.062))
        frame((s*1.35,2.6,z),(2.97,.09,.078),-.355*s)
        if i%2==0:
            rod((x,1.73,z),(s*2.18,2.27,z),.026,sage)
    rod((s*2.785,2.09,-5.28),(s*2.785,2.09,5.28),.061,'3d4c46')
    rod((s*2.783,2.09,4.92),(s*2.783,.12,4.92),.047,'3d4c46')
    for z in (-5.2,5.2):
        frame((s*.735,1.42,z),(.084,2.79,.084))
        frame((s*1.74,1.42,z),(.056,2.09,.056))
        frame((s*1.72,.39,z),(2,.081,.099))
    pane([(s*.73,.37,5.2),(x,.37,5.2),(x,2.1,5.2),(s*.73,2.1,5.2)])
    # Sliding doors parked open beside the entrance.
    for a in [.768,1.48]: frame((s*a,1.105,5.29),(.061,2.08,.065),0,sill)
    for y in [.095,.78,2.116]: frame((s*1.12,y,5.29),(.759,.075,.069),0,sill)
    for i in range(6): slab((s*(.846+.11*i),.434,5.29),(.103,.625,.041),sage)
    rod((s*.852,.994,5.356),(s*.852,1.33,5.356),.023,'c6a567',metal=.7)
    for y in [.994,1.33]: rod((s*.852,y,5.356),(s*.852,y,5.29),.021,'c6a567')
    # Timber retainers, compost, split bamboo stakes and alternating tomato trusses.
    center=1.9*s
    slab((center,.24,0),(1.04,.47,9.12),'493329')
    for side in (-1,1):
        for i in range(3):
            slab((center+side*.54,.09+.176*i,0),(.063,.166,9.24),wood[i])
            slab((center,.09+.176*i,4.59*side),(1.06,.166,.064),wood[i])
    for i in range(10):
        z=-4.05+i*.9
        h=U(1.47,1.94)
        rod((center+.07,.455,z),(center+.07,1.96,z),.014,'bf9357',n=5)
        rod((center,.46,z),(center,h,z),.02,'52773d',.008,n=5)
        for j in range(9):
            y=.58+(h-.55)*j/9
            a=j*2.4+i
            stem=V((center,y,z))
            axis=V((cos(a),.18,sin(a)))
            side=V((-sin(a),0,cos(a)))
            for t,sign in [(.09,-1),(.12,1),(.21,0)]:
                mid=stem+axis*t+side*sign*.084
                tip=mid+axis*.144+side*sign*.063-V((0,.062,0))
                put([stem,mid-side*.06,mid+V((0,.03,0)),mid+side*.06,tip],
                    [(0,1,2),(0,2,3),(1,4,2),(2,4,3)],random.choice(['4c6e2b','608134','3c6329']),.71,mode='leaf')
            if j in (2,5):
                fruit=stem+axis*.162
                rod(stem,fruit,.007,'687c39',n=4)
                for k in (-1,1):
                    p=fruit+side*.067*k
                    rings([(p.z+zz,p.x,p.y-.061,w,w*.92) for zz,w in [(-.075,.008),(-.035,.068),(.038,.065),(.074,.006)]],random.choice(['b03118','d94919','d37824','95a344']),7,rough=.37)
bricks(0,-5.2,14,False)
pane([(-2.7,.37,-5.2),(2.7,.37,-5.2),(2.7,2.1,-5.2),(-2.7,2.1,-5.2)])
for z in (-5.2,5.2):
    pane([(-2.7,2.1,z),(2.7,2.1,z),(0,3.1,z)])
    frame((0,2.124,z),(5.46,.11,.102))
    frame((0,2.65,z),(.087,.98,.088))
    for j in range(4): frame((0,2.36+j*.108,z+.045),(.995,.058,.103),0,sill)
frame((0,3.122,0),(.157,.118,10.69))
frame((0,2.209,5.31),(3.23,.084,.085))
for i in range(17):
    for j in (-1,0,1): slab((j*.478,.016,i*.617-4.9),(.467,.037,.609),random.choice(['a0927d','ad9e89','958978']))
finish('greenhouse',(11,0,0))
# Linked preview wheels use the same axle centres as the game.
for x in (-.88,.88):
    for z in (-1.05,1.05):
        for original in bpy.data.collections["wheel"].objects:
            copy=original.copy()
            copy.location=(x,4-z,.42)
            bpy.data.collections["car"].objects.link(copy)
bpy.ops.wm.save_as_mainfile(filepath=str(Path('tools/village.blend').resolve()),compress=True)
for name,rows in pack.items(): print(name,sum(len(r[-1]) for r in rows)//3)
Path('assets/village.json.gz').write_bytes(gzip.compress(json.dumps(pack,separators=(',',':')).encode(),mtime=0))
