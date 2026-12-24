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
    a=np.asarray(Image.open(path).convert('RGB')).astype(np.float32)
    y0,y1,x0,x1=1054,1130,392,731
    t=np.abs(np.linspace(-1,1,x1-x0))
    row=230-34*t**5
    for y in range(y0,y1):
        k=(y-y0)/(y1-y0);a[y,x0:x1]=np.stack([row-3-6*k,row-1-4*k,row+2-2*k],-1)
    a[y0:y0+3,x0:x1]=np.minimum(255,a[y0:y0+3,x0:x1]+20);a[y0+3:y0+5,x0:x1]-=18
    im=Image.fromarray(a.clip(0,255).astype(np.uint8));r=im.crop((x0-2,y0-2,x1+2,y1+2)).filter(ImageFilter.GaussianBlur(1.1));im.paste(r,(x0-2,y0-2));im.save(path,quality=93)
for key,n,mg in L:
    full='foto/'+n.replace(' + ','_').replace(' ','_')+'_'+mg.replace(' ','')+'.jpg'
    render(n,mg,full)
    if n=='Bac Water':bac(full)
    src=Image.open(full).convert('RGB')
    cut=src.copy();cut.putalpha(M);cut=cut.crop(BB)
    if key.startswith('p'):
        for bg,sh,pre in [((242,244,245),110,'t'),((17,19,21),160,'d')]:
            im=Image.new('RGB',(900,900),bg);c=cut.copy();c.thumbnail((900,640),Image.LANCZOS)
            x=(900-c.size[0])//2;y=(900-c.size[1])//2+10
            m=Image.new('L',(900,900),0);ImageDraw.Draw(m).ellipse((x+24,y+c.size[1]-16,x+c.size[0]-24,y+c.size[1]+16),fill=sh);m=m.filter(ImageFilter.GaussianBlur(14))
            im.paste((0,0,0),(0,0),m);im.paste(c,(x,y),c);im.save('img/'+pre+key[1:]+'.webp',quality=88)
print('ok')
