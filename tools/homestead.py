"""blender -b --factory-startup --python-exit-code 1 -P tools/homestead.py
Build a Z-up model facing +X. The web game owns the interior and interaction volumes.
"""
from pathlib import Path
from math import sin, cos, pi, atan2, hypot, sqrt
from random import Random
from tempfile import TemporaryDirectory
import gzip
import bpy
import numpy as np
from mathutils import Vector as V, Euler
from mathutils.bvhtree import BVHTree

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
root = Path(__file__).resolve().parents[1]
tmp = TemporaryDirectory()
rng = Random(63)
u = rng.uniform
cream, pine, trim, dark, iron = 0xe9dfc2, 0x966240, 0x425d50, 0x493328, 0x323837
clay = [0xa64c31,0xb35e40,0xb96542,0x96432b,0xb05432]
boards = [0x996643,0x935e3c,0xa5744b,0x89553a,0x98603f]
stone = [0x81796a,0x918679,0xa0937f,0x665f57,0x837f74]

# Wood pores, growth rings and a few knots. Upper atlas band is mineral grain.
y,x=np.mgrid[0:256,0:512]
noise=np.random.default_rng(375).normal(size=x.shape)
grain=y+2*np.sin(x*.022+y*.052)+.76*np.sin(x*.064-y*.071)
for cx,cy in [(92,93),(240,168),(367,56),(430,131)]:
    dx,dy=(x-cx)*.43,y-cy
    grain+=dy*2*np.exp(-(dx**2+dy**2)/130)
lum=.74+.085*np.sin(grain*.89)+.051*np.sin(grain*2.9)+noise*.042
lum-=.16*np.maximum(0,np.cos(grain*.31))**12
patina=.075*np.sin(x*.061+np.sin(.12*y))+.048*np.sin(.32*x+.14*y)
lum[y>=200]=(.76+noise*.088+patina)[y>=200]
lum[246:,:]=.96
pixels=np.ones((256,512,4),dtype=np.float32)
pixels[:,:,:3]=np.clip(lum[:,:,None],.14,1)
img=bpy.data.images.new('Pine and stone',width=512,height=256)
img.pixels.foreach_set(pixels.ravel())
img.filepath_raw=str(Path(tmp.name)/'grain.png')
img.file_format='PNG'
img.save()
img.pack()

def finish_material(name,wood):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    nodes=m.node_tree.nodes
    surface=nodes.get('Principled BSDF')
    surface.inputs['Roughness'].default_value=.84
    attr=nodes.new('ShaderNodeVertexColor')
    attr.layer_name='Light'
    attr.location=(-720,120)
    output=attr.outputs['Color']
    if wood:
        tex=nodes.new('ShaderNodeTexImage')
        tex.image=img
        tex.location=(-720,-100)
        mix=nodes.new('ShaderNodeMixRGB')
        mix.location=(-270,120)
        mix.blend_type='MULTIPLY'
        mix.inputs[0].default_value=1
        m.node_tree.links.new(output,mix.inputs[1])
        m.node_tree.links.new(tex.outputs['Color'],mix.inputs[2])
        output=mix.outputs[0]
    m.node_tree.links.new(output,surface.inputs['Base Color'])
    m.use_backface_culling=wood
    return m

