"""Snow country meshes. Run with Blender in the web repository."""
import sys, pathlib
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from blender_mesh import *
random.seed(9137)
snow='edf4fc'
ice='bccfe2'
steel='384752'
pine='283e36'
brass='c69251'
red='982e27'
wood=['79462b','895436','935d3d','6e402b','805132']
choose=random.choice
def board(p,d,c,rot=(0,0,0),**kw):
    box(p,d,c,rot,mode='masonry',**kw)
def post(x,z,h,y=0):
    box((x,y+h/2,z),(.2,h,.2),wood[0])
    board((x,y+.14,z),(.247,.28,.247),steel,metal=.6)
def lamp(x,y,z):
    for h,r,c in [(0,.18,steel),(.39,.205,steel),(.43,.198,snow)]:
        box((x,y+h,z),(r*2,.056,r*2),c)
    box((x,y+.19,z),(.26,.35,.26),'ffbd62',mode='light')
    for s in [-1,1]:
        for t in [-1,1]: rod((x+s*.144,y,z+t*.144),(x+s*.144,y+.4,z+t*.144),.016,steel,n=4)
def roof(w,d,h,r):
    a=__import__('math').atan2(r,d)
    length=(r*r+d*d)**.5
    for s in (-1,1):
        for dy,thick,c in [(0,.21,wood[3]),(.24,.32,snow)]:
            box((0,h+r/2+dy,s*d/2),(2*w,thick,length+.22),c,(s*a,0,0))
        for x in [-w+.1,-w*.58,0,w*.58,w-.1]:
            board((x,h+r*.5-.17,s*d/2),(.17,.18,length+.18),wood[2],(s*a,0,0))
        for i in range(int(w*4)):
            x=-w+.25+i*.5
            oval((x,h+.214,s*(d+.08)),(.33,U(.105,.18),U(.145,.26)),snow,6)
            if U(0,1)<.53: rod((x,h+.127,s*(d+.15)),(x,h-U(.13,.5),s*(d+.15)),.039,'d1e6f4',.004,n=5,rough=.16)
    rod((-w,h+r+.28,0),(w,h+r+.28,0),.14,snow,n=8)
# Ski chalet. A raised stone plinth, notched log ends, timber porch and lit casements.
for i in range(13):
    y=.37+i*.235
    for s in [-1,1]:
        rod((-3.72,y,s*2.75),(3.72,y,s*2.75),.163,choose(wood),n=10)
        rod((s*3.5,y+.096,-2.99),(s*3.5,y+.096,2.99),.16,choose(wood),n=10)
for s in [-1,1]:
    for j in range(9):
        z=2.86-j*.324
        board((s*3.5,3.37+j*.234,0),(.21,.247,z*2),choose(wood))
    for j in range(14):
        board((-3.25+j*.5,.087,s*2.77),(.493,.42,.42),choose(['74716e','625f5f','88817c']))
    for j in range(11): board((s*3.53,.087,-2.5+j*.5),(.43,.43,.493),'757472')
    for x in (-2.03,2.03):
        z=2.948*s
        box((x,1.82,z),(1.49,1.49,.12),wood[3])
        board((x,1.82,z+.072*s),(1.27,1.28,.031),'ffb554',rough=.18)
        for t in [-1,0,1]:
            board((x+t*.654,1.82,z+.106*s),(.068,1.365,.082),'d6b486')
            board((x,1.82+t*.654,z+.109*s),(1.335,.066,.085),'d6b486')
        for t in [-1,1]:
            box((x,1.82+.774*t,z+.1*s),(1.65,.113,.316),wood[2])
            oval((x,1.904+.774*t,z+.196*s),(.825,.079,.164),snow,10)
    post(s*1.04,3.87,2.72)
    rod((s*1.04,2.03,3.87),(s*.42,2.69,3.87),.086,wood[1])
    for j in range(6):
        board((s*.48,1.3,2.965),(.112,2.38,.19),wood[0])
        board((s*(.04+j*.073),1.27,2.962),(.067,2.32,.128),'355550')
    lamp(s*.85,1.79,3.08)
