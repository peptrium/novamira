# Cyber Week 2026 – Partner-Paket: 4 Stories (1080x1920) + Infoblatt. python3 gen.py && node shot.js
CSS = """@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Sora:wght@600;700;800&display=swap');
*{margin:0;padding:0;box-sizing:border-box}
body{width:360px;height:640px;overflow:hidden;font-family:Inter,sans-serif;color:#fff;background:#05070F;position:relative}
.grad{background:linear-gradient(100deg,#FFFFFF 0%,#BFF7FF 30%,#3BE8FF 55%,#8B6CFF 100%);-webkit-background-clip:text;background-clip:text;color:transparent}
.bg{position:absolute;inset:0;background:radial-gradient(70% 38% at 50% 36%,rgba(59,232,255,.24),transparent 70%),radial-gradient(60% 34% at 85% 78%,rgba(139,108,255,.32),transparent 70%),#05070F}
.floor{position:absolute;left:-50%;right:-50%;bottom:0;height:230px;background-image:linear-gradient(rgba(59,232,255,.28) 1px,transparent 1px),linear-gradient(90deg,rgba(59,232,255,.28) 1px,transparent 1px);background-size:36px 36px;transform:perspective(280px) rotateX(62deg);transform-origin:bottom;-webkit-mask-image:linear-gradient(to top,#000 10%,transparent 85%)}
.lg{position:absolute;left:0;right:0;top:64px;display:flex;justify-content:center;align-items:center;gap:8px;font:700 13px Inter;letter-spacing:.3em}.lg img{width:24px}
.c{position:absolute;left:24px;right:24px;text-align:center}
.pill{display:inline-flex;align-items:center;gap:7px;border:1px solid rgba(59,232,255,.5);border-radius:999px;padding:7px 12px;font:700 9.5px/1 Inter;letter-spacing:.24em;color:#BFF7FF;background:rgba(59,232,255,.08)}
.pill:before{content:"";width:6px;height:6px;border-radius:50%;background:#3BE8FF;box-shadow:0 0 8px #3BE8FF}
.v{position:absolute;filter:drop-shadow(0 14px 16px rgba(0,0,0,.65))}.dim{opacity:.62}
.glow{filter:drop-shadow(0 0 22px rgba(59,232,255,.6)) drop-shadow(0 14px 16px rgba(0,0,0,.6))}
.tag{position:absolute;background:linear-gradient(90deg,#3BE8FF,#8B6CFF);color:#05070F;font:800 11px/1 Sora;letter-spacing:.08em;padding:7px 9px;border-radius:7px;transform:rotate(-6deg);z-index:6;box-shadow:0 6px 20px rgba(59,232,255,.45)}
.cta{display:inline-block;background:#fff;color:#05070F;border-radius:999px;padding:13px 22px;font:800 14px Inter}
.code{display:inline-block;border:1.5px dashed rgba(255,255,255,.6);border-radius:10px;padding:7px 14px;font:800 15px Sora;letter-spacing:.08em;margin-top:8px}
.sm{font:500 11.5px/1.45 Inter;color:#B9C3DA}
"""
HEAD = '<!doctype html><html><head><meta charset="utf-8"><style>' + CSS + '</style></head><body><div class="bg"></div>'
LOGO = '<div class="lg"><img src="logo.png">PEPTRIUM</div>'
VIALS3 = ('<img class="v dim" src="x-reta.png" style="left:52px;top:{t}px;height:150px">'
          '<img class="v dim" src="x-glow.png" style="left:132px;top:{t}px;height:150px">'
          '<img class="v glow" src="x-ghk.png" style="left:210px;top:{t2}px;height:172px"><div class="tag" style="left:216px;top:{t3}px">GRATIS</div>')
CODE = '<div class="sm" style="margin-top:14px">Mit meinem Code oder Link</div><div class="code">DEIN-CODE</div>'

