import sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
random.seed(7); np.random.seed(7)
W,H=900,1200
img=Image.new('RGB',(W,H)); d=ImageDraw.Draw(img)
# wall gradient
for y in range(760):
    t=y/760; c=(int(214-20*t),int(200-18*t),int(178-16*t)); d.line([(0,y),(W,y)],fill=c)
# floor planks
for y in range(760,H):
    t=(y-760)/(H-760); d.line([(0,y),(W,y)],fill=(int(150-30*t),int(104-22*t),int(68-16*t)))
for i in range(0,W,110):
    off=(i//110)%2*60
    d.line([(i+off-40,760),(i+off-160,H)],fill=(110,74,48),width=3)
for y in (840,950,1080):
    d.line([(0,y),(W,y)],fill=(118,80,52),width=2)
# baseboard
d.rectangle([0,748,W,766],fill=(236,232,222))
# window with sky
d.rectangle([520,120,840,470],fill=(240,240,236))
for yy in range(136,455):
    t=(yy-136)/320; d.line([(536,yy),(824,yy)],fill=(int(120+80*t),int(170+50*t),int(222+20*t)))
d.ellipse([600,330,760,420],fill=(120,160,110)); d.ellipse([700,350,830,440],fill=(98,140,92))
d.rectangle([676,136,684,455],fill=(240,240,236)); d.rectangle([536,292,824,300],fill=(240,240,236))
# curtain
d.polygon([(500,100),(560,100),(540,520),(470,520)],fill=(70,98,130))
# picture frame
d.rectangle([90,170,330,360],fill=(60,52,44)); d.rectangle([106,186,314,344],fill=(236,226,200))
d.polygon([(120,330),(200,230),(260,300),(300,250),(310,330)],fill=(80,120,90)); d.ellipse([250,200,290,240],fill=(230,170,60))
# shelf with books
d.rectangle([60,430,400,446],fill=(120,84,56))
x=72
cols=[(176,60,52),(60,96,150),(220,180,70),(80,130,90),(140,70,120),(40,40,46),(200,120,60),(90,150,160)]
for i in range(14):
    w=random.randint(14,26); h=random.randint(70,110); c=cols[i%len(cols)]
    d.rectangle([x,430-h,x+w,430],fill=c); d.line([(x+3,430-h+10),(x+w-3,430-h+10)],fill=(230,220,200),width=2); x+=w+2
    if x>380: break
# sofa
d.rounded_rectangle([60,560,620,820],radius=40,fill=(88,112,132))
d.rounded_rectangle([60,520,620,640],radius=40,fill=(98,124,146))
for cx in (90,270,450):
    d.rounded_rectangle([cx,600,cx+160,700],radius=22,fill=(110,136,158))
d.rounded_rectangle([20,600,110,820],radius=30,fill=(80,102,122)); d.rounded_rectangle([570,600,660,820],radius=30,fill=(80,102,122))
d.rounded_rectangle([140,540,250,620],radius=20,fill=(214,150,80)); d.rounded_rectangle([420,545,520,620],radius=20,fill=(190,80,70))
d.rectangle([80,820,96,860],fill=(50,40,32)); d.rectangle([590,820,606,860],fill=(50,40,32))
# rug
d.ellipse([140,900,760,1120],fill=(196,178,150))
for r in range(0,5):
    d.ellipse([170+r*40,915+r*15,730-r*40,1105-r*15],outline=(150,90,70) if r%2==0 else (90,110,120),width=8)
# plant
d.polygon([(700,880),(800,880),(785,1000),(715,1000)],fill=(180,96,62))
for i in range(22):
    a=random.uniform(-1.3,1.3); L=random.randint(80,190)
    import math
    x0,y0=750,880; x1=x0+math.sin(a)*L; y1=y0-math.cos(a)*L
    d.line([(x0,y0),(x1,y1)],fill=(50,100,50),width=4)
    d.ellipse([x1-22,y1-12,x1+22,y1+12],fill=random.choice([(60,130,60),(80,150,70),(46,110,56)]))
# lamp
d.rectangle([842,470,850,880],fill=(40,40,40)); d.polygon([(800,380),(890,380),(870,470),(820,470)],fill=(240,220,170)); d.ellipse([815,870,877,895],fill=(40,40,40))
img=img.filter(ImageFilter.GaussianBlur(2.2))
a=np.asarray(img).astype(np.float32)
a+=np.random.normal(0,7,a.shape)
# vignette
yy,xx=np.mgrid[0:H,0:W]; v=1-0.25*(((xx-W/2)/W)**2+((yy-H/2)/H)**2)*2
a*=v[...,None]
Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(sys.argv[1],quality=88)
