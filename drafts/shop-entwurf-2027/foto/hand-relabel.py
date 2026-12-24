from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
src='/tmp/claude-0/-home-user-novamira/00a8c5b6-c35e-5412-8f76-58c4e3bc367a/images/4.jpg'
im=Image.open(src).convert('RGB'); a=np.asarray(im).astype(np.float32)
g=a.mean(2); xs=np.where(g[588]<120)[0]; print('line',xs.min(),xs.max())
y0,y1,x0,x1=597,644,492,606
top=a[y0-4:y0,x0:x1].mean(0); bot=a[y1:y1+4,x0:x1].mean(0)
for y in range(y0,y1):
    t=(y-y0)/(y1-y0); a[y,x0:x1]=top*(1-t)+bot*t
rng=np.random.default_rng(2); a[y0:y1,x0:x1]+=rng.normal(0,1.4,(y1-y0,x1-x0,1))
im=Image.fromarray(a.clip(0,255).astype(np.uint8))
B='/usr/share/fonts/opentype/inter/'
name='Retatrutide'; cx=(xs.min()+xs.max())/2; maxw=(xs.max()-xs.min())-6
L=Image.new('L',im.size,0); d=ImageDraw.Draw(L)
s=46
while True:
    f=ImageFont.truetype(B+'Inter-Bold.otf',s); bb=d.textbbox((0,0),name,font=f)
    if bb[2]-bb[0]<=maxw and bb[3]-bb[1]<=34: break
    s-=1
bb=d.textbbox((0,0),name,font=f); w=bb[2]-bb[0]; h=bb[3]-bb[1]; print('size',s,w,h,cx)
d.text((cx-w/2-bb[0],619.5-h/2-bb[1]),name,font=f,fill=255)
L=L.filter(ImageFilter.GaussianBlur(0.5))
im.paste((28,28,30),(0,0),L)
im.save('hand-reta.jpg',quality=95); im.crop((400,520,720,720)).resize((640,400)).save('hand-reta-crop.png')