S = {
 'Story-1-Frueher-Zugang': HEAD + '<div class="floor"></div>' + LOGO + f'''
<div class="c" style="top:120px"><span class="pill">FRÜHER ZUGANG · HEUTE 18 UHR</span>
<div class="grad" style="font:800 104px/.9 Sora;letter-spacing:-.06em;margin-top:18px">2+1</div>
<div style="font:700 22px Sora;margin-top:4px">auf alles.</div>
<div class="sm" style="margin-top:10px">Für alle erst ab Mittwoch –<br>über meinen Link schon heute Abend.</div></div>
{VIALS3.format(t=372,t2=354,t3=346)}
<div class="c" style="top:540px"><span class="cta">Link in meiner Bio ↗</span></div></body></html>''',
 'Story-2-Jetzt-live': HEAD + '<div class="floor"></div>' + LOGO + f'''
<div class="c" style="top:118px;text-align:left"><div style="font:700 10px Inter;letter-spacing:.3em;color:#3BE8FF">CYBER WEEK · JETZT LIVE</div>
<div style="font:800 46px/.95 Sora;letter-spacing:-.04em;margin-top:12px">Jede 3.<br><span class="grad">ist gratis.</span></div>
<div class="sm" style="margin-top:10px">Peptide, Pens &amp; Zubehör – der günstigste<br>Artikel im Warenkorb geht aufs Haus.</div></div>
{VIALS3.format(t=336,t2=318,t3=310)}
<div class="c" style="top:500px">{CODE}<div class="sm" style="margin-top:8px">Nur bis So 6.12., 23:59</div></div></body></html>''',
 'Story-3-Pens': HEAD + '<div class="floor"></div>' + LOGO + f'''
<div class="c" style="top:118px"><span class="pill">AUCH DIE PENS</span>
<div style="font:800 40px/1 Sora;letter-spacing:-.04em;margin-top:16px">3 Pens,<br><span class="grad">einer gratis.</span></div>
<div class="sm" style="margin-top:10px">Fertig gemischt – kein Anmischen.<br>2+1 gilt auch für Pens.</div></div>
<img class="v" src="pen-x.png" style="left:20px;top:340px;width:300px;transform:rotate(-10deg)">
<img class="v" src="pen-x.png" style="left:30px;top:384px;width:300px;transform:rotate(-10deg);opacity:.75">
<img class="v glow" src="pen-x.png" style="left:40px;top:428px;width:300px;transform:rotate(-10deg)"><div class="tag" style="left:236px;top:404px">GRATIS</div>
<div class="c" style="top:506px">{CODE}</div></body></html>''',
 'Story-4-Nikolaus': HEAD.replace('#05070F}', '#05070F}.bg{background:radial-gradient(60% 34% at 50% 30%,rgba(255,59,92,.22),transparent 70%),radial-gradient(70% 40% at 50% 80%,rgba(59,232,255,.22),transparent 70%),#05070F!important}') + '<div class="floor"></div>' + LOGO + f'''
<div class="c" style="top:118px"><span class="pill" style="border-color:rgba(255,90,120,.55);color:#FFB3C1;background:rgba(255,59,92,.08)">🎅 NIKOLAUS · LETZTER TAG</span>
<div style="font:800 34px/1 Sora;letter-spacing:-.03em;margin-top:16px">Heute letzter Tag</div>
<div class="grad" style="font:800 92px/.9 Sora;letter-spacing:-.06em;margin-top:4px">2+1</div>
<div class="sm" style="margin-top:6px">auf alles · nur bis 23:59</div></div>
{VIALS3.format(t=356,t2=338,t3=330)}
<div class="c" style="top:528px"><span class="cta">Jetzt noch zugreifen ↗</span></div></body></html>''',
}

