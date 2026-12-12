# Klickbarer Prototyp v4: Suchbild-Kalender (Türen in verschiedenen Formen, Nummern durcheinander) + Rubbel-Los mit 6 Feldern + Bonusfeld -> tuer-spiel.html
import json, sys, random
I = json.load(open(sys.argv[1]))

# Tag-Label -> Geschenk, Bild, Mindestwert, Besonderheit
G = {
    '14': ('Retatrutide 10 mg', 'reta', 150, 'Start'), '15': ('GHK-Cu 50 mg', 'ghk', 100, ''), '16': ('MT-2', 'mt2', 80, ''),
    '17': ('MOTS-c 10 mg', 'mots', 100, ''), '18': ('BPC-157', 'bpc', 100, ''), '19': ('GHK-Cu 50 mg', 'ghk', 100, ''),
    '20': ('Retatrutide 20 mg', 'reta', 250, 'gold'), '21': ('GHK-Cu 100 mg', 'ghk', 150, ''), '22': ('MT-2', 'mt2', 80, ''),
    '23': ('MOTS-c 10 mg', 'mots', 100, ''), '24': ('Retatrutide 10 mg', 'reta', 150, 'Heiligabend'), '25': ('GHK-Cu 50 mg', 'ghk', 100, ''),
    '26': ('BPC-157', 'bpc', 100, ''), '27': ('MT-2', 'mt2', 80, ''), '28': ('MOTS-c 10 mg', 'mots', 100, ''),
    '29': ('GHK-Cu 50 mg', 'ghk', 100, ''), '30': ('GHK-Cu 100 mg', 'ghk', 150, ''), '31': ('GLOW 70 mg', 'glow', 250, 'Silvester'),
    '1.1.': ('GHK-Cu 50 mg', 'ghk', 100, 'Neujahr'), '2.1.': ('BPC-157', 'bpc', 100, ''), '3.1.': ('Retatrutide 10 mg', 'reta', 150, 'Finale'),
}
ORDER = ['14', '15', '16', '17', '18', '19', '20', '21', '22', '23', '24', '25', '26', '27', '28', '29', '30', '31', '1.1.', '2.1.', '3.1.']
TODAY = '16'  # Demo: 14 + 15 schon offen

# Plätze im 360x900-Bild: x, y, w, h, Form, Farbe
SLOTS = [
    (14, 18, 96, 120, 'rect', 0), (124, 30, 84, 84, 'circle', 2), (222, 16, 124, 90, 'rect', 3),
    (20, 152, 88, 88, 'star', 1), (118, 132, 110, 130, 'arch', 4), (242, 122, 100, 100, 'ball', 0),
    (14, 252, 120, 92, 'gift', 2), (146, 276, 80, 80, 'circle', 1), (238, 236, 108, 140, 'house', 3),
    (18, 360, 90, 120, 'arch', 0), (120, 372, 120, 96, 'rect', 4), (252, 392, 94, 94, 'star', 2),
    (16, 496, 104, 104, 'ball', 3), (132, 484, 96, 126, 'rect', 1), (240, 500, 106, 92, 'gift', 0),
    (24, 616, 120, 90, 'rect', 2), (158, 628, 86, 86, 'circle', 4), (254, 606, 92, 130, 'tree', 1),
    (14, 722, 96, 126, 'house', 4), (124, 736, 120, 110, 'gift', 3), (258, 752, 90, 90, 'star', 0),
]
LABELS = ['22', '3.1.', '17', '29', '14', '25', '31', '19', '2.1.', '26', '16', '20', '28', '23', '1.1.', '15', '30', '27', '24', '18', '21']
doors = []
for (x, y, w, h, sh, col), lab in zip(SLOTS, LABELS):
    g, im, m, sp = G[lab]
    idx = ORDER.index(lab)
    st = 'past' if idx < ORDER.index(TODAY) else ('today' if lab == TODAY else 'future')
    doors.append(dict(l=lab, g=g, i=I[im], m=m, x=sp, st=st, sh=sh, c=col,
                      p=[round(x / 3.6, 2), round(y / 9, 2), round(w / 3.6, 2), round(h / 9, 2)]))

