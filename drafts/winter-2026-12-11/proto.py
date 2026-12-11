# Klickbarer Prototyp: Winterkalender mit Tür-Öffnen-Spiel -> tuer-spiel.html
import json, sys
I = json.load(open(sys.argv[1]))

# Tag, Label, Geschenk, Bild, Hinweis, Typ (s=klein, g=groß, c=Code)
DOORS = [
    ('13', '13', 'Bac Water', 'bac', 'ab 50 €', 's'), ('14', '14', 'Spritzen 10er', 'spr', 'ab 50 €', 's'),
    ('15', '15', 'Pen Nadeln', 'nad', 'ab 50 €', 's'), ('16', '16', 'Bac Water', 'bac', 'ab 50 €', 's'),
    ('17', '17', 'Gratisversand', None, 'ohne Mindestwert', 's'), ('18', '18', 'Bac Water + Spritzen', 'spr', 'ab 50 €', 's'),
    ('19', '19', 'Spritzen 10er', 'spr', 'ab 50 €', 's'), ('20', '20', 'Bac Water', 'bac', 'ab 50 €', 's'),
    ('21', '21', 'MOTS-c 10 mg', 'mots', 'ab 150 €', 'g'), ('22', '22', 'GHK-Cu 50 mg', 'ghk', 'ab 150 €', 'g'),
    ('23', '23', 'MT-2', 'mt2', 'ab 150 €', 'g'), ('24', '24', 'Heiligabend-Paket', 'reta', 'ab 100 €', 'g'),
    ('25', '25', '−20 % Weihnachts-Code', None, 'bis 26.12.', 'c'), ('26', '26', '−20 % + Bac Water', 'bac', 'letzter Tag', 'c'),
    ('27', '27', 'Bac Water', 'bac', 'ab 50 €', 's'), ('28', '28', 'Spritzen 10er', 'spr', 'ab 50 €', 's'),
    ('29', '29', 'Gratisversand', None, 'ohne Mindestwert', 's'), ('30', '30', 'MT-2', 'mt2', 'ab 150 €', 'g'),
    ('31', '31', '−15 % Neujahrs-Code', None, 'bis 3.1.', 'c'), ('1', '1.1.', '−15 % + Pen Nadeln', 'nad', 'Neujahr', 'c'),
    ('2', '2.1.', '−15 % + Bac Water', 'bac', 'ab 50 €', 'c'), ('3', '3.1.', 'Finale: GHK-Cu 50 mg', 'ghk', 'ab 150 € · −15 %', 'g'),
]
TODAY = 2  # Index von Tür 15
data = [dict(d=d, l=l, g=g, i=(I[i] if i else ''), h=h, t=t) for d, l, g, i, h, t in DOORS]