box((0,2.71,3.49),(2.65,.18,1.49),wood[3],(.147,0,0))
box((0,2.88,3.49),(2.72,.23,1.52),snow,(.147,0,0))
for i in range(3): box((0,.24-i*.09,3.4+i*.44),(2.3,.19,.53),wood[2])
rod((.327,1.2,3.083),(.327,1.52,3.083),.032,brass,metal=.64)
roof(4.12,3.32,3.045,2.27)
for j in range(8):
    for i in (-1,1): board((2.2+i*.186,4.52+j*.192,-1),(.366,.185,.695),choose(['7a6660','967a6e','73554b']))
box((2.2,5.984,-1),(.88,.106,.85),snow)
rod((2.2,6,-1),(2.2,6.21,-1),.213,steel)
finish('chalet',(0,0,0))

# Each bough has a drooping fan with a ridged snow mantle and uneven tips.
def fir(name,h,r,layers,n,detail):
    rod((0,-.8,0),(0,h,0),.227,'594336',.022,n=7)
    # Paired panels fold around the spine of each bough. The UV axis runs
    # from the cut end to the tip. Use fewer whorls on distant trees.
    for j in range(layers):
        t=j/layers
        for i in range(n):
            angle=tau*i/n+j*2.39+U(-.23,.23)
            u=V((sin(angle),0,cos(angle)))
            v=V((cos(angle),0,-sin(angle)))
            y=h*(.25+.767*t)+U(-.18,.18)
            length=r*(1-.89*t)*U(.91,1.23)
            p=V((0,y,0))
            width=length*(.56 if detail else .84)
            tilt=U(.32,.68)
            rise=U(-.08,.12)
            pts=[]
            for f in [0,.54,1]:
                mid=p+u*length*f+V((0,length*(rise*f-tilt*f**.79),0))
                for side in (-1,0,1):
                    pts.append(mid+v*width*side-V((0,abs(side)*width*.59,0)))
            faces=[(a,a+3,a+4,a+1) for a in (0,1,3,4)]
            put(pts,faces,choose(['e3edf3','ffffff','f1f6fc','dae6f2']),.8,mode='spray')
    for i in range(4):
        angle=i*pi/4
        v=V((cos(angle),0,-sin(angle)))
        pts=[V((0,h-.95+f*.536,0))+v*side*.31 for f in range(3) for side in (-1,0,1)]
        put(pts,[(a,a+3,a+4,a+1) for a in (0,1,3,4)],snow,.85,mode='spray')
    finish(name,(len(pack)*6,12,0))
fir('a',9,2.32,14,10,True)
fir('b',6.5,2.52,11,10,True)
fir('alo',9,2.32,7,6,False)
fir('blo',6.5,2.52,6,6,False)

# Lift cabins use the actual six and nine metre cable clearances.
for top in (False,True):
    h=9 if top else 6
    board((0,.005,0),(9,.39,9),'898787')
    for s in (-1,1):
        for t in (-1,1):
            x,z=s*3.8,t*3.8
            board((x,h*.5+.52,z),(.39,h+1.12,.39),wood[1])
            board((x,.68,z),(.57,1.05,.57),'786c63')
            for a in [.19,.33,.79,.91]: board((x,h*a,z),(.425,.093,.425),steel,metal=.6)
            for dx,dz in [(1.7*s,0),(0,1.7*t)]:
                rod((x,h-.79,z),(x-dx,h+1.04,z-dz),.149,wood[2],n=6)
        board((s*3.8,h+1.076,0),(.36,.43,9.3),wood[2])
        board((0,h+1.076,s*3.8),(9.3,.43,.36),wood[2])
        lamp(s*3.8,2.77,4.14)
        lamp(s*3.8,2.77,-4.14)
        for i in range(13):
            board((s*3.8,.82,-2.16+i*.36),(.125,1.27,.295),choose(wood))
        board((s*3.8,1.49,0),(.196,.081,4.85),snow)
    for i in range(6):
        a=i*pi/6
        rod((1.6*cos(a),h,1.6*sin(a)),(-1.6*cos(a),h,-1.6*sin(a)),.067,steel,metal=.68)
    rod((0,h-.3,0),(0,h+1.38,0),.289,red,n=12)
    for i in range(28):
        rod((1.6*cos(tau*i/28),h,1.6*sin(tau*i/28)),(1.6*cos(tau*(i+1)/28),h,1.6*sin(tau*(i+1)/28)),.156,steel,n=6)
    roof(4.79,4.65,h+1.27,1.63)
    z=-5.4 if top else 5.4
    box((0,1.21,z),(3,2.42,2.41),red)
    for s in (-1,1):
        for i in range(7):
            board((1.52*s,.67+i*.163,z),(.079,.095,1.79),steel)
    box((0,2.55,z),(3.25,.25,2.71),snow)
    finish('summit' if top else 'base',(top*13,-14,0))