# One mesh per exported asset. Project grain along each face's longest edge.
class Model:
    def __init__(self):
        self.v,self.faces,self.colors,self.uv=[],[],[],[]
    def face(self,points,color,rock=False):
        start=len(self.v)
        self.v.extend(points)
        self.faces.append(tuple(range(start,len(self.v))))
        self.colors.append(color)
        # Reserve a neutral UV strip for the reflective panes and pendant.
        if color in (0x394846,0x5c7475,0x86a2a3,0x3e565c,0x829ba5,0xffc15e):
            self.uv.extend([(.5,.982)]*len(points))
            return
        axis=max((q-p for p,q in zip(points,points[1:]+points[:1])),key=lambda d:d.length_squared).normalized()
        normal=(points[1]-points[0]).cross(points[2]-points[0]).normalized()
        side=normal.cross(axis)
        along=[axis.dot(p) for p in points]
        across=[side.dot(p) for p in points]
        off=u(0,1)
        bottom=u(.79,.81) if rock else u(.02,.38)
        scale=min(.93,(.132 if rock else .36)/max(.001,max(across)-min(across)))
        self.uv.extend((a*.49+off,bottom+(b-min(across))*scale) for a,b in zip(along,across))
    def box(self,color,center,dims,rot=(0,0,0),rock=False):
        mat=Euler(rot).to_matrix()
        p=[V(center)+mat@V(tuple(d*(.5 if i&(1<<k) else -.5) for k,d in enumerate(dims))) for i in range(8)]
        for corners in [(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)]:
            self.face([p[i] for i in corners],color,rock)
    def rod(self,color,a,b,r,n=5):
        a,b=V(a),V(b)
        d=(b-a).normalized()
        x=d.orthogonal().normalized()*r
        y=d.cross(x)
        ring=[x*cos(i*2*pi/n)+y*sin(i*2*pi/n) for i in range(n)]
        if n>5:
            self.face([a+v for v in reversed(ring)],color,True)
            self.face([b+v for v in ring],color,True)
        for v,w in zip(ring,ring[1:]+ring[:1]):
            self.face([a+v,a+w,b+w,b+v],color,True)
    def build(self,name,wood=True):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(self.v,[],self.faces)
        mesh.update()
        obj=bpy.data.objects.new(name,mesh)
        bpy.context.collection.objects.link(obj)
        mesh.materials.append(finish_material(name,wood))
        uv=mesh.uv_layers.new()
        for loop,coord in zip(uv.data,self.uv): loop.uv=coord
        tint=mesh.color_attributes.new(name='Light',type='BYTE_COLOR',domain='CORNER')
        tree=BVHTree.FromPolygons(self.v,self.faces)
        rays=[V((cos(i*2.4)*sqrt(1-z*z),sin(i*2.4)*sqrt(1-z*z),z))
              for i in range(28) for z in [(i+.5)/14-1]]
        for f,color in zip(mesh.polygons,self.colors):
            n=f.normal
            hemi=[ray for ray in rays if ray.dot(n)>.02]
            rgb=[(((color>>k)&255)/255)**2.2 for k in (16,8,0)]
            for j in f.loop_indices:
                p=self.v[mesh.loops[j].vertex_index]
                start=p.lerp(f.center,.06)+n*.006
                ao=sum(1-d/.75 for ray in hemi if (d:=tree.ray_cast(start,ray,.75)[3]) is not None)/len(hemi)
                light=(1-.72*ao)*(.76+.24*min(1,max(0,p.z)*2.8))
                tint.data[j].color=[min(1,v*light) for v in rgb]+[1]
        print(name,len(mesh.polygons),'faces')
        return obj