INFO = """<!doctype html><html><head><meta charset="utf-8"><style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Sora:wght@700;800&display=swap');
*{margin:0;padding:0;box-sizing:border-box}body{width:540px;background:#05070F;color:#fff;font:400 15px/1.55 Inter}
.grad{background:linear-gradient(100deg,#FFFFFF 0%,#BFF7FF 30%,#3BE8FF 55%,#8B6CFF 100%);-webkit-background-clip:text;background-clip:text;color:transparent}
.hd{padding:36px 32px 30px;background:radial-gradient(80% 90% at 50% 0%,#12204A,#05070F 72%)}
.lg{display:flex;align-items:center;gap:8px;font:700 16px Sora}.lg img{width:30px}
.ey{font:700 10.5px/1 Inter;letter-spacing:.34em;color:#3BE8FF;margin-top:30px}
h1{font:800 46px/1 Sora;letter-spacing:-.04em;margin-top:12px}
.sub{color:#B9C3DA;margin-top:10px}
.sec{padding:0 32px;margin-top:26px}
.sec h2{font:700 10.5px/1 Inter;letter-spacing:.3em;color:#8C97B3;margin-bottom:12px}
.big{display:flex;gap:16px;align-items:center;border-radius:18px;padding:18px;background:#0C1226;border:1px solid rgba(59,232,255,.28)}
.big .n{font:800 64px/1 Sora;letter-spacing:-.06em}.big b{display:block;font:700 16px Inter}.big span{font:400 13px/1.5 Inter;color:#B9C3DA}
.li{display:grid;gap:10px}.li div{display:flex;gap:12px;font:400 14px/1.5 Inter;color:#C3CBE0}.li i{flex:0 0 22px;height:22px;border-radius:50%;background:linear-gradient(135deg,#3BE8FF,#8B6CFF);color:#05070F;font:800 12px/22px Sora;text-align:center;font-style:normal}.li b{color:#fff}
.ex{border-radius:16px;background:#fff;color:#05070F;padding:16px 18px}
.ex .r{display:flex;justify-content:space-between;gap:10px;padding:8px 0;border-bottom:1px solid #E5E8EF;font:500 13.5px Inter}.ex .r:last-child{border:0}.ex .r b{font:800 15px Sora;white-space:nowrap}
.tl .r{display:grid;grid-template-columns:118px 1fr;gap:12px;padding:11px 0;border-bottom:1px solid rgba(255,255,255,.08)}
.tl .r span{font:700 13px Inter}.tl .r div{font:400 13.5px/1.45 Inter;color:#C3CBE0}
.note{margin-top:10px;border-radius:12px;background:#111833;padding:12px 14px;font:500 13px/1.5 Inter;color:#C3CBE0}.note b{color:#fff}
.ft{padding:30px 32px 36px;font:400 12px/1.5 Inter;color:#5E6886}
</style></head><body>
<div class="hd"><div class="lg"><img src="logo.png">Peptrium · Partner</div><div class="ey">CYBER WEEK 2026 · 2.–6. DEZEMBER</div>
<h1><span class="grad">2+1</span> auf alles.</h1><div class="sub">Direkt nach der Black Week – alles, was du für deine Posts wissen musst.</div></div>
<div class="sec"><h2>DIE AKTION</h2><div class="big"><div class="n grad">2+1</div><div><b>Jede 3. ist gratis</b><span>Peptide, Pens und Zubehör, frei mischbar. Der günstigste Artikel im Warenkorb kostet nichts – automatisch, ohne Code. Bei 6 Artikeln sind 2 gratis.</span></div></div>
<div class="note">Geschenke ab 200 € (Injektionskit), 350 € (GHK-Cu) und 500 € (Retatrutide) gibt es zusätzlich. Gratisversand ab 150 €.</div></div>
<div class="sec"><h2>DEINE VORTEILE</h2><div class="li">
<div><i>1</i><span><b>Früher Zugang über deinen Link:</b> wer am Di 1.12. über deinen Link kommt, kann schon ab 18 Uhr mit 2+1 bestellen – alle anderen erst ab Mittwoch.</span></div>
<div><i>2</i><span><b>+5 % Provision</b> auf jede Bestellung mit 2+1 (z. B. 20 % → 25 %).</span></div>
<div><i>3</i><span><b>Zuordnung bleibt sicher:</b> über deinen Link oder deinen Code. Dein Code bringt bei 2+1 keinen Extra-Rabatt, ordnet die Bestellung aber dir zu – auch wenn jemand das Gerät wechselt.</span></div>
<div><i>4</i><span><b>Bei 1–2 Artikeln</b> gilt wie immer dein Code bzw. der Link-Rabatt (10 %).</span></div>
</div></div>
<div class="sec"><h2>BEISPIELE · PROVISION BEI 20 % + 5 %</h2><div class="ex">
<div class="r"><span>3× Retatrutide 10 mg: 159,80 € statt 239,70 €</span><b>39,95 €</b></div>
<div class="r"><span>3× Retatrutide 20 mg: 299,80 € statt 449,70 €</span><b>74,95 €</b></div>
<div class="r"><span>3× Retatrutide-Pen 20 mg: 529,80 € statt 794,70 €</span><b>132,45 €</b></div>
</div></div>
<div class="sec tl"><h2>WANN WAS POSTEN</h2>
<div class="r"><span>Di 1.12. ab Mittag</span><div>Story 1 „Früher Zugang heute 18 Uhr“ – nur über deinen Link</div></div>
<div class="r"><span>Mi 2.12.</span><div>Story 2 „Jetzt live: jede 3. gratis“</div></div>
<div class="r"><span>Do/Fr</span><div>Story 3 „3 Pens, einer gratis“</div></div>
<div class="r"><span>So 6.12.</span><div>Story 4 „Nikolaus: heute letzter Tag“ – bis 23:59</div></div></div>
<div class="sec"><div class="note"><b>Wichtig:</b> Auf TikTok keine Wirkstoffnamen nennen – die Vorlagen zeigen die Namen nur angedeutet. Auf den Stories steht „DEIN-CODE“: einfach mit deinem Code überkleben oder darüber schreiben.</div></div>
<div class="ft">Alle Produkte ausschließlich für Laborforschungszwecke. Fragen? Einfach melden.</div>
</body></html>"""

