"""One seamless linear RGB texture for fine fibres, grain and pitted surfaces."""
from pathlib import Path
import numpy as np
import bpy
rng = np.random.default_rng(42)
size=256
y,x=np.indices((size,size))
def noise(sx,sy):
    field = rng.normal(size=x.shape)
    u,v = np.meshgrid(np.fft.fftfreq(size),np.fft.fftfreq(size))
    blurred = np.fft.ifft2(np.fft.fft2(field)*np.exp(-((sx*u)**2+(sy*v)**2))).real
    return blurred/blurred.std()
fibre = noise(1,28)*.68+noise(2,9)*.32
grain = np.sin(y*2*np.pi*31/size+noise(65,24)*1.8)*.6+noise(35,2)*.48
pores = noise(2,2)*.64+noise(14,14)*.45
pixels = np.stack((fibre,grain,pores,np.full_like(fibre,3)),axis=2)
image=bpy.data.images.new('Microstructure',width=size,height=size,alpha=False)
image.colorspace_settings.name='Non-Color'
image.pixels.foreach_set(np.clip(.5+pixels*.2,0,1).astype('f').ravel())
image.filepath_raw=str(Path('assets/surfaces.png').resolve())
image.file_format='PNG'
image.save()
