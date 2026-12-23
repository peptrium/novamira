# Bac Water aus der Vorlage: Etikett tauschen, Pulver durch klare Flüssigkeit ersetzen
import sys;sys.path.insert(0,'foto')
from relabel import render
from PIL import Image, ImageFilter
import numpy as np
render('Bac Water','3 ml','foto/_bac.png')
a=np.asarray(Image.open('foto/_bac.png').convert('RGB')).astype(np.float32)
y0,y1,x0,x1=1128,1228,343,778
ref=a[1236:1244,x0:x1].mean(0)            # klares Glas am Boden
side=a[y0:y1,x0-6:x0].mean(1)               # Helligkeit links
for y in range(y0,y1):
    t=(y-y0)/(y1-y0)
    row=ref*0.92+12-8*t
    a[y,x0:x1]=row
a[y0:y0+3,x0:x1]=np.minimum(255,a[y0:y0+3,x0:x1]+28)   # Meniskus-Glanz
im=Image.fromarray(a.clip(0,255).astype(np.uint8))
r=im.crop((x0-2,y0-2,x1+2,y1+2)).filter(ImageFilter.GaussianBlur(1.2));im.paste(r,(x0-2,y0-2))
im.save('foto/Bac_Water_3ml.jpg',quality=92)
import os;os.remove('foto/_bac.png')
