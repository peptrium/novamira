from PIL import Image, ImageFilter
import numpy as np
from scipy import ndimage as nd
im=np.asarray(Image.open('hand-reta.jpg').convert('RGB')).astype(np.float32); H,W,_=im.shape
y,x=np.mgrid[0:H,0:W]; X=x/W; Y=y/H
F=np.stack([np.ones_like(X),X,Y,X*X,Y*Y,X*Y,X**3,Y**3],-1)
# Hintergrund-Stichprobe: obere Hälfte außerhalb der Flasche + linker Rand
samp=np.zeros((H,W),bool); samp[:420,:]=True; samp[:,:260]=True; samp[:,:]&=True
samp[100:900,380:760]=False
samp[620:,300:]=False
samp[700:1060,1050:]=True
samp[1150:,:250]=True
fit=np.zeros_like(im)
for c in range(3):
    co,*_=np.linalg.lstsq(F[samp],im[...,c][samp],rcond=None); fit[...,c]=F@co
d=np.abs(im-fit).max(-1); d=nd.gaussian_filter(d,1.2)
print(np.percentile(d[samp],[50,99,99.9]))
m=d>4.5
m=nd.binary_opening(m,iterations=2); m=nd.binary_closing(m,iterations=6)
lab,n=nd.label(m); sizes=nd.sum(m,lab,range(1,n+1)); keep=np.argsort(sizes)[::-1][:2]+1
m=np.isin(lab,keep)
v=np.asarray(Image.open('cut-u2net.png'))[...,3]>128
m=m|v
h=nd.binary_fill_holes(m)&~m
hl,hn=nd.label(h); hs=nd.sum(h,hl,range(1,hn+1))
small=np.isin(hl,[i+1 for i,s_ in enumerate(hs) if s_<3000]); m=m|small
print('holes',sorted(hs)[-3:])
a=Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))
a.save('mask.png')
o=Image.new('RGB',(W,H),(255,0,255)); o.paste(Image.open('hand-reta.jpg'),(0,0),a); o.resize((W//3,H//3)).save('chk2.png')

# ---- Komposition ----
A=np.asarray(a).astype(np.float32)/255
def radial(cin,cout,cx,cy,r):
    dd=np.clip(np.sqrt((x-cx)**2+(y-cy)**2)/r,0,1)[...,None]
    return np.array(cin)*(1-dd)+np.array(cout)*dd
# Kanten entfärben (Creme-Saum entfernen)
aa=np.clip(A,0.02,1)[...,None]
fg=np.clip((im-(1-aa)*fit)/aa,0,255)
# Glas-Hals: Hintergrund scheint durch -> Differenz übertragen
glass=np.zeros((H,W),bool); glass[395:505,430:700]=True; glass&=(A>0.5)
def comp(bg,name,dim=1.0,shadow=0.25,er=0):
    global A
    A0=A
    if er: A=nd.grey_erosion(A,size=(er,er))
    out=bg.copy()
    sh=nd.gaussian_filter(nd.shift(A,(24,16)),26)*shadow
    out=out*(1-sh[...,None])
    f=fg*dim
    g=glass[...,None]
    f=np.where(g,np.clip(0.3*fg*dim+0.7*(bg+(im-fit)*1.6)+14,0,255),f)
    out=out*(1-A[...,None])+f*A[...,None]
    Image.fromarray(out.clip(0,255).astype(np.uint8)).save(name,quality=93)
    A=A0
comp(radial((253,252,249),(238,236,230),W*0.5,H*0.36,W*0.95),'hand-hell.jpg',1.0,0.18)
bg=radial((38,42,48),(10,11,13),W*0.5,H*0.34,W*0.9)
comp(bg,'hand-dunkel.jpg',0.9,0.55,3)
i1=Image.open('hand-hell.jpg');i2=Image.open('hand-dunkel.jpg');o=Image.new('RGB',(W*2+20,H),'white');o.paste(i1,(0,0));o.paste(i2,(W+20,0));o.resize((o.width//2,H//2)).save('hand-vergleich.png')
Image.open('hand-dunkel.jpg').crop((380,250,760,560)).save('dk-crop.png')
