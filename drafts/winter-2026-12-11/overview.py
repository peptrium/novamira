# Eine Übersichtsseite mit allem (Plan, Kalender zum Ausprobieren, Shop, Mails, Partner) -> winter-uebersicht.html
import base64, io, html as H
from PIL import Image


def img(name):
    im = Image.open(f'entwurf-{name}.png').convert('RGB')
    b = io.BytesIO(); im.save(b, 'JPEG', quality=74, optimize=True)
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()


proto = open('tuer-spiel.html').read()
import re
_css = proto.split('<style>')[1].split('</style>')[0]
_body = proto.split('<body>')[1].split('<script>')[0]
_js = proto.split('<script>')[1].split('</script>')[0]


def scope(css, pre='#kal '):
    out, i, depth, inkf = [], 0, 0, False
    buf = ''
    for ch in css:
        if ch == '{':
            sel = buf.strip()
            if depth == 0:
                inkf = sel.startswith('@keyframes')
                if not sel.startswith('@'):
                    sel = ','.join(('#kal' if x.strip() in ('html', 'body', 'html,body', ':root') else pre + x.strip()) for x in sel.split(','))
            elif depth == 1 and not inkf:
                sel = ','.join(pre + x.strip() for x in sel.split(','))
            out.append(sel + '{'); buf = ''; depth += 1
        elif ch == '}':
            out.append(buf + '}'); buf = ''; depth -= 1
        else:
            buf += ch
    return ''.join(out)


KAL_CSS = scope(_css).replace('#kal canvas#fx', 'canvas#fx').replace('#kal #snow', '#snow')
KAL_HTML = _body
KAL_JS = '{' + _js + '}'



def shot(name, title, sub=''):
    return (f'<figure><div class="ph"><img loading="lazy" src="{img(name)}"></div><figcaption><b>{title}</b>{"<span>"+sub+"</span>" if sub else ""}</figcaption></figure>')


DOORS = [('13', 'Bac Water', 'ab 50 €'), ('14', 'Spritzen 10er', 'ab 50 €'), ('15', 'Pen Nadeln', 'ab 50 €'), ('16', 'Bac Water', 'ab 50 €'),
         ('17', 'Gratisversand', 'ohne Mindestwert'), ('18', 'Bac Water + Spritzen', 'ab 50 €'), ('19', 'Spritzen 10er', 'ab 50 €'), ('20', 'Bac Water', 'ab 50 €'),
         ('21', 'MOTS-c 10 mg', 'ab 150 €'), ('22', 'GHK-Cu 50 mg', 'ab 150 €'), ('23', 'MT-2', 'ab 150 €'), ('24 Heiligabend', 'Paket: Bac Water + Spritzen + MT-2', 'ab 100 €'),
         ('25', 'Weihnachts-Code −20 %', 'bis 26.12.'), ('26', '−20 % + Bac Water', 'letzter Tag'), ('27', 'Bac Water', 'ab 50 €'), ('28', 'Spritzen 10er', 'ab 50 €'),
         ('29', 'Gratisversand', 'ohne Mindestwert'), ('30', 'MT-2', 'ab 150 €'), ('31 Silvester', 'Neujahrs-Code −15 %', 'bis 3.1.'), ('1.1.', '−15 % + Pen Nadeln', 'ab 50 €'),
         ('2.1.', '−15 % + Bac Water', 'ab 50 €'), ('3.1.', 'Finale: GHK-Cu 50 mg (−15 % gilt weiter)', 'ab 150 €')]
doors = ''.join(f'<tr><td class="d">{d}</td><td>{g}</td><td class="m">{h}</td></tr>' for d, g, h in DOORS)

