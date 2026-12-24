# Pen-Bilder pro mg-Größe: Zahl im Etikett + im Fenster tauschen (python3 foto/pen-mg.py)
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
A=18;F='/usr/share/fonts/opentype/inter/'
# pro Pen: (Zeile box, Text-Start x, Grundlinie y, Name), (Fenster box, Mitte x, Mitte y)
P={'535':dict(line=(561,596,712,617),lx=565,lb=611,name='RETATRUTIDE',win=(796,573,834,600),wc=(815,587)),
   '543':dict(line=(554,594,670,617),lx=558,lb=610,name='GHK-Cu',win=(789,573,829,599),wc=(809,586)),
   '536':dict(line=(562,591,700,613),lx=565,lb=607,name='MOTS-C',win=(797,569,835,595),wc=(816,582))}
OUT={'547':('535','20'),'548':('535','30'),'549':('535','40'),'597':('543','50'),'598':('543','100'),'544':('536','20'),'545':('536','40')}
def fill(a,x0,y0,x1,y1):
    for y in range(y0,y1):
        L=a[y,x0-4:x0].mean(0);R=a[y,x1:x1+4].mean(0)
        t=np.linspace(0,1,x1-x0)[:,None];a[y,x0:x1]=L*(1-t)+R*t
def make(src,pre,mg):
    c=P[src];o=Image.open('img/%s%s.webp'%(pre,src)).convert('RGB');W,H=o.size
    bgc=(246,245,241) if pre=='t' else (17,19,21)
    r=o.rotate(-A,resample=Image.BICUBIC,expand=True,fillcolor=bgc);a=np.asarray(r).astype(np.float32).copy()
    fill(a,*c['line']);fill(a,*c['win'])
    im=Image.fromarray(a.clip(0,255).astype(np.uint8))
    lay=Image.new('L',im.size,0);d=ImageDraw.Draw(lay)
    f=ImageFont.truetype(F+'Inter-Medium.otf',14);txt='%s %s mg'%(c['name'],mg)
    bb=f.getbbox('H');d.text((c['lx'],c['lb']-bb[3]),txt,font=f,fill=255)
    fw=ImageFont.truetype(F+'Inter-Medium.otf',27 if len(mg)<3 else 20);bb=d.textbbox((0,0),mg,font=fw)
    d.text((c['wc'][0]-(bb[0]+bb[2])/2,c['wc'][1]-(bb[1]+bb[3])/2),mg,font=fw,fill=255)
    lay=lay.rotate(0.9,resample=Image.BICUBIC,center=(700,600)).filter(ImageFilter.GaussianBlur(.35))
    im.paste((26,27,30),(0,0),lay)
    m=Image.new('L',im.size,0);dm=ImageDraw.Draw(m)
    for b in (c['line'],c['win']):dm.rectangle(b,fill=255)
    back=im.rotate(A,resample=Image.BICUBIC,expand=True);mb=m.rotate(A,resample=Image.BICUBIC,expand=True)
    l=(back.width-W)//2;t=(back.height-H)//2
    back=back.crop((l,t,l+W,t+H));mb=mb.crop((l,t,l+W,t+H)).filter(ImageFilter.GaussianBlur(.8))
    out=o.copy();out.paste(back,(0,0),mb);return out
for vid,(src,mg) in OUT.items():
    for pre in 'td':make(src,pre,mg).save('img/%s%s.webp'%(pre,vid),quality=88)
print('ok')
