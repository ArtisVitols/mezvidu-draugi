"""Rebuild catalogue meshes in Blender. Run after catalogue.mjs."""
import gzip, bpy, sys, json, struct, base64, random, math
import numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree

folder = Path(sys.argv[-1])
bpy.ops.wm.read_factory_settings(use_empty=True)
rows = json.loads((folder/'coverage.json').read_text())
models = {}
material = bpy.data.materials.new('Baked albedo')
material.use_nodes = True
nodes = material.node_tree.nodes
attr = nodes.new('ShaderNodeVertexColor')
attr.layer_name = 'Albedo'
material.node_tree.links.new(attr.outputs[0], nodes.get('Principled BSDF').inputs['Base Color'])
rays = [Vector((math.cos(i*2.4)*math.sqrt(1-y*y),y,math.sin(i*2.4)*math.sqrt(1-y*y)))
        for i in range(12) for y in [(i+.5)/6-1]]
encode = lambda data: base64.b64encode(data).decode()
for index,line in enumerate((folder/'list').read_text().splitlines()):
    key,name,count = line.split()
    count = int(count)
    item = next(r for r in rows if key in r['parts'])
    rng = random.Random(key)
    raw = (folder/(key+'.bin')).read_bytes()
    p,n,pbr,col = np.frombuffer(raw,'<f4',count*12).reshape(4,count,3)
    faces = np.frombuffer(raw,'<u4',offset=count*48).reshape(-1,3)
    fur = name.startswith(('animal-', 'npc-')) and not name.endswith(('varde','cuka','mezacuka'))
    plant = name.startswith(('under-','lotree-','fruittree','bush','mz','berries','mushroom','decor-ziedudobe'))
    wood = name.startswith(('house','gate','stall','cart','busstop','sign','decor','fingerpost'))
    # Continuous displacement field keeps coincident vertices at hard edges together.
    span = float(np.ptp(p,axis=0).max())
    x,y,z = p.T
    scale = min(span,3)
    amp = scale * (.009 if plant else .003 if fur else .0012 if wood else .00045)
    f = 13/max(.1,scale)
    field = np.stack([np.sin(f*a+1.3)*np.cos(f*b*.74+f*c*.31)
                      for a,b,c in [(y,z,x),(z,x,y),(x,y,z)]],axis=1)
    if plant:
        field[:,0] += .8*np.sin(y*f*.3)
        field[:,2] += .55*np.cos(y*f*.45)
    offsets = np.rint(field*64).astype('i1')
    verts = p + offsets*(amp/64)
    mesh = bpy.data.meshes.new(key)
    mesh.from_pydata(verts.tolist(),[],faces.tolist())
    mesh.update()
    tree = BVHTree.FromPolygons(verts.tolist(),faces.tolist(),all_triangles=True)
    radius = min(.55,span*.16)
    ao = bytearray()
    for i,v in enumerate(mesh.vertices):
        normal = Vector(n[i])
        start = v.co + normal*(radius*.012)
        total = shade = 0.
        for ray in rays:
            weight = normal.dot(ray)
            if weight <= .025: continue
            total += weight
            dist = tree.ray_cast(start,ray,radius)[3]
            if dist is not None: shade += weight*(1-dist/radius)
        light = 1-.64*shade/max(.01,total)
        if pbr[i,0]>.55:
            grain = math.sin(145*y[i]+2*math.sin(9*x[i]+6*z[i])) if wood else rng.uniform(-1,1)
            light *= .96+.04*grain
        ao.append(round(light*255))
    # Root each guard hair or leaf at one source vertex to inherit its rig.
    detail = bytearray()
    extra, tints = [], []
    ids = list(range(count))
    rng.shuffle(ids)
    budget = min(count//4,420 if fur else 140 if plant else 0)
    for i in ids:
        if len(extra)//3 >= budget: break
        if pbr[i,0]<(.82 if fur else .44) or pbr[i,2]>.01: continue
        if plant and col[i,1]<max(col[i,0]*1.09,col[i,2]*1.2): continue
        axis = Vector(n[i]).normalized()
        if axis.length<.9: continue
        strand = Vector((rng.uniform(-.45,.45),-1 if fur else .6,rng.uniform(-.5,.5)))
        tangent = strand - axis*strand.dot(axis)
        if tangent.length<.1: continue
        tangent.normalize()
        side = axis.cross(tangent)
        length = min(.022 if fur else .105,span*(.016 if fur else .058))*rng.uniform(.52,1)
        w = length*(.16 if fur else .25)
        base = -axis*(length*.055)
        tip = (tangent+axis*(.48 if fur else .95))*length
        points = [base+side*w,base-side*w,tip]
        q = np.clip(np.rint(np.array([list(a) for a in points])*1000),-127,127).astype('i1')
        detail.extend(struct.pack('<H',i)+q.tobytes())
        extra.extend((verts[i]+q*.001).tolist())
        tints.extend([i]*3)
    models[key] = [amp/64,encode(offsets),encode(ao),encode(detail)]
    if extra:
        mesh.clear_geometry()
        triangles = np.arange(count,count+len(extra)).reshape(-1,3).tolist()
        mesh.from_pydata(verts.tolist()+extra,[],faces.tolist()+triangles)
    colors = col*np.frombuffer(ao,'u1')[:,None]/255
    colors = np.vstack((colors,colors[tints]))
    paint = mesh.color_attributes.new(name='Albedo',type='BYTE_COLOR',domain='POINT')
    paint.data.foreach_set('color',np.column_stack((colors,np.ones(len(colors)))).astype('f').ravel())
    mesh.materials.append(material)
    obj = bpy.data.objects.new(item['id']+' '+name,mesh)
    obj.rotation_euler.x = math.pi/2
    obj.location = ((index%15)*16,(index//15)*16,0)
    bpy.context.collection.objects.link(obj)
    if index%25==0: print(index,name,flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(Path('tools/catalogue.blend').resolve()),compress=True)
Path("assets/catalogue.json.gz").write_bytes(gzip.compress(json.dumps(models,separators=(",",":")).encode(),mtime=0))
Path('tools/coverage.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