MAILS = [('Sa 12.12. · 18:00', 'Alle', 'Teaser: „Morgen öffnet sich Tür 13 🎄“', 'm'),
         ('So 13.12. · 10:00', 'Alle', 'Start: „Tür 13 ist offen – was steckt dahinter? 👀“', 'm'),
         ('So 13.12. · 18:00', '~41 fällige Kunden', 'Persönlich: ihr Produkt mit 1 Klick nachbestellen', 'm'),
         ('Di 15.12. · 18:00', 'Abonnenten ohne Bestellung (~95)', '„Dein 10-%-Code läuft am 31.12. ab“', 'm'),
         ('Fr 18.12. · 18:00', 'Alle', 'Last Call: „Bis So bestellen = vor Heiligabend da“', 'n'),
         ('Mo 21.12. · 18:00', 'Alle', '„Ab heute die großen Türen“', 'n'),
         ('Do 24.12. · 09:00', 'Alle', 'Weihnachtsgruß + Tür 24 + −20 %-Code', 'n'),
         ('Sa 26.12. · 11:00', 'Nicht-Käufer seit 24.', '„Heute letzter Tag −20 %“', 'n'),
         ('Di 29.12. · 18:00', 'Einmal-Käufer', '„Deine 2. Bestellung“ + Januar-Guthaben', 'n'),
         ('Do 31.12. · 11:00', 'Alle', 'Silvester: Neujahrs-Code −15 %', 'n'),
         ('So 3.1. · 11:00', 'Nicht-Käufer seit 31.', 'Finale: „Letzte Tür, Code endet heute“', 'n'),
         ('Mo 4.1. · 10:00', 'Dezember-Käufer', '„Dein Januar-Guthaben ist da“', 'n')]
mails = ''.join(f'<tr><td class="d">{w}</td><td>{t}<div class="m">{a}</div></td><td class="m">{"Entwurf unten ✓" if s=="m" else "2. Runde"}</td></tr>' for w, a, t, s in MAILS)

CSS = '''
:root{color-scheme:dark;--bg:#050A16;--card:#0D1A36;--line:#1A2C55;--mu:#9FB2D3;--gold:#F2D08A}
*{box-sizing:border-box}html,body{margin:0;background:var(--bg);color:#fff;font-family:Inter,system-ui,-apple-system,sans-serif;-webkit-font-smoothing:antialiased}
.w{max-width:980px;margin:0 auto;padding-block:22px 60px;padding-left:max(4vw,16px,env(safe-area-inset-left,0px));padding-right:max(4vw,16px,env(safe-area-inset-right,0px))}
h1{font:800 32px/1.08 Sora,Inter,sans-serif;letter-spacing:-.03em;margin:10px 0 0}
h2{font:800 22px/1.2 Sora,Inter,sans-serif;letter-spacing:-.02em;margin:0}
.ey{font:700 10.5px Inter;letter-spacing:.24em;color:var(--gold)}
.lead{color:#C9D6EE;font-size:15px;line-height:1.55;margin:10px 0 0}
section{margin-top:34px;padding-top:26px;border-top:1px solid var(--line)}
.sec-h{display:flex;gap:12px;align-items:baseline;margin-bottom:6px}.sec-h .n{font:800 13px Inter;color:#050A16;background:var(--gold);border-radius:999px;width:26px;height:26px;display:inline-flex;align-items:center;justify-content:center;flex:none}
.kp{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px;margin-top:16px}
.kp div{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:14px}
.kp b{display:block;font:800 15px Inter}.kp span{display:block;color:var(--mu);font-size:13px;line-height:1.45;margin-top:4px}
.gal{display:flex;gap:16px;overflow-x:auto;padding:14px 2px 10px;scroll-snap-type:x mandatory}
figure{margin:0;flex:0 0 300px;scroll-snap-align:start}
.ph{height:560px;overflow-y:auto;border-radius:20px;border:1px solid var(--line);background:#000}
.ph img{display:block;width:100%}
figcaption{margin-top:8px;font-size:13.5px}figcaption span{display:block;color:var(--mu);font-size:12.5px;margin-top:2px;line-height:1.4}
.phone{width:100%;max-width:420px;border:1px solid var(--line);border-radius:28px;margin:16px auto 0;display:block;background:radial-gradient(120% 60% at 70% 0%,#1C3566,#0B1630 45%,#050A16);overflow:hidden}
table{width:100%;border-collapse:collapse;margin-top:14px;font-size:14px}
td{padding:10px 8px;border-bottom:1px solid var(--line);vertical-align:top}
td.d{font-weight:800;white-space:nowrap;color:var(--gold);width:1%}td .m,.m{color:var(--mu);font-size:12.5px}
.tw{display:grid;grid-template-columns:1fr;gap:20px}@media(min-width:820px){.tw{grid-template-columns:1fr 1fr}}
.ok{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:6px 16px;margin-top:14px}
.ok label{display:flex;gap:12px;padding:12px 0;border-bottom:1px solid var(--line);font-size:14.5px;line-height:1.45;align-items:flex-start}
.ok label:last-child{border:0}.ok input{width:20px;height:20px;accent-color:#E7B85A;flex:none;margin-top:1px}
.ok small{display:block;color:var(--mu);font-size:12.5px}
.hint{font-size:12.5px;color:var(--mu);margin-top:6px}
.tl{display:flex;gap:6px;margin-top:16px;overflow-x:auto;padding-bottom:6px}
.tl div{flex:1 0 110px;border-radius:12px;padding:10px;font-size:12px;line-height:1.35;color:#C9D6EE;background:var(--card);border:1px solid var(--line)}
.tl b{display:block;color:#fff;font-size:12.5px;margin-bottom:3px}
'''

