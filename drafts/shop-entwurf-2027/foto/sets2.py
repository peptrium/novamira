# Set-Bilder aus den neuen Flaschen (vorlage2) neu zusammensetzen: python3 foto/sets2.py
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
BG=(246,245,241)
M=Image.open('foto/maske2.png').convert('L');BB=M.getbbox()
def vial(f,h):
    s=Image.open(f).convert('RGB');c=s.copy();c.putalpha(M);c=c.crop(BB)
    return c.resize((int(c.size[0]*h/c.size[1]),h),Image.LANCZOS)
def bg(W,H):
    y,x=np.mgrid[0:H,0:W];d=np.sqrt(((x-W*.52)/W)**2+((y-H*.40)/H)**2)
    k=np.clip(1-d*0.32,0,1)[...,None];base=np.array(BG,np.float32)
    a=base*(0.93+0.07*k)+np.array([4,3,1])*k
    return Image.fromarray(a.clip(0,255).astype(np.uint8))
def shadow(im,box,a,blur):
    m=Image.new('L',im.size,0);ImageDraw.Draw(m).ellipse(box,fill=a);m=m.filter(ImageFilter.GaussianBlur(blur));im.paste((40,36,30),(0,0),m)
def pads():
    src=Image.open('foto/bundle-vorlage.jpg').convert('RGB');m=Image.open('foto/bundle-maske.png').convert('L')
    a=np.asarray(m).copy();a[:, 352:]=0;a[:430]=0;m=Image.fromarray(a)
    c=src.copy();c.putalpha(m);bb=c.getbbox();c=c.crop(bb)
    # weiß -> leicht warm
    z=np.asarray(c).astype(np.float32);w=np.clip((z[...,:3].mean(-1)-150)/100,0,1);z[...,0]+=1*w;z[...,2]-=4*w
    return Image.fromarray(z.clip(0,255).astype(np.uint8),'RGBA')
SY=Image.open('foto/spritze.png').convert('RGBA')
def make(main,out):
    W,H=1250,1000;im=bg(W,H)
    v=vial(main,500);b=vial('foto/Bac_Water_3ml.jpg',395)
    gw=v.size[0]+b.size[0]-14;vx=(W-gw)//2-40;vy=660-v.size[1];bx=vx+v.size[0]-14;by=645-b.size[1]
    p=pads();sc=0.74;p=p.resize((int(p.size[0]*sc),int(p.size[1]*sc)),Image.LANCZOS)
    px=vx+60-p.size[0];py=vy+v.size[1]+6-p.size[1]
    shadow(im,(px+10,py+p.size[1]-34,px+p.size[0]+10,py+p.size[1]+18),60,20);im.paste(p,(px,py),p)
    shadow(im,(bx+6,by+b.size[1]-12,bx+b.size[0]-6,by+b.size[1]+14),120,10);im.paste(b,(bx,by),b)
    shadow(im,(vx+6,vy+v.size[1]-14,vx+v.size[0]-6,vy+v.size[1]+16),140,11);im.paste(v,(vx,vy),v)
    for (sx,sy) in [(vx+150,640),(vx+190,712)]:
        s=SY.resize((int(SY.size[0]*1.05),int(SY.size[1]*1.05)),Image.LANCZOS).rotate(19,expand=True,resample=Image.BICUBIC)
        sh=Image.new('L',im.size,0);sh.paste(s.split()[3].point(lambda a:int(a*.4)),(sx+10,sy+16));sh=sh.filter(ImageFilter.GaussianBlur(9));im.paste((40,36,30),(0,0),sh)
        im.paste(s,(sx,sy),s)
    im.resize((1000,800),Image.LANCZOS).save(out,quality=90)
def make_pen(out):
    W,H=1250,1000;im=bg(W,H)
    pen=Image.open('foto/pen.png').convert('RGBA');pen=pen.resize((int(pen.size[0]*1.3),int(pen.size[1]*1.3)),Image.LANCZOS)
    nd=Image.open('foto/nadeln.png').convert('RGBA');nd=nd.resize((int(nd.size[0]*1.25),int(nd.size[1]*1.25)),Image.LANCZOS)
    px=(W-pen.size[0])//2-20;py=230
    nx=px+pen.size[0]-nd.size[0]+10;ny=py+pen.size[1]-40
    for o,x,y,a in [(pen,px,py,.42),(nd,nx,ny,.38)]:
        sh=Image.new('L',im.size,0);sh.paste(o.split()[3].point(lambda v:int(v*a)),(x+14,y+22));sh=sh.filter(ImageFilter.GaussianBlur(14));im.paste((40,36,30),(0,0),sh)
    im.paste(pen,(px,py),pen);im.paste(nd,(nx,ny),nd)
    im.resize((1000,800),Image.LANCZOS).save(out,quality=90)

if __name__=='__main__':
    pass
    for f,o in [('foto/Retatrutide_10mg.jpg','b-reta'),('foto/GHK-Cu_50mg.jpg','b-ghk'),('foto/BPC-157_10mg.jpg','b-bpc')]:make(f,'img/'+o+'.webp')
    make_pen('img/b-pen.webp');print('ok')
