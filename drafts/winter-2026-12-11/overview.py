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


EKR = {'Retatrutide 10 mg': 8.79, 'Retatrutide 20 mg': 11.29, 'GHK-Cu 50 mg': 3.05, 'GHK-Cu 100 mg': 6.02, 'MOTS-c 10 mg': 6.57, 'BPC-157': 6.02,
       'MT-2': 4.63, 'GLOW 70 mg': 16.66, 'Bac Water + Spritzen': 3.97, 'Gratisversand + Bac Water': 7.66, '5 € Gutschein': 5, '10 € Gutschein': 10}
VK = {'Retatrutide 10 mg': 79.90, 'Retatrutide 20 mg': 149.90, 'GHK-Cu 50 mg': 39.90, 'GHK-Cu 100 mg': 74.90, 'MOTS-c 10 mg': 34.90, 'BPC-157': 39.90,
      'MT-2': 29.90, 'GLOW 70 mg': 139.90, 'Bac Water + Spritzen': 19.80, 'Gratisversand + Bac Water': 14.80, '5 € Gutschein': 5, '10 € Gutschein': 10}
DOORS = [('Mo 14', 'Start · große Tür', 'Retatrutide 10 mg', 99), ('Di 15', 'kleine Tür', '10 € Gutschein', 99), ('Mi 16', '', 'MT-2', 99),
         ('Do 17', '', 'GHK-Cu 50 mg', 99), ('Fr 18', 'Last Call · kleine Tür', '10 € Gutschein', 99), ('Sa 19', '', 'MOTS-c 10 mg', 99),
         ('So 20', '✨ Goldene Tür (sehr groß)', 'Retatrutide 20 mg', 99), ('Mo 21', '', 'BPC-157', 99), ('Di 22', 'kleine Tür', '10 € Gutschein', 99),
         ('Mi 23', 'große Tür', 'Retatrutide 10 mg', 99), ('Do 24', '🎄 Heiligabend · größte Tür', 'GLOW 70 mg', 99)]


def eur(x): return f"{x:,.2f} €".replace(',', 'X').replace('.', ',').replace('X', '.')


doors = ('<tr><td class="m">Tag</td><td class="m">Geschenk</td><td class="m">ab Warenwert</td></tr>'
         + ''.join(f'<tr><td class="d">{d}{"<div class=m>"+n+"</div>" if n else ""}</td><td>{g}<div class="m">Wert {eur(VK[g])}</div></td>'
                   f'<td><b style="white-space:nowrap">{t} €</b><div class="m" style="white-space:nowrap">EK {eur(EKR[g])}*</div></td></tr>' for d, n, g, t in DOORS))