WA = """Hey 👋⚡

direkt nach der Black Week geht's weiter – *Cyber Week: 2+1 auf alles!*

⚡ *Jede 3. ist gratis*
📅 Mi 2.12. bis So 6.12. (Nikolaus), 23:59
Peptide, Pens und Zubehör – frei mischbar. Der günstigste Artikel im Warenkorb kostet nichts, automatisch und ohne Code. Bei 6 Artikeln sind 2 gratis. Die Geschenke ab 200/350/500 € gibt es zusätzlich.

🔑 *Früher Zugang über deinen Link*
Wer am *Di 1.12.* über deinen Link kommt, kann schon *ab 18 Uhr* mit 2+1 bestellen – alle anderen erst ab Mittwoch. Perfekt für eine Story am Dienstag: „Nur über meinen Link schon heute Abend“.

💰 *Für dich*
• *+5 % Provision* auf jede Bestellung mit 2+1
• Zuordnung über deinen Link oder deinen Code – dein Code gibt bei 2+1 keinen Extra-Rabatt, sorgt aber dafür, dass die Bestellung sicher bei dir landet
• Bei 1–2 Artikeln gilt wie immer dein Code bzw. 10 % über den Link
• Beispiel bei 20 %: 3× Retatrutide 10 mg = 159,80 € → *39,95 €* für dich (mit Bonus)

📲 *Wann was posten*
• Di 1.12. ab Mittag: Früher Zugang heute 18 Uhr
• Mi 2.12.: Jetzt live – jede 3. gratis
• Do/Fr: 3 Pens, einer gratis
• So 6.12.: Nikolaus – heute letzter Tag

Story-Vorlagen + Infoblatt hängen an. Auf den Stories steht „DEIN-CODE“ – einfach mit deinem Code überkleben. Auf TikTok bitte keine Wirkstoffnamen nennen, die Vorlagen zeigen sie nur angedeutet.

Fragen? Einfach hier schreiben 🙌
"""

if __name__ == '__main__':
    for k, h in S.items():
        open(k + '.html', 'w').write(h)
    open('info.html', 'w').write(INFO)
    open('whatsapp-text.txt', 'w').write(WA)
    print('ok')
