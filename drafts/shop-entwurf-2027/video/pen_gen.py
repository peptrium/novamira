# erzeugt pen.html (Pen-Video ~30 s, 720x1280) – Animation rein per CSS (render per currentTime, wie trust_gen.py)
# im Ordner video/ ausführen: python3 pen_gen.py ; Render: node render_pen.js [preview]
T=30.0
K=[]
TN=28.6
OLD=[0,3.6,9.4,14.4,18.8,23.9,27.1,30.0];NEW=[0,2.2,8.35,13.0,16.45,21.5,24.35,28.6]
def warp(t):
    for i in range(len(OLD)-1):
        if t<=OLD[i+1]:return NEW[i]+(t-OLD[i])/(OLD[i+1]-OLD[i])*(NEW[i+1]-NEW[i])
    return NEW[-1]
def kf(name,steps):
    K.append('@keyframes %s{%s}'%(name,''.join('%.3f%%{%s}'%(max(0,min(100,warp(t)/TN*100)),v) for t,v in steps)))
    return 'animation:%s %ss linear infinite'%(name,T)
n=[0]
def show(a,b,dy=24,sc=1,fade=.45):
    n[0]+=1;nm='k%d'%n[0]
    hid='opacity:0;transform:translateY(%dpx) scale(%s)'%(dy,sc)
    on='opacity:1;transform:none'
    return kf(nm,[(0,hid),(a,hid),(a+fade,on),(b-.35,on),(b,'opacity:0;transform:translateY(-%dpx)'%(dy//2)),(T,'opacity:0')])
H=[]
def el(cls,html,a,b,style='',**kw):
    H.append('<div class="%s" style="%s;%s">%s</div>'%(cls,style,show(a,b,**kw),html))

# ---------- Pen (Bild 1630x244 -> Box 800x120), Ebenen: offen + Kappe ----------
W,Hh=800,120
def rot(r,ty=0):return 'transform:translateY(%dpx) rotate(%sdeg)'%(ty,r)
def cz(ox,oy,s):return 'transform-origin:%s%% %s%%;transform:scale(%.3f)'%(ox,oy,s)
kf('rot',[(0,rot(-38,900)),(0.2,rot(-38,900)),(1.5,rot(-38)),(3.8,rot(-34)),(4.4,rot(-24)),(5.2,rot(-10)),(9.2,rot(-8)),(10.0,rot(-6)),(14.0,rot(-5)),(14.9,rot(-28,-150)),(18.4,rot(-28,-150)),(T,rot(-28,-150))])
kf('cz',[(0,cz(50,50,1.12)),(3.8,cz(50,50,1.08)),(4.6,cz(40,50,1.2)),(5.4,cz(24,52,2.7)),(9.2,cz(27,52,2.85)),(10.1,cz(80,52,2.6)),(14.0,cz(82,52,2.75)),(14.9,cz(50,50,.72)),(T,cz(50,50,.72))])
kf('cap',[(0,'transform:none;opacity:1'),(3.7,'transform:none;opacity:1'),(4.5,'transform:translateX(-42%) translateY(-6%) rotate(-4deg);opacity:1'),(5.1,'transform:translateX(-70%) translateY(-10%) rotate(-8deg);opacity:0'),(14.2,'transform:translateX(-45%) translateY(-6%) rotate(-4deg);opacity:0'),(14.6,'transform:translateX(-30%) translateY(-4%) rotate(-2deg);opacity:1'),(15.3,'transform:none;opacity:1'),(T,'transform:none;opacity:1')])
kf('penfade',[(0,'opacity:0'),(0.2,'opacity:0'),(0.9,'opacity:1'),(18.2,'opacity:1'),(18.7,'opacity:0'),(T,'opacity:0')])
kf('sweep',[(0,'transform:translateX(-120%)'),(1.4,'transform:translateX(-120%)'),(3.0,'transform:translateX(120%)'),(T,'transform:translateX(120%)')])
H.append('<div class="pw" style="animation:penfade %ss linear infinite"><div class="rot" style="animation:rot %ss cubic-bezier(.45,0,.25,1) infinite"><div class="cz" style="animation:cz %ss cubic-bezier(.45,0,.25,1) infinite"><img src="pen/pen2-offen.webp"><img class="cap" src="pen/pen2-kappe.webp" style="animation:cap %ss cubic-bezier(.5,0,.3,1) infinite"><i class="swp" style="animation:sweep %ss linear infinite"></i></div></div></div>'%(T,T,T,T,T))

# Szene 1 – Ein Pen
el('ey','DER PEPTRIUM PEN',0.3,3.8,'top:150px')
el('h','Ein Pen.<br><span class="g">Schon fertig gelöst.</span>',0.4,3.8,'top:190px')
# Szene 2 – Patrone
el('ey','01 · UNTER DER KAPPE',4.0,9.4,'top:150px')
el('h','Kein Anmischen.<br><span class="g">Kein Aufziehen.</span>',4.1,9.4,'top:190px')
el('lab','<b>Glaspatrone</b>im klaren Halter',5.6,9.2,'top:470px',dy=10)
el('sub','Das Peptid ist in der Glaspatrone<br>schon gelöst – du siehst sie im klaren Halter.',6.0,9.4,'top:1010px',dy=14)
# Szene 3 – Fenster + Drehknopf
el('ey','02 · FENSTER &amp; DREHKNOPF',10.0,14.4,'top:150px')
el('h','Einstellen.<br><span class="g">Ablesen. Fertig.</span>',10.1,14.4,'top:190px')
el('lab','<b>Sichtfenster</b>bis 60 Einheiten',10.9,14.2,'top:470px',dy=10)
for i,t0 in enumerate([11.6,12.4,13.2]):
    H.append('<i class="rip" style="left:%dpx;top:%dpx;%s"></i>'%(668,612,kf('rip%d'%i,[(0,'opacity:0;transform:scale(.3)'),(t0,'opacity:0;transform:scale(.3)'),(t0+.05,'opacity:.9;transform:scale(.3)'),(t0+.7,'opacity:0;transform:scale(1.6)'),(T,'opacity:0;transform:scale(1.6)')])))
el('sub','Am Drehknopf einstellen – Skala und Fenster<br>zeigen genau, was eingestellt ist.',11.8,14.4,'top:1010px',dy=14)
# Szene 4 – frisch befüllt
el('ey','03 · FRISCH BEFÜLLT',14.8,18.7,'top:150px')
el('h','Erst nach deiner<br><span class="g">Bestellung befüllt.</span>',14.9,18.7,'top:190px')
st=[('Bestellt','<path d="M6 6h15l-1.5 9h-12z"/><circle cx="9" cy="20" r="1.4"/><circle cx="18" cy="20" r="1.4"/><path d="M6 6L5 3H2"/>'),
    ('Frisch befüllt','<path d="M9 3h6M10 3v5l-4 9a2 2 0 0 0 2 3h8a2 2 0 0 0 2-3l-4-9V3"/><path d="M7.5 14h9"/>'),
    ('Versendet','<path d="M3 7h11v9H3zM14 10h4l3 3v3h-7"/><circle cx="7" cy="18" r="1.6"/><circle cx="17" cy="18" r="1.6"/>')]
for i,(t,svg) in enumerate(st):
    el('stp','<b><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">%s</svg></b><span>%s</span>'%(svg,t),[15.6,16.4,17.2][i],18.6,'top:760px;left:%dpx!important'%[60,275,490][i],dy=16)
H.append('<div class="stl" style="%s"><i style="%s"></i></div>'%(show(15.6,18.6,dy=0),kf('stf',[(0,'width:0'),(15.8,'width:0'),(17.6,'width:100%'),(T,'width:100%')])))
el('sub','Darum ist der Pen nie lange vorproduziert.',16.0,18.7,'top:1010px',dy=14)
# Szene 5 – drei Pens, mehrere Größen
el('ey','04 · DREI PEPTIDE',18.9,23.8,'top:150px')
el('h','Drei Peptide.<br><span class="g">Mehrere Größen.</span>',19.0,23.8,'top:190px')
pens=[('Retatrutide',['20','30','40']),('GHK-Cu',['50','100']),('MOTS-c',['20','40'])]
for i,(nm,mg) in enumerate(pens):
    el('pn','<b>%s</b><span>%s</span>'%(nm,''.join('<u>%s mg</u>'%m for m in mg)),19.4+i*.45,23.7,'top:%dpx'%(440+i*170),dy=40)
el('sub','Gleicher Pen – du wählst Peptid und Menge.',20.6,23.8,'top:1010px',dy=14)
# Szene 6 – Pen Nadeln
el('ey','DAZU',24.0,27.0,'top:150px')
el('h','Pen Nadeln<br><span class="g">passend dazu.</span>',24.1,27.0,'top:190px')
el('nd','<img src="pen/pen2-offen.webp" class="np"><img src="pen/nadeln.png" class="nn">',24.2,27.0,'top:500px',dy=40)
el('sub','15 Stück pro Packung · 32G × 4 mm',24.8,27.0,'top:1010px',dy=14)
# Szene 7 – Ende
el('end','<img src="../img/a374.webp"><div class="wm">PEPTRIUM</div><div class="ln2"></div><div class="tg">Fertig gelöst. Frisch befüllt.</div><div class="cta">peptrium.com</div><div class="ft">Nur für Forschungs- und Laborzwecke.</div>',27.1,30.0,'top:380px',dy=30,fade=.6)

segs=[(0,3.6),(3.6,9.4),(9.4,14.4),(14.4,18.8),(18.8,23.9),(23.9,27.1),(27.1,30)]
bars=''
for i,(a,b) in enumerate(segs):
    kf('sb%d'%i,[(0,'width:0'),(a,'width:0'),(b,'width:100%'),(T,'width:100%')])
    bars+='<i><b style="animation:sb%d %ss linear infinite"></b></i>'%(i,T)
kf('orb',[(0,'transform:translate(0,0)'),(T*.5,'transform:translate(-160px,240px)'),(T,'transform:translate(0,0)')])
kf('orb2',[(0,'transform:translate(0,0)'),(T*.5,'transform:translate(180px,-200px)'),(T,'transform:translate(0,0)')])

html='''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
html,body{margin:0;width:720px;height:1280px;overflow:hidden;background:#07080A;font-family:'Inter Display',Inter,system-ui,sans-serif;color:#fff}
.st{position:absolute;inset:0;overflow:hidden;background:radial-gradient(80% 50% at 50% 45%,#1A1E24,#0A0C0F 60%,#050607)}
.o1,.o2{position:absolute;border-radius:50%;filter:blur(60px)}
.o1{width:520px;height:520px;left:300px;top:80px;background:rgba(170,185,205,.14);animation:orb @@T@@s ease-in-out infinite}
.o2{width:460px;height:460px;left:-120px;top:700px;background:rgba(150,120,220,.10);animation:orb2 @@T@@s ease-in-out infinite}
.bars{position:absolute;left:28px;right:28px;top:28px;display:flex;gap:6px;z-index:9}
.bars i{flex:1;height:4px;border-radius:2px;background:rgba(255,255,255,.18);overflow:hidden}.bars b{display:block;height:100%;background:#fff;width:0}
.st>div{position:absolute;left:56px;right:56px;z-index:3}
.h{font-size:62px;font-weight:700;line-height:1.08;letter-spacing:-.03em}
.g{background:linear-gradient(180deg,#fff,#8E959E);-webkit-background-clip:text;background-clip:text;color:transparent}
.ey{font-size:20px;letter-spacing:.22em;color:#AEB4BB;font-weight:600}
.sub{font-size:26px;line-height:1.4;color:#C9CDD2}
.st>.pw{left:0;right:0;top:0;bottom:0;z-index:1}
.rot{position:absolute;left:-40px;top:580px;width:800px;height:120px;filter:drop-shadow(0 40px 40px rgba(0,0,0,.75))}.cz{position:absolute;inset:0}
.cz img{position:absolute;left:0;top:0;width:800px;height:120px;display:block}.cz .cap{transform-origin:0 50%}
.swp{position:absolute;inset:0;-webkit-mask:url(pen/pen2-offen.webp) 0 0/100% 100%;mask:url(pen/pen2-offen.webp) 0 0/100% 100%;overflow:hidden}
.swp:before{content:'';position:absolute;inset:0;background:linear-gradient(100deg,transparent 35%,rgba(255,255,255,.75) 50%,transparent 65%);mix-blend-mode:soft-light}
.call{display:flex;align-items:center;gap:0;width:auto}
.call .dot{width:16px;height:16px;border-radius:50%;background:#fff;border:4px solid #0D0F12;box-shadow:0 0 0 8px rgba(255,255,255,.35),0 0 18px rgba(0,0,0,.6);flex:none}
.call .ln{height:3px;box-shadow:0 0 0 1px rgba(13,15,18,.7);background:linear-gradient(90deg,#fff,rgba(255,255,255,.3));flex:none}.call.r .ln{background:linear-gradient(270deg,#fff,rgba(255,255,255,.3))}
.call span{background:rgba(13,15,18,.78);border:1px solid rgba(255,255,255,.18);border-radius:18px;padding:14px 18px;font-size:22px;color:#C9CDD2;backdrop-filter:blur(8px)}
.call span b{display:block;color:#fff;font-size:26px;margin-bottom:2px}
.lab{width:auto;right:auto!important;background:rgba(13,15,18,.8);border:1px solid rgba(255,255,255,.18);border-radius:18px;padding:14px 20px;font-size:22px;color:#C9CDD2;backdrop-filter:blur(8px)}.lab b{display:block;color:#fff;font-size:28px;margin-bottom:2px}
.rip{position:absolute;width:70px;height:70px;margin:-35px 0 0 -35px;border-radius:50%;border:3px solid #fff;z-index:4}
.stp{display:flex;flex-direction:column;align-items:center;gap:14px;width:170px;right:auto!important}
.stp:nth-of-type(n){}
.stp b{width:96px;height:96px;border-radius:50%;background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.2);display:flex;align-items:center;justify-content:center}
.stp svg{width:44px;height:44px}.stp span{font-size:24px;font-weight:600}
.stl{top:807px;left:145px!important;right:145px!important;height:3px;background:rgba(255,255,255,.15);z-index:2!important}.stl i{display:block;height:100%;background:#fff}
.pn{background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.14);border-radius:24px;padding:26px 28px}
.pn b{display:block;font-size:36px;margin-bottom:14px}.pn span{display:flex;flex-wrap:wrap;gap:8px}
.pn u{text-decoration:none;font-size:22px;font-weight:600;border:1px solid rgba(255,255,255,.3);border-radius:30px;padding:6px 14px;color:#E6E9EC}
.nd{height:420px}.nd .np{position:absolute;left:-60px;top:60px;width:720px;transform:rotate(-14deg);filter:drop-shadow(0 30px 30px rgba(0,0,0,.7))}
.nd .nn{position:absolute;right:-10px;top:200px;width:280px;filter:drop-shadow(0 30px 30px rgba(0,0,0,.7))}
.end{text-align:center}.end img{width:170px;display:block;margin:0 auto;filter:drop-shadow(0 20px 30px rgba(0,0,0,.6))}
.end .wm{font-size:44px;font-weight:700;letter-spacing:.32em;margin-top:18px;padding-left:.32em}
.end .ln2{height:2px;margin:30px 60px;background:linear-gradient(90deg,transparent,rgba(255,255,255,.7),transparent)}
.end .tg{font-size:30px;font-weight:600}.end .cta{display:inline-block;margin-top:34px;background:#fff;color:#0A0C0F;font-size:28px;font-weight:700;border-radius:40px;padding:20px 40px}
.end .ft{margin-top:28px;font-size:20px;color:#6B727B}
.vig{position:absolute;inset:0;background:radial-gradient(100% 70% at 50% 45%,transparent 60%,rgba(0,0,0,.6));pointer-events:none;z-index:5}
@@K@@
</style></head><body><div class="st"><i class="o1"></i><i class="o2"></i>
<div class="bars">@@B@@</div>
@@H@@
<i class="vig"></i></div></body></html>'''.replace('@@K@@','\n'.join(K)).replace('@@B@@',bars).replace('@@H@@','\n'.join(H)).replace('@@T@@',str(T))
html=html.replace(str(T)+'s',str(TN)+'s')
open('pen.html','w').write(html)
print(len(html))
