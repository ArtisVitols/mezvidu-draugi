"""Shared authoring and packed mesh export for Blender 5.3."""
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
        if mode=='spray':
            uv=mesh.uv_layers.new(name='Spruce')
            for loop in mesh.loops:
                k=loop.vertex_index%9
                uv.data[loop.index].uv=(.024+.476*(k%3),.045+.464*(k//3))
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
                lookup[key]=len(verts)//(9 if mode=='spray' else 7)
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
                if mode=='spray':
                    verts.extend([round(t*1000) for t in mesh.uv_layers.active.data[loop.index].uv])
            indices.append(lookup[key])
        pack[name].append([bone,color,rough,metal,mode,verts,indices])
    parts.clear()
