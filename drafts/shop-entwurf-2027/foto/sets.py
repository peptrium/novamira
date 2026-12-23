# Set-Bilder als Bundle: Teile gruppiert auf einem Podest (python3 foto/sets.py)
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
M=Image.open('foto/maske.png');BB=M.getbbox()
def vial(f,h):
    s=Image.open(f).convert('RGB');s.putalpha(M);c=s.crop(BB);c=c.crop((0,0,c.size[0],c.size[1]-14))
    return c.resize((int(c.size[0]*h/c.size[1]),h),Image.LANCZOS)
def bg(W,H):
    y,x=np.mgrid[0:H,0:W];d=np.sqrt(((x-W*.5)/W)**2+((y-H*.42)/H)**2)
    v=(251-d*40).clip(220,251);return Image.fromarray(np.stack([v-2,v-1,v+1],-1).astype(np.uint8))
def shadow(im,box,a,blur):
    m=Image.new('L',im.size,0);ImageDraw.Draw(m).ellipse(box,fill=a);m=m.filter(ImageFilter.GaussianBlur(blur));im.paste((20,22,26),(0,0),m)
def podium(im,cx,ty,w,eh=96,th=64):
    x0,x1=cx-w//2,cx+w//2
    shadow(im,(x0+30,ty+th-6,x1-30,ty+th+eh//2+30),110,28)
    g=np.linspace(0,1,w);prof=236-34*np.abs(g-0.45)**1.3*2
    side=Image.fromarray(np.repeat(np.stack([prof,prof+1,prof+3],-1)[None],th+eh,0).clip(0,255).astype(np.uint8))
    m=Image.new('L',side.size,0);ImageDraw.Draw(m).rectangle((0,eh//2,w,eh//2+th),fill=255);ImageDraw.Draw(m).ellipse((0,th,w-1,th+eh-1),fill=255)
    im.paste(side,(x0,ty-eh//2),m)
    top=Image.new('L',(w,eh),0);ImageDraw.Draw(top).ellipse((0,0,w-1,eh-1),fill=255)
    tg=Image.fromarray(np.repeat(np.linspace(244,250,eh)[:,None],w,1).astype(np.uint8)).convert('RGB')
    im.paste(tg,(x0,ty-eh//2),top)
    rim=Image.new('L',(w,eh),0);ImageDraw.Draw(rim).ellipse((2,2,w-3,eh-3),outline=255,width=3);im.paste((255,255,255),(x0,ty-eh//2),rim.filter(ImageFilter.GaussianBlur(1.2)))
SY=Image.open('foto/spritze.png')
def make(main,out):
    W,H=1200,1000;im=bg(W,H);cx,ty=600,740
    podium(im,cx,ty,860)
    b=vial('foto/Bac_Water_3ml.jpg',430);bx=cx+70;by=ty-22-b.size[1]
    shadow(im,(bx+8,by+b.size[1]-12,bx+b.size[0]-8,by+b.size[1]+12),120,8);im.paste(b,(bx,by),b)
    v=vial(main,580);vx=cx-v.size[0]+40;vy=ty+18-v.size[1]
    shadow(im,(vx+6,vy+v.size[1]-14,vx+v.size[0]-6,vy+v.size[1]+16),150,9);im.paste(v,(vx,vy),v)
    s=SY.resize((600,int(660*SY.size[1]/SY.size[0])),Image.LANCZOS).rotate(-5,expand=True,resample=Image.BICUBIC)
    sx=cx-s.size[0]//2+10;sy=ty-14
    shadow(im,(sx+30,sy+s.size[1]-26,sx+s.size[0]-30,sy+s.size[1]+2),130,6);im.paste(s,(sx,sy),s)
    im=im.crop((0,20,1200,980)).resize((1000,800),Image.LANCZOS);im.save(out,quality=88)
for m,o in [('Retatrutide_10mg','b-reta'),('GHK-Cu_50mg','b-ghk'),('BPC-157_10mg','b-bpc')]:make('foto/'+m+'.jpg','img/'+o+'.webp')
print('ok')
def make_pen(out):
    W,H=1200,1000;im=bg(W,H);cx,ty=600,760
    podium(im,cx,ty,860)
    p=Image.open('foto/pen.png');p=p.resize((900,int(820*p.size[1]/p.size[0])),Image.LANCZOS)
    px=cx-p.size[0]//2-50;py=ty-p.size[1]+50
    shadow(im,(px+80,ty-6,px+p.size[0]-40,ty+40),140,14);im.paste(p,(px,py),p)
    n=Image.open('foto/nadeln.png');n=n.resize((360,int(330*n.size[1]/n.size[0])),Image.LANCZOS)
    nx=cx+90;ny=ty+56-n.size[1]
    shadow(im,(nx+20,ny+n.size[1]-16,nx+n.size[0]-10,ny+n.size[1]+14),130,9);im.paste(n,(nx,ny),n)
    im=im.crop((0,20,1200,980)).resize((1000,800),Image.LANCZOS);im.save(out,quality=88)
make_pen('img/b-pen.webp')
