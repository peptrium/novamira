# Neuer Pen (pen2-zu) mit Peptid + mg statt Slogan -> img/pl-<vid>.webp (freigestellt, waagerecht)
from PIL import Image,ImageDraw,ImageFont
import numpy as np,sys
F=sys.argv[1] if len(sys.argv)>1 else ''
src=Image.open('foto/pen2-zu.png').convert('RGBA');a=np.array(src).astype(float)
x0,x1,y0,y1=884,1098,137,154
for y in range(y0,y1):
    L=a[y,x0-3:x0].mean(0);R=a[y,x1:x1+3].mean(0)
    for x in range(x0,x1):
        t=(x-x0)/(x1-x0);a[y,x]=L*(1-t)+R*t
base=Image.fromarray(a.astype('uint8'))
V={547:('RETATRUTIDE','20'),548:('RETATRUTIDE','30'),549:('RETATRUTIDE','40'),597:('GHK-CU','50'),598:('GHK-CU','100'),544:('MOTS-C','20'),545:('MOTS-C','40')}
fn=ImageFont.truetype(F+'Inter-SemiBold.otf',14)
for vid,(n,mg) in V.items():
    im=base.copy();d=ImageDraw.Draw(im)
    d.text((890,139),n+'  ·  '+mg+' MG',font=fn,fill=(70,76,84,255))
    bb=im.getbbox();im=im.crop(bb)
    im.thumbnail((1000,400));im.save('img/pl-%d.webp'%vid,quality=90)
print('ok')