cottage=Model()
box=cottage.box
rod=cottage.rod
# Four elevations. Front and rear use the same local framing system.
for end in [True,False]:
    span=2.3 if end else 3.2
    for s in [-1,1]:
        front=end and s==1
        def wall(color,t,z,w,h,depth=.06,offset=0,rock=False):
            pos=(s*(3.2+offset),t,z) if end else (t,s*(2.3+offset),z)
            box(color,pos,(depth,w,h) if end else (w,depth,h),rock=rock)
        spans=[(-span,-.62),(.62,span)] if front else [(-span,span)]
        for l,r in spans:
            wall(dark,(l+r)/2,1.3,r-l,2.6,.1,-.07)
            for row in range(2):
                count=round((r-l)/.45)+row
                for j in range(count):
                    w=(r-l)/count
                    wall(rng.choice(stone),l+(j+.5)*w,.058+row*.162,w-.009,.155,.16,u(-.008,.014),True)
            for i in range(14):
                wall(rng.choice(boards),(l+r)/2,.39+.164*i,r-l,.159,.059,u(.001,.012))
        if front: wall(pine,0,2.34,1.3,.51,.1)
        if end:
            for i in range(-14,15):
                top=4.5-abs(i)*.16*.814
                wall(rng.choice(boards),i*.16,(top+2.6)/2,.156,top-2.6)
            wall(cream,0,2.63,4.78,.125,.11,.07)
            wall(trim,0,3.24,.72,.76,.105,.1)
            wall(0x394244,0,3.24,.54,.6,.1,.125)
            for i in range(5): wall(cream,0,3.04+i*.1,.55,.036,.08,.165)
        for t in ([-1.49,1.49] if front else [0] if end else [-1.57,1.42]):
            # Dark recessed reveal, six glass panes, painted sash and drip sill.
            w=.79 if front else 1.09
            wall(dark,t,1.42,w+.27,1.42,.09,.068)
            wall(cream,t,1.42,w+.2,1.36,.1,.091)
            for j in [-1,1]:
                for k in range(3):
                    wall([0x394846,0x5c7475,0x86a2a3][k],t+j*w*.25,1.04+k*.38,w*.5-.036,.347,.035,.137)
                wall(cream,t+j*(w*.5+.047),1.42,.092,1.35,.105,.13)
                if not front:
                    tx=t+j*(w*.5+.324)
                    for i in range(-1,2): wall(trim,tx+i*.127,1.42,.119,1.24,.084,.085)
                    for z in [.98,1.86]: wall(0x314939,tx,z,.39,.066,.048,.15)
            wall(cream,t,1.42,.041,1.2,.059,.145)
            wall(cream,t,2.14,w+.39,.105,.29,.131)
            wall(trim,t,.72,w+.33,.1,.31,.141)
        for t in [-span+.052,span-.052]:
            wall(cream,t,1.45,.177,2.32,.105,.043)

# High-pitched roof, interlocking clay courses, exposed rafters, flashing and gutters.
ang=atan2(1.91,2.3)
for s in [-1,1]:
    def slope(dist,lift):
        return s*(dist*cos(ang)+lift*sin(ang)),4.51-dist*sin(ang)+lift*cos(ang)
    box(dark,(0,*slope(1.79,-.025)),(7.46,3.62,.132),(-s*ang,0,0))
    for j in range(10):
        for i in range(26):
            d=(j+.5)*.357
            box(rng.choice(clay),((i-12.5)*.284,*slope(d,.087)),(.283,.399,.055),(-s*(ang-.085),0,0),True)
    for i in range(-13,14):
        rod(rng.choice(clay),(i*.284,*slope(.02,.117)),(i*.284,*slope(3.58,.117)),.046,6)
    for i in range(-5,6):
        box(pine,(i*.68,*slope(3.21,-.138)),(.104,.81,.132),(-s*ang,0,0))
    for x in [-3.73,3.73]:
        box(cream,(x,*slope(1.79,.005)),(.096,3.72,.24),(-s*ang,0,0))
        box(trim,(x,*slope(1.79,.137)),(.132,3.73,.056),(-s*ang,0,0))
    rod(iron,(-3.74,s*2.87,2.22),(3.74,s*2.87,2.22),.072,9)
    rod(iron,(-2.95,s*2.45,.18),(-2.95,s*2.45,1.84),.052,8)
    rod(iron,(-2.95,s*2.45,1.84),(-2.95,s*2.87,2.22),.052,8)
rod(0x8e3924,(-3.85,0,4.636),(3.85,0,4.636),.127,9)
box(0x928578,(-1.85,.64,4.48),(.56,.49,1.57),rock=True)
for j in range(13):
    for s in [-1,1]:
        for i in [-1,1]:
            box(rng.choice(clay),(-1.85+i*.144,.64+s*.248,3.82+j*.11),(.276,.04,.098),rock=True)
            box(rng.choice(clay),(-1.85+s*.282,.64+i*.128,3.82+j*.11),(.04,.242,.098),rock=True)
