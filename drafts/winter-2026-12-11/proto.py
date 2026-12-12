# Klickbarer Prototyp v3: Winterkalender 14.12.–3.1. mit Tür-Öffnen, Rubbelfeld und Schneeflocken -> tuer-spiel.html
import json, sys
I = json.load(open(sys.argv[1]))

# Tag, Label, Geschenk, Bild, Mindestwert, Besonderheit
DOORS = [
    ('14', '14', 'Retatrutide 10 mg', 'reta', 150, 'Start'), ('15', '15', 'GHK-Cu 50 mg', 'ghk', 100, ''),
    ('16', '16', 'MT-2', 'mt2', 80, ''), ('17', '17', 'MOTS-c 10 mg', 'mots', 100, ''),
    ('18', '18', 'BPC-157', 'bpc', 100, ''), ('19', '19', 'GHK-Cu 50 mg', 'ghk', 100, ''),
    ('20', '20', 'Retatrutide 20 mg', 'reta', 250, 'gold'), ('21', '21', 'GHK-Cu 100 mg', 'ghk', 150, ''),
    ('22', '22', 'MT-2', 'mt2', 80, ''), ('23', '23', 'MOTS-c 10 mg', 'mots', 100, ''),
    ('24', '24', 'Retatrutide 10 mg', 'reta', 150, 'Heiligabend'), ('25', '25', 'GHK-Cu 50 mg', 'ghk', 100, ''),
    ('26', '26', 'BPC-157', 'bpc', 100, ''), ('27', '27', 'MT-2', 'mt2', 80, ''),
    ('28', '28', 'MOTS-c 10 mg', 'mots', 100, ''), ('29', '29', 'GHK-Cu 50 mg', 'ghk', 100, ''),
    ('30', '30', 'GHK-Cu 100 mg', 'ghk', 150, ''), ('31', '31', 'GLOW 70 mg', 'glow', 250, 'Silvester'),
    ('1', '1.1.', 'GHK-Cu 50 mg', 'ghk', 100, 'Neujahr'), ('2', '2.1.', 'BPC-157', 'bpc', 100, ''),
    ('3', '3.1.', 'Retatrutide 10 mg', 'reta', 150, 'Finale'),
]
TODAY = 2  # Index von Tür 16 (Demo: 14 + 15 schon geöffnet)
data = [dict(d=d, l=l, g=g, i=I[i], m=m, x=x) for d, l, g, i, m, x in DOORS]

