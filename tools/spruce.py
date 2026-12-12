"""Paint a tile of paired needle sprays over a branching rachis. Requires Pillow."""
from PIL import Image,ImageDraw
from random import Random
from math import sin,cos,pi
rng=Random(139)
u=rng.uniform
image=Image.new('RGBA',(768,768),(36,60,54,0))
draw=ImageDraw.Draw(image)
def spot(x,y,r,c):
    draw.ellipse((x-r,y-r,x+r,y+r),fill=c)
draw.line((384,760,384,39),'#654937',12)
for i in range(18):
    t=i/18
    for s in (-1,1):
        cx=384+u(-9,9)
        cy=730-600*t
        width=u(211,306)*(1-t**1.64)
        curve=u(.56,1.08)
        last=(cx,cy)
        for k in range(13):
            f=k/13
            x=cx+s*f*width
            y=cy-curve*width*f**1.6-49*f
            draw.line((last[0],last[1],x,y),'#485341',7)
            last=(x,y)
            for d in (-1,1):
                a=u(.58,1.05)+f*.48+d*.76
                dx=s*cos(a)*u(38,88)
                dy=-sin(a)*u(46,83)
                color=rng.choice(['#203d36','#174335','#376052','#234939','#496953'])
                draw.line((x,y,x+dx,y+dy),color,6)
                for j in range(15):
                    p=j/15
                    xx,yy=x+p*dx,y+p*dy
                    ang=a+(-1 if j%2 else 1)*u(.4,1.43)
                    l=u(13,32)
                    draw.line((xx,yy,xx+s*l*cos(ang),yy-l*sin(ang)),rng.choice([color,'#305645','#4c7862','#28463e']),3)
        if rng.random()>.19:
            for k in range(21):
                f=k/24
                x=cx+s*f*width
                y=cy-curve*width*f**1.6-49*f
                r=u(20,47)*(1.12-.72*f)
                spot(x,y+6,r,'#9bafbf')
                spot(x,y,r*.92,rng.choice(['#dce7f1','#c4d4de','#d4e4ee']))
                spot(x-2,y-r*.3,r*.72,'#eaf3f9')
# A solid patch in the lower left is reserved for trunk UVs.
draw.rectangle((0,742,25,767),fill='white')
image.resize((384,384),Image.Resampling.LANCZOS).save('assets/spruce.webp',quality=90)