box(iron,(-1.85,.64,5.25),(.7,.63,.115),rock=True)
# Covered entry with open passage, offset plank door and fieldstone steps.
for s in [-1,1]:
    box(cream,(3.27,s*.674,1.08),(.19,.132,2.18))
    box(trim,(4.26,s*.9,1.17),(.132,.132,2.34))
    box(0x716356,(4.26,s*.9,.2),(.238,.238,.37),rock=True)
    box(cream,(3.81,s*.9,2.27),(1.51,.144,.146))
    box(trim,(4.07,s*.9,2.016),(.115,.115,.61),(0,pi/4,0))
    box(cream,(4.52,s*.596,2.53),(.09,1.39,.128),(-s*.45,0,0))
    for k in range(5):
        box(rng.choice(clay),(3.837,s*(.15+k*.263),2.864-k*.131),(1.48,.327,.088),(-s*.395,0,0),True)
box(cream,(3.258,0,2.15),(.18,1.53,.125))
for i in range(6): box(trim,(3.36+i*.173,.67,.998),(.17,.067,1.965))
for z in [.3,1.7]: box(iron,(3.65,.617,z),(.68,.038,.057))
for i in range(7): box(pine,(3.32+i*.174,0,.083),(.166,1.97,.106))
box(0x9b9182,(4.69,0,.042),(.51,1.86,.098),rock=True)
box(dark,(0,0,.044),(6.37,4.52,.092))
rod(0x903d26,(3.14,0,2.964),(4.59,0,2.964),.088,8)
# Two gabled dormers. Their cheeks terminate inside the main roof.
for side in [-1,1]:
    cx=.38 if side<0 else 1.16
    def dormer(x,y,z):
        return (cx+x,side*y,z)
    box(dark,dormer(0,1.58,3.37),(1.59,1.28,1.02))
    for j in range(-6,7):
        z=4.405-abs(j)*.093
        box(rng.choice(boards),dormer(.123*j,2.24,(z+2.86)*.5),(.12,.07,z-2.86))
    box(iron,dormer(0,2.285,2.824),(1.72,.14,.196),(-side*ang,0,0))
    box(cream,dormer(0,2.29,3.48),(1.06,.08,.914))
    for s in [-1,1]:
        for j in range(2):
            box([0x3e565c,0x829ba5][j],dormer(s*.241,2.34,3.286+j*.386),(.44,.033,.352))
        for j in range(7):
            box(rng.choice(boards),dormer(.788*s,1.54,2.91+j*.145),(.069,1.34,.137))
        box(cream,dormer(.78*s,2.266,3.35),(.086,.145,.9))
        box(dark,dormer(.456*s,1.53,4.14),(1.18,2.06,.09),(0,s*.627,0))
        for j in range(4):
            box(rng.choice(clay),dormer(s*(.126+j*.241),1.53,4.444-j*.175),
                (.334,2.04,.079),(0,s*.55,0),True)
        box(cream,dormer(.478*s,2.571,4.122),(1.25,.072,.118),(0,s*.627,0))
    rod(0x9a4933,dormer(0,.52,4.534),dormer(0,2.64,4.534),.082,7)
    box(trim,dormer(0,2.34,2.999),(1.23,.3,.088))

# Zinc flashing, flues, porch pendant and lever.
for x in [-2.006,-1.7]:
    rod(0x8c4a31,(x,.64,5.27),(x,.64,5.55),.107,10)
    rod(iron,(x,.64,5.52),(x,.64,5.588),.135,10)
rod(iron,(3.94,0,2.72),(3.94,0,2.416),.018)
rod(iron,(3.94,0,2.45),(3.94,0,2.395),.128,8)
rod(0xffc15e,(3.94,0,2.18),(3.94,0,2.4),.088,8)
rod(iron,(3.94,0,2.148),(3.94,0,2.191),.107,8)
for i in range(4):
    a=pi*.5*i
    x,y=3.94+.091*cos(a),.091*sin(a)
    rod(iron,(x,y,2.18),(x,y,2.4),.009,4)
rod(0xb39455,(4.1,.61,1.06),(4.1,.54,1.06),.029,6)
rod(0xb39455,(4.1,.54,1.06),(3.96,.54,1.06),.021,6)

