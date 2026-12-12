"""Run from repo root with Python 3.11, bpy 4.3.0, numpy 1.26 and Pillow.
Blender Z up, X towards the cottage entrance. Export Y up for Three.js.
"""
import math as m, gzip, struct, random
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from PIL import Image
from pathlib import Path

out = Path('assets/garden')
out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
rng = random.Random(21)
bm = bmesh.new()
paint = bm.faces.layers.int.new('paint')
uv = bm.loops.layers.uv.new()
stream = bytearray()
pi = m.pi
cream, oak, dark, teal, gold = 0xffedbf, 0xa6552d, 0x583039, 0x197777, 0xffb636

def part(color, pos, size, angle=0, sides=0, taper=1, bevel=0):
    p = Vector(pos)
    rot = Matrix.Rotation(angle,3,'X')
    old = set(bm.verts)
    if sides:
        verts = bmesh.ops.create_cone(bm,cap_ends=True,segments=sides,radius1=.5,radius2=.5*taper,depth=1)['verts']
    else:
        verts = bmesh.ops.create_cube(bm,size=1)['verts']
    for v in verts:
        v.co = Vector([a*b for a,b in zip(v.co,size)])
    if bevel:
        edges = set(e for v in verts for e in v.link_edges)
        bmesh.ops.bevel(bm,geom=list(edges)+verts,offset=bevel,segments=1,affect='EDGES')
    # Disconnected solids. Map grain along the longest edge of each face.
    added = set(bm.verts)-old
    for f in {f for v in added for f in v.link_faces}:
        f[paint] = color
        f.normal_update()
        e = max(f.edges,key=lambda e:e.calc_length())
        u = (e.verts[0].co-e.verts[1].co).normalized()
        v = f.normal.cross(u)
        for l in f.loops:
            l[uv].uv = (l.vert.co.dot(u)/2,l.vert.co.dot(v)/2)
    for v in added:
        v.co = rot @ v.co + p


