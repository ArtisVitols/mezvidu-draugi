"""Generate a wraparound horizon by projecting successive bands of snowy relief."""
import bpy
import numpy as np
from pathlib import Path
w,h=2048,384
rng=np.random.default_rng(42)
def terrain(scale):
    # Tile the angular axis at every octave.
    grid=rng.normal(size=(128,scale))
    angles=np.arange(w)*scale/w
    i=angles.astype(int)
    a=angles-i
    return grid[:,i]*(1-a)+grid[:,(i+1)%scale]*a
height=np.zeros((128,w))
for i in range(8):
    freq=2**i
    g=terrain(12*freq)
    z=np.arange(128)*freq/128
    j=z.astype(int)
    t=(z-j)[:,None]
    ridge=g[j]*(1-t)+g[(j+1)%128]*t
    height+=np.abs(ridge)*.57**i
height=height.max()-height
rows=np.arange(h)[:,None]
field=np.zeros((h,w,4))
for k,base in enumerate([.19,.095,.006]):
    heights=np.roll(height,k*431,axis=1)
    heights=(heights-heights.mean())*.146+base
    heights-=((np.arange(128)[:,None]-64)/115)**2
    dy,dx=np.gradient(heights)
    normal=1/np.sqrt(1+(dx*47)**2+(dy*62)**2)
    light=np.clip((.46-dx*37+dy*13)*normal,0,1)
    lo=np.zeros(w,dtype=int)
    for i in range(128):
        hi=np.clip(((heights[i]+.67)*h*.86).astype(int),0,h)
        snow=np.clip((normal[i]-.42)*3+(heights[i]-base)*6+.26,0,1)
        value=light[i]*.32+snow*.29
        rgb=np.array([.32,.42,.53])+value[:,None]
        haze=.37+(2-k)*.15
        rgb=rgb*(1-haze)+np.array([.76,.83,.88])*haze
        mask=(rows>=lo)&(rows<hi)
        yy,xx=np.where(mask)
        field[yy,xx,:3]=rgb[xx]
        field[yy,xx,3]=1
        lo=hi
    field[:,:,:3]=field[:,:,:3]*(1-.29*(1-rows/h)[:,:,None])+np.array([.78,.85,.91])*.29*(1-rows/h)[:,:,None]
fog=np.clip((.55-rows/h)*4.5,0,1)[:,:,None]
field[:,:,:3]=field[:,:,:3]*(1-fog)+np.array([.82,.88,.92])*fog
field[:,:,:3]=np.clip(field[:,:,:3],0,1)**2.2
image=bpy.data.images.new('Snow ridges',width=w,height=h,alpha=True)
image.pixels.foreach_set(field.astype('f').ravel())
image.filepath_raw=str(Path('assets/ridges.png').resolve())
image.file_format='PNG'
image.save()
