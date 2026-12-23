# Winterkalender 2026 – Tages-Mails Tür 14–24 + Neujahrs-Rabatt (25.12./31.12./3.1.) + Januar-Guthaben (Automation)
# python3 gen2.py -> t<key>.body + m-<key>.html (Vorschau) + meta2.json ; Bilder hero/d-<n>.png, hero/n-neujahr.png -> uploads/sp-email/nl-wk6-*.jpg
import json, os
from PIL import Image
import gen as G
from gen import F, E, K, TH, utm, R, P, H, EY, btn, btn2, card, info, LOGO

D = os.path.dirname(os.path.abspath(__file__))
HB = '#0B1630'


def scene(name, src, link, alt):
    w, h = Image.open(os.path.join(D, 'hero', src)).size
    return (f'<tr><td bgcolor="{HB}" style="padding:0;line-height:0;background:{HB};"><a href="{link}" style="display:block;line-height:0;">'
            f'<img src="{E}{name}" width="600" height="{round(h * 600 / w)}" alt="{alt}" style="display:block;width:100%;max-width:600px;height:auto;border:0;background:{HB};"></a></td></tr>')


def head(lab, pill, l1, l2, c2, sub, sc=''):
    top = (f'<tr><td bgcolor="{HB}" style="background:{HB};padding:18px 22px 0;font-family:{F};">'
           f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>'
           f'<td width="32" valign="middle"><img src="{LOGO}" width="26" height="26" alt="Peptrium" style="display:block;width:26px;height:26px;border:0;"></td>'
           f'<td valign="middle" style="font-family:{F};font-size:11.5px;font-weight:800;letter-spacing:.32em;color:#FFFFFF;">PEPTRIUM</td>'
           f'<td align="right" valign="middle" style="font-family:{F};font-size:9.5px;font-weight:700;letter-spacing:.24em;color:#B9CCEE;">{lab}</td></tr></table></td></tr>')
    txt = (f'<tr><td bgcolor="{HB}" style="background:{HB};padding:26px 24px {"14px" if sc else "30px"};text-align:center;font-family:{F};">'
           f'<span style="display:inline-block;border:1px solid #8A7444;border-radius:999px;padding:8px 13px;font-size:10px;font-weight:700;letter-spacing:.24em;color:#F2D08A;">{pill}</span>'
           f'<div style="font-size:36px;line-height:1.06;font-weight:800;letter-spacing:-.02em;color:#FFFFFF;margin-top:18px;">{l1}<br><span style="color:{c2};">{l2}</span></div>'
           f'<div style="font-size:15px;line-height:1.5;color:#C9D6EE;margin:12px auto 0;max-width:330px;">{sub}</div></td></tr>')
    return top + txt + sc


def flake_line(th, extra=''):
    return info(th, '❄ <b style="color:#fff">Schneeflocken:</b> Jede abgeholte Tür = 1 Flocke. 3 = Bac Water · 7 = GHK-Cu 50 mg · 10 = Wunschflasche – gratis in deiner nächsten Bestellung ab 99 €.' + extra)