html = r'''<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Winterkalender – Prototyp</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Sora:wght@700;800&display=swap" rel="stylesheet">
<style>
:root{--bg:#050A16;--gold:#F2D08A}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
html{overflow-x:clip}html,body{margin:0;background:var(--bg);color:#fff;font-family:Inter,system-ui,sans-serif;-webkit-font-smoothing:antialiased}
body{background:radial-gradient(120% 60% at 70% 0%,#1C3566 0%,#0B1630 45%,#050A16 100%) fixed;min-height:100vh;overflow-x:hidden}
#snow,canvas#fx{width:100%;height:100%}#snow{position:fixed;inset:0;pointer-events:none;z-index:0}
.wrap{position:relative;z-index:1;max-width:460px;margin:0 auto;padding:18px 16px 40px}
.hd{display:flex;align-items:center;justify-content:space-between}
.hd .lg{display:flex;align-items:center;gap:9px}.hd img{width:26px}.hd b{font:800 11px Inter;letter-spacing:.3em}
.hd span{font:700 9.5px Inter;letter-spacing:.26em;color:#B9CCEE}
.pill{display:inline-flex;border:1px solid rgba(242,208,138,.55);border-radius:999px;padding:8px 13px;font:700 10px Inter;letter-spacing:.24em;color:var(--gold);background:rgba(242,208,138,.08)}
h1{font:800 34px/1.05 Sora;letter-spacing:-.04em;margin:14px 0 0}
.ice{background:linear-gradient(100deg,#fff,#DDEBFF 35%,#9CC3FF 65%,#E9F2FF);-webkit-background-clip:text;background-clip:text;color:transparent}
.sub{color:#C9D6EE;font-size:14.5px;line-height:1.55;margin:10px 0 0}
.top{text-align:center;margin-top:18px}
.hook{text-align:center;margin-top:12px;font:600 12.5px/1.45 Inter;color:var(--gold)}
/* Schneeflocken */
.flk{margin-top:16px;padding:14px;border-radius:18px;background:rgba(8,16,36,.75);border:1px solid rgba(156,195,255,.25)}
.flk .row{display:flex;justify-content:space-between;align-items:baseline;gap:10px}.flk .pct{font:800 20px Sora;color:var(--gold);flex:none}
.flk b{font:800 14px Inter}.flk small{display:block;font:500 12px/1.4 Inter;color:#9FB2D3;margin-top:2px}
.fl{display:flex;justify-content:space-between;margin-top:12px;position:relative}
.fl i{width:26px;height:26px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-style:normal;font-size:13px;background:#13244A;border:1px solid #2A4270;color:#4A6390;transition:.4s;position:relative}.fl i.ms{border-color:rgba(242,208,138,.6)}.fl i.ms:after{content:attr(data-p);position:absolute;top:30px;left:50%;transform:translateX(-50%);font:800 10px Inter;color:var(--gold);white-space:nowrap}.flk .leg{height:14px}
.fl i.on{background:radial-gradient(circle,#E9F2FF,#9CC3FF);color:#0B1630;border-color:#DDEBFF;box-shadow:0 0 14px rgba(156,195,255,.6)}
.fl i.pop{animation:pop .7s}
@keyframes pop{40%{transform:scale(1.5) rotate(40deg)}}
.flk.done{border-color:var(--gold);box-shadow:0 0 24px rgba(242,208,138,.25)}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:18px}
.door{position:relative;height:118px;perspective:700px;cursor:pointer;border-radius:16px}
.in{position:absolute;inset:0;border-radius:16px;background:radial-gradient(circle at 50% 40%,#2A4A86,#0E1B38);display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:8px;overflow:hidden;border:1px solid rgba(255,255,255,.1)}
.in img{height:56px;filter:drop-shadow(0 6px 8px rgba(0,0,0,.5))}
.in .gn{font:800 11.5px/1.2 Inter;margin-top:5px}.in .gh{font:500 10px Inter;color:#9FB2D3;margin-top:2px}
.door.isgold .in{background:radial-gradient(circle at 50% 40%,#6B4E14,#1A1406);border-color:var(--gold)}
.leaf{position:absolute;top:0;bottom:0;width:50%;background:linear-gradient(160deg,#17325F,#0C1A38);border:1px solid rgba(156,195,255,.28);transition:transform 1.1s cubic-bezier(.2,.75,.25,1);backface-visibility:hidden;z-index:2}
.leaf.l{left:0;border-radius:16px 4px 4px 16px;transform-origin:left center;border-right:none}
.leaf.r{right:0;border-radius:4px 16px 16px 4px;transform-origin:right center;border-left:none}
.leaf:after{content:"";position:absolute;inset:7px;border:1px dashed rgba(255,255,255,.16);border-radius:10px}
.knob{position:absolute;top:80%;width:5px;height:16px;margin-top:-8px;border-radius:3px;background:linear-gradient(#F7DE9E,#B8892E)}
.leaf.l .knob{right:6px}.leaf.r .knob{left:6px}
.num{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;z-index:3;pointer-events:none;transition:opacity .25s}
.num b{font:800 32px/1 Sora}.num small{font:600 10px Inter;color:#9FB2D3;margin-top:6px}
.door.today{animation:pulse 2.2s ease-in-out infinite}
.door.today .leaf{border-color:var(--gold)}
@keyframes pulse{0%,100%{box-shadow:0 0 18px rgba(242,208,138,.25)}50%{box-shadow:0 0 38px rgba(242,208,138,.65)}}
.door.today .num small{color:var(--gold);font-weight:800;letter-spacing:.12em}
.door.past .in{opacity:.5}.door.past .leaf,.door.past .num{display:none}
.door.past .in:after{content:attr(data-st);position:absolute;top:7px;right:8px;font:700 9px Inter;color:#8FA3C7}
.door.open .leaf.l{transform:rotateY(-108deg)}.door.open .leaf.r{transform:rotateY(108deg)}.door.open .num{opacity:0}
.door.shake{animation:shake .45s}
@keyframes shake{20%{transform:translateX(-5px) rotate(-1deg)}40%{transform:translateX(5px) rotate(1deg)}60%{transform:translateX(-3px)}80%{transform:translateX(3px)}}
.door.wiggle .leaf.l{animation:wig .18s 3}.door.wiggle .leaf.r{animation:wigr .18s 3}
@keyframes wig{50%{transform:rotateY(-9deg)}}@keyframes wigr{50%{transform:rotateY(9deg)}}
.light{position:absolute;inset:0;border-radius:16px;z-index:1;background:radial-gradient(circle,rgba(255,236,180,.95),rgba(242,208,138,0) 70%);opacity:0;transition:opacity .4s}
.door.glow .light{opacity:1}
.hint{text-align:center;color:#8FA3C7;font-size:12.5px;line-height:1.5;margin-top:14px}
.toast{position:fixed;left:50%;bottom:24px;transform:translate(-50%,30px);opacity:0;background:#fff;color:#0B1630;font:700 13.5px Inter;padding:12px 18px;border-radius:999px;transition:.3s;z-index:60;white-space:nowrap}
.toast.on{opacity:1;transform:translate(-50%,0)}
/* Reveal + Rubbelfeld */
.ov{position:fixed;inset:0;z-index:40;background:rgba(3,6,14,.8);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);display:flex;align-items:center;justify-content:center;padding:18px;opacity:0;pointer-events:none;transition:opacity .35s}
.ov.on{opacity:1;pointer-events:auto}
.card{-webkit-user-select:none;user-select:none;position:relative;width:100%;max-width:360px;border-radius:26px;padding:22px 20px 20px;text-align:center;background:radial-gradient(120% 80% at 50% 0%,#24407A,#0B1630 70%);border:1px solid rgba(242,208,138,.5);box-shadow:0 30px 80px rgba(0,0,0,.6);transform:scale(.7) translateY(30px);transition:transform .55s cubic-bezier(.2,1.4,.4,1)}
.ov.on .card{transform:none}
.card.isgold{background:radial-gradient(120% 80% at 50% 0%,#7A5A16,#1A1406 75%);border-color:var(--gold)}
.card .ey{font:800 10px Inter;letter-spacing:.24em;color:var(--gold)}
.sc{position:relative;margin:14px auto 0;width:100%;max-width:300px;height:230px;border-radius:18px;overflow:hidden;background:radial-gradient(circle at 50% 40%,#2A4A86,#0B1630);touch-action:none}
.card.isgold .sc{background:radial-gradient(circle at 50% 40%,#8A6A22,#2A1C05)}
.sc .prize{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center}
.sc .prize img{height:140px;filter:drop-shadow(0 14px 18px rgba(0,0,0,.6))}
.sc .prize b{font:800 19px/1.2 Sora;margin-top:8px}
.sc canvas{position:absolute;inset:0;width:100%;height:100%;cursor:grab}
.sc .rays{position:absolute;left:50%;top:44%;width:300px;height:300px;margin:-150px 0 0 -150px;border-radius:50%;background:conic-gradient(from 0deg,transparent,rgba(242,208,138,.3),transparent 12%,rgba(242,208,138,.3) 25%,transparent 37%,rgba(242,208,138,.3) 50%,transparent 62%,rgba(242,208,138,.3) 75%,transparent 87%,rgba(242,208,138,.3));-webkit-mask:radial-gradient(circle,#000 20%,transparent 68%);mask:radial-gradient(circle,#000 20%,transparent 68%);animation:spin 9s linear infinite;opacity:0;transition:opacity .6s}
.sc.won .rays{opacity:1}
@keyframes spin{to{transform:rotate(360deg)}}
.after{max-height:0;overflow:hidden;opacity:0;transition:max-height .6s,opacity .6s}
.after.on{max-height:400px;opacity:1}
.card h2{font:800 23px/1.15 Sora;letter-spacing:-.02em;margin:14px 0 0}
.card p{color:#C9D6EE;font-size:13.5px;line-height:1.5;margin:8px 0 0}
.lock{display:inline-flex;gap:8px;align-items:center;margin-top:12px;background:rgba(47,163,107,.15);border:1px solid rgba(47,163,107,.5);color:#7FE0AE;border-radius:999px;padding:8px 13px;font:700 12px Inter}
.cnt{font:700 12.5px Inter;color:#9FB2D3;margin-top:10px}.cnt b{color:#fff;font-variant-numeric:tabular-nums}
.btn{display:block;width:100%;border:0;margin-top:14px;background:linear-gradient(90deg,#F7DE9E,#E7B85A);color:#2A1C05;font:800 16px Inter;padding:17px;border-radius:999px;cursor:pointer}
.btn2{background:none;border:0;color:#9FB2D3;font:600 13px Inter;margin-top:8px;cursor:pointer;padding:8px}
.x{position:absolute;right:14px;top:12px;background:none;border:0;color:#9FB2D3;font-size:22px;cursor:pointer;z-index:2}
.schint{font:600 12px Inter;color:#9FB2D3;margin-top:10px}
canvas#fx{position:fixed;inset:0;pointer-events:none;z-index:45}
.reset{display:block;margin:26px auto 0;background:none;border:1px solid rgba(255,255,255,.2);color:#9FB2D3;border-radius:999px;padding:9px 16px;font:600 12px Inter;cursor:pointer}
</style></head><body>
<canvas id="snow"></canvas><canvas id="fx"></canvas>
<div class="wrap">
 <div class="hd"><div class="lg"><img src="__LOGO__"><b>PEPTRIUM</b></div><span>WINTERKALENDER</span></div>
 <div class="top"><div class="pill">14.12. – 3.1. · JEDEN TAG EINE TÜR</div>
 <h1>Was steckt heute<br><span class="ice">hinter der Tür?</span></h1>
 <p class="sub">Tür antippen, Feld frei rubbeln – das Gratis-Produkt dahinter ist heute für dich reserviert.</p>
 <div class="hook">Hinter jeder Tür eine ganze Flasche – bis zu Retatrutide 20 mg. Eine Tür ist golden. Exklusiv für Newsletter-Insider.</div></div>
 <div class="flk" id="flk"><div class="row"><div><b id="flt">❄ 2 Schneeflocken</b><small id="fls"></small></div><div class="pct" id="flp">10 %</div></div><div class="fl" id="fl"></div><div class="leg"></div></div>
 <div class="grid" id="g"></div>
 <p class="hint">Morgen öffnet sich die nächste Tür. Vergangene Türen siehst du aufgedeckt.<br>Geschenk gilt bei Bestellung am selben Tag ab dem Mindestwert.</p>
 <button class="reset" onclick="try{localStorage.removeItem('spw_v3')}catch(e){};location.reload()">Prototyp zurücksetzen</button>
</div>
<div class="ov" id="ov"><div class="card" id="card"><button class="x" onclick="closeOv()">✕</button>
 <div class="ey" id="rey">TÜR 16 · GEÖFFNET</div>
 <div class="sc" id="sc"><div class="rays"></div><div class="prize"><img id="rimg"><b id="rname"></b></div><canvas id="scc"></canvas></div>
 <div class="schint" id="schint">👆 Mit dem Finger frei rubbeln</div>
 <div class="after" id="after">
  <h2 id="rtit">MT-2 gratis!</h2>
  <p id="rtxt"></p>
  <div class="lock">✓ Für dich reserviert</div>
  <div class="cnt">❄ +1 Schneeflocke · Gilt nur heute · noch <b id="cd">--:--:--</b></div>
  <button class="btn" onclick="toast('→ würde jetzt den Shop öffnen')">Geschenk sichern – zum Shop</button>
  <button class="btn2" onclick="closeOv()">Später</button>
 </div>
</div></div>
<div class="ov" id="gate"><div class="card"><button class="x" onclick="document.getElementById('gate').classList.remove('on')">✕</button>
 <div class="ey">NUR FÜR INSIDER</div><h2>Deine E-Mail – dann geht die Tür auf.</h2>
 <p>Kalender-Geschenke und Schneeflocken gibt es für Newsletter-Abonnenten. Schon dabei? Einfach deine Adresse eingeben.</p>
 <input id="gm" type="email" placeholder="deine@email.de" style="width:100%;margin-top:14px;padding:15px 16px;border-radius:14px;border:1px solid rgba(255,255,255,.2);background:#0B1630;color:#fff;font:500 16px Inter">
 <button class="btn" id="gok">Tür öffnen 🎁</button>
 <p style="font-size:11.5px;color:#8FA3C7">Abmelden jederzeit mit einem Klick. Bestätigungslink kommt per Mail – das Geschenk von heute gilt trotzdem sofort.</p>
</div></div>
<div class="toast" id="t"></div>
<script>
{
const D=__DATA__,T=__TODAY__;
const KEY='spw_v3';let st={open:false};try{st=JSON.parse(localStorage.getItem(KEY))||st}catch(e){}
const g=document.getElementById('g');
function flakes(){return T+(st.open?1:0)}
function drawFlakes(popIdx){const n=Math.min(10,flakes()),fl=document.getElementById('fl');fl.innerHTML='';
 for(let k=0;k<10;k++){const e=document.createElement('i');e.textContent='❄';if(k==4){e.classList.add('ms');e.dataset.p='20 %'}if(k==9){e.classList.add('ms');e.dataset.p='25 %'}if(k<n)e.classList.add('on');if(k===popIdx)e.classList.add('pop');fl.appendChild(e)}
 const p=n>=10?25:n>=5?20:10;document.getElementById('flp').textContent=p+' %';
 document.getElementById('flt').textContent='❄ '+n+' Schneeflocke'+(n==1?'':'n');
 document.getElementById('fls').textContent=n>=10?'Maximum erreicht: 25 % Januar-Guthaben.':n>=5?'20 % gesichert – noch '+(10-n)+' bis 25 %.':'Noch '+(5-n)+' Tür'+(5-n==1?'':'en')+' bis 20 % Januar-Guthaben.';
 document.getElementById('flk').classList.toggle('done',n>=5)}
drawFlakes(-1);
D.forEach((d,i)=>{const el=document.createElement('div');const gold=d.x==='gold';
 el.className='door'+(i<T?' past':'')+(i==T?' today':'')+(gold&&i<=T?' isgold':'');
 el.innerHTML='<div class="light"></div><div class="in" data-st="'+(i<T?'geöffnet':'')+'"><img src="'+d.i+'"><div class="gn">'+(gold?'✨ ':'')+d.g+'</div><div class="gh">ab '+d.m+' €</div></div>'+
  '<div class="leaf l"><span class="knob"></span></div><div class="leaf r"><span class="knob"></span></div>'+
  '<div class="num"><b>'+d.l+'</b><small>'+(i==T?'HEUTE · TIPPEN':(d.x&&d.x!=='gold'?d.x:'❄'))+'</small></div>';
 if(i==T&&st.open)el.classList.add('open');
 el.onclick=()=>tap(el,i);g.appendChild(el)});
function tap(el,i){
 if(i<T){toast('Tür '+D[i].l+' war schon dran');return}
 if(i>T){el.classList.remove('shake');void el.offsetWidth;el.classList.add('shake');toast('🔒 Tür '+D[i].l+' öffnet sich erst am '+(D[i].l.includes('.')?D[i].l:D[i].l+'.12.'));return}
 if(el.classList.contains('open')){reveal(i,true);return}
 if(!st.mail){const g=document.getElementById('gate');g.classList.add('on');document.getElementById('gok').onclick=()=>{const v=document.getElementById('gm').value;if(!/.+@.+\..+/.test(v)){toast('Bitte E-Mail eingeben');return}st.mail=v;try{localStorage.setItem(KEY,JSON.stringify(st))}catch(e){};g.classList.remove('on');setTimeout(()=>tap(el,i),350)};return}
 el.classList.add('wiggle');buzz(30);
 setTimeout(()=>{el.classList.remove('wiggle');el.classList.add('glow');buzz(20)},560);
 setTimeout(()=>{el.classList.add('open');burst(el);buzz([40,40,80])},850);
 setTimeout(()=>{st.open=true;try{localStorage.setItem(KEY,JSON.stringify(st))}catch(e){};drawFlakes(flakes()-1);reveal(i,false)},1600);
}
let scratched=false;
function reveal(i,already){const d=D[i],gold=d.x==='gold';
 document.getElementById('card').classList.toggle('isgold',gold);
 document.getElementById('rey').textContent=(gold?'✨ GOLDENE TÜR · ':'TÜR '+d.l+' · ')+'GEÖFFNET';
 document.getElementById('rimg').src=d.i;document.getElementById('rname').textContent=d.g;
 document.getElementById('rtit').textContent=d.g+' gratis!';
 document.getElementById('rtxt').textContent='Bestell heute ab '+d.m+' € Warenwert mit deiner Newsletter-E-Mail – das Geschenk liegt automatisch mit im Paket.';
 document.getElementById('ov').classList.add('on');
 const done=already&&st.scr;setupScratch(done);
}
function setupScratch(done){const sc=document.getElementById('sc'),c=document.getElementById('scc'),x=c.getContext('2d');
 sc.classList.toggle('won',!!done);document.getElementById('after').classList.toggle('on',!!done);document.getElementById('schint').style.display=done?'none':'';
 const k=devicePixelRatio||1,r=sc.getBoundingClientRect();c.width=r.width*k;c.height=r.height*k;scratched=!!done;
 if(done){x.clearRect(0,0,c.width,c.height);return}
 const gr=x.createLinearGradient(0,0,c.width,c.height);gr.addColorStop(0,'#F7DE9E');gr.addColorStop(.5,'#C99A3D');gr.addColorStop(1,'#F2D08A');
 x.globalCompositeOperation='source-over';x.fillStyle=gr;x.fillRect(0,0,c.width,c.height);
 x.fillStyle='rgba(42,28,5,.18)';for(let i=0;i<260;i++){x.fillRect(Math.random()*c.width,Math.random()*c.height,2*k,2*k)}
 x.fillStyle='#2A1C05';x.textAlign='center';x.font='800 '+(15*k)+'px Inter';x.fillText('HIER RUBBELN',c.width/2,c.height/2-6*k);
 x.font='600 '+(30*k)+'px Inter';x.fillText('❄',c.width/2,c.height/2+30*k);
 let down=false,last=null,moves=0;
 const pos=e=>{const b=c.getBoundingClientRect();return[(e.clientX-b.left)*k,(e.clientY-b.top)*k]};
 const rub=(p)=>{x.globalCompositeOperation='destination-out';x.lineWidth=46*k;x.lineCap='round';x.beginPath();x.moveTo(...(last||p));x.lineTo(...p);x.stroke();last=p;
  if(++moves%8===0){buzz(8);check()}};
 c.onpointerdown=e=>{down=true;last=null;c.setPointerCapture(e.pointerId);rub(pos(e))};
 c.onpointermove=e=>{if(down)rub(pos(e))};
 c.onpointerup=c.onpointercancel=()=>{down=false;last=null;check()};
 function check(){if(scratched)return;const d=x.getImageData(0,0,c.width,c.height).data;let cl=0,n=0;for(let i=3;i<d.length;i+=4*40){n++;if(d[i]<40)cl++}
  if(cl/n>.45){scratched=true;win()}}
 function win(){c.style.transition='opacity .5s';c.style.opacity=0;setTimeout(()=>{x.clearRect(0,0,c.width,c.height);c.style.opacity=1},500);
  sc.classList.add('won');document.getElementById('schint').style.display='none';document.getElementById('after').classList.add('on');
  st.scr=true;try{localStorage.setItem(KEY,JSON.stringify(st))}catch(e){};buzz([30,30,90]);confetti()}
}
window.closeOv=function(){document.getElementById('ov').classList.remove('on')};
function buzz(p){try{navigator.vibrate&&navigator.vibrate(p)}catch(e){}}
let tt;window.toast=function(s){const t=document.getElementById('t');t.textContent=s;t.classList.add('on');clearTimeout(tt);tt=setTimeout(()=>t.classList.remove('on'),1800)};
setInterval(()=>{const n=new Date(),m=new Date(n);m.setHours(24,0,0,0);let s=Math.floor((m-n)/1000);const p=v=>String(v).padStart(2,'0');
 document.getElementById('cd').textContent=p(Math.floor(s/3600))+':'+p(Math.floor(s%3600/60))+':'+p(s%60)},1000);
const sc0=document.getElementById('snow'),sx=sc0.getContext('2d');let fl=[];
function rs(){sc0.width=innerWidth*devicePixelRatio;sc0.height=innerHeight*devicePixelRatio;fl=Array.from({length:70},()=>({x:Math.random()*sc0.width,y:Math.random()*sc0.height,r:(Math.random()*2+.6)*devicePixelRatio,v:(Math.random()*.6+.25)*devicePixelRatio,o:Math.random()*.6+.25}))}
rs();addEventListener('resize',rs);
(function sn(){sx.clearRect(0,0,sc0.width,sc0.height);for(const f of fl){f.y+=f.v;f.x+=Math.sin(f.y/40)*.3;if(f.y>sc0.height){f.y=-5;f.x=Math.random()*sc0.width}sx.globalAlpha=f.o;sx.beginPath();sx.arc(f.x,f.y,f.r,0,7);sx.fillStyle='#fff';sx.fill()}requestAnimationFrame(sn)})();
const fc=document.getElementById('fx'),fx=fc.getContext('2d');let P=[];
function fsz(){fc.width=innerWidth*devicePixelRatio;fc.height=innerHeight*devicePixelRatio}fsz();addEventListener('resize',fsz);
function burst(el){const r=el.getBoundingClientRect(),k=devicePixelRatio;for(let i=0;i<46;i++){const a=Math.random()*6.28,s=(Math.random()*5+2)*k;P.push({x:(r.left+r.width/2)*k,y:(r.top+r.height/2)*k,vx:Math.cos(a)*s,vy:Math.sin(a)*s-2*k,l:1,c:Math.random()<.6?'#F2D08A':'#FFFFFF',r:(Math.random()*2.5+1)*k,g:.12*k})}}
function confetti(){const k=devicePixelRatio,cols=['#F2D08A','#FFFFFF','#9CC3FF','#E7B85A'];for(let i=0;i<120;i++){P.push({x:fc.width/2+(Math.random()-.5)*80*k,y:fc.height*.42,vx:(Math.random()-.5)*14*k,vy:(-Math.random()*12-4)*k,l:1.4,c:cols[i%4],r:(Math.random()*3+2)*k,g:.25*k,sq:1,rot:Math.random()*6})}}
(function fl2(){fx.clearRect(0,0,fc.width,fc.height);P=P.filter(p=>p.l>0);for(const p of P){p.x+=p.vx;p.y+=p.vy;p.vy+=p.g;p.vx*=.98;p.l-=.012;fx.globalAlpha=Math.max(0,Math.min(1,p.l));fx.fillStyle=p.c;
 if(p.sq){p.rot+=.2;fx.save();fx.translate(p.x,p.y);fx.rotate(p.rot);fx.fillRect(-p.r,-p.r/2,p.r*2,p.r);fx.restore()}else{fx.beginPath();fx.arc(p.x,p.y,p.r,0,7);fx.fill()}}requestAnimationFrame(fl2)})();
}
</script></body></html>'''
html = html.replace('__DATA__', json.dumps(data, ensure_ascii=False)).replace('__TODAY__', str(TODAY)).replace('__LOGO__', I['logo'])
open('tuer-spiel.html', 'w').write(html)
print(len(html))
