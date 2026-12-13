"""Market, racing and forest trail scenery. Run in Blender from the web root."""
import pathlib, sys
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from blender_mesh import *
random.seed(927)
wood=lambda:random.choice(['8a5432','996039','875231','915e40','a47348'])
iron='303b41'
brass='cc944c'
ivory='f7e6bf'
def lamp(x,y,z):
    for h,r in [(-.16,.13),(.15,.16)]:
        rod((x,y+h,z),(x,y+h+.05,z),r,iron,end=r*.8,n=8)
    rod((x,y-.12,z),(x,y+.15,z),.1,'ffca65',mode='light',n=8)
    for i in range(4):
        a,b=x+.103*cos(i*pi/2),z+.103*sin(i*pi/2)
        rod((a,y-.12,b),(a,y+.15,b),.013,iron)
# Vendor's oak counter, folded canvas and stocked shelves
for i in range(13):
    x=(i-6)*.30
    box((x,.065,-.43),(.294,.13,2.52),wood())
    box((x,.495,.56),(.295,.74,.08),wood())
    box((x,1.51,-1.62),(.295,2.83,.07),wood())
    for y in [.24,.76]:
        rod((x,y,.6),(x,y,.62),.017,iron)
for y,z in [(.2,.62),(.8,.62),(2.79,.65),(2.9,-1.51)]:
    box((0,y,z),(3.86,.11,.09),wood())
for y,z,d in [(.865,.25,1),(1.2,-1.33,.46),(1.96,-1.33,.46)]:
    box((0,y,z),(3.84,.11,d),'b07c4a')
for s in [-1,1]:
    for z in [.61,-1.51]:
        box((1.76*s,1.52,z),(.15,3,.15),wood())
        rod((1.76*s,2.17,z),(1.12*s,2.8,z),.065,wood())
        for h in [.22,2.15]:box((1.76*s,h,z),(.17,.085,.17),iron)
    box((s,3,.92),(.065,.55,.06),wood())
    lamp(s*1.72,2.38,.83)
    for y in [1.255,2.015]:
        for j in range(5):
            x=s*(.39+j*.286)
            rod((x,y,-1.3),(x,y+.26,-1.3),.115,random.choice(['713524','b57419','565928','793746']),n=10)
            rod((x,y+.26,-1.3),(x,y+.3,-1.3),.119,brass,n=10)
            box((x,y+.13,-1.186),(.14,.11,.015),ivory)
for i in range(15):
    x=(i-7)*.28
    c='paint' if i%2==0 else ivory
    for s in [-1,1]:
        box((x,3.105,-.4+s*.705),(.283,.067,1.56),c,(s*.42,0,0))
    box((x,2.72,1.015),(.28,.2,.06),c)
    oval((x,2.62,1.017),(.14,.083,.032),c,8)
finish('canopy',(0,0,0))

# Race truss in the local pit frame. Keep the entire road clear.
for s in [-1,1]:
    for dx in [-.24,.24]:
        for z in [-.28,.28]:
            x=7.65*s+dx
            rod((x,-.4,z),(x,6.12,z),.062,'afb9be',metal=.6)
            for i in range(7):
                rod((x,i*.8,z),(x-dx*2,(i+1)*.8,z),.029,iron)
    box((7.65*s,.51,0),(.91,1.2,.98),'b12e29')
    for h in [.45,.85]:box((7.65*s,h,0),(.93,.18,1),'f4f0db')
for z in [-.29,.29]:
    for y in [5,6.1]:
        rod((-7.96,y,z),(7.96,y,z),.081,'b9c9cd',metal=.6)
    for i in range(20):
        x=-7.9+i*.79
        rod((x,5+1.1*(i%2),z),(x+.79,6.1-1.1*(i%2),z),.046,iron)
    for i in range(32):
        for j in range(2):
            box(((i-15.5)*.49,5.3+j*.49,z*1.29),(.49,.49,.06),iron if (i+j)%2 else 'f4f0df',mode='masonry')
    box((0,5.55,z*1.55),(4.9,1.18,.15),iron)
    for i in range(-2,3):
        for d in [-.17,.17]:
            rod((i*.92+d,5.55,z*1.8),(i*.92+d,5.55,z*2.15),.16,'df3021',mode='light',n=12)
finish('raceTruss',(14,0,0))

