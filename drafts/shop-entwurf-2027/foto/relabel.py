# Erzeugt Produktbilder aus der KPV-Vorlage (schwarzer Deckel): Name + mg tauschen
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
BASE='img/kpv-referenz-full.png'
B='/usr/share/fonts/opentype/inter/'
def fill_cols(a,y0,y1,x0,x1):
    top=a[y0-3:y0,x0:x1].mean(0);bot=a[y1:y1+3,x0:x1].mean(0)
    for y in range(y0,y1):
        t=(y-y0)/(y1-y0);a[y,x0:x1]=top*(1-t)+bot*t
def render(name,mg,out):
    im=Image.open(BASE).convert('RGB');a=np.asarray(im).astype(np.float32)
    fill_cols(a,822,912,350,790)      # Name
    fill_cols(a,938,987,442,680)      # mg im Rahmen
    im=Image.fromarray(a.clip(0,255).astype(np.uint8))
    # leichtes Korn, damit die Fläche nicht glatt wirkt
    n=np.random.default_rng(1).normal(0,1.6,(90,440,1));z=np.asarray(im).astype(np.float32);z[822:912,350:790]+=n;z[938:987,442:680]+=n[:49,:238]
    im=Image.fromarray(z.clip(0,255).astype(np.uint8))
    L=Image.new('L',im.size,0);d=ImageDraw.Draw(L);col=255
    cx=561
    # Name: Cap-Höhe ~66px, max. Breite 380
    s=92
    while True:
        f=ImageFont.truetype(B+'Inter-Bold.otf',s);bb=d.textbbox((0,0),name,font=f)
        if bb[2]-bb[0]<=380 or s<40:break
        s-=2
    bb=d.textbbox((0,0),name,font=f);w=bb[2]-bb[0];h=bb[3]-bb[1]
    cy=866;d.text((cx-w/2-bb[0],cy-h/2-bb[1]),name,font=f,fill=col)
    f2=ImageFont.truetype(B+'Inter-SemiBold.otf',48);bb=d.textbbox((0,0),mg,font=f2);w=bb[2]-bb[0];h=bb[3]-bb[1]
    d.text((cx-w/2-bb[0],962-h/2-bb[1]),mg,font=f2,fill=col)
    L=L.filter(ImageFilter.GaussianBlur(0.6));im.paste((26,28,31),(0,0),L)
    im.save(out)
if __name__=='__main__':render(sys.argv[1],sys.argv[2],sys.argv[3])