DOOR = {  # n: (Tag, pill, l1, l2, Farbe, sub, Absatz, Info)
    14: ('Mo', 'TÜR 14 IST OFFEN', 'Hinter Tür 14', 'wartet was.', '#F2D08A', 'Öffnen, freirubbeln, abholen – ab 99 € ist es gratis dabei.', None,
         '🎄 <b style="color:#fff">Vor Heiligabend da:</b> Bestell bis Fr 18.12. – Versand in 2 Werktagen, diskret verpackt.'),
    15: ('Di', 'TÜR 15 IST OFFEN', 'Tür 15', 'ist offen.', '#F2D08A', 'Was dahinter steckt, siehst du erst beim Freirubbeln.', None,
         '🎄 <b style="color:#fff">Vor Heiligabend da:</b> Bestell bis Fr 18.12. – bei Vorkasse zählt der Bestelltag.'),
    16: ('Mi', 'TÜR 16 IST OFFEN', 'Hinter Tür 16', 'steckt was.', '#CFE0FF', 'Bergfest im Kalender – noch 9 Türen bis Heiligabend.', None,
         '🎄 <b style="color:#fff">Vor Heiligabend da:</b> Noch bis Fr 18.12. bestellen.'),
    17: ('Do', 'TÜR 17 IST OFFEN', 'Tür 17 –', 'und nur noch 1 Tag.', '#F2D08A', 'Bis morgen bestellen, dann ist es vor Heiligabend bei dir.', None,
         '⏰ <b style="color:#fff">Weihnachts-Deadline: morgen, Fr 18.12.</b> Bis dahin bestellt = sicher vor Heiligabend da. Bei Vorkasse zählt der Bestelltag.'),
    18: ('Fr', 'LETZTER TAG FÜR WEIHNACHTEN', 'Heute bestellen,', 'vor Heiligabend da.', '#F2D08A', 'Und hinter Tür 18 wartet noch ein Geschenk dazu.', None,
         '⏰ <b style="color:#fff">Heute ist der letzte Tag</b>, an dem wir die Lieferung vor Heiligabend sicher schaffen. Bei Vorkasse zählt der Bestelltag – überweisen kannst du danach.'),
    19: ('Sa', 'TÜR 19 IST OFFEN', 'Hinter Tür 19', 'wartet was.', '#CFE0FF', 'Das Wochenende fängt gut an: Tür öffnen, freirubbeln, abholen.', None,
         '📦 Ab heute können wir die Lieferung vor Heiligabend nicht mehr versprechen – dein Tür-Geschenk bekommst du trotzdem.'),
    20: ('So', 'DIE GOLDENE TÜR', 'Heute öffnest du', 'die goldene Tür.', '#F2D08A', 'Tür 20 ist etwas Besonderes – schau rein.', None, None),
    21: ('Mo', 'NOCH 4 TÜREN', 'Hinter Tür 21', 'steckt was.', '#CFE0FF', 'Noch 4 Türen bis Heiligabend.', None, None),
    22: ('Di', 'NOCH 3 TÜREN', 'Tür 22', 'ist offen.', '#F2D08A', 'Noch 3 Türen – hol dir deine Schneeflocke.', None, None),
    23: ('Mi', 'DIE VORLETZTE TÜR', 'Die vorletzte Tür', 'ist offen.', '#CFE0FF', 'Morgen ist Schluss – heute wartet Tür 23.', None, None),
    24: ('Do', 'HEILIGABEND · TÜR 24', 'Heute öffnest du', 'die letzte Tür.', '#F2D08A', 'Frohe Weihnachten! Ein letztes Mal: öffnen, freirubbeln, abholen.', None,
         '🎆 <b style="color:#fff">Ab morgen: Neujahrs-Rabatt.</b> 25.12.–3.1. automatisch bis −20 % im Warenkorb, kein Code nötig.'),
}


def m_door(n):
    th = TH['dark']; c = f'winter-tuer{n}'; L = utm(K, c)
    tag, pill, l1, l2, c2, sub, para, inf = DOOR[n]
    rows = head(f'TÜR {n} · {tag.upper()} {n}.12.', '❄&nbsp; ' + pill, l1, l2, c2, sub, scene(f'nl-wk6-d{n}.jpg', f'd-{n}.png', L, f'Tür {n}'))
    rows += R(btn(f'Tür {n} öffnen 🎁', L, th), '22px 22px 6px', th)
    rows += R(P('Nur heute bis 23:59 – um 0 Uhr ist das Geschenk weg.' if n < 24 else 'Nur heute bis 23:59 – die letzte Chance im Kalender.', th, 12.5, c=th['mu']), '8px 24px 6px', th)
    if inf: rows += R(info(th, inf), '18px 24px 6px', th)
    rows += R(flake_line(th, ' Gilt bis 31.1.' if n >= 21 else ''), '14px 24px 6px', th)
    rows += R(btn2('Alle Produkte ansehen', utm('https://peptrium.com/alle-produkte/', c), th), '20px 22px 28px', th)
    return th, rows