# Covered grandstand with stepped seating and cantilever supports
for i in range(5):
    box((0,i*.38-.22,-i*.86),(13,1.15,.88),'777a76')
    for j in range(-9,10):
        if j==0: continue
        x=j*.66
        c=['ab2c23','d44734','faf2de','1b5367','21415a'][i]
        box((x,.52+i*.38,-i*.86),(.55,.09,.48),c)
        box((x,.75+i*.38,-i*.86-.23),(.55,.52,.09),c,(-.13,0,0))
for x in [-6,-3,0,3,6]:
    rod((x,-.6,-4),(x,5,-4),.117,iron)
    rod((x,3,-4),(x,5.38,-1.1),.072,iron)
    rod((x,4.95,-4.2),(x,5.62,1),.107,iron)
for i in range(27):
    box(((i-13)*.51,5.4,-1.64),(.5,.12,5.56),'c2cacc',(-.13,0,0))
box((0,5.65,1.1),(13.8,.42,.13),'a83124')
finish('stands',(14,10,0))

def bank():
    for _ in range(10):
        x,z=U(-1,1),U(-.45,.45)
        r=U(.12,.39)
        oval((x,r*.2,z),(r,.7*r,r*.82),random.choice(['66665a','878073','616356']),7)
    for _ in range(45):
        x,z=U(-1,1),U(-.54,.54)
        h=U(.27,.76)
        rod((x,-.13,z),(x+U(-.22,.22),h,z+U(-.22,.22)),.041,random.choice(['72823a','556523','919245']),end=.005,n=3,mode='leaf')
        if random.random()<.25:
            rod((x,0,z),(x,h+.14,z),.012,'677832',n=4)
            oval((x,h+.14,z),(.055,.105,.055),'a884cc',6,mode='leaf')
bank()
finish('heath',(0,7,0))
for s in [-1,1]:
    x=1.89*s
    box((x,1.55,0),(.27,4.25,.27),wood())
    for i in range(3):
        box((x,.2+i*.23,0),(.62-.07*i,.23,.62-.07*i),'716e65')
    for y in [.8,2.52,3.3]:box((x,y,0),(.3,.095,.3),iron)
    rod((x,2.57,0),(x*.59,3.42,0),.105,wood())
    for z in [-.36,.36]:
        lamp(s*1.84,2.27,z)
        rod((x,2.53,0),(s*1.84,2.47,z),.05,iron)
for z in [-.17,.17]:
    box((0,3.43,z),(4.88,.27,.12),wood())
for i in range(25):
    for s in [-1,1]:
        box(((i-12)*.2,3.85,s*.39),(.195,.1,.98),wood(),(s*.57,0,0))
rod((-2.54,4.15,0),(2.54,4.15,0),.09,'543831')
finish('trailArch',(0,12,0))
# porch
# Village cottage porch, dormer trim, shutters and geranium boxes
for i in range(3):
    box((0,.24-i*.1,2.4+i*.22),(2.32,.19,.3),wood())
for s in [-1,1]:
    box((.94*s,1.44,2.88),(.115,2.38,.115),wood())
    rod((.94*s,2.01,2.88),(.94*s,2.72,2.28),.061,wood())
    box((1.6*s,1.28,2.44),(1.06,.28,.32),wood())
    for d in [-1,1]:
        box((1.6*s+.69*d,2,2.25),(.32,1.03,.08),'345751')
        for j in range(7):
            box((1.6*s+.69*d,1.61+j*.126,2.31),(.28,.071,.047),'47736c',(.18,0,0))
    for j in range(12):
        x=1.6*s+U(-.46,.46)
        oval((x,1.46,2.42),(.093,.1,.132),'466128',6)
        oval((x,U(1.48,1.62),2.48),(.055,.058,.06),random.choice(['c33036','e87165',ivory]),6)
    for z in [s*2.7]:
        box((0,3.06,z),(5.93,.16,.12),'533320')
    rod((2.83*s,3.04,-2.62),(2.83*s,5.08,0),.09,wood())
    rod((2.83*s,3.04,2.62),(2.83*s,5.08,0),.09,wood())
for j in range(13):
    box(((j-6)*.19,2.72,2.72),(.185,.085,1.32),'474944',(.41,0,0))
box((0,2.49,3.31),(2.52,.14,.12),wood())
lamp(.76,2,2.44)
finish('porch',(7,18,0))
bpy.ops.wm.save_as_mainfile(filepath=str(Path('tools/landscape.blend').resolve()),compress=True)
Path('assets/landscape.json.gz').write_bytes(gzip.compress(json.dumps(pack,separators=(',',':')).encode(),mtime=0))
