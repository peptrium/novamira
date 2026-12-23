# erzeugt trust.html (20 s Vertrauensvideo, 720x1280) – Animation rein per CSS, damit render per currentTime geht
T=26.5
K=[]
def kf(name,steps):
    K.append('@keyframes %s{%s}'%(name,''.join('%.3f%%{%s}'%(max(0,min(100,t/T*100)),v) for t,v in steps)))
    return 'animation:%s %ss linear infinite'%(name,T)
n=[0]
def show(a,b,dy=24,sc=1,fade=.45,extra_in='',extra_out=''):
    n[0]+=1;nm='k%d'%n[0]
    hid='opacity:0;transform:translateY(%dpx) scale(%s)'%(dy,sc)
    on='opacity:1;transform:none'
    return kf(nm,[(0,hid),(a,hid),(a+fade,on),(b-.35,on),(b,'opacity:0;transform:translateY(-%dpx)'%(dy//2)),(T,'opacity:0')])
H=[]
def el(cls,html,a,b,style='',**kw):
    H.append('<div class="%s" style="%s;%s">%s</div>'%(cls,style,show(a,b,**kw),html))
# Szene 1
el('vial','<img src="../img/hv-reta.webp"><i class="rim"></i>',0.1,3.0,'left:50%;margin-left:-135px;top:480px;width:270px',dy=160,fade=.9)
el('h','Woher weißt du,<br>was wirklich<br>drin ist?',0.2,3.0,'top:150px',fade=.6)
# Szene 2
el('ey','LABORANALYTIK',3.0,9.3,'top:150px')
el('h','Geprüft.<br><span class="g">Nicht nur versprochen.</span>',3.1,9.3,'top:190px')
items=['Reinheit ≥ 99 % <small>(HPLC)</small>','Identität bestätigt <small>(LC-MS)</small>','Gefriergetrocknet &amp; versiegelt']
for i,t in enumerate(items):
    el('chk','<b>✓</b>'+t,[4.9,7.0,8.1][i],9.3,'top:%dpx'%(420+i*92),dy=18)
H.append('<div class="chrom" style="%s"><svg viewBox="0 0 600 220"><path class="axis" d="M20 190H580"/><path class="ln" d="M20 188 L120 186 L160 182 L190 176 L215 184 L250 187 L300 186 L318 170 L330 40 L342 172 L360 186 L420 187 L450 180 L465 186 L580 188"/></svg><span>Symbolische Darstellung · HPLC-Chromatogramm</span></div>'%show(5.0,9.3,dy=20))
kf('draw',[(0,'stroke-dashoffset:1200'),(5.1,'stroke-dashoffset:1200'),(6.6,'stroke-dashoffset:0'),(T,'stroke-dashoffset:0')])
# Szene 3
el('h','In 2 Werktagen<br><span class="g">bei dir.</span>',9.4,13.6,'top:150px')
el('sub','Neutral verpackt · DHL mit Sendungsnummer',9.6,13.6,'top:330px',dy=14)
H.append('<div class="boxw" style="%s"><div class="box"><i class="f1"></i><i class="f2"></i><i class="f3"></i><i class="f4"></i><i class="f5"></i><i class="f6"></i><i class="tape"></i><i class="lbl"><u></u><u></u><u></u><s></s></i></div></div>'%show(9.5,13.6,dy=60,fade=.7))
kf('spin',[(0,'transform:rotateX(-22deg) rotateY(-40deg)'),(9.5,'transform:rotateX(-22deg) rotateY(-80deg)'),(13.6,'transform:rotateX(-22deg) rotateY(10deg)'),(T,'transform:rotateX(-22deg) rotateY(10deg)')])
steps=['Bestellt','Bezahlt','Versendet','Zugestellt']
H.append('<div class="trk" style="%s"><div class="bar"><i></i></div><div class="lb">%s</div></div>'%(show(10.6,13.6,dy=14),''.join('<span>%s</span>'%s for s in steps)))
kf('fill',[(0,'width:0'),(10.8,'width:0'),(13.0,'width:100%'),(T,'width:100%')])
# Szene 4
el('h','Echte Menschen.<br><span class="g">Kein Bot.</span>',13.7,18.1,'top:150px')
el('sub','Support per Telegram &amp; E-Mail – auf Deutsch',14.5,18.1,'top:330px',dy=14)
el('bub me','Wie lagere ich das angemischt?',13.8,18.1,'top:470px',dy=20)
el('typ','<i></i><i></i><i></i>',14.6,15.45,'top:600px',dy=10)
el('bub you','<small>Peptrium Support</small>Kühl bei 2–8 °C, lichtgeschützt. Alles Weitere steht im Lagerungs-Guide 👍',15.4,18.1,'top:600px',dy=20)
# Szene 5
el('h','Bezahlen,<br><span class="g">wie du willst.</span>',18.2,21.3,'top:150px')
for i,(t,s) in enumerate([('Vorkasse','Bankdaten zum Kopieren'),('Krypto','BTC, ETH, USDT u. a.'),('Guthaben','fürs Abo und Nachbestellen')]):
    el('pay','<b>%s</b><span>%s</span>'%(t,s),[18.9,19.8,20.5][i],21.3,'top:%dpx'%(390+i*140),dy=18)
el('sub','✓ Gratisversand ab 150 €',20.8,21.3,'top:840px',dy=14)
# Szene 6
el('end','<img src="../img/a374.webp"><div class="wm">PEPTRIUM</div><div class="ln2"></div><div class="tg"><span class="w1">Geprüft.</span> <span class="w2">Diskret.</span> <span class="w3">Schnell.</span></div><div class="cta">Zum Sortiment →</div><div class="ft">Nur für Forschungs- und Laborzwecke.</div>',21.4,26.5,'top:380px',dy=30,fade=.6)
for k,t0 in (('w1',21.5),('w2',22.45),('w3',23.2)):
    kf(k,[(0,'opacity:.15'),(t0,'opacity:.15'),(t0+.25,'opacity:1'),(T-.4,'opacity:1'),(T,'opacity:.15')])
K.append('.end .tg span{display:inline-block}'+''.join('.end .%s{animation:%s %ss linear infinite}'%(k,k,T) for k in ('w1','w2','w3')))
# Fortschrittsbalken oben (Story-Look)
segs=[(0,3.0),(3.0,9.3),(9.3,13.6),(13.6,18.1),(18.1,21.3),(21.3,26.5)]
bars=''
for i,(a,b) in enumerate(segs):
    nm='sb%d'%i
    kf(nm,[(0,'width:0'),(a,'width:0'),(b,'width:100%'),(T,'width:100%')])
    bars+='<i><b style="animation:%s %ss linear infinite"></b></i>'%(nm,T)
kf('wave',[(0,'transform:translateX(0)'),(T,'transform:translateX(-600px)')])
kf('orb',[(0,'transform:translate(0,0)'),(T*.5,'transform:translate(-160px,240px)'),(T,'transform:translate(0,0)')])
kf('orb2',[(0,'transform:translate(0,0)'),(T*.5,'transform:translate(180px,-200px)'),(T,'transform:translate(0,0)')])
dots=''.join('<circle cx="%d" cy="%.1f" r="%.1f"/>'%(x,60+40*__import__('math').sin(x/60),1.6+.9*abs(__import__('math').sin(x/45))) for x in range(0,1800,14))
dots2=''.join('<circle cx="%d" cy="%.1f" r="1.3"/>'%(x,60-40*__import__('math').sin(x/60)) for x in range(7,1800,14))
html='''<!DOCTYPE html><html><head><meta charset="utf-8"><style>

html,body{margin:0;width:720px;height:1280px;overflow:hidden;background:#07080A;font-family:'Inter Display',Inter,system-ui,sans-serif;color:#fff}
.st{position:absolute;inset:0;overflow:hidden;background:radial-gradient(80% 50% at 50% 40%,#1A1E24,#0A0C0F 60%,#050607)}
.o1,.o2{position:absolute;border-radius:50%;filter:blur(60px)}
.o1{width:520px;height:520px;left:300px;top:80px;background:rgba(170,185,205,.16);animation:orb 26.5s ease-in-out infinite}
.o2{width:460px;height:460px;left:-120px;top:700px;background:rgba(120,135,160,.14);animation:orb2 26.5s ease-in-out infinite}
.wv{position:absolute;left:0;top:960px;width:1800px;height:120px;fill:#C9D1DA;opacity:.35;animation:wave 26.5s linear infinite}
.bars{position:absolute;left:28px;right:28px;top:28px;display:flex;gap:6px;z-index:9}
.bars i{flex:1;height:4px;border-radius:2px;background:rgba(255,255,255,.18);overflow:hidden}.bars b{display:block;height:100%;background:#fff;width:0}
.st>div{position:absolute;left:56px;right:56px}
.h{font-size:64px;font-weight:700;line-height:1.08;letter-spacing:-.03em}
.g{background:linear-gradient(180deg,#fff,#8E959E);-webkit-background-clip:text;background-clip:text;color:transparent}
.ey{font-size:20px;letter-spacing:.22em;color:#AEB4BB;font-weight:600}
.sub{font-size:26px;color:#C9CDD2}
.vial{filter:drop-shadow(0 50px 50px rgba(0,0,0,.8))}.vial img{width:100%;display:block}
.chk{display:flex;align-items:center;gap:18px;font-size:30px;font-weight:600;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.14);border-radius:20px;padding:22px 24px}
.chk b{width:40px;height:40px;border-radius:50%;background:#fff;color:#0A0C0F;display:flex;align-items:center;justify-content:center;font-size:22px;flex:none}.chk small{color:#8E959E;font-weight:500;font-size:24px}
.chrom{top:740px}.chrom svg{width:100%;display:block}.chrom .axis{stroke:rgba(255,255,255,.25);stroke-width:2;fill:none}
.chrom .ln{stroke:#fff;stroke-width:4;fill:none;stroke-linejoin:round;stroke-dasharray:1200;animation:draw 26.5s linear infinite;filter:drop-shadow(0 0 8px rgba(255,255,255,.6))}
.chrom span{display:block;text-align:center;font-size:18px;color:#6B727B;margin-top:8px}
.boxw{top:430px;height:420px;perspective:1100px;display:flex;justify-content:center;align-items:center}
.box{position:relative;width:300px;height:180px;transform-style:preserve-3d;animation:spin 26.5s linear infinite}
.box i{position:absolute;left:0;top:0;background:linear-gradient(135deg,#E9ECEF,#BFC5CC);border:1px solid rgba(0,0,0,.08)}
.box .f1{width:300px;height:180px;transform:translateZ(110px)}.box .f2{width:300px;height:180px;transform:rotateY(180deg) translateZ(110px);background:#C9CED4}
.box .f3{width:220px;height:180px;left:40px;transform:rotateY(90deg) translateZ(150px);background:linear-gradient(135deg,#D5D9DE,#A9B0B8)}.box .f4{width:220px;height:180px;left:40px;transform:rotateY(-90deg) translateZ(150px);background:#B9BFC6}
.box .f5{width:300px;height:220px;top:-20px;transform:rotateX(90deg) translateZ(90px);background:linear-gradient(135deg,#F4F6F8,#D3D8DD)}.box .f6{width:300px;height:220px;top:-20px;transform:rotateX(-90deg) translateZ(90px);background:#8C939B}
.box .tape{width:300px;height:44px;top:68px;transform:rotateX(90deg) translateZ(91px) translateY(0);background:rgba(255,255,255,.55)}
.box .lbl{width:120px;height:74px;left:150px;top:86px;transform:translateZ(111px);background:#fff;border-radius:4px;padding:8px;box-sizing:border-box}.box .lbl u{display:block;height:5px;margin-bottom:6px;background:#B8BEC5;border-radius:2px;width:80%}.box .lbl s{display:block;height:16px;background:repeating-linear-gradient(90deg,#222 0 2px,transparent 2px 4px,#222 4px 5px,transparent 5px 8px)}
.trk{top:900px}.trk .bar{height:8px;border-radius:4px;background:rgba(255,255,255,.15);overflow:hidden}.trk .bar i{display:block;height:100%;background:#fff;animation:fill 26.5s linear infinite}
.trk .lb{display:flex;justify-content:space-between;font-size:20px;color:#AEB4BB;margin-top:14px}
.bub{font-size:28px;line-height:1.35;border-radius:26px;padding:22px 26px;max-width:470px}
.bub.me{left:auto!important;right:56px;background:#fff;color:#0A0C0F;border-bottom-right-radius:8px}
.bub.you{background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.16);border-bottom-left-radius:8px}.bub small{display:block;font-size:18px;color:#8E959E;margin-bottom:6px;font-weight:600}
.typ{display:flex;gap:8px;width:auto!important;right:auto!important;background:rgba(255,255,255,.08);border-radius:24px;padding:22px 26px}.typ i{width:12px;height:12px;border-radius:50%;background:#AEB4BB}
.pay{display:flex;flex-direction:column;gap:6px;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.14);border-radius:22px;padding:24px 28px}.pay b{font-size:34px}.pay span{font-size:22px;color:#AEB4BB}
.end{text-align:center}.end img{width:170px;display:block;margin:0 auto;filter:drop-shadow(0 20px 30px rgba(0,0,0,.6))}
.end .wm{font-size:44px;font-weight:700;letter-spacing:.32em;margin-top:18px;padding-left:.32em}
.end .ln2{height:2px;margin:30px 60px;background:linear-gradient(90deg,transparent,rgba(255,255,255,.7),transparent)}
.end .tg{font-size:32px;font-weight:600}.end .cta{display:inline-block;margin-top:34px;background:#fff;color:#0A0C0F;font-size:28px;font-weight:700;border-radius:40px;padding:20px 40px}
.end .ft{margin-top:28px;font-size:20px;color:#6B727B}
.vig{position:absolute;inset:0;background:radial-gradient(100% 70% at 50% 45%,transparent 60%,rgba(0,0,0,.6));pointer-events:none}
@@K@@
</style></head><body><div class="st"><i class="o1"></i><i class="o2"></i><svg class="wv" viewBox="0 0 1800 120">@@D1@@<g opacity=".5">@@D2@@</g></svg>
<div class="bars">@@B@@</div>
@@H@@
<i class="vig"></i></div></body></html>'''.replace('@@K@@','\n'.join(K)).replace('@@D1@@',dots).replace('@@D2@@',dots2).replace('@@B@@',bars).replace('@@H@@','\n'.join(H))
open('trust.html','w').write(html)
print(len(html))
