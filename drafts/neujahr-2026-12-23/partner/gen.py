# Neujahrs-Aktion 2026/27 – Partner-Stories (360x640 @3x) + Infoblatt. python3 gen.py && node shot.js s-1-start s-2-silvester s-3-letzter && node shoti.js
H = open('_head.html').read() + '''
body{background:radial-gradient(90% 60% at 50% 30%,#1E1B3A,#0B0C14 70%)}
.gold{background:linear-gradient(180deg,#FFF3D0 0%,#F2D08A 45%,#B98A3C 70%,#F7DE9E 100%);-webkit-background-clip:text;background-clip:text;color:transparent}
.fw{position:absolute;border-radius:50%;border:2px dotted rgba(242,208,138,.55)}
.code{display:inline-block;margin-top:10px;border:1.5px dashed rgba(242,208,138,.8);border-radius:12px;padding:8px 16px;font:800 18px Sora;letter-spacing:.06em;color:#F2D08A}
</style></head><body>'''
FW = ('<div class="fw" style="left:24px;top:110px;width:90px;height:90px"></div><div class="fw" style="right:20px;top:150px;width:70px;height:70px;border-color:rgba(190,180,255,.5)"></div>'
      '<div class="fw" style="left:150px;top:96px;width:56px;height:56px;border-color:rgba(255,255,255,.5)"></div>')
VIALS = ('<div class="vw" data-src="x-ghk.png" data-rim="left" data-color="242,208,138" style="left:88px;top:376px;width:52px;filter:brightness(.6) blur(.4px)"></div>'
         '<div class="vw" data-src="x-glow.png" data-rim="right" data-color="242,208,138" style="left:220px;top:376px;width:52px;filter:brightness(.6) blur(.4px)"></div>'
         '<div class="vw" data-src="x-reta.png" data-rim="both" data-color="242,208,138" data-top=1 style="left:143px;top:318px;width:74px;"></div><div class="hz" style="top:516px"></div>')
T = '</div><div class="grain"></div><script src="vial.js"></script></body></html>'


def story(ey, big, sub, small, foot):
    return (H + '<div class="lg"><img src="logo.png">Peptrium</div>' + FW +
            f'<div class="c" style="top:124px"><div class="ey">{ey}</div><div class="gold" style="font:800 48px/.96 Sora;letter-spacing:-.04em;margin-top:10px">{big}</div>'
            f'<div style="font:600 16px/1.35 Inter;margin-top:8px">{sub}</div><div style="font:400 12px Inter;color:#B9BCD6;margin-top:4px">{small}</div></div>' + VIALS +
            f'<div class="c" style="top:528px">{foot}' + T)


FOOT = lambda t: (f'<div style="font:500 12.5px Inter;color:#D6D8EA">{t}</div><div class="code">DEIN CODE</div>'
                  '<div style="font:500 11px Inter;color:#9A9DB8;margin-top:7px">Mit meinem Code zusätzlich −10 % · peptrium.com</div>')
S = {
    's-1-start': story('NEUJAHR · BIS 3.1.', '1 Flasche<br>gratis.', 'Du suchst sie dir aus.', 'ab 150 € · ab 250 € die große', FOOT('Auswahl im Warenkorb')),
    's-2-silvester': story('NUR HEUTE · 31.12.', 'Die große<br>Flasche.', 'Schon ab 150 € gratis.', 'statt ab 250 € – nur bis Mitternacht', FOOT('Guten Rutsch 🥂')),
    's-3-letzter': story('LETZTER TAG · 3.1.', 'Heute<br>bis 23:59.', 'Deine Gratis-Flasche.', 'ab 150 € · du suchst sie dir aus', FOOT('Danach ist Schluss')),
}
for k, v in S.items(): open(k + '.html', 'w').write(v)

