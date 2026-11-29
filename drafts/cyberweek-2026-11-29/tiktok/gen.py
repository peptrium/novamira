# Cyber Week – Vorlagen für den EIGENEN TikTok-Account (Story/Foto-Post 1080x1920).
# Kein Code, keine Links (in TikTok nicht klickbar) – CTA = "peptrium.com". Namen nur angedeutet.
import sys; sys.path.insert(0, '../partner')
from gen import HEAD, LOGO, VIALS3
URL = '<div class="c" style="top:{t}px"><span class="cta">peptrium.com</span>{x}</div>'
S = {
 'TikTok-1-Teaser': HEAD + '<div class="floor"></div>' + LOGO + '''
<div class="c" style="top:120px"><span class="pill">BLACK WEEK VORBEI?</span>
<div style="font:800 40px/1 Sora;letter-spacing:-.04em;margin-top:18px">Nicht ganz.</div>
<div class="sm" style="margin-top:12px;font-size:13px">Ab Mittwoch kommt was Neues.<br>Jede 3. … du ahnst es schon.</div>
<div class="grad" style="font:800 96px/.9 Sora;letter-spacing:-.06em;margin-top:22px">2+?</div></div>
''' + URL.format(t=530, x='<div class="sm" style="margin-top:10px">Mi 2.12. · 0 Uhr</div>') + '</body></html>',
 'TikTok-2-Frueher-Zugang': HEAD + '<div class="floor"></div>' + LOGO + '''
<div class="c" style="top:118px"><span class="pill">FRÜHER ZUGANG · HEUTE 18 UHR</span>
<div class="grad" style="font:800 96px/.9 Sora;letter-spacing:-.06em;margin-top:18px">2+1</div>
<div style="font:700 21px Sora;margin-top:4px">auf alles.</div>
<div class="sm" style="margin-top:10px">Newsletter-Abonnenten schon heute ab 18 Uhr –<br>alle anderen erst ab Mittwoch.</div></div>
''' + VIALS3.format(t=372, t2=354, t3=346) + URL.format(t=540, x='<div class="sm" style="margin-top:8px">Newsletter unten auf der Seite</div>') + '</body></html>',
 'TikTok-3-Jetzt-live': HEAD + '<div class="floor"></div>' + LOGO + '''
<div class="c" style="top:118px;text-align:left"><div style="font:700 10px Inter;letter-spacing:.3em;color:#3BE8FF">CYBER WEEK · JETZT LIVE</div>
<div style="font:800 46px/.95 Sora;letter-spacing:-.04em;margin-top:12px">Jede 3.<br><span class="grad">ist gratis.</span></div>
<div class="sm" style="margin-top:10px">Peptide, Pens &amp; Zubehör – der günstigste<br>Artikel im Warenkorb geht aufs Haus.</div></div>
''' + VIALS3.format(t=336, t2=318, t3=310) + URL.format(t=520, x='<div class="sm" style="margin-top:8px">Nur bis So 6.12., 23:59</div>') + '</body></html>',
 'TikTok-4-Pens': HEAD + '<div class="floor"></div>' + LOGO + '''
<div class="c" style="top:118px"><span class="pill">AUCH DIE PENS</span>
<div style="font:800 40px/1 Sora;letter-spacing:-.04em;margin-top:16px">3 Pens,<br><span class="grad">einer gratis.</span></div>
<div class="sm" style="margin-top:10px">Fertig gemischt – kein Anmischen.</div></div>
<img class="v" src="pen-x.png" style="left:20px;top:330px;width:300px;transform:rotate(-10deg)">
<img class="v" src="pen-x.png" style="left:30px;top:374px;width:300px;transform:rotate(-10deg);opacity:.75">
<img class="v glow" src="pen-x.png" style="left:40px;top:418px;width:300px;transform:rotate(-10deg)"><div class="tag" style="left:236px;top:394px">GRATIS</div>
''' + URL.format(t=530, x='<div class="sm" style="margin-top:8px">Nur bis So 6.12.</div>') + '</body></html>',
 'TikTok-5-Nikolaus': HEAD.replace('#05070F}', '#05070F}.bg{background:radial-gradient(60% 34% at 50% 30%,rgba(255,59,92,.22),transparent 70%),radial-gradient(70% 40% at 50% 80%,rgba(59,232,255,.22),transparent 70%),#05070F!important}', 1) + '<div class="floor"></div>' + LOGO + '''
<div class="c" style="top:118px"><span class="pill" style="border-color:rgba(255,90,120,.55);color:#FFB3C1;background:rgba(255,59,92,.08)">🎅 NIKOLAUS · LETZTER TAG</span>
<div style="font:800 34px/1 Sora;letter-spacing:-.03em;margin-top:16px">Heute letzter Tag</div>
<div class="grad" style="font:800 92px/.9 Sora;letter-spacing:-.06em;margin-top:4px">2+1</div>
<div class="sm" style="margin-top:6px">auf alles · nur bis 23:59</div></div>
''' + VIALS3.format(t=372, t2=354, t3=346) + URL.format(t=540, x='') + '</body></html>',
}
for k, h in S.items(): open(k + '.html', 'w').write(h)
print('ok')