def tiers(th, b=0):
    rows = ''.join(f'<tr><td style="padding:12px 0;border-bottom:1px solid {th["line"]};font-family:{F};font-size:15px;color:{th["lt"]};text-align:left;">ab <b style="color:#fff">{a} €</b> Bestellwert</td>'
                   f'<td align="right" style="padding:12px 0;border-bottom:1px solid {th["line"]};font-family:{F};font-size:22px;font-weight:800;color:{th["ac"]};">−{p + b} %</td></tr>'
                   for a, p in [(99, 10), (150, 15), (200, 20)])
    return card(EY('🎆 NEUJAHRS-RABATT' + (' · SILVESTER +5 %' if b else ''), th) + f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{rows}</table>'
                + f'<div style="font-size:12.5px;line-height:1.5;color:{th["mu"]};margin-top:10px;">Automatisch im Warenkorb – kein Code nötig. Nicht mit anderen Rabatten kombinierbar: Du bekommst immer den höheren.</div>', th, '#F2D08A')


NJ_IMG = lambda L: scene('nl-wk6-nj.jpg', 'n-neujahr.png', L, 'Neujahrs-Rabatt')


def m_nj_start():
    th = TH['dark']; c = 'neujahr-start'; L = utm('https://peptrium.com/alle-produkte/', c)
    rows = head('NEUJAHRS-RABATT', '🎆&nbsp; 25.12. – 3.1.', 'Bis zu −20 %', 'bis Neujahr.', '#F2D08A', 'Kein Code nötig – der Rabatt steht automatisch im Warenkorb.', NJ_IMG(L))
    rows += R(P('Danke, dass du beim Winterkalender dabei warst. Zum Jahreswechsel gibt’s noch etwas obendrauf: <b style="color:#fff">je mehr im Warenkorb, desto mehr Rabatt</b>.', th), '24px 24px 6px', th)
    rows += R(tiers(th), '16px 20px 6px', th)
    rows += R(info(th, '🎆 <b style="color:#fff">Silvester (31.12.)</b> gibt’s +5 % obendrauf – also bis −25 %.'), '18px 24px 6px', th)
    rows += R(flake_line(th, ' Gilt bis 31.1.'), '14px 24px 6px', th)
    rows += R(btn('Jetzt shoppen →', L, th), '20px 22px 8px', th)
    rows += R(P('Bei Vorkasse zählt der Bestelltag. Versand in 2 Werktagen, diskret verpackt.', th, 12.5, c=th['mu']), '8px 24px 28px', th)
    return th, rows


def m_nj_silvester():
    th = TH['dark']; c = 'neujahr-silvester'; L = utm('https://peptrium.com/alle-produkte/', c)
    rows = head('SILVESTER', '🎆&nbsp; NUR HEUTE · 31.12.', 'Nur heute:', '+5 % obendrauf.', '#F2D08A', 'Bis −25 % automatisch im Warenkorb – nur bis Mitternacht.', NJ_IMG(L))
    rows += R(tiers(th, 5), '22px 20px 6px', th)
    rows += R(btn('Jetzt bis −25 % sichern →', L, th), '20px 22px 8px', th)
    rows += R(P('Ab morgen gilt wieder −10/−15/−20 % – bis 3.1.', th, 12.5, c=th['mu']), '8px 24px 6px', th)
    rows += R(flake_line(th, ' Gilt bis 31.1.'), '16px 24px 28px', th)
    return th, rows


def m_nj_letzter():
    th = TH['dark']; c = 'neujahr-letzter'; L = utm('https://peptrium.com/alle-produkte/', c)
    rows = head('NEUJAHRS-RABATT', '⏰&nbsp; LETZTER TAG · 3.1.', 'Letzter Tag:', 'bis −20 % bis 0 Uhr.', '#F2D08A', 'Heute um 23:59 endet der Neujahrs-Rabatt.', NJ_IMG(L))
    rows += R(tiers(th), '22px 20px 6px', th)
    rows += R(btn('Noch schnell bestellen →', L, th), '20px 22px 8px', th)
    rows += R(P('Bei Vorkasse zählt der Bestelltag – überweisen kannst du danach.', th, 12.5, c=th['mu']), '8px 24px 6px', th)
    rows += R(flake_line(th, ' Gilt bis 31.1.'), '16px 24px 28px', th)
    return th, rows