for s in (-1,1):
    for x in [-.415,-.14,.14,.415]:
        if s==1:
            box((x,-.056,0),(.267,.106,.54),'283843',rough=.58)
            box((x,.305,-.292),(.267,.559,.086),'28485c',(.107,0,0),rough=.57)
    for a,b in [((s*.57,-.09,.24),(s*.57,-.09,-.31)),((s*.57,-.09,-.31),(s*.57,.625,-.31)),((s*.57,.625,-.31),(0,.625,-.31)),((s*.57,.573,-.31),(s*.57,.44,.307)),((s*.57,.44,.307),(s*.43,-.49,.355))]:
        rod(a,b,.026,steel,n=6,metal=.61)
rod((0,.624,-.31),(0,2.29,-.31),.043,steel,metal=.69)
rod((0,2.29,-.31),(0,2.29,.061),.054,steel)
rod((-.59,.44,.307),(.59,.44,.307),.033,'b6b7b2',metal=.57)
board((0,-.496,.36),(1,.056,.179),steel)
board((0,.624,-.31),(1.2,.051,.097),red)
finish('chair',(10,0,1))

for hat in ('top','bucket'):
    for y,r in [(.57,.663),(1.354,.509),(2.023,.382)]:
        oval((0,y,0),(r,r*.963,r),snow,18,rough=.95)
    for s in (-1,1):
        oval((s*.133,2.109,.343),(.043,.046,.039),'272324',8)
        rod((s*.36,1.42,0),(s*1.014,1.87,.04),.048,'513724',.023)
        rod((s*.826,1.738,.028),(s*.878,1.983,.048),.026,'634025',.009)
        rod((s*.924,1.794,.025),(s*1.149,1.786,.018),.017,'563527',.008)
    for i in range(-2,3): oval((i*.059,1.889+.013*i*i,.347),(.019,.018,.019),'443530',6)
    for i in range(3): oval((0,1.156+.16*i,.506-.051*abs(i-1)),(.041,.045,.03),steel,8)
    rod((0,2.01,.324),(.041,2.026,.649),.066,'d3702b',.009,n=9)
    rod((0,1.613,0),(0,1.787,0),.424,red,n=18)
    board((.254,1.48,.426),(.165,.59,.073),red,(.14,0,.167))
    for j in range(4): board((.27,1.241+.05*j,.49),(.158,.021,.022),brass)
    c=steel if hat=='top' else '748187'
    rod((0,2.269,0),(0,2.314,0),.417 if hat=='top' else .34,c,n=18)
    rod((0,2.313,0),(0,2.661,0),.286,c,.281 if hat=='top' else .208,n=18)
    rod((0,2.32,0),(0,2.41,0),.295,red,n=18)
    oval((0,2.666,0),(.284,.047,.274),snow)
    finish(hat,(14 if hat=='top' else 17,0,0))

rod((0,0,0),(0,3,0),.088,steel,.052,metal=.63)
for y,r in [(.02,.18),(.39,.149),(2.8,.115),(3,.181)]:
    rod((0,y,0),(0,y+.082,0),r,steel,metal=.62)
