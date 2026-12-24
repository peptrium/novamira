# Produktbilder aus der neuen Vorlage (vorlage2.jpg, echte Flaschenform): Name + mg tauschen
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
BASE='foto/vorlage2.jpg'
B='/usr/share/fonts/opentype/inter/'
NAME=(806,874,418,708)   # y0,y1,x0,x1 Fläche für den Namen
MG=(894,935,467,658)     # Innenfläche des mg-Rahmens
CX=561
def fill_cols(a,y0,y1,x0,x1):
    top=a[y0-3:y0,x0:x1].mean(0);bot=a[y1:y1+3,x0:x1].mean(0)
    for y in range(y0,y1):
        t=(y-y0)/(y1-y0);a[y,x0:x1]=top*(1-t)+bot*t
def fit(d,txt,font,maxw,start,minsize):
    s=start
    while True:
        f=ImageFont.truetype(B+font,s);bb=d.textbbox((0,0),txt,font=f)
        if bb[2]-bb[0]<=maxw or s<=minsize:return f,bb
        s-=1
def render(name,mg,out,base=BASE):
    im=Image.open(base).convert('RGB');a=np.asarray(im).astype(np.float32)
    fill_cols(a,*NAME);fill_cols(a,*MG)
    rng=np.random.default_rng(1)
    for (y0,y1,x0,x1) in (NAME,MG):a[y0:y1,x0:x1]+=rng.normal(0,1.4,(y1-y0,x1-x0,1))
    im=Image.fromarray(a.clip(0,255).astype(np.uint8))
    L=Image.new('L',im.size,0);d=ImageDraw.Draw(L)
    maxw=272
    f,bb=fit(d,name,'Inter-Bold.otf',maxw,72,40)
    lines=[name]
    if bb[2]-bb[0]>maxw and ' ' in name:      # zu lang: zwei Zeilen
        i=name.index(' + ') if ' + ' in name else name.index(' ')
        lines=[name[:i].strip(),name[i:].strip()]
        f=min((fit(d,l,'Inter-Bold.otf',maxw,40,24)[0] for l in lines),key=lambda x:x.size)
    elif bb[2]-bb[0]>maxw:
        f,bb=fit(d,name,'Inter-Bold.otf',maxw,50,24)
    cy=(NAME[0]+NAME[1])/2
    if len(lines)==1:
        bb=d.textbbox((0,0),name,font=f);w=bb[2]-bb[0]
        cap=d.textbbox((0,0),'H',font=f);h=cap[3]-cap[1]
        d.text((CX-w/2-bb[0],cy-h/2-cap[1]),name,font=f,fill=255)
    else:
        cap=d.textbbox((0,0),'H',font=f);h=cap[3]-cap[1];gap=h*0.55
        tot=2*h+gap
        for k,l in enumerate(lines):
            bb=d.textbbox((0,0),l,font=f);w=bb[2]-bb[0]
            d.text((CX-w/2-bb[0],cy-tot/2+k*(h+gap)-cap[1]),l,font=f,fill=255)
    f2=ImageFont.truetype(B+'Inter-SemiBold.otf',34);bb=d.textbbox((0,0),mg,font=f2);w=bb[2]-bb[0]
    cap=d.textbbox((0,0),'1',font=f2);h=cap[3]-cap[1]
    d.text((CX-w/2-bb[0],(MG[0]+MG[1])/2-h/2-cap[1]),mg,font=f2,fill=255)
    L=L.filter(ImageFilter.GaussianBlur(0.55));im.paste((24,26,29),(0,0),L)
    im.save(out,quality=93)
if __name__=='__main__':render(sys.argv[1],sys.argv[2],sys.argv[3])
