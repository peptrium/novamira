# pen-float-* (Startseite) + b-pen (Pen-Set) mit dem neuen Pen
from PIL import Image, ImageDraw, ImageFilter
import math
for name,vid in (('reta',547),('ghk',597),('motsc',544)):
    p=Image.open(f'img/pl-{vid}.webp').convert('RGBA').rotate(28,expand=True,resample=Image.BICUBIC)
    p=p.crop(p.getbbox()); p.thumbnail((790,570),Image.LANCZOS)
    c=Image.new('RGBA',(800,582),(0,0,0,0)); c.paste(p,((800-p.width)//2,(582-p.height)//2),p)
    c.save(f'img/pen-float-{name}.webp',quality=88)
W,H=1000,800
bg=Image.new('RGB',(W,H));px=bg.load()
for y in range(H):
    for x in range(W):
        d=min(1,math.hypot((x-480)/620,(y-330)/520))
        px[x,y]=tuple(int(a+(b-a)*d) for a,b in zip((255,252,249),(244,241,236)))
pen=Image.open('img/pl-547.webp').convert('RGBA'); w=860; pen=pen.resize((w,round(pen.height*w/pen.width)),Image.LANCZOS)
pen=pen.rotate(24,expand=True,resample=Image.BICUBIC); pen=pen.crop(pen.getbbox())
nd=Image.open('foto/nadeln.png').convert('RGBA'); nd=nd.resize((300,round(nd.height*300/nd.width)),Image.LANCZOS)
sh=Image.new('L',(W,H),0); d=ImageDraw.Draw(sh)
d.ellipse((90,560,760,620),fill=80); d.ellipse((640,650,960,700),fill=90)
sh=sh.filter(ImageFilter.GaussianBlur(24)); bg.paste((0,0,0),(0,0),sh)
bg.paste(pen,(60,170),pen)
bg.paste(nd,(650,680-nd.height),nd)
bg.save('img/b-pen.webp',quality=86)