def m_januar():
    th = TH['dark']; c = 'winter-guthaben'; L = utm('https://peptrium.com/alle-produkte/', c)
    pre = '[[contact.custom_properties.'
    code = (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border-collapse:separate;"><tr>'
            f'<td width="118" style="background:#F2D08A;border-radius:16px 0 0 16px;text-align:center;font-family:{F};padding:16px 6px;"><div style="font-size:24px;font-weight:800;color:#1A1205;line-height:1.1;">{pre}wk_betrag]]</div><div style="font-size:9px;font-weight:800;letter-spacing:.18em;color:#1A1205;margin-top:5px;">GUTHABEN</div></td>'
            f'<td style="background:#0D1A36;border:1px solid #1A2C55;border-left:2px dashed #F2D08A;border-radius:0 16px 16px 0;padding:14px 16px;font-family:{F};text-align:left;">'
            f'<div style="font-size:10px;font-weight:700;letter-spacing:.2em;color:#8FA3C7;">DEIN CODE</div><div style="font-size:17px;font-weight:800;letter-spacing:.04em;color:#F2D08A;margin-top:4px;white-space:nowrap;">{pre}wk_code]]</div>'
            f'<div style="font-size:12px;color:#8FA3C7;margin-top:3px;">gültig bis {pre}wk_bis]]</div></td></tr></table>')
    rows = head('DEIN GUTHABEN', '❄&nbsp; JANUAR-GUTHABEN', 'Danke für', 'deinen Winter.', '#F2D08A', 'Dein Guthaben aus dem Winterkalender ist da.')
    rows += R(P(f'Du hast im Winterkalender bestellt – dafür bekommst du jetzt <b style="color:#fff">{pre}wk_prozent]] vom Warenwert deiner Kalender-Bestellungen</b> als Guthaben zurück.', th), '24px 24px 6px', th)
    rows += R(code, '16px 20px 6px', th)
    rows += R(P('Code kopieren und im Warenkorb bei „Rabattcode“ einfügen. Gilt ab 100 € Bestellwert, einmal einlösbar, nur mit deiner E-Mail-Adresse.', th, 12.5, c=th['mu']), '8px 24px 6px', th)
    rows += R(info(th, '❄ Hast du noch Schneeflocken-Geschenke offen? Die kommen bis 31.1. automatisch in deine nächste Bestellung ab 99 €.'), '18px 24px 6px', th)
    rows += R(btn('Guthaben einlösen →', L, th), '20px 22px 28px', th)
    return th, rows


MAILS = {f'tuer{n}': (lambda n=n: m_door(n), s, ph, at, f'Winterkalender Tür {n} ({DOOR[n][0]} {n}.12. 10 Uhr)') for n, s, ph, at in [
    (14, 'Tür 14 ist offen 🎁', 'Öffnen, freirubbeln, abholen – ab 99 € gratis dabei.', '2026-12-14T09:00:00Z'),
    (15, 'Was steckt hinter Tür 15? 👀', 'Heute vielleicht genau dein Favorit – nur bis 23:59.', '2026-12-15T09:00:00Z'),
    (16, 'Bergfest: Tür 16 ist offen ❄', 'Noch 9 Türen bis Heiligabend.', '2026-12-16T09:00:00Z'),
    (17, 'Tür 17 + nur noch 1 Tag bis zur Weihnachts-Deadline', 'Bis morgen bestellen = vor Heiligabend da.', '2026-12-17T09:00:00Z'),
    (18, 'Heute bestellen = vor Heiligabend da 🎄', 'Letzter Tag für Weihnachten – und Tür 18 wartet.', '2026-12-18T09:00:00Z'),
    (19, 'Tür 19 ist offen 🎁', 'Dein Wochenend-Geschenk wartet – nur heute.', '2026-12-19T09:00:00Z'),
    (20, 'Heute: die goldene Tür ✨', 'Tür 20 ist etwas Besonderes.', '2026-12-20T09:00:00Z'),
    (21, 'Noch 4 Türen – Tür 21 ist offen', 'Öffnen, freirubbeln, Schneeflocke sichern.', '2026-12-21T09:00:00Z'),
    (22, 'Noch 3 Türen ❄', 'Tür 22 wartet – nur bis 23:59.', '2026-12-22T09:00:00Z'),
    (23, 'Die vorletzte Tür ist offen', 'Morgen ist der Kalender vorbei.', '2026-12-23T09:00:00Z'),
    (24, 'Die letzte Tür 🎄 Frohe Weihnachten!', 'Tür 24 ist offen – und ab morgen gibt’s den Neujahrs-Rabatt.', '2026-12-24T09:00:00Z')]}
