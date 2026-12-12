"""Generate editable Blender trees and a GLB with embedded leaf and bark textures."""
from math import sin, cos, pi
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
import bpy
from mathutils import Vector as V
from PIL import Image, ImageDraw

bpy.ops.wm.read_factory_settings(use_empty=True)
root = Path(__file__).resolve().parents[1]
folder = TemporaryDirectory()
rand = Random(31)
u = rand.uniform

def material(name, bitmap, leaf=False):
    path = Path(folder.name)/(name+'.png')
    bitmap.save(path)
    im = bpy.data.images.load(str(path))
    im.pack()
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nodes = m.node_tree.nodes
    surface = nodes.get('Principled BSDF')
    tex = nodes.new('ShaderNodeTexImage')
    tex.image = im
    tex.location = (-600,260)
    m.node_tree.links.new(tex.outputs['Color'],surface.inputs['Base Color'])
    surface.inputs['Roughness'].default_value = .94
    if leaf:
        m.node_tree.links.new(tex.outputs['Alpha'],surface.inputs['Alpha'])
        m.blend_method = 'CLIP'
        m.alpha_threshold = .34
    m.use_backface_culling = not leaf
    return m

# Draw twig fans at different depths. The spaces between twigs stay transparent.
def spray():
    pic=Image.new('RGBA',(512,512),(65,96,39,0))
    pen=ImageDraw.Draw(pic)
    for j in range(19):
        a=j*2.399
        length=u(135,226)
        end=(256+cos(a)*length,256+sin(a)*length)
        pen.line([(256,256),end],fill='#544128',width=4)
        for k in range(8):
            f=(k+2)/10
            x=256+cos(a)*length*f
            y=256+sin(a)*length*f
            angle=a+(-1)**k*u(.4,1.28)
            r=u(25,60)*(1-.45*f)
            q=(x+r*cos(angle),y+r*sin(angle))
            pen.line([(x,y),q],fill='#625337',width=2)
            for i in range(6):
                b=angle+u(-1.6,1.6)
                ox=x+(q[0]-x)*i/6
                oy=y+(q[1]-y)*i/6
                size=u(19,38)
                light=u(.62,1.25)*(.64+.4*f)
                rgb=(int(103*light),int(147*light),int(55*light),255)
                def point(t,s):
                    return (ox+size*(cos(b)*t-sin(b)*s),oy+size*(sin(b)*t+cos(b)*s))
                pen.polygon([point(0,0),point(.25,-.21),point(.58,-.26),point(1,0),point(.54,.23),point(.19,.16)],fill=rgb)
                pen.line([point(0,0),point(.79,0)],fill=(rgb[0]+22,rgb[1]+17,rgb[2],255))
    return material('Lapas',pic.resize((256,256),Image.Resampling.LANCZOS),True)

def bark(birch):
    pic=Image.new('RGB',(128,256),'#d9d4bf' if birch else '#715641')
    draw=ImageDraw.Draw(pic)
    for i in range(1200):
        x,y=u(0,128),u(0,256)
        if birch:
            c=rand.choice(['#958e78','#e8e4d7','#dfdacd','#51473d' if i%12==0 else '#cdc9bd'])
            draw.line([(x,y),(x+u(2,18),y+u(-1,1))],fill=c,width=rand.randint(1,3))
        else:
            c=rand.choice(['#554231','#7f6041','#9a8265','#473828','#70513a'])
            draw.line([(x,y),(x+u(-2,2),y+u(3,52))],fill=c,width=rand.randint(1,3))
    return material('Birch' if birch else 'Oak',pic)

leaf=spray()
up=V((0,0,1))
class Mesh:
    def __init__(self):
        self.p,self.faces,self.uv=[],[],[]
    def quad(self,points,tex):
        start=len(self.p)
        self.p.extend(points)
        self.faces.append(range(start,start+4))
        self.uv.extend(tex)
    def wood(self,a,b,r,s,n=5):
        d=(b-a).normalized()
        side=d.orthogonal().normalized()
        across=d.cross(side)
        ring=[side*cos(i*2*pi/n)+across*sin(i*2*pi/n) for i in range(n+1)]
        for i in range(n):
            l,h=ring[i:i+2]
            self.quad([a+l*r,a+h*r,b+h*s,b+l*s],[(i/n,0),((i+1)/n,0),((i+1)/n,1),(i/n,1)])
    def leaves(self,c,size,angle,tilt):
        x=V((cos(angle),sin(angle),0))*size
        y=V((-sin(angle)*sin(tilt),cos(angle)*sin(tilt),cos(tilt)))*size
        self.quad([c-x-y,c+x-y,c+x+y,c-x+y],[(0,0),(1,0),(1,1),(0,1)])
    def save(self,name,mat,x):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(self.p,[],self.faces)
        mesh.update()
        uv=mesh.uv_layers.new()
        for loop,coord in zip(uv.data,self.uv):
            loop.uv=coord
        obj=bpy.data.objects.new(name,mesh)
        bpy.context.collection.objects.link(obj)
        obj.location.x=x
        mesh.materials.append(mat)

for birch,name in [(True,'Birch'),(False,'Oak')]:
    trunk,crown=Mesh(),Mesh()
    height=8.9 if birch else 6.85
    width=.186 if birch else .29
    def axis(t):
        return V((.23*sin(5*t),.29*sin(7*t),height*t))
    for j in range(10):
        radius=lambda t: width*(1.04-.99*t)*(1.42 if not t else 1)
        trunk.wood(axis(j/10)-up*.044,axis((j+1)/10)+up*.035,radius(j/10),radius((j+1)/10),8)
    for j in range(14):
        t=.27+.65*j/14
        a=j*2.4+u(-.35,.35)
        radial=V((cos(a),sin(a),0))
        side=radial.cross(up)
        reach=(2.05 if birch else 2.98)*u(.79,1.13)*(1-.65*(j/14)**3)
        base=axis(t)
        mid=base+radial*reach*.52+up*u(.55,1.17)
        end=base+radial*reach+up*u(1.13,1.66)
        r=width*(1-t)*.65
        trunk.wood(base,mid,r,r*.62)
        trunk.wood(mid,end,r*.7,.017)
        for k in [-1,0,1]:
            tip=end+side*reach*.38*k+up*u(-.54,.48)-radial*abs(k)*.24
            if k: trunk.wood(mid,tip,r*.42,.009,3)
            for m in range(2):
                anchor=tip-up*(.29 if birch else 0)+side*u(-.23,.23)
                crown.leaves(anchor,u(.87,1.31) if birch else u(1.04,1.59),
                             a+m*pi/2+u(-.43,.43),u(-.5,.5) if not m else u(.58,1.34))
        crown.leaves(mid+up*.37,1.24,a+.6,u(-.75,.75))
    x=-4 if birch else 4
    trunk.save(name+'Wood',bark(birch),x)
    crown.save(name+'Leaves',leaf,x)

bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'tools/orchard.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=str(root/'assets/garden/orchard.glb'),export_format='GLB',export_animations=False)
