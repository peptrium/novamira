# Alle Flaschen aus der Vorlage erzeugen: python3 foto/alle.py
import sys
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0,'foto');from relabel import render
L=[('p415','Retatrutide','10 mg'),('p416','GHK-Cu','50 mg'),('p1052','Cagrilintid','10 mg'),('p532','KPV','10 mg'),('p1056','GLOW','70 mg'),('p439','BPC-157','10 mg'),('p417','MOTS-c','10 mg'),('p1054','Melanotan II','10 mg'),('p442','Selank','10 mg'),('p531','Tesamorelin','10 mg'),('p441','TB-500','10 mg'),('p413','CJC + Ipamorelin','10 mg'),('p534','IGF-1 LR3','1 mg'),('p440','Semax','10 mg'),
   ('x556','Retatrutide','20 mg'),('x1012','GHK-Cu','100 mg')]
M=Image.open('foto/maske.png');bb=M.getbbox()
for key,n,mg in L:
    full='foto/'+n.replace(' ','_').replace('+','')+'_'+mg.replace(' ','')+'.png';render(n,mg,full)
    src=Image.open(full).convert('RGB');src.save(full.replace('.png','.jpg'),quality=92)
    cut=src.copy();cut.putalpha(M);cut=cut.crop(bb)
    if key.startswith('p'):
        for bg,sh,pre in [((242,244,245),110,'t'),((17,19,21),160,'d')]:
            im=Image.new('RGB',(900,900),bg);c=cut.copy();c.thumbnail((900,610),Image.LANCZOS)
            x=(900-c.size[0])//2;y=(900-c.size[1])//2+10
            m=Image.new('L',(900,900),0);ImageDraw.Draw(m).ellipse((x+20,y+c.size[1]-18,x+c.size[0]-20,y+c.size[1]+18),fill=sh);m=m.filter(ImageFilter.GaussianBlur(14))
            im.paste((0,0,0),(0,0),m);im.paste(c,(x,y),c);im.save('img/'+pre+key[1:]+'.webp',quality=88)
    import os;os.remove(full)
print('ok')