INFO = '''<!doctype html><html><head><meta charset="utf-8"><style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Sora:wght@700;800&display=swap');
*{margin:0;padding:0;box-sizing:border-box}body{width:540px;background:#0B0C14;color:#fff;font:400 15px/1.55 Inter}
.gold{background:linear-gradient(180deg,#FFF3D0 0%,#F2D08A 45%,#B98A3C 70%,#F7DE9E 100%);-webkit-background-clip:text;background-clip:text;color:transparent}
.hd{padding:36px 32px 28px;background:radial-gradient(80% 90% at 50% 0%,#25204A,#0B0C14 70%)}
.lg{display:flex;align-items:center;gap:8px;font:700 16px Sora}.lg img{width:30px}
.ey{font:600 10.5px/1 Inter;letter-spacing:.4em;color:#B9BCD6;margin-top:30px}
h1{font:800 44px/1.02 Sora;letter-spacing:-.04em;margin-top:12px}
.sub{color:#B9BCD6;margin-top:10px}
.sec{padding:0 32px;margin-top:26px}
.sec h2{font:600 10.5px/1 Inter;letter-spacing:.32em;color:#9A9DB8;margin-bottom:12px}
.ph{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.c{border-radius:16px;padding:16px;background:#15172A;border:1px solid rgba(255,255,255,.07)}
.c .n{font:800 34px/1 Sora;letter-spacing:-.04em}.c b{display:block;font:600 14px Inter;margin-top:8px}.c span{font:400 12.5px/1.45 Inter;color:#A9ACC6}
.c.hot{background:linear-gradient(160deg,#2B2650,#14152A);border-color:rgba(242,208,138,.35)}
.note{margin-top:10px;border-radius:12px;background:#1B1D33;padding:12px 14px;font:500 13px/1.5 Inter;color:#D0D2E6}.note b{color:#fff}
.li{display:grid;gap:10px}.li div{display:flex;gap:12px;font:400 14px/1.5 Inter;color:#D0D2E6}.li div i{flex:0 0 22px;height:22px;border-radius:50%;background:#F2D08A;color:#1A1205;font:800 12px/22px Sora;text-align:center;font-style:normal}.li b{color:#fff}
.ex{border-radius:16px;background:#fff;color:#0B0C0E;padding:18px}
.ex .r{display:flex;justify-content:space-between;gap:10px;padding:8px 0;border-bottom:1px solid #E5E6E8;font:500 14px Inter}.ex .r:last-child{border:0}.ex .r b{font:800 16px Sora;white-space:nowrap}
.tl .r{display:grid;grid-template-columns:96px 1fr;gap:12px;padding:11px 0;border-bottom:1px solid rgba(255,255,255,.07)}
.tl .r span{font:700 13px Inter}.tl .r div{font:400 13.5px/1.45 Inter;color:#D0D2E6}
.ft{padding:30px 32px 36px;font:400 12px/1.5 Inter;color:#7A7D96}
</style></head><body>
<div class="hd"><div class="lg"><img src="logo.png">Peptrium · Partner</div><div class="ey">NEUJAHR · 25.12. – 3.1.</div><h1>Eine Flasche gratis –<br><span class="gold">du suchst sie aus.</span></h1><div class="sub">Alles für deine Posts zwischen den Jahren – auf einen Blick.</div></div>
<div class="sec"><h2>DIE AKTION</h2><div class="ph">
<div class="c"><div class="n gold">ab 150 €</div><b>Eine Flasche gratis</b><span>Retatrutide 10 mg, GHK-Cu 50 mg, MOTS-c 10 mg oder BPC-157</span></div>
<div class="c hot"><div class="n gold">ab 250 €</div><b>Eine große Flasche gratis</b><span>Retatrutide 20 mg, GHK-Cu 100 mg, Cagrilintid oder GLOW</span></div></div>
<div class="note">Der Kunde wählt die Flasche im Warenkorb aus, sie liegt automatisch für 0 € drin. <b>Kein extra Code nötig.</b><br>🎆 <b>Silvester (31.12.):</b> nur an diesem Tag gibt es die große Auswahl schon ab 150 €.<br>🖊 <b>Pens:</b> Ein Retatrutide-Pen liegt über 250 € – dazu gibt es eine große Flasche nach Wahl gratis und das Injektionskit mit Pen-Nadeln.</div></div>
<div class="sec"><h2>FÜR DICH</h2><div class="li">
<div><i>1</i><span><b>+5 % Provision</b> auf jede Bestellung vom 25.12. bis 3.1. – mit deinem Code oder über deinen Link.</span></div>
<div><i>2</i><span><b>Dein Code lohnt sich doppelt:</b> deine Follower bekommen <b>−10 % UND die Gratis-Flasche</b>. Die 150-€-Grenze zählt <b>vor</b> deinem Rabatt – z. B. Retatrutide 20 mg + Bac Water (159,80 €) mit deinem Code = 143,82 € und trotzdem Flasche gratis.</span></div>
<div><i>3</i><span>Über deinen Link genauso: 10 % Empfehlungs-Rabatt + Gratis-Flasche, Bestellung landet bei dir.</span></div></div></div>
<div class="sec"><h2>BEISPIEL BEI 20 % + 5 % BONUS</h2><div class="ex">
<div class="r"><span>Retatrutide 20 mg + Bac Water · 143,82 €</span><b>35,96 €</b></div>
<div class="r"><span>2× Retatrutide 20 mg · 269,82 €</span><b>67,46 €</b></div>
<div class="r"><span>Pen Retatrutide 20 mg · 238,41 €</span><b>59,60 €</b></div></div></div>
<div class="sec tl"><h2>WANN WAS POSTEN</h2>
<div class="r"><span>Fr 25.12.</span><div>Story 1 · „1 Flasche gratis – du suchst sie dir aus“</div></div>
<div class="r"><span>So 27.12.</span><div>Story 1 nochmal (Erinnerung)</div></div>
<div class="r"><span>Do 31.12.</span><div>Story 2 · Silvester: große Flasche ab 150 €</div></div>
<div class="r"><span>So 3.1.</span><div>Story 3 · Letzter Tag, 23:59</div></div></div>
<div class="sec"><div class="note"><b>TikTok:</b> keine Wirkstoffnamen nennen oder zeigen. Die Story-Vorlagen deuten die Namen nur an. Bitte deinen Code auf „DEIN CODE“ schreiben.</div></div>
<div class="ft">Fragen? Schreib uns direkt. · Alle Produkte ausschließlich für Laborforschungszwecke.</div>
</body></html>'''
open('info.html', 'w').write(INFO)
print('ok')