html = r'''<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Winterkalender – Prototyp</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Sora:wght@600;700;800&family=Playfair+Display:ital,wght@1,700&display=swap" rel="stylesheet">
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
h1{font:800 31px/1.08 Sora;letter-spacing:-.04em;margin:14px 0 0}
.ice{background:linear-gradient(100deg,#fff,#DDEBFF 35%,#9CC3FF 65%,#E9F2FF);-webkit-background-clip:text;background-clip:text;color:transparent}
.sub{color:#C9D6EE;font-size:14.5px;line-height:1.55;margin:10px 0 0}
.top{text-align:center;margin-top:18px}
.hook{text-align:center;margin-top:10px;font:600 12.5px/1.45 Inter;color:var(--gold)}
.flk{margin-top:16px;padding:14px;border-radius:18px;background:rgba(8,16,36,.75);border:1px solid rgba(156,195,255,.25)}
.flk .row{display:flex;justify-content:space-between;align-items:baseline;gap:10px}.flk .pct{font:800 20px Sora;color:var(--gold);flex:none}
.flk b{font:800 14px Inter}.flk small{display:block;font:500 12px/1.4 Inter;color:#9FB2D3;margin-top:2px}
.fl{display:flex;justify-content:space-between;margin-top:12px}
.fl i{width:26px;height:26px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-style:normal;font-size:13px;background:#13244A;border:1px solid #2A4270;color:#4A6390;transition:.4s;position:relative}
.fl i.ms{border-color:rgba(242,208,138,.6)}.fl i.ms:after{content:attr(data-p);position:absolute;top:30px;left:50%;transform:translateX(-50%);font:800 10px Inter;color:var(--gold);white-space:nowrap}
.flk .leg{height:14px}
.fl i.on{background:radial-gradient(circle,#E9F2FF,#9CC3FF);color:#0B1630;border-color:#DDEBFF;box-shadow:0 0 14px rgba(156,195,255,.6)}
.fl i.pop{animation:pop .7s}@keyframes pop{40%{transform:scale(1.6) rotate(40deg)}}
.flk.done{border-color:var(--gold);box-shadow:0 0 24px rgba(242,208,138,.25)}
.find{position:sticky;top:8px;z-index:20;margin-top:14px;display:flex;align-items:center;justify-content:space-between;gap:10px;padding:10px 12px 10px 16px;border-radius:999px;background:rgba(5,10,22,.88);border:1px solid rgba(242,208,138,.5);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px)}
.find b{font:800 14px Inter}.find b span{color:var(--gold)}
.tip{border:0;background:rgba(242,208,138,.15);color:var(--gold);font:700 12px Inter;padding:8px 12px;border-radius:999px;cursor:pointer;opacity:.35;transition:.4s}
.tip.ready{opacity:1;animation:tipb 1.6s ease-in-out infinite}@keyframes tipb{50%{background:rgba(242,208,138,.32)}}
.scene{position:relative;width:100%;aspect-ratio:360/900;margin-top:14px;border-radius:24px;overflow:hidden;background:linear-gradient(#0D1C3D,#0A1530 60%,#0B1835);border:1px solid rgba(156,195,255,.18)}
.scene svg.bg{position:absolute;inset:0;width:100%;height:100%}
.door{position:absolute;perspective:600px;cursor:pointer}
.door .in,.door .face,.door .fi{position:absolute;inset:0}
.door .in{display:flex;align-items:center;justify-content:center;background:radial-gradient(circle at 50% 40%,#FFF3D2,#E7B85A 60%,#8A6420);overflow:hidden}
.door .in img{height:62%;filter:drop-shadow(0 4px 6px rgba(0,0,0,.45))}
.door .face{transform-origin:left center;transition:transform 1.1s cubic-bezier(.2,.75,.25,1);background:rgba(242,208,138,.75);z-index:2;backface-visibility:hidden}
.door .fi{inset:2px;display:flex;align-items:center;justify-content:center;overflow:hidden}
.door .fi:before{content:"";position:absolute;inset:0;background-image:radial-gradient(rgba(255,255,255,.18) 1px,transparent 1.4px);background-size:14px 14px;opacity:.6}
.door .nm{position:relative;font:800 28px/1 Sora;letter-spacing:-.03em;text-shadow:0 2px 0 rgba(0,0,0,.35)}
.door.lg .nm{font-size:34px}.door.sm .nm{font-size:21px}
.door .nm.s{font-family:'Playfair Display',serif;font-style:italic;font-weight:700}
.door .knob{position:absolute;right:7px;top:50%;width:5px;height:14px;margin-top:-7px;border-radius:3px;background:linear-gradient(#F7DE9E,#B8892E);z-index:3}
.c0 .fi{background:linear-gradient(160deg,#1C3A70,#0E1E42)}.c1 .fi{background:linear-gradient(160deg,#2B2A63,#16163A)}
.c2 .fi{background:linear-gradient(160deg,#16465A,#0B2533)}.c3 .fi{background:linear-gradient(160deg,#4A1F35,#25101C)}
.c4 .fi{background:linear-gradient(160deg,#24427A,#0F2047)}
.rect .in,.rect .face{border-radius:14px}.rect .fi{border-radius:12px}
.circle .in,.circle .face,.circle .fi,.ball .in,.ball .face,.ball .fi{border-radius:50%}
.arch .in,.arch .face,.arch .fi{border-radius:50% 50% 12px 12px/38% 38% 12px 12px}
.gift .in,.gift .face,.gift .fi{border-radius:8px}
.gift .fi:after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,transparent 44%,rgba(242,208,138,.55) 44%,rgba(242,208,138,.55) 56%,transparent 56%),linear-gradient(transparent 44%,rgba(242,208,138,.55) 44%,rgba(242,208,138,.55) 56%,transparent 56%)}
.gift .nm{background:rgba(5,10,22,.75);padding:3px 7px;border-radius:8px;z-index:1}
.gift:before{content:"";position:absolute;left:50%;top:-12px;width:30px;height:16px;margin-left:-15px;border:3px solid #E7B85A;border-radius:50% 50% 0 0/100% 100% 0 0;border-bottom:0;z-index:3}
.ball:before{content:"";position:absolute;left:50%;top:-9px;width:18px;height:12px;margin-left:-9px;border-radius:3px 3px 1px 1px;background:linear-gradient(#F7DE9E,#B8892E);z-index:3}
.star .in,.star .face,.star .fi{clip-path:polygon(50% 0,62% 34%,98% 36%,70% 58%,80% 94%,50% 73%,20% 94%,30% 58%,2% 36%,38% 34%)}
.star .knob,.tree .knob,.house .knob{display:none}
.star .nm{font-size:19px!important;margin-top:10%}
.house .in,.house .face,.house .fi{clip-path:polygon(50% 0,100% 34%,100% 100%,0 100%,0 34%)}
.house .nm{margin-top:28%}
.tree .in,.tree .face,.tree .fi{clip-path:polygon(50% 0,82% 32%,68% 32%,94% 66%,62% 66%,62% 100%,38% 100%,38% 66%,6% 66%,32% 32%,18% 32%)}
.tree .nm{font-size:19px!important;margin-top:18%}
.door.open .face,.door.past .face{transform:rotateY(-112deg)}
.door.past .in{filter:saturate(.5) brightness(.65)}
.door.past:after{content:"✓";position:absolute;right:-4px;top:-4px;width:20px;height:20px;border-radius:50%;background:#2FA36B;color:#fff;font:800 12px/20px Inter;text-align:center;z-index:4}
.door.shake{animation:shake .45s}
@keyframes shake{20%{transform:translateX(-5px) rotate(-2deg)}40%{transform:translateX(5px) rotate(2deg)}60%{transform:translateX(-3px)}80%{transform:translateX(3px)}}
.door.hint{animation:hint 1s ease-in-out 3}
@keyframes hint{50%{transform:scale(1.12);filter:drop-shadow(0 0 18px #F2D08A)}}
.door.found .face{animation:wig .18s 3}@keyframes wig{50%{transform:rotateY(-10deg)}}
.hint2{text-align:center;color:#8FA3C7;font-size:12.5px;line-height:1.5;margin-top:14px}
.toast{position:fixed;left:50%;bottom:24px;transform:translate(-50%,30px);opacity:0;background:#fff;color:#0B1630;font:700 13.5px Inter;padding:12px 18px;border-radius:999px;transition:.3s;z-index:60;width:max-content;max-width:92vw;text-align:center}
.toast.on{opacity:1;transform:translate(-50%,0)}
.ov{position:fixed;inset:0;z-index:40;background:rgba(3,6,14,.82);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);display:flex;justify-content:center;padding:18px;opacity:0;pointer-events:none;transition:opacity .35s;overflow-y:auto}
.ov.on{opacity:1;pointer-events:auto}
.card{-webkit-user-select:none;user-select:none;position:relative;width:100%;max-width:370px;margin:auto 0;border-radius:26px;padding:20px 16px 18px;text-align:center;background:radial-gradient(120% 80% at 50% 0%,#24407A,#0B1630 70%);border:1px solid rgba(242,208,138,.5);box-shadow:0 30px 80px rgba(0,0,0,.6);transform:scale(.8) translateY(30px);transition:transform .55s cubic-bezier(.2,1.4,.4,1)}
.ov.on .card{transform:none}
.card.isgold{background:radial-gradient(120% 80% at 50% 0%,#7A5A16,#1A1406 75%);border-color:var(--gold)}
.card .ey{font:800 10px Inter;letter-spacing:.24em;color:var(--gold)}
.card h2{font:800 22px/1.15 Sora;letter-spacing:-.02em;margin:10px 0 0}
.card p{color:#C9D6EE;font-size:13.5px;line-height:1.5;margin:8px 0 0}
.lo{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:14px}
.f{position:relative;aspect-ratio:1;border-radius:14px;overflow:hidden;background:radial-gradient(circle at 50% 40%,#2A4A86,#0B1630);touch-action:none;transition:box-shadow .4s}
.f .ct{position:absolute;inset:0;display:flex;align-items:center;justify-content:center}
.f .ct img{height:78%;filter:drop-shadow(0 6px 8px rgba(0,0,0,.55))}
.f .ct i{font-style:normal;font-size:34px;opacity:.75}
.f canvas,.bon canvas{position:absolute;inset:0;width:100%;height:100%;touch-action:none}
.f.win{box-shadow:0 0 0 3px #F2D08A,0 0 22px rgba(242,208,138,.6)}
.f.win .ct{animation:pop .7s}
.prog{display:flex;justify-content:center;gap:8px;margin-top:12px;font:700 12.5px Inter;color:#9FB2D3;align-items:center}
.prog i{width:30px;height:30px;border-radius:9px;border:1.5px dashed rgba(242,208,138,.5);display:inline-flex;align-items:center;justify-content:center;font-style:normal;overflow:hidden}
.prog i img{height:26px}.prog i.on{border-style:solid;background:rgba(242,208,138,.18)}
.bon{position:relative;height:74px;border-radius:14px;overflow:hidden;margin-top:14px;background:linear-gradient(90deg,#13244A,#1C3566);display:none;touch-action:none}
.bon.on{display:block}
.bon .ct{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;gap:10px;font:800 17px Inter}
.bon .ct b{font:800 26px Sora;color:#DDEBFF}
.after{max-height:0;overflow:hidden;opacity:0;transition:max-height .6s,opacity .6s}
.after.on{max-height:520px;opacity:1}
.gbx{display:flex;align-items:center;gap:12px;margin-top:14px;padding:12px;border-radius:16px;background:rgba(242,208,138,.1);border:1px solid rgba(242,208,138,.4);text-align:left}
.gbx img{height:74px;filter:drop-shadow(0 8px 10px rgba(0,0,0,.5))}
.gbx b{font:800 19px/1.2 Sora}
.lock{display:inline-flex;gap:8px;align-items:center;margin-top:12px;background:rgba(47,163,107,.15);border:1px solid rgba(47,163,107,.5);color:#7FE0AE;border-radius:999px;padding:8px 13px;font:700 12px Inter}
.cnt{font:700 12.5px Inter;color:#9FB2D3;margin-top:10px}.cnt b{color:#fff;font-variant-numeric:tabular-nums}
.btn{display:block;width:100%;border:0;margin-top:14px;background:linear-gradient(90deg,#F7DE9E,#E7B85A);color:#2A1C05;font:800 16px Inter;padding:17px;border-radius:999px;cursor:pointer}
.btn2{background:none;border:0;color:#9FB2D3;font:600 13px Inter;margin-top:8px;cursor:pointer;padding:8px}
.x{position:absolute;right:14px;top:12px;background:none;border:0;color:#9FB2D3;font-size:22px;cursor:pointer;z-index:2}
canvas#fx{position:fixed;inset:0;pointer-events:none;z-index:45}
.reset{display:block;margin:26px auto 0;background:none;border:1px solid rgba(255,255,255,.2);color:#9FB2D3;border-radius:999px;padding:9px 16px;font:600 12px Inter;cursor:pointer}
</style></head><body>
<canvas id="snow"></canvas><canvas id="fx"></canvas>
<div class="wrap">
 <div class="hd"><div class="lg"><img src="__LOGO__"><b>PEPTRIUM</b></div><span>WINTERKALENDER</span></div>
 <div class="top"><div class="pill">14.12. – 3.1. · JEDEN TAG EINE TÜR</div>
 <h1>Finde die Tür.<br><span class="ice">Rubbel dein Geschenk frei.</span></h1>
 <p class="sub">Die Türen sind gut versteckt. Finde die von heute, öffne sie und rubbel das Los frei.</p>
 <div class="hook">Hinter jeder Tür eine ganze Flasche – bis zu Retatrutide 20 mg. Eine Tür ist golden. Exklusiv für Newsletter-Insider.</div></div>
 <div class="flk" id="flk"><div class="row"><div><b id="flt">❄ 2 Schneeflocken</b><small id="fls"></small></div><div class="pct" id="flp">10 %</div></div><div class="fl" id="fl"></div><div class="leg"></div></div>
 <div class="find"><b>🔍 Finde heute <span>Tür __TODAY__</span></b><button class="tip" id="tip">💡 Tipp</button></div>
 <div class="scene" id="sc"><svg class="bg" viewBox="0 0 360 900" preserveAspectRatio="none">
  <g fill="#fff">__STARS__</g>
  <path d="M0 830 Q60 790 130 815 T260 805 T360 812 V900 H0Z" fill="#1A2E58"/>
  <path d="M0 860 Q90 830 180 852 T360 846 V900 H0Z" fill="#DDE8F8" opacity=".9"/>
  <g fill="#0B1630" opacity=".85"><path d="M30 860 l14 -40 l14 40z"/><path d="M300 856 l12 -34 l12 34z"/><path d="M200 866 l10 -28 l10 28z"/></g>
 </svg></div>
 <p class="hint2">Falsche Tür? Kein Problem – sie verrät dir, wann sie dran ist.<br>Geschenk gilt bei Bestellung am selben Tag ab dem Mindestwert.</p>
 <button class="reset" onclick="try{localStorage.removeItem('spw_v4')}catch(e){};location.reload()">Prototyp zurücksetzen</button>
</div>
<div class="ov" id="ov"><div class="card" id="card"><button class="x" onclick="closeOv()">✕</button>
 <div class="ey" id="rey">TÜR 16 · DEIN LOS</div>
 <h2 id="lt">Rubbel 3 gleiche frei</h2>
 <p id="ls" style="margin-top:6px">6 Felder – irgendwo stecken 3 gleiche Geschenke.</p>
 <div class="lo" id="lo"></div>
 <div class="prog" id="prog"></div>
 <div class="bon" id="bon"><div class="ct"><b>+1</b> ❄ Schneeflocke</div></div>
 <div class="after" id="after">
  <div class="gbx"><img id="rimg"><div><div class="ey" style="font-size:9px">DEIN GESCHENK</div><b id="rname"></b><div id="rtxt" style="font:500 12.5px/1.45 Inter;color:#C9D6EE;margin-top:4px"></div></div></div>
  <div class="lock">✓ Für dich reserviert</div>
  <div class="cnt">Gilt nur heute · noch <b id="cd">--:--:--</b></div>
  <button class="btn" onclick="toast('→ würde jetzt den Shop öffnen')">Geschenk sichern – zum Shop</button>
  <button class="btn2" onclick="closeOv()">Später</button>
 </div>
</div></div>
<div class="ov" id="gate"><div class="card"><button class="x" onclick="document.getElementById('gate').classList.remove('on')">✕</button>
 <div class="ey">GEFUNDEN! · NUR FÜR INSIDER</div><h2>Deine E-Mail – dann geht die Tür auf.</h2>
 <p>Kalender-Geschenke und Schneeflocken gibt es für Newsletter-Abonnenten. Schon dabei? Einfach deine Adresse eingeben.</p>
 <input id="gm" type="email" placeholder="deine@email.de" style="width:100%;margin-top:14px;padding:15px 16px;border-radius:14px;border:1px solid rgba(255,255,255,.2);background:#0B1630;color:#fff;font:500 16px Inter">
 <button class="btn" id="gok">Tür öffnen 🎁</button>
 <p style="font-size:11.5px;color:#8FA3C7">Abmelden jederzeit mit einem Klick. Bestätigungslink kommt per Mail – das Geschenk von heute gilt trotzdem sofort.</p>
</div></div>
<div class="toast" id="t"></div>
<script>
{
const D=__DATA__;
const KEY='spw_v4';let st={open:false};try{st=JSON.parse(localStorage.getItem(KEY))||st}catch(e){}
const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(st))}catch(e){}};
const PAST=D.filter(d=>d.st=='past').length;
function flakes(){return PAST+(st.bonus?1:0)}
function drawFlakes(popIdx){const n=Math.min(10,flakes()),fl=document.getElementById('fl');fl.innerHTML='';
 for(let k=0;k<10;k++){const e=document.createElement('i');e.textContent='❄';if(k==4){e.classList.add('ms');e.dataset.p='20 %'}if(k==9){e.classList.add('ms');e.dataset.p='25 %'}if(k<n)e.classList.add('on');if(k===popIdx)e.classList.add('pop');fl.appendChild(e)}
 const p=n>=10?25:n>=5?20:10;document.getElementById('flp').textContent=p+' %';
 document.getElementById('flt').textContent='❄ '+n+' Schneeflocke'+(n==1?'':'n');
 document.getElementById('fls').textContent=n>=10?'Maximum erreicht: 25 % Januar-Guthaben.':n>=5?'20 % gesichert – noch '+(10-n)+' bis 25 %.':'Noch '+(5-n)+' Tür'+(5-n==1?'':'en')+' bis 20 % Januar-Guthaben.';
 document.getElementById('flk').classList.toggle('done',n>=5)}
drawFlakes(-1);
const sc=document.getElementById('sc');let wrong=0;
D.forEach((d,k)=>{const el=document.createElement('div');const w=d.p[2];
 el.className='door '+d.sh+' c'+d.c+(d.st=='past'?' past':'')+(w>31?' lg':w<24?' sm':'');
 el.style.cssText='left:'+d.p[0]+'%;top:'+d.p[1]+'%;width:'+d.p[2]+'%;height:'+d.p[3]+'%';
 el.innerHTML='<div class="in"><img src="'+d.i+'"></div><div class="face"><div class="fi"><span class="nm'+(k%3==1?' s':'')+'">'+d.l+'</span></div><span class="knob"></span></div>';
 if(d.st=='today'&&st.open)el.classList.add('open');
 el.onclick=()=>tap(el,d);d.el=el;sc.appendChild(el)});
const tip=document.getElementById('tip');setTimeout(()=>tip.classList.add('ready'),12000);
tip.onclick=()=>{if(!tip.classList.contains('ready')){toast('Such noch ein bisschen 😉');return}const t=D.find(d=>d.st=='today').el;t.scrollIntoView({behavior:'smooth',block:'center'});t.classList.remove('hint');void t.offsetWidth;t.classList.add('hint')};
function dateOf(l){return l.includes('.')?l:l+'.12.'}
function tap(el,d){
 if(d.st=='past'){toast('Tür '+d.l+' hast du schon geöffnet ✓');return}
 if(d.st=='future'){el.classList.remove('shake');void el.offsetWidth;el.classList.add('shake');buzz(20);wrong++;
  toast('Das ist Tür '+d.l+' – die öffnet am '+dateOf(d.l)+' Such weiter!');if(wrong>=3)tip.classList.add('ready');return}
 if(el.classList.contains('open')){reveal(d,true);return}
 if(!st.mail){const g=document.getElementById('gate');g.classList.add('on');document.getElementById('gok').onclick=()=>{const v=document.getElementById('gm').value;if(!/.+@.+\..+/.test(v)){toast('Bitte E-Mail eingeben');return}st.mail=v;save();g.classList.remove('on');setTimeout(()=>tap(el,d),350)};return}
 el.classList.add('found');buzz(30);
 setTimeout(()=>{el.classList.remove('found');el.classList.add('open');burst(el);buzz([40,40,80])},600);
 setTimeout(()=>{st.open=true;save();reveal(d,false)},1500);
}
let found=0;
function foil(c,label,wide){const x=c.getContext('2d'),k=devicePixelRatio||1,r=c.getBoundingClientRect();c.width=r.width*k;c.height=r.height*k;
 const g=x.createLinearGradient(0,0,c.width,c.height);g.addColorStop(0,'#E8EEF6');g.addColorStop(.35,'#9FB0C8');g.addColorStop(.6,'#DCE5F1');g.addColorStop(1,'#8C9BB4');
 x.fillStyle=g;x.fillRect(0,0,c.width,c.height);
 x.fillStyle='rgba(11,22,48,.16)';for(let i=0;i<c.width*c.height/(90*k*k);i++)x.fillRect(Math.random()*c.width,Math.random()*c.height,1.6*k,1.6*k);
 x.fillStyle='rgba(11,22,48,.55)';x.textAlign='center';x.textBaseline='middle';
 if(wide){x.font='800 '+12*k+'px Inter';x.fillText(label,c.width/2,c.height/2)}
 else{x.font='700 '+22*k+'px Inter';x.fillText('❄',c.width/2,c.height/2-6*k);x.font='800 '+9*k+'px Inter';x.fillText(label,c.width/2,c.height/2+18*k)}
 return {x,k}}
function scratch(c,label,wide,thr,onDone){const {x,k}=foil(c,label,wide);let down=false,last=null,mv=0,done=false;
 const pos=e=>{const b=c.getBoundingClientRect();return[(e.clientX-b.left)*k,(e.clientY-b.top)*k]};
 const rub=p=>{x.globalCompositeOperation='destination-out';x.lineWidth=(wide?30:24)*k;x.lineCap='round';x.lineJoin='round';x.beginPath();x.moveTo(...(last||p));x.lineTo(...p);x.stroke();last=p;if(++mv%10===0){buzz(6);check()}};
 c.onpointerdown=e=>{e.preventDefault();down=true;last=null;c.setPointerCapture(e.pointerId);rub(pos(e))};
 c.onpointermove=e=>{if(down)rub(pos(e))};
 c.onpointerup=c.onpointercancel=()=>{down=false;last=null;check()};
 function check(){if(done)return;const d=x.getImageData(0,0,c.width,c.height).data;let cl=0,n=0;for(let i=3;i<d.length;i+=4*23){n++;if(d[i]<40)cl++}
  if(cl/n>thr){done=true;c.style.transition='opacity .45s';c.style.opacity=0;setTimeout(()=>c.remove(),460);onDone()}}}
function setTxt(a,b){document.getElementById('lt').textContent=a;document.getElementById('ls').textContent=b}
function reveal(d,already){const gold=d.x==='gold';
 document.getElementById('card').classList.toggle('isgold',gold);
 document.getElementById('rey').textContent=(gold?'✨ GOLDENE TÜR · ':'TÜR '+d.l+' · ')+'DEIN LOS';
 document.getElementById('rimg').src=d.i;document.getElementById('rname').textContent=d.g+' gratis';
 document.getElementById('rtxt').textContent='Bestell heute ab '+d.m+' € Warenwert mit deiner Newsletter-E-Mail – liegt automatisch mit im Paket.';
 const lo=document.getElementById('lo');lo.innerHTML='';found=0;
 const cells=[1,1,1,0,0,0].sort(()=>Math.random()-.5);let oi=0;const fill=['❄','★','🎄'];
 const pr=document.getElementById('prog');pr.innerHTML='<span>Gefunden:</span><i></i><i></i><i></i>';
 const done=already&&st.scr;
 document.getElementById('bon').classList.toggle('on',!!(done&&st.bonus));
 document.getElementById('after').classList.toggle('on',!!(done&&st.bonus));
 document.getElementById('ov').classList.add('on');
 cells.forEach(w=>{const f=document.createElement('div');f.className='f';
  f.innerHTML='<div class="ct">'+(w?'<img src="'+d.i+'">':'<i>'+fill[oi++]+'</i>')+'</div>'+(done?'':'<canvas></canvas>');lo.appendChild(f);
  if(done){if(w)f.classList.add('win');return}
  requestAnimationFrame(()=>scratch(f.querySelector('canvas'),'RUBBELN',false,.5,()=>{if(!w)return;f.classList.add('win');found++;
   const s=pr.querySelectorAll('i')[found-1];s.classList.add('on');s.innerHTML='<img src="'+d.i+'">';buzz([20,20,40]);
   if(found==3){st.scr=true;save();burstEl(lo);setTimeout(()=>{setTxt('3 gleiche – gewonnen! 🎉','Jetzt noch das Bonusfeld freirubbeln.');bonus()},500)}}))});
 if(done){pr.querySelectorAll('i').forEach(s=>{s.classList.add('on');s.innerHTML='<img src="'+d.i+'">'});setTxt(d.g+' gratis','Heute für dich reserviert.');if(!st.bonus)bonus()}
 else setTxt('Rubbel 3 gleiche frei','6 Felder – irgendwo stecken 3 gleiche Geschenke.');
}
function bonus(){const b=document.getElementById('bon');b.classList.add('on');
 if(!b.querySelector('canvas'))b.insertAdjacentHTML('beforeend','<canvas></canvas>');
 requestAnimationFrame(()=>{b.scrollIntoView({behavior:'smooth',block:'center'});scratch(b.querySelector('canvas'),'BONUSFELD · HIER RUBBELN',true,.55,()=>{
  st.bonus=true;save();drawFlakes(flakes()-1);document.getElementById('ls').textContent='❄ Schneeflocke gesammelt – dein Geschenk ist reserviert.';buzz([30,30,90]);confetti();
  setTimeout(()=>{const a=document.getElementById('after');a.classList.add('on');setTimeout(()=>a.scrollIntoView({behavior:'smooth',block:'end'}),300)},500)})})}
window.closeOv=function(){document.getElementById('ov').classList.remove('on')};
function buzz(p){try{navigator.vibrate&&navigator.vibrate(p)}catch(e){}}
let tt;window.toast=function(s){const t=document.getElementById('t');t.textContent=s;t.classList.add('on');clearTimeout(tt);tt=setTimeout(()=>t.classList.remove('on'),2200)};
setInterval(()=>{const n=new Date(),m=new Date(n);m.setHours(24,0,0,0);let s=Math.floor((m-n)/1000);const p=v=>String(v).padStart(2,'0');
 document.getElementById('cd').textContent=p(Math.floor(s/3600))+':'+p(Math.floor(s%3600/60))+':'+p(s%60)},1000);
const sc0=document.getElementById('snow'),sx=sc0.getContext('2d');let fl=[];
function rs(){sc0.width=innerWidth*devicePixelRatio;sc0.height=innerHeight*devicePixelRatio;fl=Array.from({length:70},()=>({x:Math.random()*sc0.width,y:Math.random()*sc0.height,r:(Math.random()*2+.6)*devicePixelRatio,v:(Math.random()*.6+.25)*devicePixelRatio,o:Math.random()*.6+.25}))}
rs();addEventListener('resize',rs);
(function sn(){sx.clearRect(0,0,sc0.width,sc0.height);for(const f of fl){f.y+=f.v;f.x+=Math.sin(f.y/40)*.3;if(f.y>sc0.height){f.y=-5;f.x=Math.random()*sc0.width}sx.globalAlpha=f.o;sx.beginPath();sx.arc(f.x,f.y,f.r,0,7);sx.fillStyle='#fff';sx.fill()}requestAnimationFrame(sn)})();
const fc=document.getElementById('fx'),fx=fc.getContext('2d');let P=[];
function fsz(){fc.width=innerWidth*devicePixelRatio;fc.height=innerHeight*devicePixelRatio}fsz();addEventListener('resize',fsz);
function burstAt(cx,cy,n){const k=devicePixelRatio;for(let i=0;i<n;i++){const a=Math.random()*6.28,s=(Math.random()*5+2)*k;P.push({x:cx*k,y:cy*k,vx:Math.cos(a)*s,vy:Math.sin(a)*s-2*k,l:1,c:Math.random()<.6?'#F2D08A':'#FFFFFF',r:(Math.random()*2.5+1)*k,g:.12*k})}}
function burst(el){const r=el.getBoundingClientRect();burstAt(r.left+r.width/2,r.top+r.height/2,46)}
function burstEl(el){const r=el.getBoundingClientRect();burstAt(r.left+r.width/2,r.top+r.height/2,70)}
function confetti(){const k=devicePixelRatio,cols=['#F2D08A','#FFFFFF','#9CC3FF','#E7B85A'];for(let i=0;i<120;i++){P.push({x:fc.width/2+(Math.random()-.5)*80*k,y:fc.height*.42,vx:(Math.random()-.5)*14*k,vy:(-Math.random()*12-4)*k,l:1.4,c:cols[i%4],r:(Math.random()*3+2)*k,g:.25*k,sq:1,rot:Math.random()*6})}}
(function fl2(){fx.clearRect(0,0,fc.width,fc.height);P=P.filter(p=>p.l>0);for(const p of P){p.x+=p.vx;p.y+=p.vy;p.vy+=p.g;p.vx*=.98;p.l-=.012;fx.globalAlpha=Math.max(0,Math.min(1,p.l));fx.fillStyle=p.c;
 if(p.sq){p.rot+=.2;fx.save();fx.translate(p.x,p.y);fx.rotate(p.rot);fx.fillRect(-p.r,-p.r/2,p.r*2,p.r);fx.restore()}else{fx.beginPath();fx.arc(p.x,p.y,p.r,0,7);fx.fill()}}requestAnimationFrame(fl2)})();
}
</script></body></html>'''
random.seed(7)
stars = ''.join(f'<circle cx="{random.randint(0,360)}" cy="{random.randint(0,800)}" r="{random.choice([.6,.8,1,1.3])}" opacity="{random.choice([.3,.5,.8])}"/>' for _ in range(90))
html = (html.replace('__DATA__', json.dumps(doors, ensure_ascii=False))
        .replace('__TODAY__', TODAY).replace('__LOGO__', I['logo']).replace('__STARS__', stars))
open('tuer-spiel.html', 'w').write(html)
print(len(html))