html = r'''<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Winterkalender – Prototyp</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Sora:wght@700;800&display=swap" rel="stylesheet">
<style>
:root{--bg:#050A16;--gold:#F2D08A}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
html,body{margin:0;background:var(--bg);color:#fff;font-family:Inter,system-ui,sans-serif;-webkit-font-smoothing:antialiased}
body{background:radial-gradient(120% 60% at 70% 0%,#1C3566 0%,#0B1630 45%,#050A16 100%) fixed;min-height:100vh;overflow-x:hidden}
#snow{position:fixed;inset:0;pointer-events:none;z-index:0}
.wrap{position:relative;z-index:1;max-width:460px;margin:0 auto;padding:18px 16px 40px}
.hd{display:flex;align-items:center;justify-content:space-between}
.hd .lg{display:flex;align-items:center;gap:9px}.hd img{width:26px}.hd b{font:800 11px Inter;letter-spacing:.3em}
.hd span{font:700 9.5px Inter;letter-spacing:.26em;color:#B9CCEE}
.pill{display:inline-flex;border:1px solid rgba(242,208,138,.55);border-radius:999px;padding:8px 13px;font:700 10px Inter;letter-spacing:.24em;color:var(--gold);background:rgba(242,208,138,.08)}
h1{font:800 34px/1.05 Sora;letter-spacing:-.04em;margin:14px 0 0}
.ice{background:linear-gradient(100deg,#fff,#DDEBFF 35%,#9CC3FF 65%,#E9F2FF);-webkit-background-clip:text;background-clip:text;color:transparent}
.sub{color:#C9D6EE;font-size:14.5px;line-height:1.55;margin:10px 0 0}
.top{text-align:center;margin-top:18px}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:22px}
.door{position:relative;height:122px;perspective:700px;cursor:pointer}
.door.big{grid-column:span 2}
.in{position:absolute;inset:0;border-radius:16px;background:radial-gradient(circle at 50% 40%,#2A4A86,#0E1B38);display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:8px;overflow:hidden;border:1px solid rgba(255,255,255,.1)}
.in img{max-height:60px;max-width:80%;border-radius:8px;filter:drop-shadow(0 6px 8px rgba(0,0,0,.5))}
.in .gn{font:800 12px/1.2 Inter;margin-top:6px}.in .gh{font:500 10px Inter;color:#9FB2D3;margin-top:2px}
.in .cd{font:800 22px/1 Sora;color:var(--gold)}
.leaf{position:absolute;top:0;bottom:0;width:50%;background:linear-gradient(160deg,#17325F,#0C1A38);border:1px solid rgba(156,195,255,.28);transition:transform 1.1s cubic-bezier(.2,.75,.25,1);backface-visibility:hidden;z-index:2}
.leaf.l{left:0;border-radius:16px 4px 4px 16px;transform-origin:left center;border-right:none}
.leaf.r{right:0;border-radius:4px 16px 16px 4px;transform-origin:right center;border-left:none}
.leaf:after{content:"";position:absolute;inset:7px;border:1px dashed rgba(255,255,255,.16);border-radius:10px}
.leaf.l:after{right:2px;border-radius:10px 3px 3px 10px}.leaf.r:after{left:2px;border-radius:3px 10px 10px 3px}
.knob{position:absolute;top:80%;width:5px;height:16px;margin-top:-8px;border-radius:3px;background:linear-gradient(#F7DE9E,#B8892E)}
.leaf.l .knob{right:6px}.leaf.r .knob{left:6px}
.num{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;z-index:3;pointer-events:none;transition:opacity .25s}
.num b{font:800 34px/1 Sora}.num small{font:600 10px Inter;color:#9FB2D3;margin-top:6px}
.door.g .leaf{background:linear-gradient(160deg,#3A2A0C,#1A1406);border-color:rgba(242,208,138,.45)}.door.g .num b{color:var(--gold)}.door.g .num small{color:#E8C77E}
.door.c .leaf{background:linear-gradient(160deg,#3B1630,#1A0A16);border-color:rgba(255,150,200,.35)}.door.c .num b{color:#FFC7E3}.door.c .num small{color:#F0A9CC}
.door.today .leaf{border-color:var(--gold);box-shadow:0 0 0 1px var(--gold)}
.door.today{animation:pulse 2.2s ease-in-out infinite;border-radius:16px}
@keyframes pulse{0%,100%{box-shadow:0 0 18px rgba(242,208,138,.25)}50%{box-shadow:0 0 38px rgba(242,208,138,.65)}}
.door.today .num small{color:var(--gold);font-weight:800;letter-spacing:.12em}
.door.past .in{opacity:.45}.door.past .leaf{display:none}.door.past .num{display:none}
.door.past .in:after{content:"vorbei";position:absolute;top:7px;right:8px;font:700 9px Inter;color:#8FA3C7}
.door.open .leaf.l{transform:rotateY(-108deg)}.door.open .leaf.r{transform:rotateY(108deg)}.door.open .num{opacity:0}
.door.shake{animation:shake .45s}
@keyframes shake{20%{transform:translateX(-5px) rotate(-1deg)}40%{transform:translateX(5px) rotate(1deg)}60%{transform:translateX(-3px)}80%{transform:translateX(3px)}}
.door.wiggle .leaf{animation:wig .18s 3}
@keyframes wig{50%{transform:rotateY(-9deg)}}
.door.wiggle .leaf.r{animation-name:wigr}@keyframes wigr{50%{transform:rotateY(9deg)}}
.light{position:absolute;inset:0;border-radius:16px;z-index:1;background:radial-gradient(circle at 50% 50%,rgba(255,236,180,.95),rgba(242,208,138,.0) 70%);opacity:0;transition:opacity .4s}
.door.glow .light{opacity:1}
.hint{text-align:center;color:#8FA3C7;font-size:12.5px;margin-top:14px}
.toast{position:fixed;left:50%;bottom:24px;transform:translate(-50%,30px);opacity:0;background:#fff;color:#0B1630;font:700 13.5px Inter;padding:12px 18px;border-radius:999px;transition:.3s;z-index:50;white-space:nowrap}
.toast.on{opacity:1;transform:translate(-50%,0)}
/* Reveal */
.ov{position:fixed;inset:0;z-index:40;background:rgba(3,6,14,.78);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);display:flex;align-items:center;justify-content:center;padding:20px;opacity:0;pointer-events:none;transition:opacity .35s}
.ov.on{opacity:1;pointer-events:auto}
.card{position:relative;width:100%;max-width:360px;border-radius:26px;padding:26px 22px 22px;text-align:center;background:radial-gradient(120% 80% at 50% 0%,#24407A,#0B1630 70%);border:1px solid rgba(242,208,138,.5);box-shadow:0 30px 80px rgba(0,0,0,.6),0 0 60px rgba(242,208,138,.2);transform:scale(.7) translateY(30px);transition:transform .55s cubic-bezier(.2,1.4,.4,1)}
.ov.on .card{transform:none}
.card .ey{font:800 10px Inter;letter-spacing:.24em;color:var(--gold)}
.gift{position:relative;height:170px;margin:14px 0 6px;display:flex;align-items:center;justify-content:center}
.gift img{max-height:160px;max-width:200px;border-radius:14px;filter:drop-shadow(0 16px 20px rgba(0,0,0,.6));transform:scale(0) rotate(-12deg);transition:transform .7s .25s cubic-bezier(.2,1.6,.4,1)}
.ov.on .gift img{transform:none}
.gift .big{font:800 54px/1 Sora;color:var(--gold);transform:scale(0);transition:transform .7s .25s cubic-bezier(.2,1.6,.4,1)}.ov.on .gift .big{transform:none}
.rays{position:absolute;width:260px;height:260px;border-radius:50%;background:conic-gradient(from 0deg,rgba(242,208,138,.0),rgba(242,208,138,.28),rgba(242,208,138,0) 12%,rgba(242,208,138,.28) 25%,rgba(242,208,138,0) 37%,rgba(242,208,138,.28) 50%,rgba(242,208,138,0) 62%,rgba(242,208,138,.28) 75%,rgba(242,208,138,0) 87%,rgba(242,208,138,.28));-webkit-mask:radial-gradient(circle,#000 20%,transparent 68%);mask:radial-gradient(circle,#000 20%,transparent 68%);animation:spin 9s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}
.card h2{font:800 25px/1.15 Sora;letter-spacing:-.02em;margin:6px 0 0}
.card p{color:#C9D6EE;font-size:13.5px;line-height:1.5;margin:8px 0 0}
.lock{display:inline-flex;gap:8px;align-items:center;margin-top:14px;background:rgba(47,163,107,.15);border:1px solid rgba(47,163,107,.5);color:#7FE0AE;border-radius:999px;padding:8px 13px;font:700 12px Inter}
.cnt{font:700 12.5px Inter;color:#9FB2D3;margin-top:10px}.cnt b{color:#fff;font-variant-numeric:tabular-nums}
.btn{display:block;width:100%;border:0;margin-top:16px;background:linear-gradient(90deg,#F7DE9E,#E7B85A);color:#2A1C05;font:800 16px Inter;padding:17px;border-radius:999px;cursor:pointer}
.btn2{background:none;border:0;color:#9FB2D3;font:600 13px Inter;margin-top:10px;cursor:pointer;padding:8px}
.x{position:absolute;right:14px;top:12px;background:none;border:0;color:#9FB2D3;font-size:22px;cursor:pointer}
canvas#fx{position:fixed;inset:0;pointer-events:none;z-index:45}
.reset{display:block;margin:26px auto 0;background:none;border:1px solid rgba(255,255,255,.2);color:#9FB2D3;border-radius:999px;padding:9px 16px;font:600 12px Inter}
.legend{display:flex;justify-content:center;gap:14px;margin-top:14px;font:600 11px Inter;color:#9FB2D3}
.legend i{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:5px;vertical-align:-1px}
</style></head><body>
<canvas id="snow"></canvas><canvas id="fx"></canvas>
<div class="wrap">
 <div class="hd"><div class="lg"><img src="__LOGO__"><b>PEPTRIUM</b></div><span>WINTERKALENDER</span></div>
 <div class="top"><div class="pill">13.12. – 3.1. · JEDEN TAG EINE TÜR</div>
 <h1>Was steckt heute<br><span class="ice">hinter der Tür?</span></h1>
 <p class="sub">Tippe auf die leuchtende Tür, um sie zu öffnen. Das Geschenk dahinter gehört dir – bei deiner Bestellung heute kommt es automatisch mit.</p></div>
 <div class="legend"><span><i style="background:#17325F"></i>Geschenk</span><span><i style="background:#3A2A0C;border:1px solid #F2D08A"></i>große Tür</span><span><i style="background:#3B1630"></i>Code-Tag</span></div>
 <div class="grid" id="g"></div>
 <p class="hint">Morgen öffnet sich die nächste Tür. Vergangene Türen siehst du aufgedeckt.</p>
 <button class="reset" onclick="localStorage.removeItem('spw_open');location.reload()">Prototyp zurücksetzen</button>
</div>
<div class="ov" id="ov"><div class="card"><button class="x" onclick="closeOv()">✕</button>
 <div class="ey" id="rey">TÜR 15 · GEÖFFNET</div>
 <div class="gift"><div class="rays"></div><div id="rimg"></div></div>
 <h2 id="rtit">Pen Nadeln gratis!</h2>
 <p id="rtxt">Bestell heute ab 50 € – das Geschenk liegt automatisch mit im Paket.</p>
 <div class="lock">✓ Für dich reserviert</div>
 <div class="cnt">Gilt nur heute · noch <b id="cd">07:42:18</b></div>
 <button class="btn" onclick="toast('→ würde jetzt den Shop öffnen')">Geschenk sichern – zum Shop</button>
 <button class="btn2" onclick="closeOv()">Später</button>
</div></div>
<div class="toast" id="t"></div>
<script>
const D=__DATA__,T=__TODAY__;
const g=document.getElementById('g');let opened=false;try{opened=localStorage.getItem('spw_open')==='1'}catch(e){}
D.forEach((d,i)=>{const el=document.createElement('div');el.className='door '+d.t+(i<T?' past':'')+(i==T?' today':'')+((d.d=='23'||d.d=='24')?' big':'');
 const inner=d.i?'<img src="'+d.i+'">':'<div class="cd">'+(d.t=='c'?(d.g.match(/−\d+ %/)||[''])[0]:'🚚')+'</div>';
 el.innerHTML='<div class="light"></div><div class="in">'+inner+'<div class="gn">'+d.g+'</div><div class="gh">'+d.h+'</div></div>'+
  '<div class="leaf l"><span class="knob"></span></div><div class="leaf r"><span class="knob"></span></div>'+
  '<div class="num"><b>'+d.l+'</b><small>'+(i==T?'HEUTE · TIPPEN':(d.d=='24'?'Heiligabend':d.d=='31'?'Silvester':d.t=='g'?'✦ große Tür':d.t=='c'?'✦ Code-Tag':'❄'))+'</small></div>';
 if(i==T&&opened)el.classList.add('open');
 el.onclick=()=>tap(el,i);g.appendChild(el)});
function tap(el,i){
 if(i<T){toast('Tür '+D[i].l+' ist schon vorbei');return}
 if(i>T){el.classList.remove('shake');void el.offsetWidth;el.classList.add('shake');toast('🔒 Tür '+D[i].l+' öffnet sich erst am '+D[i].l+(D[i].l.includes('.')?'':'.12.'));return}
 if(el.classList.contains('open')){reveal(i,false);return}
 el.classList.add('wiggle');buzz(30);
 setTimeout(()=>{el.classList.remove('wiggle');el.classList.add('glow');buzz(20)},560);
 setTimeout(()=>{el.classList.add('open');burst(el);buzz([40,40,80])},850);
 setTimeout(()=>{reveal(i,true);try{localStorage.setItem('spw_open','1')}catch(e){}},1650);
}
function reveal(i,fx){const d=D[i];
 document.getElementById('rey').textContent='TÜR '+d.l+' · GEÖFFNET';
 document.getElementById('rimg').innerHTML=d.i?'<img src="'+d.i+'">':'<div class="big">'+(d.t=='c'?(d.g.match(/−\d+ %/)||[''])[0]:'🚚')+'</div>';
 document.getElementById('rtit').textContent=d.g+(d.t=='c'?'':' gratis!');
 document.getElementById('rtxt').textContent='Bestell heute '+d.h+' – das Geschenk liegt automatisch mit im Paket.';
 document.getElementById('ov').classList.add('on');if(fx)setTimeout(confetti,350)}
function closeOv(){document.getElementById('ov').classList.remove('on')}
function buzz(p){try{navigator.vibrate&&navigator.vibrate(p)}catch(e){}}
let tt;function toast(s){const t=document.getElementById('t');t.textContent=s;t.classList.add('on');clearTimeout(tt);tt=setTimeout(()=>t.classList.remove('on'),1800)}
// Countdown bis Mitternacht
setInterval(()=>{const n=new Date(),m=new Date(n);m.setHours(24,0,0,0);let s=Math.floor((m-n)/1000);const p=x=>String(x).padStart(2,'0');
 document.getElementById('cd').textContent=p(Math.floor(s/3600))+':'+p(Math.floor(s%3600/60))+':'+p(s%60)},1000);
// Schnee
const sc=document.getElementById('snow'),sx=sc.getContext('2d');let fl=[];
function rs(){sc.width=innerWidth*devicePixelRatio;sc.height=innerHeight*devicePixelRatio;fl=Array.from({length:70},()=>({x:Math.random()*sc.width,y:Math.random()*sc.height,r:(Math.random()*2+.6)*devicePixelRatio,v:(Math.random()*.6+.25)*devicePixelRatio,o:Math.random()*.6+.25}))}
rs();addEventListener('resize',rs);
(function sn(){sx.clearRect(0,0,sc.width,sc.height);for(const f of fl){f.y+=f.v;f.x+=Math.sin(f.y/40)*.3;if(f.y>sc.height){f.y=-5;f.x=Math.random()*sc.width}sx.globalAlpha=f.o;sx.beginPath();sx.arc(f.x,f.y,f.r,0,7);sx.fillStyle='#fff';sx.fill()}requestAnimationFrame(sn)})();
// Funken / Konfetti
const fc=document.getElementById('fx'),fx=fc.getContext('2d');let P=[];
function fsz(){fc.width=innerWidth*devicePixelRatio;fc.height=innerHeight*devicePixelRatio}fsz();addEventListener('resize',fsz);
function burst(el){const r=el.getBoundingClientRect(),k=devicePixelRatio;for(let i=0;i<46;i++){const a=Math.random()*6.28,s=(Math.random()*5+2)*k;P.push({x:(r.left+r.width/2)*k,y:(r.top+r.height/2)*k,vx:Math.cos(a)*s,vy:Math.sin(a)*s-2*k,l:1,c:Math.random()<.6?'#F2D08A':'#FFFFFF',r:(Math.random()*2.5+1)*k,g:.12*k})}}
function confetti(){const k=devicePixelRatio,cols=['#F2D08A','#FFFFFF','#9CC3FF','#E7B85A'];for(let i=0;i<120;i++){P.push({x:fc.width/2+(Math.random()-.5)*80*k,y:fc.height*.42,vx:(Math.random()-.5)*14*k,vy:(-Math.random()*12-4)*k,l:1.4,c:cols[i%4],r:(Math.random()*3+2)*k,g:.25*k,sq:1,rot:Math.random()*6})}}
(function fl2(){fx.clearRect(0,0,fc.width,fc.height);P=P.filter(p=>p.l>0);for(const p of P){p.x+=p.vx;p.y+=p.vy;p.vy+=p.g;p.vx*=.98;p.l-=.012;fx.globalAlpha=Math.max(0,Math.min(1,p.l));fx.fillStyle=p.c;
 if(p.sq){p.rot+=.2;fx.save();fx.translate(p.x,p.y);fx.rotate(p.rot);fx.fillRect(-p.r,-p.r/2,p.r*2,p.r);fx.restore()}else{fx.beginPath();fx.arc(p.x,p.y,p.r,0,7);fx.fill()}}requestAnimationFrame(fl2)})();
</script></body></html>'''
html = html.replace('__DATA__', json.dumps(data, ensure_ascii=False)).replace('__TODAY__', str(TODAY)).replace('__LOGO__', I['logo'])
open('tuer-spiel.html', 'w').write(html)
print(len(html))