# Planters with trailing foliage. The flower heads are grouped for small screens.
for s in [-1,1]:
    box(dark,(3.41,s*1.5,.602),(.33,1.04,.213))
    for z in [.526,.647]:
        box(pine,(3.59,s*1.5,z),(.066,1.119,.11))
    for edge in [-.494,.494]:
        box(pine,(3.42,s*1.5+edge,.599),(.395,.059,.245))
        box(iron,(3.52,s*1.5+edge*.72,.501),(.236,.043,.088))
    for j in range(32):
        p=V((u(3.45,3.61),s*1.5+u(-.46,.46),.714))
        a=j*2.4
        axis=V((cos(a),sin(a),0))
        cross=V((-sin(a),cos(a),0))
        tip=p+axis*.137+V((.038,0,u(.11,.246)))
        cottage.face([p,tip-cross*.078,tip+axis*.071,tip+cross*.078],
                     rng.choice([0x609341,0x39612c,0x6a872e]))
        if j%2: continue
        tip=tip+V((.051,0,.079))
        rod(0x47702e,p,tip,.008,3)
        tone=rng.choice([0xde3749,0xff7367,0xfff6df])
        for k in range(5):
            a=k*2*pi/5
            d=V((-.037*cos(a),.072*sin(a),.061*cos(a)))
            b=V((.023*sin(a),.038*cos(a),-.032*sin(a)))
            cottage.face([tip,tip+d+b,tip+d*1.31,tip+d-b],tone)

house=cottage.build('TimberCottage')

# A single reusable clump of meadow grasses, daisies and blue lupines.
meadow=Model()
for i in range(64):
    x,y=u(-.74,.74),u(-.44,.44)
    a=u(0,2*pi)
    d=V((cos(a),sin(a),0))
    b=V((-sin(a),cos(a),0))*u(.012,.036)
    base=V((x,y,0))
    h=u(.15,.43)
    mid=base+d*.08+V((0,0,h*.73))
    tip=base+d*u(.13,.32)+V((0,0,h))
    color=rng.choice([0x567629,0x6a8736,0x385b23,0x829546])
    meadow.face([base-b*.45,base+b*.45,mid+b,mid-b],color)
    meadow.face([mid-b,mid+b,tip],color)
for i in range(18):
    h=u(.32,.68)
    foot=V((u(-.66,.66),u(-.39,.39),0))
    top=foot+V((u(-.17,.17),u(-.12,.12),h))
    meadow.rod(0x57772f,foot,top,.008,3)
    if i<6:
        for j in range(16):
            p=top+V((0,0,.016*j))
            a=j*2.4
            d=V((cos(a),sin(a),0))*(.073-.0028*j)
            side=V((-sin(a),cos(a),0))*.033
            meadow.face([p,p+d-side,p+d+V((0,0,.062)),p+d+side],
                        [0x7566be,0x9c87d5,0xc0a1e5][j//6])
    else:
        for k in range(9):
            a=k*2*pi/9
            d=V((cos(a),sin(a),u(-.15,.42)))*.064
            side=V((-sin(a),cos(a),0))*.018
            meadow.face([top,top+d*.76-side,top+d,top+d*.76+side],0xfff7dc if i%3 else 0xffc745)
        meadow.face([top+V((.022*cos(j*pi/3),.022*sin(j*pi/3),.008)) for j in range(6)],0xe99518)
flowers=meadow.build('Wildflowers',False)
flowers.location=(4.12,-1.7,0)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'tools/homestead.blend'),compress=True)

# Explicitly export the active colour layer. Bind the packed grain image as base colour.
for obj in [house,flowers]:
    mat=obj.data.materials[0]
    nodes=mat.node_tree.nodes
    base=nodes.get('Principled BSDF').inputs['Base Color']
    mat.node_tree.links.remove(base.links[0])
    base.default_value=(1,1,1,1)
    if obj==house:
        mat.node_tree.links.new(nodes.get('Image Texture').outputs['Color'],base)
file=Path(tmp.name)/'homestead.glb'
bpy.ops.export_scene.gltf(filepath=str(file),export_format='GLB',export_animations=False,
                          export_vertex_color='ACTIVE',export_image_format='JPEG',export_jpeg_quality=86)
(root/'assets/garden/homestead.glb.gz').write_bytes(gzip.compress(file.read_bytes(),9,mtime=0))
