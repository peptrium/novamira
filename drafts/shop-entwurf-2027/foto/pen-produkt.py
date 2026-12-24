# Produktbilder t<id>/d<id>.webp (900x900) aus dem neuen Pen (img/pl-<vid>.webp)
from PIL import Image, ImageDraw, ImageFilter
import math
MAP={535:547,543:597,536:544}
for v in (547,548,549,597,598,544,545): MAP[v]=v
S=900
def bg(dark):
    im=Image.new('RGB',(S,S))
    px=im.load()
    c0=(36,40,46) if dark else (255,252,249)
    c1=(15,16,20) if dark else (246,244,240)
    for y in range(S):
        for x in range(S):
            d=min(1,math.hypot((x-450)/520,(y-330)/470))
            px[x,y]=tuple(int(c0[i]+(c1[i]-c0[i])*d) for i in range(3))
    return im
B={False:bg(False),True:bg(True)}
for out,vid in MAP.items():
    pen=Image.open(f'img/pl-{vid}.webp').convert('RGBA')
    w=900; pen=pen.resize((w,round(pen.height*w/pen.width)),Image.LANCZOS)
    rot=pen.rotate(28,expand=True,resample=Image.BICUBIC)
    for dark in (False,True):
        im=B[dark].copy()
        sh=Image.new('L',(S,S),0); d=ImageDraw.Draw(sh)
        d.ellipse((150,640,750,700),fill=150 if dark else 90)
        sh=sh.filter(ImageFilter.GaussianBlur(26))
        im.paste((0,0,0),(0,0),sh)
        x=(S-rot.width)//2; y=(S-rot.height)//2-20
        im.paste(rot,(x,y),rot)
        im.save(f'img/{"d" if dark else "t"}{out}.webp',quality=86)
    print(out,vid)
