# Alle Flaschen aus der neuen Vorlage (vorlage2.jpg): python3 foto/alle2.py
import sys,os
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
sys.path.insert(0,'foto');from relabel2 import render
L=[('p415','Retatrutide','10 mg'),('p416','GHK-Cu','50 mg'),('p1052','Cagrilintid','10 mg'),('p532','KPV','10 mg'),('p1056','GLOW','70 mg'),('p439','BPC-157','10 mg'),('p417','MOTS-c','10 mg'),('p1054','Melanotan II','10 mg'),('p442','Selank','10 mg'),('p531','Tesamorelin','10 mg'),('p441','TB-500','10 mg'),('p413','CJC-1295 + Ipamorelin','10 mg'),('p534','IGF-1 LR3','1 mg'),('p440','Semax','10 mg'),('p418','Bac Water','3 ml'),
   ('x556','Retatrutide','20 mg'),('x1012','GHK-Cu','100 mg')]
MP='foto/maske2.png'
if not os.path.exists(MP):
    from rembg import remove
    m=remove(Image.open('foto/vorlage2.jpg').convert('RGB'),only_mask=True)
    a=np.asarray(m).copy();a[1168:]=0                    # Spiegelung abschneiden
    Image.fromarray(a).save(MP)
M=Image.open(MP).convert('L');BB=M.getbbox()
def bac(path):
    # Klare Flüssigkeit: unten Glas-Struktur aus der Schulter statt Pulver, Füllstand mit Meniskus in der Schulter
    a=np.asarray(Image.open(path).convert('RGB')).astype(np.float32)
    mk=np.asarray(M).astype(np.float32)/255
    T=a[555:628,392:731].copy()
    y0,y1,x0,x1=1050,1132,392,731
    Ti=np.asarray(Image.fromarray(T.clip(0,255).astype(np.uint8)).resize((x1-x0,y1-y0),Image.LANCZOS)).astype(np.float32)
    t=np.abs(np.linspace(-1,1,x1-x0))[None,:,None]
    Ti=Ti*np.array([.95,.975,1.0])-18*t**3+np.array([-2,0,4])
    k=np.ones((y1-y0,1,1));k[:4,0,0]=np.linspace(0,1,4);k[-4:,0,0]=np.linspace(1,0,4)
    a[y0:y1,x0:x1]=a[y0:y1,x0:x1]*(1-k)+Ti*k
    # Füllstand in der Schulter
    L=596;yb=632;xs=np.arange(330,800)
    for y in range(L,yb):
        row=a[y,330:800];m=mk[y,330:800][:,None]
        tt=np.abs(np.linspace(-1,1,len(xs)))[:,None]
        liq=row*np.array([.88,.92,.965])-16*tt**3
        a[y,330:800]=row*(1-m)+liq*m
    for dy,v in [(-2,10),(-1,26),(0,44),(1,30),(2,-20),(3,-26),(4,-14),(5,-6)]:
        y=L+dy;m=mk[y,330:800][:,None];a[y,330:800]+=v*m
    im=Image.fromarray(a.clip(0,255).astype(np.uint8));r=im.crop((x0-2,y0-2,x1+2,y1+2)).filter(ImageFilter.GaussianBlur(.6));im.paste(r,(x0-2,y0-2));im.save(path,quality=93)
for key,n,mg in L:
    full='foto/'+n.replace(' + ','_').replace(' ','_')+'_'+mg.replace(' ','')+'.jpg'
    render(n,mg,full)
    if n=='Bac Water':bac(full)
    src=Image.open(full).convert('RGB')
    cut=src.copy();cut.putalpha(M);cut=cut.crop(BB)
    if key.startswith('p'):
        for bg,sh,pre in [((246,245,241),110,'t'),((17,19,21),160,'d')]:
            im=Image.new('RGB',(900,900),bg);c=cut.copy();c.thumbnail((900,640),Image.LANCZOS)
            x=(900-c.size[0])//2;y=(900-c.size[1])//2+10
            m=Image.new('L',(900,900),0);ImageDraw.Draw(m).ellipse((x+24,y+c.size[1]-16,x+c.size[0]-24,y+c.size[1]+16),fill=sh);m=m.filter(ImageFilter.GaussianBlur(14))
            im.paste((0,0,0),(0,0),m);im.paste(c,(x,y),c);im.save('img/'+pre+key[1:]+'.webp',quality=88)
print('ok')