MAILS = [('So 13.12. · 10:00', 'Alle', 'Teaser: „Morgen öffnet sich die erste Tür 🎄“', 'm'),
         ('Mo 14.12. · 10:00', 'Alle außer den fälligen Kunden', 'Start: „Hinter Tür 14 steckt eine ganze Flasche 👀“', 'm'),
         ('Mo 14.12. · 10:00', '~41 fällige Kunden (bekommen nur diese)', 'Persönlich: ihr Produkt mit 1 Klick nachbestellen + Tür 14', 'm'),
         ('Di 15.12. · 18:00', 'Abonnenten ohne Bestellung (~95)', '„Dein 10-%-Code läuft bald ab“ – Codes werden bis 3.1. verlängert', 'm'),
         ('Fr 18.12. · 18:00', 'Alle', 'Last Call: „Bis So bestellen = vor Heiligabend da“', 'n'),
         ('So 20.12. · 10:00', 'Alle', '„Heute ist etwas anders …“ (Goldene Tür, ohne sie zu verraten)', 'n'),
         ('Do 24.12. · 09:00', 'Alle', 'Weihnachtsgruß + größte Tür', 'n'),
         ('Sa 26.12. · 11:00', 'Alle', 'Neujahrs-Treppe startet: bis zu −20 %', 'n'),
         ('Di 29.12. · 18:00', 'Einmal-Käufer', '„Deine 2. Bestellung“ + Treppe', 'n'),
         ('Do 31.12. · 10:00', 'Alle', 'Silvester: heute +5 % auf jede Stufe', 'n'),
         ('So 3.1. · 11:00', 'Nicht-Käufer seit 14.12.', 'Letzter Tag der Treppe', 'n'),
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
<title>Winterkalender Übersicht</title><meta name="claude:search" content="Übersichtsseite einer Winteraktion für einen Online-Shop: ein klickbarer Kalender mit 21 Türen zum Öffnen, Entwürfe für Startseite, Warenkorb, Mails und eine Partner-Challenge, dazu eine Freigabe-Checkliste. Dunkles Nachtblau mit Gold und Schnee."><meta name="claude:viewport-fit-sides" content="cover">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Sora:wght@700;800&display=swap" rel="stylesheet"><style>{CSS}{KAL_CSS}</style></head><body><div class="w">
<div class="ey">PEPTRIUM · WINTERAKTION 14.12. – 3.1. (Adventskalender + Neujahrs-Treppe)</div>
<h1>Winterkalender – alles auf einer Seite</h1>
<p class="lead">Alle Entwürfe zum Freigeben. Nichts davon ist live. Ganz unten kannst du abhaken, was passt.</p>

<div class="kp">
<div><b>🎄 Adventskalender 14.–24.12.</b><span>11 Türen der Reihe nach, in verschiedenen Formen (Stern, Kugel, Haus, Päckchen …). Je größer die Tür, desto größer das Geschenk – Heiligabend ist die größte. Öffnen → Rubbel-Los mit 6 Feldern (3 gleiche = Geschenk) + Bonusfeld für die Schneeflocke.</span></div>
<div><b>🎁 Flaschen + Gutscheine</b><span><b>Ab 99 € steckt hinter jeder Tür dein Geschenk</b> – eine Zahl für alles. 8 Türen mit ganzen Flaschen, 3 kleine Türen mit 10-€-Gutscheinen.</span></div>
<div><b>✨ Goldene Tür</b><span>An einem geheimen Tag: Retatrutide 20 mg (Wert 149,90 €) – auch ab 99 €. Grund, täglich reinzuschauen.</span></div>
<div><b>❄️ Schneeflocken sammeln</b><span>Jede geöffnete Tür = 1 Flocke. Januar-Guthaben aus den Dezember-Bestellungen: 10 %, mit 5 Flocken 20 %, mit 10 Flocken 25 %. Bringt die Leute jeden Tag zurück.</span></div>
<div><b>✉️ Spielen frei, Abholen mit E-Mail</b><span>Jeder Besucher kann Türen öffnen und rubbeln. Erst beim „Geschenk abholen“ kommt die E-Mail-Abfrage (eingeloggte Kunden nicht). Neue melden sich so zum Newsletter an – das Geschenk gilt sofort, auch vor dem Bestätigungsklick.</span></div>
<div><b>🎆 Danach: Neujahrs-Treppe 25.12.–3.1.</b><span>Kein Kalender mehr, sondern automatischer Rabatt nach Warenkorb: ab 150 € −10 %, ab 250 € −15 %, ab 400 € −20 %. Silvester (31.12.) je Stufe +5 %. Details unten in Abschnitt 4.</span></div>
<div><b>💰 Marge bleibt</b><span>Ein Tür-Geschenk kostet dich 3–17 € Einkauf. Beispiel 99-€-Bestellung: Ware ~12 € + Geschenk 3–9 € + 20 % Partner-Provision → dir bleiben rund 50 €. Das Januar-Guthaben (bis 25 %, max. 50 €) gilt erst für die NÄCHSTE Bestellung – es holt Kunden zurück, statt die jetzige Bestellung billiger zu machen.</span></div>
<div><b>🏆 Partner-Challenge</b><span>Ab 5 Bestellungen +5 %, je 2 weitere +1 %, max +10 %, rückwirkend.</span></div>
</div>
<div class="tl">
<div><b>So 13.12.</b>Teaser-Mail, Partner-Info</div><div><b>Mo 14.12.</b>Start, Tür 14</div><div><b>bis Fr 18.12.</b>sicher vor Heiligabend da</div>
<div><b>So 20.12.</b>Goldene Tür</div><div><b>24.12.</b>Heiligabend: GLOW, Kalender endet</div><div><b>25.12.–3.1.</b>Neujahrs-Treppe −10/15/20 %</div><div><b>31.12.</b>Silvester: +5 % je Stufe</div><div><b>4.1.</b>alles aus, Januar-Guthaben</div>
</div>

<section><div class="sec-h"><span class="n">1</span><h2>Der Kalender – zum Ausprobieren</h2></div>
<p class="hint">Tür 14 und 15 sind schon offen (= 2 Flocken). Tippe auf die leuchtende Tür 16 (Stern), rubbel die 6 Felder frei, bis 3 gleiche Geschenke da sind, dann das Bonusfeld. Erst bei „Geschenk abholen“ fragt er nach der E-Mail (beliebig, ist nur Demo). „Prototyp zurücksetzen“ ganz unten setzt alles zurück.</p>
<div id="kal" class="phone">{KAL_HTML}</div></section>

<section><div class="sec-h"><span class="n">2</span><h2>Shop im Winter-Look</h2></div>
<p class="hint">Bilder wischen →, im Bild scrollen ↓</p>
<div class="gal">{shot('startseite','Startseite','Banner + Hero mit „Tür 16 wartet“, Lieferfrist, Geschenkstufen')}{shot('warenkorb','Warenkorb','Fortschritt zur nächsten Gratis-Stufe, Tür-Geschenk, Januar-Guthaben')}{shot('konto','Kundenkonto → Winterkalender','alle Flocken, Stufe, Januar-Guthaben bisher, jede Tür mit Status')}{shot('danke','Danke-Seite + Bestellmail','Geschenk, Flocken-Stand, Guthaben bisher, morgen Tür 17')}</div>
<p class="hint">Dazu (ohne Bild): Schnee-Effekt, Hinweis in Produktkarten und Kaufbox, Zeile in der Kasse, „Du sparst“-Box auf der Danke-Seite und in der Bestellmail. Wer die Tür noch nicht geöffnet hat, sieht im Warenkorb „🎁 Tür noch zu – jetzt öffnen“.</p></section>

<section><div class="sec-h"><span class="n">3</span><h2>Die Türen</h2></div>
<div class="tw"><div style="overflow-x:auto"><table>{doors}</table><p class="hint">* EK = dein Einkaufspreis laut Umsatz &amp; Marge. Der Shop-Wert ist das, was der Kunde sieht. Bestellt jemand mit einem Pen (ab 264,90 €), ist er bei jeder Tür automatisch dabei – auch bei der Goldenen.</p></div>
<div><div class="ok" style="padding:14px 16px"><b>Regeln</b><div class="hint" style="font-size:13.5px;line-height:1.55">• Geschenk nur, wenn die Tür am selben Tag geöffnet und abgeholt (E-Mail) wurde – geht auch direkt im Warenkorb.<br>• Mindestwert = Warenwert nach Rabatten, ohne Versand und ohne Geschenke.<br>• 1 Tür-Geschenk pro Kunde und Tag, kommt automatisch in den Warenkorb.<br>• Es zählt der Bestelltag, nicht der Zahlungseingang (wichtig bei Vorkasse).<br>• Dazu wie immer: Gratisversand ab 150 €, Injektionskit ab 200 €, GHK-Cu ab 350 €, Retatrutide ab 500 €, plus 10 % Januar-Guthaben.<br>• Ist ein Geschenk-Produkt ausverkauft, gibt es ein gleichwertiges.<br>• Goldene Tür: sieht aus wie jede andere, niemand weiß vorher, wann.<br>• Spielen darf jeder; abholen nur mit Newsletter-E-Mail (auch unbestätigt am selben Tag), eingeloggte Kunden direkt. Geschenk nur bei Bestellung mit derselben E-Mail – mehrere Adressen bringen nichts, weil auch Lieferadresse/Telefon geprüft werden.<br>• Schneeflocken: jede geöffnete Tür = 1 Flocke (auch ohne Bestellung), gezählt pro E-Mail auf dem Server – Handywechsel oder Cookies löschen ändert nichts.<br>• Gutschein-Türen: 10 € ab 99 € Warenwert, automatisch abgezogen, nur am selben Tag, nicht mit anderen Codes.<br>• Nach dem Öffnen kommt ein Rubbel-Los: 6 Felder, darunter 3× das Geschenk des Tages. Kein Glücksspiel – jeder bekommt dasselbe Geschenk, das Rubbeln ist nur der Spaß. Die Schneeflocke gibt es erst nach dem Bonusfeld.</div></div><div class="ok" style="padding:14px 16px;margin-top:10px"><b>Januar-Guthaben – so ist es abgesichert</b><div class="hint" style="font-size:13.5px;line-height:1.55">• <b>Ein Code pro Kunde</b>, nicht pro Bestellung: Summe aller bezahlten Kalender-Bestellungen (14.–24.12.) × 10/20/25 %, als fester €-Betrag. Beispiel: 190 € im Dezember + 10 Flocken = 47,50 €.<br>• <b>Einmal nutzbar</b>, an die E-Mail gebunden (andere E-Mail = Fehlermeldung), gültig 4.–31.1.<br>• <b>Max. 50 €</b> pro Code, einlösbar ab 100 € Warenwert (von dir bestätigt).<br>• Nur Warenwert zählt (ohne Versand, Geschenke, Guthaben-Aufladung). Stornierte/erstattete Bestellungen zählen nicht, Testbestellungen nie.<br>• Flocken-Stufe = Stand am 24.12. um 23:59 (max. 11 Flocken möglich); Flocken ohne Bestellung bringen kein Guthaben (kostet dich nichts).<br>• <b>Wo finde ich ihn?</b> Ab 4.1. im Kundenkonto (Karte „Dein Januar-Guthaben“ mit Code, Betrag, Gültig bis, Kopier-Button), dazu Mail am 4.1. und Erinnerung am 25.1. Schon im Dezember zeigen Danke-Seite, Bestellmail und Konto: „Dein Januar-Guthaben bisher: X €“. Gäste bekommen ihn per Mail.<br>• Nicht mit Aufladungen oder Abo-Lieferungen per Guthaben kombinierbar; mit normalen Codes nicht kombinierbar (es gilt der bessere). Partner-Provision wird wie immer vom tatsächlich bezahlten Betrag berechnet.</div></div><div class="ok" style="padding:14px 16px;margin-top:10px"><b>🎆 Nach Heiligabend: Neujahrs-Treppe (25.12.–3.1.) – mein Vorschlag</b><div class="hint" style="font-size:13.5px;line-height:1.55">• Automatisch im Warenkorb, kein Code nötig: <b>ab 150 € −10 %, ab 250 € −15 %, ab 400 € −20 %</b>. Der Warenkorb zeigt „Noch 32 € bis −15 %“.<br>• Warum Treppe statt pauschal −20 %: Kleine Bestellungen bleiben voll bezahlt, große werden belohnt – der Durchschnittsbon (jetzt ~194 €) steigt Richtung 250 €. Pauschal −20 % hätte bei einer 100-€-Bestellung 20 € gekostet, ohne dass sie größer wird.<br>• Zwischen den Jahren haben die Leute Zeit und Weihnachtsgeld, Versand läuft ab Mo 28.12. wieder.<br>• <b>Silvester 31.12.:</b> nur heute +5 % je Stufe (15/20/25 %) – ein Grund, an dem Tag eine Mail zu schicken.<br>• Gilt auf alles (auch Pens), nicht mit anderen Codes kombinierbar, Partner-Codes zählen trotzdem für die Zuordnung (wie bei Black Week). Partner-Challenge läuft weiter bis 3.1.<br>• Januar-Guthaben und Schneeflocken gibt es nur für Kalender-Bestellungen 14.–24.12. – sonst doppelt rabattiert.<br>• Alternativ, falls du lieber Geschenke als Rabatt willst: „Neujahrs-Paket“ – ab 200 € eine Flasche nach Wahl gratis. Ich empfehle aber die Treppe, weil sie sich nach den Geschenken im Advent frisch anfühlt.</div></div></div></div></section>

<section><div class="sec-h"><span class="n">★</span><h2>Schritt für Schritt – so läuft es ab</h2></div><div class="kp"><div><b>1 · Neuer Besucher, noch kein Abonnent</b><span>Kommt auf /winterkalender/ (Banner, Startseite, Mail, Partner) → tippt die leuchtende Tür von heute → Tür geht auf → rubbelt die 6 Felder, bis 3 gleiche da sind → rubbelt das Bonusfeld → sieht sein Geschenk mit „Noch nicht reserviert“ → tippt „Geschenk abholen“ → gibt seine E-Mail ein (Newsletter-Häkchen-Text darunter) → „✓ Reserviert“. Im Hintergrund: Newsletter-Anmeldung mit Bestätigungsmail, Reservierung + Schneeflocke werden auf dem Server zu seiner E-Mail gespeichert. Er muss den Bestätigungslink NICHT sofort klicken – das Geschenk gilt heute trotzdem.</span></div><div><b>2 · Schon Abonnent oder eingeloggt</b><span>Eingeloggt UND Abonnent: „Geschenk abholen“ reserviert direkt, keine Eingabe. Eingeloggt, aber kein Abonnent: ein Knopf „Mit name@… anmelden & abholen“ (ein Tipp, E-Mail ist vorausgefüllt – wir dürfen niemanden ungefragt anmelden). Nicht eingeloggt, aber Abonnent: E-Mail eingeben → wird erkannt → sofort reserviert, keine neue Bestätigungsmail.</span></div><div><b>3 · Gerubbelt, aber noch nicht abgeholt – kommt später wieder</b><span>Am selben Tag: Tür steht offen, Los ist schon frei, der Knopf „Geschenk abholen“ wartet – nichts muss neu gerubbelt werden (auf demselben Gerät). Auf einem anderen Gerät: Tür ist noch zu, er rubbelt neu und bekommt dasselbe Geschenk. Am nächsten Tag: das Geschenk von gestern ist weg, es gibt die neue Tür. Die Schneeflocke zählt erst mit dem Abholen (sonst könnte man ohne E-Mail nichts speichern).</span></div><div><b>4 · Reserviert – und dann?</b><span>Im Warenkorb steht oben „🎁 Tür 16: MT-2 ist für dich reserviert“. Unter 99 €: „Noch 9,20 € bis zu deinem Geschenk“ + Vorschläge. Ab 99 € kommt das Geschenk automatisch als Zeile „MT-2 · Tür 16 · 0,00 €“ in den Warenkorb, fällt er wieder unter 99 €, verschwindet es (mit Hinweis). Gutschein-Türen: Zeile „Tür 15: −10 €“. Kommt er später am Tag zurück (gleiches Gerät oder eingeloggt), ist die Reservierung noch da.</span></div><div><b>5 · An der Kasse</b><span>Das Geschenk gilt für die E-Mail, mit der reserviert wurde. Gibt er an der Kasse eine andere E-Mail ein, erscheint: „Dein Tür-Geschenk ist für a@b.de reserviert – bitte diese E-Mail verwenden“ (sonst entfällt es). Vorkasse: es zählt der Bestelltag, nicht der Zahlungseingang. 1 Tür-Geschenk pro Person und Tag – geprüft über E-Mail UND Lieferadresse, eine zweite Bestellung am selben Tag bekommt keins mehr. Die normalen Geschenkstufen (Gratisversand 150 €, Kit 200 €, GHK-Cu 350 €, Reta 500 €) gibt es zusätzlich, berechnet ohne das Tür-Geschenk.</span></div><div><b>6 · Tür vergessen</b><span>Bestellt jemand ab 99 € ohne die Tür geöffnet zu haben, erscheint im Warenkorb UND an der Kasse „🎁 Heute ist Tür 16 noch zu – jetzt öffnen“. Ein Tipp öffnet das Los direkt dort (ohne Seitenwechsel), danach geht es mit dem Geschenk weiter zur Kasse. So verliert niemand sein Geschenk.</span></div><div><b>7 · Mitternacht</b><span>Türen wechseln um 0:00 Uhr deutscher Zeit. Wer um 23:58 das Geschenk im Warenkorb hat und erst um 0:03 bestellt, bekommt es trotzdem: Die Reservierung gilt bis 0:30 Uhr. Danach wird es aus dem Warenkorb genommen und die neue Tür angeboten.</span></div><div><b>8 · Nach der Bestellung</b><span>Danke-Seite + Bestellmail: „🎁 Tür 16 ist mit dabei: MT-2“, „❄ 3 Schneeflocken – Januar-Guthaben bisher: 19,80 €“ und „Morgen öffnet sich Tür 17“. Storno: das Geschenk geht mit zurück, die Bestellung zählt nicht fürs Guthaben. Ausverkauft (sollte nicht passieren): gleichwertige Flasche.</span></div><div><b>9 · Schneeflocken & Januar-Guthaben</b><span>1 Flocke pro abgeholter Tür (pro E-Mail, max. 11). Überall steht dabei, wofür sie sind: im Kalender (Klappbox „Wofür sind Schneeflocken?“ mit Tabelle + Beispiel), nach dem Rubbeln („6 Flocken = 20 % Januar-Guthaben · noch 4 bis 25 %“), auf der Danke-Seite, in der Bestellmail und im Kundenkonto unter „Winterkalender“ (Flocken, Guthaben bisher, alle Türen mit Status). Gäste ohne Konto sehen den Stand im Kalender, sobald sie ihre E-Mail eingeben. Stand 24.12. 23:59 entscheidet: 0–4 = 10 %, 5–9 = 20 %, 10–11 = 25 % auf die Summe der bezahlten Bestellungen 14.–24.12., max. 50 €. Am 4.1. kommt der Code per Mail und steht im Kundenkonto: einmal nutzbar, nur mit dieser E-Mail, ab 100 € Warenwert, gültig bis 31.1. Erinnerung am 25.1.</span></div><div><b>10 · Partner-Kunden & Pens</b><span>Kunden über Partner-Link oder -Code bekommen das Tür-Geschenk ganz normal, die Provision wird vom bezahlten Betrag berechnet (Geschenk = 0 €). Wer einen Pen kauft, ist automatisch über 99 €.</span></div><div><b>11 · Ab 25.12.</b><span>Der Kalender zeigt „Danke fürs Mitmachen – du hast X Schneeflocken“ + den Stand des Januar-Guthabens und leitet zur Neujahrs-Treppe (ab 150/250/400 € −10/15/20 %, Silvester +5 %).</span></div></div><div class="ok" style="padding:14px 16px;margin-top:10px"><b>💡 Bei der Prüfung noch dazugekommen</b><div class="hint" style="font-size:13.5px;line-height:1.55">• <b>Erinnerung am Abend:</b> Wer heute reserviert, aber noch nicht bestellt hat, bekommt um 19 Uhr eine kurze Mail „Dein MT-2 wartet nur noch bis Mitternacht“ (max. 1× pro Tag, nur an diese Leute). Das holt erfahrungsgemäß die meisten Bestellungen zurück – kostet nichts extra.<br>• <b>Eingeloggte Nicht-Abonnenten</b> brauchen einen Tipp zur Anmeldung (rechtlich nötig), aber keine Eingabe.<br>• <b>Tür vergessen</b> direkt im Warenkorb und an der Kasse öffnen – damit es keine enttäuschten Kunden gibt.<br>• <b>30 Minuten Kulanz nach Mitternacht</b>, damit niemand beim Bestellen sein Geschenk verliert.<br>• Die Schneeflocke zählt erst beim Abholen – so sind Flocken immer an eine E-Mail gebunden und können nicht verloren gehen.</div></div></section>
<section><div class="sec-h"><span class="n">4</span><h2>Mails</h2></div>
<table>{mails}</table>
<div class="gal">{shot('mail-1-teaser','Teaser · So 13.12.','an alle')}{shot('mail-2-start','Start · Mo 14.12.','an alle')}{shot('mail-3-nachkauf','Persönlicher Nachkauf · Mo 14.12.','statt der Start-Mail an fällige Kunden, mit echtem Vornamen + Produkt')}{shot('mail-4-code','Code läuft ab · Di 15.12.','an Abonnenten ohne Bestellung, mit ihrem echten Code')}</div>
<div class="ok" style="padding:14px 16px;margin-bottom:10px"><b>Was ich an den Mails verbessert habe</b><div class="hint" style="font-size:13.5px;line-height:1.55">• Jede Mail zeigt jetzt, was hinter den Türen steckt (ganze Flaschen Retatrutide, GHK-Cu, MOTS-c, BPC-157) – vorher wusste man nicht, warum man klicken soll.<br>• Start-Betreff „Hinter Tür 14 steckt eine ganze Flasche 👀“ statt nur „Tür 14 ist offen“: macht neugierig und zeigt den Wert.<br>• Die 41 fälligen Kunden bekommen am Montag NUR ihre persönliche Mail statt zwei Mails am selben Tag.<br>• Nachkauf-Mail: „mit 2× bist du schon bei 159,80 € → Gratisversand + Tür 14“ statt 3× – realistischer.<br>• Code-Mail: alle unbenutzten HALLO-Codes laufen bis 3.1. (Aktionsende), damit „gilt bis 3.1.“ für jeden stimmt; dazu Vertrauens-Zeile (2 Werktage, diskret, HPLC, Vorkasse/Krypto) für Erstkäufer.<br>• Teaser: Hinweis „Tür 14 geht um 0 Uhr auf“, Lieferfrist vor Heiligabend und der Schneeflocken-Bonus.<br>• Keine Mail verrät das Geschenk des Tages – das sieht man erst beim Öffnen auf der Seite.</div></div>
<p class="hint">Während der Aktion zusätzlich: Willkommens- und Warenkorb-Mails zeigen „Tür von heute“. Normale Nachkauf-/Rückgewinnungs-Mails pausieren 14.–20.12., damit niemand doppelt Post bekommt.</p></section>

<section><div class="sec-h"><span class="n">5</span><h2>Partner-Challenge</h2></div>
<div class="gal">{shot('partner-konto','Im Partnerkonto','Fortschritt live, rückwirkender Bonus')}{shot('partner-info','Info zum Weiterleiten','geht So 13.12. an alle Partner')}</div></section>

<section><div class="sec-h"><span class="n">6</span><h2>Aus Kundensicht geprüft</h2></div>
<div class="kp">
<div><b>„Lohnt sich das für mich?“</b><span>Vorher gab es Tage mit nur Bac Water – das lockt niemanden. Jetzt steht überall „bis zu Retatrutide 20 mg“, ohne die Tür von heute zu verraten.</span></div>
<div><b>„Wie viel muss ich bestellen?“</b><span>Eine Zahl für alles: ab 99 €. Schon 1× Retatrutide 10 + Bac Water + Spritzen (99,70 €) reicht. Der Warenkorb zeigt „Noch 9,20 € bis zum Tür-Geschenk“.</span></div>
<div><b>„Ich zahle per Vorkasse – zählt das?“</b><span>Ja, es zählt der Bestelltag. Steht in Warenkorb und Kasse.</span></div>
<div><b>„Ich habe die Tür vergessen“</b><span>Im Warenkorb erscheint „Tür noch zu – jetzt öffnen“. Niemand verliert sein Geschenk durch einen fehlenden Klick.</span></div>
<div><b>„Ich kaufe Pens“</b><span>Mit einem Pen (ab 264,90 €) ist man bei jeder Tür dabei, auch der Goldenen – das sagen wir Pen-Kunden auch so.</span></div>
<div><b>„Kommt es vor Weihnachten?“</b><span>Klare Frist überall: bis Fr 18.12. sicher, Sa/So mit Echtzeitüberweisung oder Krypto meistens noch.</span></div>
<div><b>„Morgen wieder?“</b><span>Danke-Seite und Bestellmail: „Morgen öffnet sich Tür 17“ – man darf jeden Tag wieder bestellen.</span></div>
<div><b>„Wo finde ich den Kalender?“</b><span>Kleiner Geschenk-Knopf „🎁 Tür 16“ auf jeder Seite, Banner oben, Startseite.</span></div>
</div></section>

<section><div class="sec-h"><span class="n">7</span><h2>Freigabe</h2></div>
<div class="ok">
<label><input type="checkbox">Adventskalender 14.–24.12. (Türen der Reihe nach, Größe = Geschenk) + Rubbel-Los<small>Spielen frei, Abholen mit E-Mail</small></label>
<label><input type="checkbox">Neujahrs-Treppe 25.12.–3.1.: ab 150/250/400 € −10/15/20 %, Silvester +5 %</label>
<label><input type="checkbox">Schneeflocken: 10 % / 5 Flocken 20 % / 10 Flocken 25 % Januar-Guthaben<small>einmalig, an die E-Mail gebunden, im Kundenkonto sichtbar – Regeln siehe Abschnitt 3</small></label>
<label><input type="checkbox">Kalender-Geschenke nur mit Newsletter-E-Mail (beim Abholen)</label>
<label><input type="checkbox">Türen wie in der Tabelle: alles ab 99 €, Gutscheine 10 €<small>Bitte prüfen: reicht dein Vorrat? Grob geschätzt 3–6 Geschenke pro Tag.</small></label>
<label><input type="checkbox">Goldene Tür: Retatrutide 20 mg am So 20.12., Heiligabend GLOW</label>
<label><input type="checkbox">10 % Januar-Guthaben für Dezember-Bestellungen</label>
<label><input type="checkbox">Partner-Challenge wie im Bild</label>
<label><input type="checkbox">Mails 1–4 so einplanen</label>
</div>
<p class="hint">Schreib mir einfach „alles passt“ oder was geändert werden soll. Danach baue ich alles in der Vorschau, du bekommst einen Testlink, Start Mo 14.12.</p></section>
</div><script>{KAL_JS}</script></body></html>'''
open('winter-uebersicht.html', 'w').write(page)
print(len(page) // 1024, 'KB')
