# Set-Bilder aus dem Bundle-Foto des Users: Deckel schwarz, Name + mg tauschen (python3 foto/bundle.py)
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
B='/usr/share/fonts/opentype/inter/'
def base():
    a=np.asarray(Image.open('foto/bundle-vorlage.jpg').convert('RGB')).astype(np.float32)
    r,g,b=a[...,0],a[...,1],a[...,2]
    blue=((b-r)>28)&((b-g)>12);blue[480:]=False
    m=Image.fromarray((blue*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.7))
    m=np.asarray(m).astype(np.float32)[...,None]/255
    v=a.max(2,keepdims=True)/255
    blk=10+np.power(v,1.7)*120
    a=a*(1-m)+np.repeat(blk,3,2)*m
    return a
def fill(a,y0,y1,x0,x1,seed):
    top=a[y0-4:y0,x0:x1].mean(0);bot=a[y1:y1+4,x0:x1].mean(0)
    t=np.linspace(0,1,y1-y0)[:,None,None]
    a[y0:y1,x0:x1]=top*(1-t)+bot*t+np.random.default_rng(seed).normal(0,1.8,(y1-y0,x1-x0,1))
def txt(im,s,font,maxw,cx,cy,size):
    L=Image.new('L',im.size,0);d=ImageDraw.Draw(L)
    while True:
        f=ImageFont.truetype(B+font,size);bb=d.textbbox((0,0),s,font=f)
        if bb[2]-bb[0]<=maxw or size<24:break
        size-=1
    w,h=bb[2]-bb[0],bb[3]-bb[1];d.text((cx-w/2-bb[0],cy-h/2-bb[1]),s,font=f,fill=255)
    im.paste((26,27,30),(0,0),L.filter(ImageFilter.GaussianBlur(.55)))
def make(name,mg,out):
    a=base()
    fill(a,612,685,368,622,1)      # Name
    fill(a,700,736,432,560,2)      # mg im Rahmen
    im=Image.fromarray(a.clip(0,255).astype(np.uint8))
    txt(im,name,'Inter-Bold.otf',236,496,648,74)
    txt(im,mg,'Inter-Bold.otf',124,496,717,35)
    W=int(im.size[1]*1.25);c=Image.new('RGB',(W,im.size[1]),(254,254,254));c.paste(im,((W-im.size[0])//2,0))
    c.resize((1000,800),Image.LANCZOS).save(out,quality=90)
    return im
if __name__=='__main__':
    make('KPV','10 mg','/tmp/claude-0/s/664244663591/scratchpad/bkpv.webp')
    for n,mg,o in [('Retatrutide','10 mg','b-reta'),('GHK-Cu','50 mg','b-ghk'),('BPC-157','10 mg','b-bpc')]:make(n,mg,'img/'+o+'.webp')
    print('ok')