def bake(name):
    global bm, paint, uv
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bm.normal_update()
    bm.verts.index_update()
    assert all(f[paint] and f.calc_area()>1e-10 for f in bm.faces)
    print([tuple(round(fn(v.co[i] for v in bm.verts),2) for i in range(3)) for fn in (min,max)])
    tree = BVHTree.FromBMesh(bm)
    sun = Vector((.51,.60,.616)).normalized()
    rays = [Vector((m.cos(i*2.4)*m.sqrt(1-z*z),m.sin(i*2.4)*m.sqrt(1-z*z),z))
            for i in range(40) for z in [(i+.5)/20-1]]
    data, indices, cache = {}, [], {}
    tint = bm.loops.layers.color.new('Sunlight')
    for f in bm.faces:
        n = f.normal
        for l in f.loops:
            p = l.vert.co
            key = (l.vert.index,tuple(round(x,3) for x in n),f[paint])
            if key not in cache:
                origin = p+n*.008
                ao = sum(1-hit/1.6 for d in rays if d.dot(n)>0 and
                         (hit:=tree.ray_cast(origin,d,1.6)[3]) is not None)/20
                direct = max(0,n.dot(sun)) if tree.ray_cast(origin,sun)[0] is None else 0
                light = (.87 + .22*n.z + .24*direct)*(1-.68*ao)
                cache[key] = [min(255,round(((f[paint]>>k)&255)*light**.45)) for k in (16,8,0)]
            rgb = cache[key]
            l[tint] = [x/255 for x in rgb]+[1]
            row = struct.pack('<3h3b2h3B',*[round(x*1000) for x in (p.x,p.z,-p.y)],
                *[round(x*127) for x in (n.x,n.z,-n.y)],*[round(x*1024) for x in l[uv].uv],*rgb)
            indices.append(data.setdefault(row,len(data)))
    stream.extend(struct.pack('<II',len(data),len(indices)))
    stream.extend(b''.join(data))
    stream.extend(struct.pack('<%dH'%len(indices),*indices))
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    obj = bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    print(name,len(data),len(indices)//3,flush=True)
    bm.free()
    bm = bmesh.new()
    paint = bm.faces.layers.int.new('paint')
    uv = bm.loops.layers.uv.new()

# Scalloped overlapping courses and ridge caps.
a = m.atan2(1.45,2.3)
for sign in [-1,1]:
    for j in range(8):
        d = (j+.5)*.394
        for i in range(14):
            part(rng.choice([0x286077,0x346b80,0x2d6171,0x386f7c]),
                 ((i-6.5)*.511,sign*d*m.cos(a),4.205-d*m.sin(a)),(.51,.475,.095),-sign*(a-.087))
    # Cottage shutters with brass latches.
    for side in [-1,1]:
        x = -.6+side*.91
        for i in range(3):
            part(teal,(x+(i-1)*.142,sign*2.36,1.45),(.138,.105,1.12),bevel=.012)
        for h in [1.12,1.78]:
            part(cream,(x,sign*2.43,h),(.45,.06,.073))
        part(gold,(x,sign*2.47,1.44),(.07,.04,.07))
    for j in range(11):
        part(oak,(3.215,sign*1.52,.34+j*.199),(.075,1.49,.192),bevel=.009)
    part(cream,(3.31,sign*1.47,1.42),(.18,.83,1.08),bevel=.035)
    part(0x5199aa,(3.408,sign*1.47,1.42),(.035,.68,.91))
    for w,h in [(.065,.95),(.71,.056)]:
        part(cream,(3.442,sign*1.47,1.42),(.06,w,h))
    part(teal,(3.46,sign*1.47,.862),(.36,.98,.14),bevel=.025)
    part(cream,(3.46,sign*1.47,2.01),(.37,1,.12),bevel=.018)
    part(dark,(3.45,sign*.77,2.25),(.7,.12,.12))
part(teal,(3.51,0,2.38),(1,1.87,.14),bevel=.045)
for i in range(16):
    part(0x204758,((i-7.5)*.454,0,4.244),(.45,.26,.18),bevel=.04)
bake('Cottage')
# Half-timbered mill, separate rotor around local X.
part(cream,(0,0,4.6),(6,6,9.2),sides=16,taper=.62)
for h,r in [(.38,6.12),(4.5,5.25),(8.85,4.18)]:
    part(dark,(0,0,h),(r,r,.36),sides=16)
part(0xb34028,(0,0,10.43),(5.5,5.5,2.8),sides=16,taper=.08)
part(gold,(0,0,12.07),(.45,.45,.66),sides=8,taper=.28)
for y in [-.87,.87]:
    part(teal,(2.21,y,5.82),(.32,.68,1.26),bevel=.09)
    part(cream,(2.4,y,5.82),(.1,.078,1.28))
    part(cream,(2.4,y,5.82),(.1,.74,.08))
part(oak,(2.91,0,1.41),(.31,1.8,2.8),bevel=.12)
part(dark,(2.36,0,7.36),(1.05,.48,.48))
bake('Mill')
for i in range(4):
    a = i*pi/2
    def sail(c,y,z,w,h,x=0):
        part(c,(x,y*m.cos(a)-z*m.sin(a),z*m.cos(a)+y*m.sin(a)),(.1,w,h),a)
    sail(dark,0,2.98,.17,6.14)
    sail(cream,.59,3.8,1.08,4.47,-.07)
    sail(oak,1.12,3.8,.085,4.6)
    for j in range(8): sail(oak,.6,1.64+j*.62,1.26,.072,.02)
part(gold,(.08,0,0),(.72,.72,.44),pi/2,bevel=.11)
bake('Sails')
# Roadside lantern with copper cap and honey glass.
part(dark,(0,0,1.52),(.18,.18,3.04),sides=8,taper=.72)
for h,w in [(.25,.36),(.59,.25),(2.87,.39),(3.04,.54),(3.67,.66)]:
    part(teal,(0,0,h),(w,w,.48 if h==.25 else .11),sides=8)
part(0xffdb75,(0,0,3.36),(.41,.41,.58),bevel=.045)
for x in [-.21,.21]:
    for y in [-.21,.21]: part(dark,(x,y,3.36),(.047,.047,.61))
part(0x28726c,(0,0,3.84),(.68,.68,.29),sides=8,taper=.17)
part(gold,(0,0,4),(.13,.13,.2),sides=8)
bake('Lantern')
(out/'village.bin.gz').write_bytes(gzip.compress(stream,compresslevel=9,mtime=0))
y,x = np.mgrid[:256,:256]*pi/128
grain = 217+12*np.cos(y*7+np.sin(x*2))+8*np.cos(y*36+4*np.sin(x+y))+np.random.default_rng(42).normal(0,5,x.shape)
Image.fromarray(np.uint8(np.clip(grain,0,255))).convert('RGB').save(out/'grain.webp',quality=83)

# Tileable moss: independent noise scales for clumps and leaf tips.
rng = np.random.default_rng(815)
def noise(n):
    src = rng.random((n,n)).astype('float32')
    return np.asarray(Image.fromarray(np.tile(src,(3,3))).resize((1536,1536),Image.Resampling.BICUBIC))[512:1024,512:1024]
moss = sum(noise(n)*w for n,w in [(6,.32),(24,.22),(87,.25),(240,.21)])
colors = np.array([43,75,31])+moss[:,:,None]**1.65*np.array([142,127,49])
Image.fromarray(np.uint8(np.clip(colors,0,255))).save(out/'moss.webp',quality=84)

# Bake a layered volume into a cloud impostor using front-to-back extinction.
y,x = np.mgrid[-1:1:256j,-2:2:512j]
bumps = [(rng.uniform(-1.5,1.5),rng.uniform(-.45,.45),rng.uniform(.24,.51)) for _ in range(32)]
bumps += [(-.39,.1,.79),(.47,-.25,.62)]
field = np.zeros_like(y)
light = np.zeros_like(y)
for z in np.linspace(-1,1,44):
    density = np.zeros_like(y)
    for cx,cz,r in bumps:
        if abs(z-cz)>r: continue
        dy = y-.48+r*.99
        d = r*r-(x-cx)**2-dy**2-(z-cz)**2
        density = np.maximum(density,d)
    f = np.clip(density*4,0,.54)*(1-field)
    light += f*np.clip(.85-y*.27-z*.17,0,1)
    field += f
light /= np.maximum(field,.0001)
rgba = np.stack([.45+.55*light,.59+.41*light,.75+.24*light,field],axis=-1)
Image.fromarray(np.uint8(np.clip(rgba*255,0,255))).save(out/'cloud.webp',quality=87)
