# Winter bei Peptrium 2026 – Entwürfe (Shop, Kalender, Drawer, Mails, Partner-Challenge)
# python3 gen.py -> *.html ; node shot.js -> entwurf-*.png
import random
random.seed(7)

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Sora:wght@600;700;800&display=swap');
*{box-sizing:border-box}html,body{margin:0;width:390px;background:#050A16}
body{font-family:Inter,sans-serif;color:#fff;-webkit-font-smoothing:antialiased}
.w{position:relative;overflow:hidden;width:390px}
.night{background:radial-gradient(120% 70% at 70% 0%,#1C3566 0%,#0B1630 45%,#050A16 100%)}
.ice{background:linear-gradient(100deg,#FFFFFF 0%,#DDEBFF 35%,#9CC3FF 65%,#E9F2FF 100%);-webkit-background-clip:text;background-clip:text;color:transparent}
.gold{color:#F2D08A}
.snow{position:absolute;inset:0;pointer-events:none;z-index:3}
.snow i{position:absolute;border-radius:50%;background:#fff}
.hd{display:flex;justify-content:space-between;align-items:center;padding:18px 20px;position:relative;z-index:5}
.hd .lg{display:flex;align-items:center;gap:9px}.hd img{width:26px}.hd b{font:800 11px Inter;letter-spacing:.3em}
.hd span{font:700 9.5px/1 Inter;letter-spacing:.28em;color:#B9CCEE}
.pill{display:inline-flex;align-items:center;gap:8px;border:1px solid rgba(242,208,138,.55);border-radius:999px;padding:8px 13px;font:700 10px/1 Inter;letter-spacing:.26em;color:#F2D08A;background:rgba(242,208,138,.08)}
.h1{font:800 44px/1 Sora;letter-spacing:-.045em}
.p{font:400 15px/1.55 Inter;color:#C9D6EE}
.btn{display:block;text-align:center;background:#fff;color:#050A16;font:800 16px/1 Inter;padding:18px;border-radius:999px;text-decoration:none}
.btn.g{background:linear-gradient(90deg,#F7DE9E,#E7B85A);}
.btn.o{background:transparent;color:#fff;border:1px solid rgba(255,255,255,.35)}
.card{background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.12);border-radius:20px}
.ey{font:700 10.5px/1 Inter;letter-spacing:.26em;color:#9CC3FF}
.v{position:absolute;filter:drop-shadow(0 18px 22px rgba(0,0,0,.6))}
.tile{background:#06070A;border-radius:14px;overflow:hidden;display:flex;align-items:center;justify-content:center}
.tile img{width:100%;height:100%;object-fit:cover}
.lt{background:#F3F6FB;color:#0B1630}.lt .p{color:#46546E}
.muted{color:#8FA3C7}
"""


def snow(n=70, h=900, top=0):
    s = ''
    for _ in range(n):
        r = random.choice([1.5, 2, 2, 2.5, 3, 4])
        s += f'<i style="left:{random.randint(0,388)}px;top:{random.randint(top,h)}px;width:{r}px;height:{r}px;opacity:{random.uniform(.25,.9):.2f};{"filter:blur(1px);" if r>3 else ""}"></i>'
    return f'<div class="snow">{s}</div>'


def page(name, body, extra=''):
    open(name + '.html', 'w').write(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{extra}</style></head><body>{body}</body></html>')


def hd(r='WINTER'):
    return f'<div class="hd"><div class="lg"><img src="img/logo.png"><b>PEPTRIUM</b></div><span>{r}</span></div>'


DOORS = [  # Label, Geschenk, Bild, ab, Besonderheit
    ('14', 'Retatrutide 10 mg', 'reta.png', 150, 'Start'), ('15', 'GHK-Cu 50 mg', 'ghk.png', 100, ''), ('16', 'MT-2', 'mt2.png', 80, ''),
    ('17', 'MOTS-c 10 mg', 'mots.png', 100, ''), ('18', 'BPC-157', 'bpc.png', 100, ''), ('19', 'GHK-Cu 50 mg', 'ghk.png', 100, ''),
    ('20', 'Retatrutide 20 mg', 'reta.png', 250, 'gold'), ('21', 'GHK-Cu 100 mg', 'ghk.png', 150, ''), ('22', 'MT-2', 'mt2.png', 80, ''),
    ('23', 'MOTS-c 10 mg', 'mots.png', 100, ''), ('24', 'Retatrutide 10 mg', 'reta.png', 150, 'Heiligabend'), ('25', 'GHK-Cu 50 mg', 'ghk.png', 100, ''),
    ('26', 'BPC-157', 'bpc.png', 100, ''), ('27', 'MT-2', 'mt2.png', 80, ''), ('28', 'MOTS-c 10 mg', 'mots.png', 100, ''),
    ('29', 'GHK-Cu 50 mg', 'ghk.png', 100, ''), ('30', 'GHK-Cu 100 mg', 'ghk.png', 150, ''), ('31', 'GLOW 70 mg', 'glow.png', 250, 'Silvester'),
    ('1.1.', 'GHK-Cu 50 mg', 'ghk.png', 100, 'Neujahr'), ('2.1.', 'BPC-157', 'bpc.png', 100, ''), ('3.1.', 'Retatrutide 10 mg', 'reta.png', 150, 'Finale'),
]
TIERS = [(150, 'Gratisversand'), (200, 'Injektionskit'), (350, 'GHK-Cu'), (500, 'Reta 10 mg')]

# ---------------------------------------------------------------- Startseite (Handy)
topbar = ('<div style="background:linear-gradient(90deg,#0E2350,#1C3566,#0E2350);padding:10px 14px;text-align:center;font:600 12px/1.35 Inter;color:#fff;position:relative;z-index:6">'
          '🎄 <b>Tür 16 wartet:</b> Was steckt dahinter? <u>Jetzt öffnen</u> · <span class="gold">07:42:18</span></div>')
hero = (f'<div class="w night" style="height:690px">{snow(80,690)}{hd("WINTERKALENDER")}'
        '<div style="position:relative;z-index:5;padding:6px 22px 0"><div class="pill">14. – 24.12.</div>'
        '<div class="h1" style="margin-top:16px">Jeden Tag<br>eine Tür.<br><span class="ice">Jeden Tag<br>gratis dazu.</span></div>'
        '<div class="p" style="margin-top:14px;max-width:215px">Hinter jeder Tür eine ganze Flasche gratis – bis zu Retatrutide.</div></div>'
        '<img class="v" src="img/reta.png" style="right:50px;top:318px;height:190px;transform:rotate(6deg)">'
        '<img class="v" src="img/ghk.png" style="right:-10px;top:345px;height:165px;transform:rotate(14deg);opacity:.9">'
        # door card
        '<div style="position:absolute;left:18px;right:18px;bottom:96px;z-index:6;display:flex;gap:12px;align-items:center;padding:12px;background:rgba(8,16,36,.78);border:1px solid rgba(242,208,138,.5);border-radius:18px;backdrop-filter:blur(8px);box-shadow:0 0 34px rgba(242,208,138,.18)">'
        '<div style="width:56px;height:56px;border-radius:12px;background:linear-gradient(135deg,#F7DE9E,#C99A3D);display:flex;flex-direction:column;align-items:center;justify-content:center;color:#2A1C05"><small style="font:800 8px Inter;letter-spacing:.2em">TÜR</small><b style="font:800 24px/1 Sora">15</b></div>'
        '<div style="flex:1"><div style="font:700 10px Inter;letter-spacing:.2em;color:#F2D08A">TÜR 15 · NOCH ZU</div><div style="font:800 17px/1.2 Inter;margin-top:4px">Was steckt dahinter?</div><div style="font:500 12px Inter;color:#9FB2D3;margin-top:3px">Tippen zum Öffnen · nur heute</div></div>'
        '<div style="width:58px;height:44px;border-radius:10px;background:#0B1630;border:1px dashed rgba(242,208,138,.6);display:flex;align-items:center;justify-content:center;font:800 20px Sora;color:#F2D08A">?</div></div>'
        '<div style="position:absolute;left:18px;right:18px;bottom:22px;z-index:6;display:flex;gap:10px"><a class="btn g" style="flex:1.3;padding:17px 10px">Tür öffnen 🎁</a><a class="btn o" style="flex:1;padding:16px 10px">Shop</a></div></div>')
deadline = ('<div style="background:#0B1630;padding:16px 20px;display:flex;gap:12px;align-items:center;border-top:1px solid rgba(255,255,255,.08)">'
            '<div style="font-size:26px">🎁</div><div><div style="font:800 14.5px Inter">Vor Heiligabend da</div><div style="font:500 12.5px/1.45 Inter;color:#9FB2D3">Bis <b style="color:#fff">Fr 18.12.</b> bestellen – mit Echtzeitüberweisung oder Krypto sogar bis So 20.12.</div></div></div>')


def ladder(cur=187, dark=True):
    n = len(TIERS)
    # Fortschritt stückweise: Stufe i liegt mittig in ihrem Fünftel
    pos = [(i + .5) / n * 100 for i in range(n)]
    pct = 0
    prev_t, prev_x = 0, 0
    for (t, _), x in zip(TIERS, pos):
        if cur >= t:
            pct = x
        else:
            pct = prev_x + (x - prev_x) * max(0, cur - prev_t) / (t - prev_t)
            break
        prev_t, prev_x = t, x
    dots = ''
    for (t, nm), x in zip(TIERS, pos):
        ok = cur >= t
        dots += (f'<div style="position:absolute;left:{x}%;top:-7px;transform:translateX(-50%)">'
                 f'<div style="width:20px;height:20px;border-radius:50%;background:{"#F2D08A" if ok else ("#13244A" if dark else "#fff")};border:2px solid {"#F2D08A" if ok else ("#38507E" if dark else "#B8C4D8")};color:#2A1C05;font:800 11px/16px Inter;text-align:center">{"✓" if ok else ""}</div></div>')
    labels = ''.join(f'<div style="flex:1;text-align:center;font:600 10.5px/1.25 Inter;color:{"#F2D08A" if cur>=t else ("#8FA3C7" if dark else "#6B7A93")}"><b style="display:block;font:800 12px Inter;color:{"#fff" if dark else "#0B1630"}">{t} €</b>{nm}</div>' for t, nm in TIERS)
    return (f'<div style="position:relative;height:6px;border-radius:3px;background:{"#1A2C55" if dark else "#DCE4F0"};margin:14px 0 22px">'
            f'<div style="width:{pct}%;height:100%;border-radius:3px;background:linear-gradient(90deg,#9CC3FF,#F2D08A)"></div>{dots}</div>'
            f'<div style="display:flex;gap:2px">{labels}</div>')


tiers_sec = ('<div class="lt" style="padding:28px 20px">'
             '<div class="ey" style="color:#3A63B8">WINTER-GESCHENKE</div><div style="font:800 26px/1.15 Sora;letter-spacing:-.03em;margin-top:8px">Je mehr im Paket,<br>desto mehr gratis.</div>'
             '<div class="p" style="margin-top:8px;font-size:14px">Zusätzlich zur Tür von heute – alles kommt automatisch in den Warenkorb.</div>'
             + ladder(0, False) +
             '<div style="margin-top:22px;padding:14px 16px;border-radius:16px;background:#0B1630;color:#fff;display:flex;gap:12px;align-items:center">'
             '<div style="font-size:24px">❄️</div><div><div style="font:800 14.5px Inter">Bis zu 25 % zurück für Januar</div><div style="font:500 12.5px/1.45 Inter;color:#9FB2D3">Jede Dezember-Bestellung bringt dir einen Guthaben-Code über 10 % deines Einkaufs – einlösbar 4.–31. Januar.</div></div></div></div>')


def pcard(img, name, price, badge='❄️ Tür + Geschenke'):
    return (f'<div style="flex:1;background:#fff;border-radius:18px;overflow:hidden;color:#0B1630">'
            f'<div style="height:150px;background:radial-gradient(circle at 50% 35%,#24407A,#0B1630);position:relative;display:flex;justify-content:center;align-items:flex-end">'
            f'<img src="img/{img}" style="height:136px;filter:drop-shadow(0 10px 12px rgba(0,0,0,.5))"><div style="position:absolute;left:8px;top:8px;background:rgba(255,255,255,.92);color:#0B1630;border-radius:999px;padding:5px 8px;font:700 10px Inter">{badge}</div></div>'
            f'<div style="padding:11px 12px 13px"><div style="font:700 14px Inter">{name}</div><div style="font:800 15px Inter;margin-top:4px">{price}</div>'
            f'<div style="margin-top:9px;background:#0B1630;color:#fff;border-radius:999px;text-align:center;padding:10px;font:700 12.5px Inter">In den Warenkorb</div></div></div>')


prods = ('<div class="lt" style="padding:0 16px 28px"><div class="ey" style="color:#3A63B8;padding:0 4px">BESTSELLER</div><div style="display:flex;gap:10px;margin-top:12px">'
         + pcard('reta.png', 'Retatrutide', 'ab 79,90 €') + pcard('ghk.png', 'GHK-Cu', 'ab 39,90 €') + '</div></div>')
page('startseite', topbar + hero + deadline + tiers_sec + prods)

# ---------------------------------------------------------------- Kalenderseite /adventskalender
TODAY = 2  # Index -> Tür 16


def door(i):
    day, gift, img, ab, x = DOORS[i]
    if i < TODAY:
        return (f'<div style="height:104px;border-radius:16px;background:#0E1B38;border:1px solid rgba(255,255,255,.08);padding:8px;position:relative;opacity:.55;text-align:center">'
                f'<div style="font:700 9px Inter;color:#8FA3C7;text-align:right">geöffnet</div><img src="img/{img}" style="height:42px"><div style="font:700 10.5px/1.2 Inter;color:#C9D6EE;margin-top:3px">{gift}</div></div>')
    if i == TODAY:
        return (f'<div style="height:104px;border-radius:16px;background:linear-gradient(160deg,#16305F,#0C1A38);border:1.5px solid #F2D08A;box-shadow:0 0 30px rgba(242,208,138,.45);position:relative;overflow:hidden">'
                f'<div style="position:absolute;inset:7px;border:1px dashed rgba(255,255,255,.18);border-radius:11px"></div>'
                f'<div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center"><div style="font:800 30px/1 Sora">{day}</div>'
                f'<div style="font:800 9.5px Inter;letter-spacing:.12em;color:#F2D08A;margin-top:6px">HEUTE · TIPPEN</div></div></div>')
    lab = x if x and x != 'gold' else '❄'
    return (f'<div style="height:104px;border-radius:16px;background:linear-gradient(160deg,#16305F,#0C1A38);border:1px solid rgba(156,195,255,.25);position:relative;overflow:hidden">'
            f'<div style="position:absolute;inset:7px;border:1px dashed rgba(255,255,255,.18);border-radius:11px"></div>'
            f'<div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center"><div style="font:800 30px/1 Sora">{day}</div>'
            f'<div style="font:600 10px Inter;color:#9FB2D3;margin-top:6px">{lab}</div></div></div>')


def flakes(n=2):
    dots = ''.join(f'<span style="display:inline-block;width:26px;height:26px;border-radius:50%;margin-left:5px;text-align:center;font:15px/26px Inter;{"background:radial-gradient(circle,#E9F2FF,#9CC3FF);color:#0B1630" if k<n else "background:#13244A;border:1px solid #2A4270;color:#4A6390"}">❄</span>' for k in range(5))
    return (f'<div style="position:relative;z-index:5;margin:16px 16px 0;padding:13px 14px;border-radius:16px;background:rgba(8,16,36,.78);border:1px solid rgba(156,195,255,.25);display:flex;align-items:center;justify-content:space-between;gap:8px">'
            f'<div><div style="font:800 13.5px Inter">❄ {n} von 5 Schneeflocken</div><div style="font:500 11.5px/1.4 Inter;color:#9FB2D3;margin-top:2px">5 = 20 % · 10 = 25 % Januar-Guthaben</div></div><div style="flex:none">{dots}</div></div>')


grid = ''.join(door(i) for i in range(len(DOORS)))
kal = (f'<div class="w night" style="padding-bottom:26px">{snow(90,1150)}{hd("WINTERKALENDER")}'
       '<div style="position:relative;z-index:5;padding:4px 20px 0;text-align:center"><div class="pill">TÄGLICH NEU · 14.12. – 3.1.</div>'
       '<div style="font:800 36px/1.05 Sora;letter-spacing:-.04em;margin-top:14px">Dein Peptrium<br><span class="ice">Winterkalender</span></div>'
       '<div class="p" style="margin-top:10px;font-size:14px">Tür antippen, Feld frei rubbeln – bestellst du am selben Tag ab dem Mindestwert, liegt die Flasche automatisch mit im Paket.</div></div>' + flakes(2) +
       f'<div style="position:relative;z-index:5;display:grid;grid-template-columns:1fr 1fr 1fr;gap:9px;padding:22px 16px 0">{grid}</div>'
       '<div style="position:relative;z-index:5;padding:20px 16px 0"><a class="btn g">Tür 16 öffnen 🎁</a>'
       '<div style="text-align:center;font:500 12px Inter;color:#8FA3C7;margin-top:10px">Kein Code nötig · gilt bis 23:59 · 1 Geschenk pro Bestellung</div></div></div>'
       '<div class="lt" style="padding:26px 20px">'
       '<div class="ey" style="color:#3A63B8">DAZU: WINTER-GESCHENKE</div><div style="font:800 22px/1.2 Sora;letter-spacing:-.02em;margin-top:8px">Bis zu 3 Gratis-Produkte obendrauf</div>'
       + ladder(0, False) +
       '<div style="margin-top:24px" class="ey"><span style="color:#3A63B8">SO KOMMT ES VOR WEIHNACHTEN AN</span></div>'
       '<div style="margin-top:12px;border-left:2px solid #C9D6EA;padding-left:16px">'
       + ''.join(f'<div style="position:relative;padding:0 0 14px"><div style="position:absolute;left:-23px;top:3px;width:12px;height:12px;border-radius:50%;background:{c}"></div><div style="font:800 14px Inter">{a}</div><div style="font:500 12.5px/1.45 Inter;color:#5D6C88">{b}</div></div>'
                 for a, b, c in [('Bis Fr 18.12. bestellen', 'Sicher vor Heiligabend da – Versand in 2 Werktagen.', '#2FA36B'),
                                 ('Sa 19. – So 20.12.', 'Mit Echtzeitüberweisung oder Krypto bezahlen, dann schaffen wir es meistens noch.', '#E7B85A'),
                                 ('Ab Mo 21.12.', 'Türen laufen weiter bis 3.1. – Lieferung dann nach den Feiertagen.', '#9AA7BD')]) +
       '</div><div style="margin-top:8px;padding:14px 16px;border-radius:16px;background:#0B1630;color:#fff;display:flex;gap:12px;align-items:center">'
       '<div style="font-size:24px">❄️</div><div><div style="font:800 14.5px Inter">Bis zu 25 % zurück für Januar</div><div style="font:500 12.5px/1.45 Inter;color:#9FB2D3">Zu deinen Dezember-Bestellungen ein Guthaben-Code über 10 % – mit 5 Schneeflocken 20 %, mit 10 sogar 25 %. Einlösbar 4.–31. Januar, auch in deinem Kundenkonto.</div></div></div></div>')
page('kalender', kal)

# ---------------------------------------------------------------- Warenkorb (Drawer)
drawer = ('<div class="w" style="background:#fff;color:#0B1630;padding-bottom:20px">'
          '<div style="display:flex;justify-content:space-between;align-items:center;padding:18px 18px 12px;border-bottom:1px solid #E6EBF3"><b style="font:800 18px Inter">Warenkorb (3)</b><span style="font-size:20px;color:#6B7A93">✕</span></div>'
          '<div style="margin:14px 14px 0;padding:14px 16px;border-radius:16px;background:radial-gradient(120% 120% at 80% 0%,#1C3566,#0B1630);color:#fff;position:relative;overflow:hidden">'
          + snow(18, 160) +
          '<div style="position:relative;z-index:4"><div style="font:700 10px Inter;letter-spacing:.2em;color:#F2D08A">WINTER-GESCHENKE</div>'
          '<div style="font:800 16px/1.3 Inter;margin-top:6px">Noch 30,30 € bis <span class="gold">Injektionskit gratis</span></div>'
          + ladder(169.7, True).replace('color:#fff', 'color:#fff') + '</div></div>'
          + ''.join(f'<div style="display:flex;gap:12px;align-items:center;padding:14px 18px;border-bottom:1px solid #EEF2F7"><div class="tile" style="width:62px;height:62px;{"background:#0B1630" if dk else ""}"><img src="img/{i}" style="{"object-fit:contain;height:56px" if dk else ""}"></div>'
                    f'<div style="flex:1"><div style="font:700 14px Inter">{n}</div><div style="font:500 12px Inter;color:{c}">{s}</div></div><div style="font:800 14px Inter;text-align:right">{p}</div></div>'
                    for i, n, s, p, c, dk in [('reta.png', 'Retatrutide 10 mg', '2× · Menge −/+', '159,80 €', '#6B7A93', 1),
                                              ('bac.png', 'Bac Water', '1×', '9,90 €', '#6B7A93', 0),
                                              ('ghk.png', 'GHK-Cu 50 mg', '🎄 Tür 17 · Geschenk ab 99 €', '<s style="color:#9AA7BD;font-weight:500">39,90 €</s><br>0,00 €', '#B07A12', 1)]) +
          '<div style="margin:14px 18px 0;padding:12px 14px;border-radius:14px;background:#F3F6FB;display:flex;gap:10px;align-items:center;font:500 12.5px/1.4 Inter;color:#46546E"><span style="font-size:20px">❄️</span><span><b style="color:#0B1630">16,97 € Januar-Guthaben</b> bekommst du für diese Bestellung (10 %).</span></div>'
          '<div style="display:flex;justify-content:space-between;padding:16px 18px 6px;font:600 14px Inter"><span>Zwischensumme</span><span>169,70 €</span></div>'
          '<div style="display:flex;justify-content:space-between;padding:0 18px 14px;font:600 13px Inter;color:#2FA36B"><span>Du bekommst gratis</span><span>39,90 €</span></div>'
          '<div style="padding:0 18px"><div style="background:#0B1630;color:#fff;text-align:center;border-radius:999px;padding:18px;font:800 16px Inter">🔒 Zur Kasse</div>'
          '<div style="text-align:center;font:500 11.5px Inter;color:#6B7A93;margin-top:10px">✓ Gratisversand ✓ Vor Heiligabend da bei Bestellung bis Fr 18.12.</div></div></div>')
page('warenkorb', drawer)

# ---------------------------------------------------------------- Mails
MAIL_FOOT = ('<div style="padding:26px 22px 30px;text-align:center;background:#050A16;border-top:1px solid #142347"><img src="img/logo.png" style="width:40px">'
             '<div style="font:800 11px Inter;letter-spacing:.32em;margin-top:8px">PEPTRIUM</div><div style="font:400 11px/1.6 Inter;color:#5E6E90;margin-top:10px">'
             'Alle Produkte ausschließlich für Laborforschungszwecke.<br>Impressum · Abmelden</div></div>')


def mail(name, subj, pre, body):
    head = (f'<div style="background:#E9EDF3;color:#0B1630;padding:10px 14px;font:500 11.5px/1.4 Inter;border-bottom:1px solid #CDD5E2">'
            f'<b>Betreff:</b> {subj}<br><span style="color:#6B7A93"><b>Vorschau:</b> {pre}</span></div>')
    page(name, head + '<div class="w" style="background:#050A16">' + body + MAIL_FOOT + '</div>')


def doorrow(d=14, g='Bac Water', img='bac.png', ab=50):
    return (f'<div style="margin:0 20px;display:flex;gap:12px;align-items:center;padding:12px;border-radius:16px;border:1px solid rgba(242,208,138,.5);background:#0D1A36">'
            f'<div style="width:52px;height:52px;border-radius:12px;background:linear-gradient(135deg,#F7DE9E,#C99A3D);display:flex;flex-direction:column;align-items:center;justify-content:center;color:#2A1C05"><small style="font:800 8px Inter;letter-spacing:.2em">TÜR</small><b style="font:800 22px/1 Sora">{d}</b></div>'
            f'<div style="flex:1"><div style="font:700 9.5px Inter;letter-spacing:.2em;color:#F2D08A">TÜR {d} · NOCH ZU</div><div style="font:800 16px Inter;margin-top:4px">Was steckt dahinter?</div><div style="font:500 12px Inter;color:#9FB2D3">Öffnen &amp; Geschenk sichern · nur heute</div></div>'
            f'<div style="width:60px;height:46px;border-radius:10px;background:#0B1630;border:1px dashed rgba(242,208,138,.6);display:flex;align-items:center;justify-content:center;font:800 20px Sora;color:#F2D08A">?</div></div>')


def tiers_mail():
    rows = ''.join(f'<div style="display:flex;justify-content:space-between;padding:11px 0;border-bottom:1px solid #1A2C55;font:600 14px Inter"><span style="color:#C9D6EE">ab <b style="color:#fff">{t} €</b></span><span>{n} <span class="gold">gratis</span></span></div>' for t, n in TIERS)
    return f'<div style="padding:24px 22px 0"><div class="ey">OBENDRAUF: WINTER-GESCHENKE</div><div style="margin-top:8px;border-top:1px solid #1A2C55">{rows}</div></div>'


def strip(title='WAS HINTER DEN TÜREN STECKT', sub='Ganze Flaschen gratis zu deiner Bestellung – ab 99 € Warenwert. Dazu ein paar 10-€-Gutscheine.'):
    items = [('reta.png', 'Retatrutide', '10 &amp; 20 mg'), ('ghk.png', 'GHK-Cu', '50 &amp; 100 mg'), ('mots.png', 'MOTS-c', '10 mg'), ('bpc.png', 'BPC-157', '10 mg')]
    cards = ''.join(f'<div style="flex:1;border-radius:14px;background:#0D1A36;border:1px solid #1A2C55;overflow:hidden;text-align:center"><div style="height:96px;display:flex;justify-content:center;align-items:flex-end;background:radial-gradient(circle at 50% 30%,#24407A,#0D1A36)"><img src="img/{i}" style="height:88px"></div><div style="padding:8px 4px 10px"><div style="font:700 12px Inter">{n}</div><div style="font:500 10.5px Inter;color:#9FB2D3">{m}</div></div></div>' for i, n, m in items)
    return (f'<div style="padding:24px 22px 0"><div class="ey">{title}</div><div style="font:500 13.5px/1.5 Inter;color:#C9D6EE;margin-top:8px">{sub}</div>'
            f'<div style="display:flex;gap:8px;margin-top:12px">{cards}</div>'
            '<div style="margin-top:10px;padding:12px 14px;border-radius:14px;border:1px solid rgba(242,208,138,.55);background:linear-gradient(90deg,rgba(242,208,138,.14),rgba(242,208,138,.03));font:600 13px/1.45 Inter;color:#F2D08A">✨ Und eine Tür ist golden. Welche? Verraten wir nicht.</div></div>')


def trust():
    it = [('🚚', 'In 2 Werktagen da'), ('📦', 'Diskret verpackt'), ('🔬', 'HPLC-geprüft'), ('💳', 'Vorkasse oder Krypto')]
    return ('<div style="padding:22px 22px 0;display:grid;grid-template-columns:1fr 1fr;gap:8px">'
            + ''.join(f'<div style="padding:11px 12px;border-radius:12px;background:#0D1A36;border:1px solid #1A2C55;font:600 12.5px Inter;color:#C9D6EE">{e}&nbsp; {t}</div>' for e, t in it) + '</div>')


def jan():
    return ('<div style="margin:22px 20px 0;padding:16px;border-radius:16px;background:#F3F6FB;color:#0B1630;display:flex;gap:12px;align-items:center">'
            '<div style="font-size:26px">❄️</div><div><div style="font:800 15px Inter">Bis zu 25 % zurück für Januar</div><div style="font:500 12.5px/1.45 Inter;color:#46546E">Für deine Dezember-Bestellungen ein Guthaben-Code über 10 % – mit 5 geöffneten Türen 20 %, mit 10 sogar 25 %.</div></div></div>')


# 1 Teaser
mail('mail-1-teaser', 'Morgen öffnet sich die erste Tür 🎄', 'Hinter den Türen: ganze Flaschen gratis – bis zu Retatrutide 20 mg.',
     f'<div class="night" style="position:relative;height:510px;overflow:hidden">{snow(70,510)}{hd("WINTERKALENDER")}'
     '<div style="position:relative;z-index:5;text-align:center;padding:30px 22px 0"><div class="pill">AB MORGEN · MO 14.12.</div>'
     '<div style="font:800 46px/1 Sora;letter-spacing:-.045em;margin-top:18px">11 Türen.<br><span class="ice">11 Geschenke.</span></div>'
     '<div class="p" style="margin-top:14px">Ab morgen öffnest du bis Heiligabend jeden Tag eine Tür. Dahinter: ganze Flaschen GHK-Cu, MOTS-c, BPC-157, Retatrutide – und an Heiligabend die größte Tür. Gratis zu deiner Bestellung – exklusiv für Newsletter-Insider wie dich.</div></div>'
     # mini doors row
     '<div style="position:absolute;left:0;right:0;bottom:40px;display:flex;justify-content:center;gap:8px;z-index:5">'
     + ''.join(f'<div style="width:52px;height:68px;border-radius:12px;background:{"linear-gradient(135deg,#F7DE9E,#C99A3D)" if d==14 else "linear-gradient(160deg,#16305F,#0C1A38)"};border:1px solid rgba(156,195,255,.3);display:flex;align-items:center;justify-content:center;font:800 20px Sora;color:{"#2A1C05" if d==14 else "#fff"};{"box-shadow:0 0 26px rgba(242,208,138,.55);transform:translateY(-8px)" if d==14 else ""}">{d}</div>' for d in [14, 15, 16, 17, 18, 19]) +
     '</div></div>'
     '<div style="padding:26px 22px 0"><div class="ey">SO FUNKTIONIERT’S</div>'
     + ''.join(f'<div style="display:flex;gap:12px;padding:10px 0"><div style="width:30px;height:30px;border-radius:50%;background:#F2D08A;color:#2A1C05;font:800 14px/30px Inter;text-align:center;flex:none">{n}</div><div><div style="font:700 15px Inter">{a}</div><div style="font:500 13px/1.45 Inter;color:#8FA3C7">{b}</div></div></div>'
               for n, a, b in [('1', 'Jeden Tag eine neue Tür', 'Auf peptrium.com/winterkalender – antippen, frei rubbeln, Geschenk sehen.'),
                               ('2', 'Geschenk ist reserviert', 'Bestellst du am selben Tag ab dem Mindestwert der Tür, ist es gratis dabei.'),
                               ('3', 'Schneeflocken sammeln', 'Jede geöffnete Tür = 1 Flocke. Bei 5 Flocken 20 % Januar-Guthaben, bei 10 sogar 25 %.'),
                               ('4', 'Eine Tür ist golden', 'Wann? Verraten wir nicht. Schau jeden Tag rein.')]) +
     '</div>' + strip() + '<div style="padding:14px 22px 0"><div style="padding:14px 16px;border-radius:16px;background:#0D1A36;border:1px solid #1A2C55;font:500 13px/1.5 Inter;color:#C9D6EE">🎁 <b style="color:#fff">Tipp für den Vorrat über die Feiertage:</b> Bestellungen bis Fr 18.12. sind sicher vor Heiligabend bei dir.</div></div>'
     '<div style="padding:22px 22px 26px"><a class="btn">Schon mal reinschauen</a><div style="text-align:center;font:500 12px Inter;color:#8FA3C7;margin-top:10px">Tür 14 geht morgen um 0 Uhr auf</div></div>')

# 2 Start
mail('mail-2-start', 'Hinter Tür 14 steckt eine ganze Flasche 👀', 'Öffne sie heute – 11 Türen bis Heiligabend, eine davon golden.',
     f'<div class="night" style="position:relative;height:600px;overflow:hidden">{snow(80,600)}{hd("WINTER BEI PEPTRIUM")}'
     '<div style="position:relative;z-index:5;padding:14px 22px 0"><div class="pill">TÜR 14 · HEUTE OFFEN</div>'
     '<div style="font:800 48px/.98 Sora;letter-spacing:-.05em;margin-top:16px">Der Winter<br><span class="ice">ist eröffnet.</span></div>'
     '<div class="p" style="margin-top:12px;max-width:230px">Hinter jeder Tür ein Gratis-Produkt – bis zu Retatrutide. Öffne heute die erste.</div></div>'
     '<img class="v" src="img/reta.png" style="left:34px;top:330px;height:230px;transform:rotate(-5deg)">'
     '<img class="v" src="img/pen.png" style="left:118px;top:400px;width:250px;transform:rotate(-14deg)">'
     '<div style="position:absolute;right:20px;top:250px;z-index:7;width:104px;height:104px;border-radius:50%;background:linear-gradient(135deg,#F7DE9E,#C99A3D);color:#2A1C05;display:flex;flex-direction:column;align-items:center;justify-content:center;transform:rotate(9deg);box-shadow:0 0 40px rgba(242,208,138,.5)"><small style="font:800 9px Inter;letter-spacing:.16em">JEDEN TAG</small><b style="font:800 25px/1 Sora;margin:3px 0">GRATIS</b><small style="font:800 9px Inter;letter-spacing:.14em">DAZU</small></div>'
     '</div><div style="padding:22px 0 0">' + doorrow(14) + '</div>' + strip('NOCH 10 TÜREN BIS HEILIGABEND', 'Ganze Flaschen oder Gutscheine – je größer die Tür, desto größer das Geschenk.') + jan() +
     '<div style="padding:22px 22px 0"><div class="ey">VOR HEILIGABEND DA</div><div style="font:500 14px/1.55 Inter;color:#C9D6EE;margin-top:8px">Bestell bis <b style="color:#fff">Fr 18.12.</b> – wir versenden wie immer in 2 Werktagen, diskret verpackt.</div></div>'
     '<div style="padding:22px 22px 26px"><a class="btn g">Tür 14 öffnen 🎁</a><div style="height:10px"></div><a class="btn o">Alle Türen ansehen</a></div>')

# 3 Persönlicher Nachkauf
mail('mail-3-nachkauf', 'Anna, dein Retatrutide müsste bald leer sein', 'Mit einem Klick nachbestellen – und hinter Tür 14 steckt heute eine ganze Flasche.',
     '<div style="background:#F3F6FB;color:#0B1630">'
     '<div style="display:flex;align-items:center;gap:9px;padding:18px 22px"><img src="img/logo.png" style="width:26px;filter:brightness(.2)"><b style="font:800 11px Inter;letter-spacing:.3em">PEPTRIUM</b></div>'
     '<div style="padding:8px 22px 0"><div style="font:800 32px/1.1 Sora;letter-spacing:-.035em">Hey Anna,<br>Zeit für Nachschub?</div>'
     '<div class="p" style="margin-top:12px;color:#46546E">Deine letzte Bestellung ist jetzt 4 Wochen her. Damit du über die Feiertage nicht ohne dastehst, haben wir dein Produkt schon vorbereitet.</div></div>'
     '<div style="margin:20px 20px 0;border-radius:20px;background:#0B1630;color:#fff;overflow:hidden;position:relative">' + snow(25, 300) +
     '<div style="display:flex;align-items:center;position:relative;z-index:4"><div style="width:150px;height:200px;display:flex;justify-content:center;align-items:flex-end"><img src="img/reta.png" style="height:185px;filter:drop-shadow(0 12px 14px rgba(0,0,0,.6))"></div>'
     '<div style="flex:1;padding:16px 18px 16px 0"><div style="font:700 9.5px Inter;letter-spacing:.2em;color:#9CC3FF">DEINE LETZTE BESTELLUNG</div><div style="font:800 19px/1.2 Inter;margin-top:6px">Retatrutide 10 mg</div><div style="font:500 13px Inter;color:#9FB2D3;margin-top:4px">2× · 159,80 €</div>'
     '<div style="margin-top:14px;background:#fff;color:#0B1630;border-radius:999px;text-align:center;padding:13px 8px;font:800 14px Inter">Nochmal bestellen →</div></div></div>'
     '<div style="position:relative;z-index:4;padding:10px 16px 14px;font:500 11.5px Inter;color:#9FB2D3;border-top:1px solid #1A2C55">Ein Klick legt es in den Warenkorb – Menge kannst du dort ändern.</div></div>'
     '<div style="padding:22px 22px 0"><div class="ey" style="color:#3A63B8">DAZU BEKOMMST DU</div>'
     + ''.join(f'<div style="display:flex;gap:12px;align-items:center;padding:12px 0;border-bottom:1px solid #DCE4F0"><div style="font-size:22px;width:30px;text-align:center">{e}</div><div><div style="font:700 14.5px Inter">{a}</div><div style="font:500 12.5px Inter;color:#5D6C88">{b}</div></div></div>'
               for e, a, b in [('🎄', 'Tür 14: eine ganze Flasche gratis', 'ab 99 € Warenwert – öffnen, dann ist sie für dich reserviert'),
                               ('🚚', 'Ab 150 € auch Gratisversand', 'mit 2× bist du schon bei 159,80 €'),
                               ('❄️', 'Bis zu 25 % zurück für Januar', 'als Guthaben-Code – je mehr Türen du öffnest, desto mehr')]) +
     '</div><div style="padding:22px 22px 26px"><div style="background:#0B1630;color:#fff;text-align:center;border-radius:999px;padding:18px;font:800 16px Inter">Retatrutide nachbestellen →</div>'
     '<div style="text-align:center;font:500 12px Inter;color:#6B7A93;margin-top:10px">Bis Fr 18.12. bestellt = vor Heiligabend da</div></div></div>')

# 4 HALLO-Code läuft ab (Abonnenten ohne Bestellung)
mail('mail-4-code', 'Dein 10-%-Code läuft bald ab', 'Noch nicht eingelöst – und hinter Tür 15 wartet heute ein Gratis-Produkt.',
     f'<div class="night" style="position:relative;overflow:hidden;padding-bottom:26px">{snow(60,520)}{hd("DEIN CODE")}'
     '<div style="position:relative;z-index:5;text-align:center;padding:16px 22px 0"><div class="pill">GILT BIS 3.1.</div>'
     '<div style="font:800 40px/1.02 Sora;letter-spacing:-.045em;margin-top:16px">Dein Code<br><span class="ice">wartet noch.</span></div>'
     '<div class="p" style="margin-top:12px">Du hast dich angemeldet, aber deinen Willkommens-Code noch nicht genutzt. Er gilt bis 3.1. – und zusätzlich bekommst du das Geschenk aus dem Winterkalender.</div></div>'
     '<div style="position:relative;z-index:5;margin:22px 22px 0;display:flex;border-radius:18px;overflow:hidden;box-shadow:0 18px 40px rgba(0,0,0,.45)">'
     '<div style="width:110px;background:linear-gradient(135deg,#F7DE9E,#C99A3D);color:#2A1C05;display:flex;flex-direction:column;align-items:center;justify-content:center;border-right:2px dashed rgba(42,28,5,.35)"><b style="font:800 38px/1 Sora">10%</b><small style="font:800 9px Inter;letter-spacing:.18em;margin-top:4px">RABATT</small></div>'
     '<div style="flex:1;background:#fff;color:#0B1630;padding:16px"><div style="font:700 9.5px Inter;letter-spacing:.2em;color:#6B7A93">DEIN CODE</div><div style="font:800 24px Sora;letter-spacing:.04em;margin-top:6px">HALLO-K7M2Q</div><div style="font:500 11.5px Inter;color:#6B7A93;margin-top:6px">gültig bis 03.01.2027</div></div></div>'
     '</div><div style="padding:22px 0 0">' + doorrow(15) + '</div>' + trust() +
     '<div style="padding:22px 22px 0"><div class="ey">BELIEBT BEI ERSTBESTELLUNGEN</div><div style="display:flex;gap:10px;margin-top:12px">'
     + ''.join(f'<div style="flex:1;border-radius:16px;background:#0D1A36;border:1px solid #1A2C55;overflow:hidden"><div style="height:120px;display:flex;justify-content:center;align-items:flex-end;background:radial-gradient(circle at 50% 30%,#24407A,#0D1A36)"><img src="img/{i}" style="height:110px"></div><div style="padding:10px 12px"><div style="font:700 13.5px Inter">{n}</div><div style="font:500 12px Inter;color:#9FB2D3;margin-top:2px">{p}</div></div></div>'
               for i, n, p in [('reta.png', 'Retatrutide', 'ab 79,90 €'), ('ghk.png', 'GHK-Cu', 'ab 39,90 €'), ('mots.png', 'MOTS-c', 'ab 34,90 €')]) +
     '</div></div><div style="padding:24px 22px 26px"><a class="btn">Code einlösen & shoppen</a><div style="text-align:center;font:500 12px Inter;color:#8FA3C7;margin-top:10px">Code im Warenkorb bei „Rabattcode“ einfügen</div></div>')

# ---------------------------------------------------------------- Partner: Challenge im Partnerkonto
STEPS = [(5, 5), (7, 6), (9, 7), (11, 8), (13, 9), (15, 10)]
cur = 8
bar = ''
for i, (n, p) in enumerate(STEPS):
    ok = cur >= n
    bar += (f'<div style="flex:1;text-align:center"><div style="height:8px;border-radius:4px;background:{"linear-gradient(90deg,#9CC3FF,#F2D08A)" if ok else "#1A2C55"}"></div>'
            f'<div style="font:800 12px Inter;margin-top:8px;color:{"#F2D08A" if ok else "#fff"}">+{p} %</div><div style="font:500 10px Inter;color:#8FA3C7">{n} Best.</div></div>')
partner = (f'<div class="w night" style="padding-bottom:24px">{snow(50,700)}{hd("PARTNERKONTO")}'
           '<div style="position:relative;z-index:5;padding:4px 18px 0"><div class="pill">WINTER-CHALLENGE · 14.12.–3.1.</div>'
           '<div style="font:800 32px/1.05 Sora;letter-spacing:-.04em;margin-top:14px">Deine Provision<br><span class="ice">wächst mit.</span></div>'
           '<div class="p" style="font-size:14px;margin-top:10px">Ab 5 Bestellungen +5 %, danach je 2 Bestellungen +1 % – bis +10 %. Gilt rückwirkend für alle Bestellungen im Zeitraum.</div></div>'
           '<div style="position:relative;z-index:5;margin:18px 14px 0;padding:18px 16px;border-radius:20px;background:rgba(8,16,36,.8);border:1px solid rgba(242,208,138,.4)">'
           '<div style="display:flex;justify-content:space-between;align-items:flex-end"><div><div class="ey" style="color:#F2D08A">DEIN STAND</div><div style="font:800 42px/1 Sora;margin-top:8px">26 %</div><div style="font:500 12.5px Inter;color:#9FB2D3;margin-top:4px">20 % Basis + 6 % Winter-Bonus</div></div>'
           '<div style="text-align:right"><div style="font:800 28px/1 Sora">8</div><div style="font:500 11.5px Inter;color:#9FB2D3">bezahlte<br>Bestellungen</div></div></div>'
           f'<div style="display:flex;gap:5px;margin-top:18px">{bar}</div>'
           '<div style="margin-top:16px;padding:12px 14px;border-radius:14px;background:#13244A;font:600 13.5px/1.45 Inter">🔥 Noch <b class="gold">1 Bestellung</b> bis <b class="gold">+7 %</b> – das sind rückwirkend ca. <b>+18 €</b> mehr auf alle 9.</div>'
           '<div style="display:flex;gap:8px;margin-top:14px">'
           + ''.join(f'<div style="flex:1;padding:10px;border-radius:12px;background:rgba(255,255,255,.05);text-align:center"><div style="font:800 16px Inter">{a}</div><div style="font:500 10.5px Inter;color:#8FA3C7;margin-top:3px">{b}</div></div>'
                     for a, b in [('1.612 €', 'Umsatz'), ('419 €', 'Provision'), ('+97 €', 'davon Bonus')]) +
           '</div></div>'
           '<div style="position:relative;z-index:5;padding:20px 18px 0"><div class="ey">SO RECHNET SICH’S</div>'
           '<div style="margin-top:10px;border-top:1px solid #1A2C55">'
           + ''.join(f'<div style="display:flex;justify-content:space-between;padding:10px 0;border-bottom:1px solid #1A2C55;font:600 13.5px Inter"><span style="color:#C9D6EE">{a}</span><span>{b}</span></div>'
                     for a, b in [('5 Bestellungen', '+5 % auf alle'), ('7 / 9 / 11 / 13', '+6 / +7 / +8 / +9 %'), ('15 Bestellungen', '+10 % (Maximum)'),
                                  ('Beispiel: 15 × 200 €', '+300 € extra')]) +
           '</div><div style="font:500 11.5px/1.5 Inter;color:#7186AD;margin-top:12px">Es zählen bezahlte Bestellungen ab 50 € im Zeitraum 14.12.–3.1. Stornos und Doppelbestellungen zählen nicht, eigene Bestellungen sind ausgeschlossen. Der Bonus wird mit der normalen Provision gutgeschrieben.</div></div></div>')
page('partner-konto', partner)

# Partner-Info (Story-Format, zum Weiterleiten)
pinfo = (f'<div class="w night" style="height:760px">{snow(80,760)}{hd("FÜR PARTNER")}'
         '<div style="position:relative;z-index:5;padding:10px 22px 0"><div class="pill">14.12. – 3.1.</div>'
         '<div style="font:800 40px/1 Sora;letter-spacing:-.045em;margin-top:16px">Die Winter-<br>Challenge.<br><span class="ice">Bis 30 % Provision.*</span></div>'
         '<div class="p" style="margin-top:12px;font-size:14px">Jede Bestellung über deinen Link oder Code bringt dich eine Stufe weiter – und der Bonus gilt rückwirkend für alle.</div></div>'
         '<div style="position:relative;z-index:5;margin:18px 18px 0;display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px">'
         + ''.join(f'<div style="padding:14px 8px;border-radius:16px;text-align:center;background:{"linear-gradient(135deg,#F7DE9E,#C99A3D)" if i==2 else "rgba(255,255,255,.06)"};color:{"#2A1C05" if i==2 else "#fff"};border:1px solid rgba(255,255,255,.12)"><div style="font:800 26px/1 Sora">{a}</div><div style="font:600 11px/1.35 Inter;margin-top:6px;opacity:.85">{b}</div></div>'
                   for i, (a, b) in enumerate([('+5 %', 'ab 5<br>Bestellungen'), ('+1 %', 'je 2<br>weitere'), ('+10 %', 'Maximum<br>ab 15')])) +
         '</div><div style="position:relative;z-index:5;margin:16px 18px 0;padding:14px 16px;border-radius:16px;background:rgba(8,16,36,.8);border:1px solid #1A2C55">'
         '<div class="ey">DEINE FOLLOWER BEKOMMEN</div>'
         + ''.join(f'<div style="font:500 13px/1.5 Inter;color:#C9D6EE;padding:4px 0"><span class="gold">✓</span> {t}</div>' for t in
                   ['Winterkalender: jeden Tag eine Tür mit Geschenk', 'Winter-Geschenke ab 150 € (bis Reta 10 mg)', 'Bis zu 25 % Januar-Guthaben (Schneeflocken)', 'Bis Fr 18.12. bestellt = vor Heiligabend da']) +
         '</div><div style="position:relative;z-index:5;padding:14px 22px 0;font:500 11px/1.5 Inter;color:#7186AD">* bei 20 % Basis-Provision. Fortschritt live im Partnerkonto unter „Bestellungen“.</div></div>')
page('partner-info', pinfo)
print('ok')


# ---------------------------------------------------------------- Kundenkonto: Winterkalender
def krow(d, g_, st_, c):
    return (f'<div style="display:flex;justify-content:space-between;align-items:center;padding:11px 0;border-bottom:1px solid #DCE4F0">'
            f'<div><div style="font:700 14px Inter">Tür {d} · {g_}</div><div style="font:500 12px Inter;color:#5D6C88">{st_}</div></div>'
            f'<div style="font:700 12px Inter;color:{c}">❄ +1</div></div>')
konto = (f'<div class="w lt" style="padding:0 0 26px">'
         '<div style="background:#0B1630;color:#fff;padding:16px 20px;display:flex;justify-content:space-between;align-items:center"><b style="font:800 11px Inter;letter-spacing:.3em">MEIN KONTO</b><span style="font:600 12px Inter;color:#9FB2D3">Anna</span></div>'
         '<div style="display:flex;gap:8px;padding:12px 16px;overflow:hidden">' + ''.join(f'<div style="flex:none;padding:8px 13px;border-radius:999px;font:700 12px Inter;{"background:#0B1630;color:#fff" if t=="❄ Winterkalender" else "background:#fff;color:#46546E;border:1px solid #DCE4F0"}">{t}</div>' for t in ['Übersicht', '❄ Winterkalender', 'Bestellungen', 'Guthaben']) + '</div>'
         f'<div class="night" style="color:#fff;position:relative;overflow:hidden;margin:4px 16px 0;border-radius:22px;padding:20px 18px">{snow(30,260)}'
         '<div style="position:relative;z-index:5"><div class="ey" style="color:#F2D08A">DEINE SCHNEEFLOCKEN</div>'
         '<div style="display:flex;align-items:baseline;justify-content:space-between;margin-top:8px"><div style="font:800 40px/1 Sora">6 <span style="font:700 16px Inter;color:#9FB2D3">von 10</span></div><div style="font:800 22px Sora;color:#F2D08A">20 %</div></div>'
         '<div style="display:flex;justify-content:space-between;margin-top:14px">' + ''.join(f'<span style="width:25px;height:25px;border-radius:50%;text-align:center;font:13px/25px Inter;{"background:radial-gradient(circle,#E9F2FF,#9CC3FF);color:#0B1630" if k<6 else "background:#13244A;border:1px solid #2A4270;color:#4A6390"}">❄</span>' for k in range(10)) + '</div>'
         '<div style="display:flex;justify-content:space-between;font:800 10px Inter;color:#F2D08A;margin-top:6px;padding:0 0 0 46%"><span>ab 5: 20 %</span><span>ab 10: 25 %</span></div>'
         '<div style="margin-top:14px;font:500 13px/1.5 Inter;color:#C9D6EE">Noch <b style="color:#fff">4 Türen</b> bis 25 %. Jede abgeholte Tür bringt eine Flocke.</div></div></div>'
         '<div style="margin:14px 16px 0;padding:16px;border-radius:18px;background:#fff;border:1px solid #DCE4F0">'
         '<div class="ey" style="color:#3A63B8">DEIN JANUAR-GUTHABEN BISHER</div>'
         '<div style="display:flex;justify-content:space-between;align-items:baseline;margin-top:8px"><div style="font:800 30px Sora">39,62 €</div><div style="font:600 12px Inter;color:#5D6C88">20 % von 198,10 €</div></div>'
         '<div style="font:500 12.5px/1.5 Inter;color:#46546E;margin-top:8px">Aus deinen Kalender-Bestellungen #3412 und #3420. Der Code kommt am <b>4.1.</b> per Mail und erscheint hier – einmal einlösbar bis 31.1., ab 100 € Bestellwert, max. 50 €.</div></div>'
         '<div style="margin:14px 16px 0;padding:6px 16px 4px;border-radius:18px;background:#fff;border:1px solid #DCE4F0"><div class="ey" style="color:#3A63B8;padding-top:10px">DEINE TÜREN</div>'
         + krow('14', 'Retatrutide 10 mg', 'abgeholt · bestellt #3412 ✓', '#2FA36B') + krow('15', '10 € Gutschein', 'abgeholt · nicht bestellt', '#2FA36B')
         + krow('16', 'MT-2', 'abgeholt · bestellt #3420 ✓', '#2FA36B') + krow('17', 'GHK-Cu 50 mg', 'abgeholt · nicht bestellt', '#2FA36B')
         + krow('18', '10 € Gutschein', 'abgeholt', '#2FA36B') + krow('19', 'MOTS-c 10 mg', 'heute · abgeholt, noch bis 23:59 einlösbar', '#2FA36B') +
         '<div style="padding:12px 0;font:700 13px Inter;color:#3A63B8">Morgen öffnet sich Tür 20 →</div></div>'
         '<div style="margin:14px 16px 0;padding:14px 16px;border-radius:16px;background:#E9EEF7;font:500 12.5px/1.5 Inter;color:#46546E"><b style="color:#0B1630">So funktioniert’s:</b> 1 abgeholte Tür = 1 Flocke. Am 24.12. um 23:59 zählt dein Stand: 0–4 Flocken 10 %, ab 5 Flocken 20 %, ab 10 Flocken 25 % deiner bezahlten Kalender-Bestellungen kommen als Januar-Guthaben zurück.</div></div>')
page('konto', konto, 'html,body{background:#F3F6FB}')

# Danke-Seite + Bestellmail (Ausschnitt)
danke = (f'<div class="w lt" style="padding:18px 16px 24px">'
         '<div style="background:#0B1630;color:#fff;border-radius:22px;padding:22px 18px;text-align:center"><div style="font-size:30px">✓</div><div style="font:800 26px Sora;margin-top:6px">Danke, Anna!</div><div style="font:500 13px Inter;color:#9FB2D3;margin-top:4px">Bestellung #3420 · 104,80 €</div></div>'
         f'<div class="night" style="color:#fff;position:relative;overflow:hidden;margin-top:12px;border-radius:20px;padding:16px">{snow(20,200)}<div style="position:relative;z-index:5">'
         '<div style="display:flex;gap:12px;align-items:center"><img src="img/mt2.png" style="height:64px"><div><div class="ey" style="color:#F2D08A">🎁 TÜR 16 IST MIT DABEI</div><div style="font:800 17px Inter;margin-top:5px">MT-2 gratis</div><div style="font:500 12px Inter;color:#9FB2D3">kommt mit deinem Paket</div></div></div>'
         '<div style="margin-top:14px;padding-top:12px;border-top:1px solid rgba(156,195,255,.2);display:flex;justify-content:space-between;align-items:center"><div style="font:700 13.5px Inter">❄ 6 Schneeflocken</div><div style="font:700 13px Inter;color:#F2D08A">= 20 % Januar-Guthaben</div></div>'
         '<div style="font:500 12.5px/1.5 Inter;color:#C9D6EE;margin-top:6px">Bisher gesammelt: <b style="color:#fff">39,62 €</b> für Januar. Code kommt am 4.1. – alles im Kundenkonto unter „Winterkalender“.</div>'
         '<div style="margin-top:12px;background:#fff;color:#0B1630;border-radius:999px;text-align:center;padding:13px;font:800 14px Inter">Morgen öffnet sich Tür 17 →</div></div></div>'
         '<div style="font:500 11.5px Inter;color:#5D6C88;text-align:center;margin-top:10px">Die gleiche Box steht auch in der Bestellbestätigung per Mail.</div></div>')
page('danke', danke, 'html,body{background:#F3F6FB}')