page = f'''<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Winterkalender Übersicht</title><meta name="claude:search" content="Übersichtsseite einer Winteraktion für einen Online-Shop: ein klickbarer Adventskalender mit 22 Türen zum Öffnen, Entwürfe für Startseite, Warenkorb, Mails und eine Partner-Challenge, dazu eine Freigabe-Checkliste. Dunkles Nachtblau mit Gold und Schnee."><meta name="claude:viewport-fit-sides" content="cover">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Sora:wght@700;800&display=swap" rel="stylesheet"><style>{CSS}{KAL_CSS}</style></head><body><div class="w">
<div class="ey">PEPTRIUM · WINTERAKTION 13.12. – 3.1.</div>
<h1>Winterkalender – alles auf einer Seite</h1>
<p class="lead">Alle Entwürfe zum Freigeben. Nichts davon ist live. Ganz unten kannst du abhaken, was passt.</p>

<div class="kp">
<div><b>🎄 22 Türen bis Neujahr</b><span>Jeden Tag eine Tür antippen → Geschenk wird aufgedeckt und für heute reserviert.</span></div>
<div><b>✨ Goldene Tür</b><span>An einem geheimen Tag steckt Retatrutide 10 mg dahinter (ab 150 €). Grund, täglich reinzuschauen.</span></div>
<div><b>🎁 Winter-Geschenke</b><span>150 € Versand · 200 € Injektionskit · <u>250 € MT-2 (neu)</u> · 350 € GHK-Cu · 500 € Reta 10 mg.</span></div>
<div><b>❄️ 10 % zurück für Januar</b><span>Jede Dezember-Bestellung bekommt einen Guthaben-Code, einlösbar 4.–31.1.</span></div>
<div><b>🎅 Code-Tage</b><span>25.–26.12. −20 % · 31.12.–3.1. −15 % (als Türen im Kalender).</span></div>
<div><b>🏆 Partner-Challenge</b><span>Ab 5 Bestellungen +5 %, je 2 weitere +1 %, max +10 %, rückwirkend.</span></div>
</div>
<div class="tl">
<div><b>Sa 12.12.</b>Teaser-Mail, Partner-Info</div><div><b>So 13.12.</b>Start, Tür 13</div><div><b>bis Fr 18.12.</b>sicher vor Heiligabend da</div>
<div><b>Mo 21.–23.</b>große Türen</div><div><b>24.12.</b>Heiligabend-Paket</div><div><b>25.–26.</b>−20 %</div><div><b>31.12.–3.1.</b>−15 % + Finale</div><div><b>4.1.</b>alles aus, Januar-Guthaben</div>
</div>

<section><div class="sec-h"><span class="n">1</span><h2>Der Kalender – zum Ausprobieren</h2></div>
<p class="hint">Tippe auf die leuchtende Tür 15. Zukünftige Türen sind gesperrt, vergangene aufgedeckt. „Prototyp zurücksetzen“ unten im Kalender schließt die Tür wieder.</p>
<div id="kal" class="phone">{KAL_HTML}</div></section>

<section><div class="sec-h"><span class="n">2</span><h2>Shop im Winter-Look</h2></div>
<p class="hint">Bilder wischen →, im Bild scrollen ↓</p>
<div class="gal">{shot('startseite','Startseite','Banner + Hero mit „Tür 15 wartet“, Lieferfrist, Geschenkstufen')}{shot('warenkorb','Warenkorb','Fortschritt zur nächsten Gratis-Stufe, Tür-Geschenk, Januar-Guthaben')}</div>
<p class="hint">Dazu (ohne Bild): Schnee-Effekt, Hinweis in Produktkarten und Kaufbox, Zeile in der Kasse, „Du sparst“-Box auf der Danke-Seite und in der Bestellmail. Wer die Tür noch nicht geöffnet hat, sieht im Warenkorb „🎁 Tür noch zu – jetzt öffnen“.</p></section>

<section><div class="sec-h"><span class="n">3</span><h2>Die Türen</h2></div>
<div class="tw"><table>{doors}</table>
<div><div class="ok" style="padding:14px 16px"><b>Regeln</b><div class="hint" style="font-size:13.5px;line-height:1.55">• Geschenk nur, wenn die Tür am selben Tag geöffnet wurde.<br>• 1 Tür-Geschenk pro Bestellung, kommt automatisch in den Warenkorb.<br>• Tür-Geschenk + Winter-Geschenke + Januar-Guthaben gelten zusammen.<br>• Code-Tage: −20 % / −15 % auf alles außer Guthaben-Aufladung, statt Mengenrabatt (der bessere gilt).<br>• Goldene Tür: wird erst am Tag selbst aufgedeckt.</div></div></div></div></section>

<section><div class="sec-h"><span class="n">4</span><h2>Mails</h2></div>
<table>{mails}</table>
<div class="gal">{shot('mail-1-teaser','Teaser · Sa 12.12.','an alle')}{shot('mail-2-start','Start · So 13.12.','an alle')}{shot('mail-3-nachkauf','Persönlicher Nachkauf · So 13.12.','an fällige Kunden, mit echtem Vornamen + Produkt')}{shot('mail-4-code','Code läuft ab · Di 15.12.','an Abonnenten ohne Bestellung, mit ihrem echten Code')}</div>
<p class="hint">Während der Aktion zusätzlich: Willkommens- und Warenkorb-Mails zeigen „Tür von heute“. Normale Nachkauf-/Rückgewinnungs-Mails pausieren 13.–20.12., damit niemand doppelt Post bekommt.</p></section>

<section><div class="sec-h"><span class="n">5</span><h2>Partner-Challenge</h2></div>
<div class="gal">{shot('partner-konto','Im Partnerkonto','Fortschritt live, rückwirkender Bonus')}{shot('partner-info','Info zum Weiterleiten','geht Sa 12.12. an alle Partner')}</div></section>

<section><div class="sec-h"><span class="n">6</span><h2>Freigabe</h2></div>
<div class="ok">
<label><input type="checkbox">Winterkalender 13.12.–3.1. mit Tür-Öffnen-Spiel<small>Geschenk nur mit geöffneter Tür</small></label>
<label><input type="checkbox">Goldene Tür (Retatrutide 10 mg ab 150 €)<small>Tag wird vorher nicht verraten – ich schlage So 20.12. vor</small></label>
<label><input type="checkbox">Neue Geschenkstufe ab 250 €: MT-2</label>
<label><input type="checkbox">10 % Januar-Guthaben für Dezember-Bestellungen</label>
<label><input type="checkbox">−20 % am 25.–26.12. und −15 % vom 31.12.–3.1.</label>
<label><input type="checkbox">Partner-Challenge wie im Bild</label>
<label><input type="checkbox">Mails 1–4 so einplanen</label>
</div>
<p class="hint">Schreib mir einfach „alles passt“ oder was geändert werden soll. Danach baue ich alles in der Vorschau, du bekommst einen Testlink, Start So 13.12.</p></section>
</div><script>{KAL_JS}</script></body></html>'''
open('winter-uebersicht.html', 'w').write(page)
print(len(page) // 1024, 'KB')