MAILS.update({
    'nj_start': (m_nj_start, 'Bis zu −20 % bis Neujahr 🎆', 'Automatisch im Warenkorb – kein Code nötig. Bis 3.1.', '2026-12-25T09:00:00Z', 'Neujahrs-Rabatt 1 – Start (Fr 25.12. 10 Uhr)'),
    'nj_silvester': (m_nj_silvester, 'Nur heute: +5 % obendrauf 🎆', 'Silvester-Bonus – bis −25 % automatisch, nur bis Mitternacht.', '2026-12-31T09:00:00Z', 'Neujahrs-Rabatt 2 – Silvester (Do 31.12. 10 Uhr)'),
    'nj_letzter': (m_nj_letzter, 'Letzter Tag: Neujahrs-Rabatt endet heute', 'Bis 23:59 automatisch bis −20 % im Warenkorb.', '2027-01-03T09:00:00Z', 'Neujahrs-Rabatt 3 – Letzter Tag (So 3.1. 10 Uhr)'),
    'januar': (m_januar, 'Dein Januar-Guthaben ist da ❄', 'Danke für deinen Winter – hier ist dein Code.', 'automation', 'Winterkalender – Januar-Guthaben (Automation)'),
})
SAMPLE = {'[[contact.custom_properties.wk_betrag]]': '24,80 €', '[[contact.custom_properties.wk_code]]': 'WINTER-K7P2XQ',
          '[[contact.custom_properties.wk_bis]]': '31.01.2027', '[[contact.custom_properties.wk_prozent]]': '20 %'}

if __name__ == '__main__':
    meta = {}
    for k, (fn, s, ph, at, nm) in MAILS.items():
        th, rows = fn()
        body = G.wrap(rows, th)
        if k == 'januar':
            body = body.replace('Du bekommst diese Mail, weil du den Peptrium-Newsletter abonniert hast.', 'Du bekommst diese Mail, weil du beim Peptrium-Winterkalender bestellt hast.').replace(' · <a href="[[unsubscribe_link]]"', ' · <a href="[[unsubscribe_link]]"')
        open(f't{k}.body', 'w').write(body)
        meta[k] = dict(subject=s, preheader=ph, at=at, name=nm)
        prev = body.replace(LOGO, 'hero/logo.png')
        for n in range(14, 25): prev = prev.replace(f'{E}nl-wk6-d{n}.jpg', f'hero/d-{n}.png')
        prev = prev.replace(f'{E}nl-wk6-nj.jpg', 'hero/n-neujahr.png')
        for a, b in SAMPLE.items(): prev = prev.replace(a, b)
        open(f'm-{k}.html', 'w').write('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><body style="margin:0;background:%s">'
                                        '<div style="background:#fff;padding:12px 16px;border-bottom:1px solid #e5e5e5;font:14px -apple-system,Inter"><b>Peptrium</b><div style="font-weight:700;margin-top:3px">%s</div><div style="color:#6b7076;font-size:13px">%s</div></div>%s</body>' % (th['bg'], s, ph, prev))
    json.dump(meta, open('meta2.json', 'w'), ensure_ascii=False, indent=1)
    print('ok', len(meta))