lamp(0,3.04,0)
rod((0,3.49,0),(0,3.663,0),.314,snow,.048,n=8)
finish('lantern',(20,0,0))
for i in range(5): board((0,.467,-1.04+i*.51),(1.568,.128,.502),choose(wood))
for s in [-1,1]:
    x=.708*s
    for z in (-.94,.76): rod((x,.086,z),(x,.713,z),.052,steel)
    rod((x,.085,-1.54),(x,.085,1.29),.058,brass,metal=.74)
    for i in range(10):
        def arc(j):return (x,.537-.452*cos(j*.25),1.29+.452*sin(j*.25))
        rod(arc(i),arc(i+1),.057,brass,metal=.74)
    for i in range(4): board((x,.57+i*.132,0),(.115,.126,2.58),red)
    board((x,1.068,0),(.137,.051,2.624),brass,metal=.69)
for i in range(8): board((0,.61+i*.149,-1.22-i*.029),(1.55,.147,.106),red)
for i,c in enumerate([pine,'932535','354b69','b48449','c84a33','315845']):
    x,z=(i%2-.5)*.622,(i//2-1)*.706
    h=U(.61,1.02)
    box((x,.54+h/2,z),(.594,h,.644),c)
    for a,b in [(.064,.657),(.606,.061)]: board((x,.54+h/2,z),(a,h+.014,b),'e0bd79')
finish('sleigh',(23,0,0))
# Staggered snow blocks, scaled to the original arena wall hit boxes.
for j in range(3):
    for i in range(7+j%2):
        n=7+j%2
        board(((i-(n-1)/2)/n,-.382+j*.336,0),(.991/n,.326,U(.98,1.16)),choose([snow,'dde8f0','e2eff7']))
for i in range(8): oval(((i-3.5)/8,.453,0),(.094,U(.117,.158),.594),snow,7)
finish('bank',(27,0,1))
bpy.context.preferences.filepaths.save_version=0
# The snowmobile is in the local coordinate system of its body joint.
rubber='23262a'
alloy='a5adb0'
def panel(p,d,c,rot=(0,0,0),**kw):
    box(p,d,c,rot,b='body',**kw)
def bar(a,b,r,c,**kw):
    rod(a,b,r,c,b='body',**kw)
rings([(z,0,y,w,h) for z,y,w,h in [(-.59,.583,.322,.127),(-.24,.597,.438,.23),(.054,.68,.481,.296),(.392,.716,.535,.337),(.761,.663,.493,.291),(1.122,.558,.353,.176),(1.27,.535,.261,.067)]],'paint',16,b='body',rough=.29,metal=.26)
panel((0,.464,-.62),(.839,.192,1.677),steel)
panel((0,.62,-.693),(.746,.18,1.441),'paint',rough=.32)
panel((0,.445,-.657),(.93,.057,1.55),alloy,metal=.67)
panel((0,.78,-.668),(.54,.18,1.233),rubber)
for i in range(10): panel((0,.874,-1.22+i*.119),(.48,.019,.082),'383838')
panel((0,.641,-1.439),(.427,.081,.05),'b32a17',mode='light')
panel((0,1.17,.222),(.734,.514,.034),'9ecbde',(-.57,0,0),rough=.07,mode='glass')
bar((0,.826,0),(0,1.118,-.103),.029,alloy,metal=.69)
bar((-.402,1.118,-.103),(.402,1.118,-.103),.022,alloy,metal=.7)
panel((0,.064,-.72),(.476,.073,1.351),rubber)
for i in range(18): board((0,.022,-1.406+.081*i),(.497,.035,.038),rubber,b='body')
for i in range(5):
    z=-1.291+i*.293
    bar((-.261,.214,z),(.261,.214,z),.164,rubber,n=14)
    bar((-.28,.214,z),(.28,.214,z),.105,steel,n=12)
    bar((-.29,.214,z),(.29,.214,z),.047,alloy,n=8)
for s in (-1,1):
    x=.48*s
    panel((x,.048,.722),(.162,.064,1.248),rubber)
    panel((x,.118,1.453),(.162,.058,.282),rubber,(-.58,0,0))
    bar((x,.122,1.181),(x,.275,1.414),.021,'paint')
    bar((x,.275,1.414),(x,.197,1.547),.021,'paint')
    for z in [.49,.907]: bar((x,.07,.718),(s*.242,.483,z),.032,alloy,metal=.74)
    bar((x,.096,.706),(x*.728,.627,.679),.044,red)
    bar((s*.286,1.119,-.103),(s*.46,1.119,-.103),.034,rubber)
    panel((s*.174,.819,.925),(.238,.112,.091),'ffdfa0',(.59,0,0),mode='light')
    for i in range(5): panel((s*.472,.714,.189+.086*i),(.112,.177,.024),rubber,(-.35,0,0))
    bar((s*.372,.704,-1.324),(s*.372,.889,-1.45),.026,steel)
bar((-.384,.891,-1.45),(.384,.891,-1.45),.026,steel)
finish('sled',(30,0,0))
# Waxed skis and bindings at the valley station.
for x in [-1.51,1.51]:post(x,0,1.43)
box((0,1.393,0),(3.36,.129,.15),wood[1])
box((0,1.477,0),(3.36,.069,.153),snow)
for i,c in enumerate([red,'305877','c48027',pine,'7c2420','394771']):
    for s in (-1,1):
        x=(i-2.5)*.49+s*.071
        board((x,.903,.152),(.124,1.762,.03),c,rough=.37)
        board((x,1.866,.197),(.124,.201,.031),c,(.469,0,0))
        for y in (.63,.92):board((x,y,.199),(.111,.111,.087),steel)
        for y in (1.494,1.55):board((x,y,.17),(.124,.031,.011),snow)
finish('rack',(33,0,0))
# Rose hips and dry bentgrass protrude from windswept drifts.
for i in range(7):
    a=2.4*i
    x,z=cos(a)*U(.21,.57),sin(a)*.37
    h=U(.45,.87)
    mid=(x*.44,h*.48,z*.62)
    rod((0,-.093,0),mid,.014,'634739',.011,n=4)
    for sign in (-1,1):
        tip=(x+sign*.083,h+sign*.077,z)
        rod(mid,tip,.01,'67443a',.004,n=4)
        if i%2==0:
            rod((tip[0]-.028,tip[1],z),tip,.029,'a52821',.017,n=5)
for i in range(34):
    x,z=U(-.5,.5),U(-.34,.34)
    tip=U(.19,.49)
    put([(x,-.08,z),(x+.023,-.08,z),(x*1.23,tip*.71,z),(x*1.34+.076,tip,z+.01)],
        [(0,1,2),(2,1,3)],choose(['bc9461','947046','ba9260']),.87,mode='twig')
finish('hips',(37,0,0))
for i in range(3):
    x,z=i*.54-.54,U(-.19,.19)
    size=U(.31,.59)
    rings([(y,z,x,size*w,size*w*1.17) for y,w in [(-.22,.84),(.1,1),(.26,.64)]],choose(['60584f','766a62','686663']),7,1,rough=.91)
    oval((x,.26,z),(size*1.13,.185,size),snow,8)
finish('outcrop',(40,0,0))
# Faded timber ski fence alongside the chalet.
for x in (-1.88,1.88):
    board((x,.44,0),(.137,1.28,.157),wood[1])
    oval((x,1.1,0),(.119,.067,.113),snow,6)
for y in (.314,.893):
    board((0,y,0),(3.86,.132,.093),wood[0])
    board((0,y+.089,0),(3.91,.068,.134),snow)
finish('rail',(43,0,0))
# Pack the needle texture so the editable scene also works away from the repo.
spruce=bpy.data.images.load(str(Path('assets/spruce.webp').resolve()))
spruce.pack()
for obj in bpy.context.scene.objects:
    if obj.data.uv_layers.get('Spruce'):
        m=obj.data.materials[0].copy()
        obj.data.materials[0]=m
        m.use_nodes=True
        nodes=m.node_tree.nodes
        shader=nodes.get('Principled BSDF')
        image=nodes.new('ShaderNodeTexImage')
        image.image=spruce
        image.location=(-450,180)
        for out,inp in [('Color','Base Color'),('Alpha','Alpha')]:
            m.node_tree.links.new(image.outputs[out],shader.inputs[inp])
bpy.ops.wm.save_as_mainfile(filepath=str(Path('tools/winter.blend').resolve()),compress=True)
for name,rows in pack.items(): print(name,sum(len(r[-1]) for r in rows)//3)
Path('assets/winter.json.gz').write_bytes(gzip.compress(json.dumps(pack,separators=(',',':')).encode(),mtime=0))
