# Winterkalender 2026 – Omnisend-Mails. python3 gen.py -> <key>.body (Omnisend) + m-<key>.html (Vorschau) + meta.json
# Kopfbilder: hero/<key>.html -> node hero/shot.js -> hero/<key>.png -> Upload als uploads/sp-email/nl-wk2-<key>.jpg (800 px, q72)
import json, os
F = "-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,Helvetica,Arial,sans-serif"
U = 'https://peptrium.com/wp-content/uploads/'
E = U + 'sp-email/'
K = 'https://peptrium.com/winterkalender/'

TH = {
    'dark': dict(bg='#070D1C', card='#0D1A36', fg='#FFFFFF', mu='#8FA3C7', lt='#C9D6EE', line='#1A2C55', ac='#F2D08A', btnbg='#F2D08A', btnfg='#1A1205', ft='#5E7299'),
    'light': dict(bg='#F3F6FB', card='#FFFFFF', fg='#0B1630', mu='#5D6C88', lt='#2E3A52', line='#DCE4F0', ac='#B07A12', btnbg='#0B1630', btnfg='#FFFFFF', ft='#8B94A6'),
}
def utm(path, c): return f'{path}{"&" if "?" in path else "?"}utm_source=newsletter&utm_medium=email&utm_campaign={c}'
def R(inner, pad, th, al='left'): return f'<tr><td style="padding:{pad};background:{th["bg"]};text-align:{al};font-family:{F};">{inner}</td></tr>'
def P(t, th, sz=15, al='center', c=None, w=400): return f'<div style="font-size:{sz}px;line-height:1.6;color:{c or th["lt"]};text-align:{al};font-weight:{w};">{t}</div>'
def H(t, th, sz=24, al='left'): return f'<div style="font-size:{sz}px;line-height:1.2;font-weight:800;color:{th["fg"]};text-align:{al};letter-spacing:-.01em;margin:0 0 8px;">{t}</div>'
def EY(t, th, al='left'): return f'<div style="font-size:11px;font-weight:700;letter-spacing:.24em;color:{th["ac"]};text-align:{al};margin:0 0 8px;">{t}</div>'
def btn(t, u, th): return f'<a href="{u}" style="display:block;background:{th["btnbg"]};color:{th["btnfg"]};text-align:center;text-decoration:none;font-family:{F};font-size:16px;font-weight:800;padding:18px;border-radius:999px;">{t}</a>'
def btn2(t, u, th): return f'<a href="{u}" style="display:block;background:transparent;color:{th["fg"]};border:1px solid {th["line"]};text-align:center;text-decoration:none;font-family:{F};font-size:15px;font-weight:700;padding:15px;border-radius:999px;">{t}</a>'
LOGO = E + 'nl-logo-88.png'  # 88x88 statt 300x300 (111 KB -> wenige KB)
def logo(): return f'<img src="{LOGO}" width="44" height="44" alt="Peptrium" style="display:block;margin:0 auto;width:44px;height:44px;border:0;">'


# Kopf als ECHTER Text (sofort sichtbar), nur die Szene darunter ist ein kleines Bild.
HB = '#0B1630'
HEADS = {
    'teaser': ('WINTERKALENDER', 'AB MORGEN · SO 13.12.', '12 Türen.', '12 Geschenke.', '#CFE0FF', 'Ab 99 € steckt hinter jeder Tür eine ganze Flasche oder ein Gutschein.'),
    'start': ('TÜR 13 · HEUTE', 'TÜR 13 IST OFFEN', 'Hinter Tür 13', 'steckt was.', '#F2D08A', 'Öffne sie, rubbel dein Los frei und hol dir dein Geschenk.'),
    'nachkauf': ('NACHBESTELLEN', 'TÜR 13 · AB 99 €', 'Zeit für', 'Nachschub?', '#CFE0FF', 'Mit einem Klick nachbestellen – und heute ein Geschenk gratis dazu.'),
    'code': ('DEIN CODE', 'GILT BIS 3.1.', 'Dein Code', 'wartet noch.', '#CFE0FF', '10 % auf deine erste Bestellung – plus das Geschenk hinter der Tür.'),
    'abend': ('TÜR VON HEUTE', 'NOCH BIS MITTERNACHT', 'Dein Geschenk', 'wartet noch.', '#F2D08A', 'Du hast es heute reserviert – um 0 Uhr öffnet sich die nächste Tür.'),
}
SCENE = {'teaser', 'start', 'nachkauf', 'abend'}


def head(k, link):
    lab, pill, l1, l2, c2, sub = HEADS[k]
    top = (f'<tr><td bgcolor="{HB}" style="background:{HB};padding:18px 22px 0;font-family:{F};">'
           f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>'
           f'<td width="32" valign="middle"><img src="{LOGO}" width="26" height="26" alt="Peptrium" style="display:block;width:26px;height:26px;border:0;"></td>'
           f'<td valign="middle" style="font-family:{F};font-size:11.5px;font-weight:800;letter-spacing:.32em;color:#FFFFFF;">PEPTRIUM</td>'
           f'<td align="right" valign="middle" style="font-family:{F};font-size:9.5px;font-weight:700;letter-spacing:.24em;color:#B9CCEE;">{lab}</td></tr></table></td></tr>')
    txt = (f'<tr><td bgcolor="{HB}" style="background:{HB};padding:26px 24px {"14px" if k in SCENE else "30px"};text-align:center;font-family:{F};">'
           f'<span style="display:inline-block;border:1px solid #8A7444;border-radius:999px;padding:8px 13px;font-size:10px;font-weight:700;letter-spacing:.24em;color:#F2D08A;">❄&nbsp; {pill}</span>'
           f'<div style="font-size:38px;line-height:1.04;font-weight:800;letter-spacing:-.02em;color:#FFFFFF;margin-top:18px;">{l1}<br><span style="color:{c2};">{l2}</span></div>'
           f'<div style="font-size:15px;line-height:1.5;color:#C9D6EE;margin:12px auto 0;max-width:320px;">{sub}</div></td></tr>')
    sc = img(f'nl-wk5-{k}.jpg', link, l1 + ' ' + l2, TH['dark']) if k in SCENE else ''
    return top + txt + sc
# Bilder: 800 px breit, JPEG q72 (≈50–80 KB). Zelle in Bildfarbe + feste Höhe -> kein weißes Aufblitzen, kein Springen beim Laden.
IMGH = {}
try:
    from PIL import Image as _I
    for _k in ['teaser', 'start', 'nachkauf', 'abend', 'strip']:
        _f = 'strip' if _k == 'strip' else 's-' + _k
        _w, _h = _I.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hero', _f + '.png')).size
        IMGH[('nl-wk2-' if _k == 'strip' else 'nl-wk5-') + _k + '.jpg'] = round(_h * 600 / _w)
except Exception:
    pass
def img(name, link, alt, th): return f'<tr><td bgcolor="#0B1630" style="padding:0;line-height:0;background:#0B1630;"><a href="{link}" style="display:block;line-height:0;"><img src="{E}{name}" width="600"{(" height=%d" % IMGH[name]) if name in IMGH else ""} alt="{alt}" style="display:block;width:100%;max-width:600px;height:auto;border:0;background:#0B1630;"></a></td></tr>'
def card(inner, th, border=None): return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border-collapse:separate;"><tr><td style="background:{th["card"]};border:1px solid {border or th["line"]};border-radius:16px;padding:16px 18px;font-family:{F};text-align:left;">{inner}</td></tr></table>')


def foot(th):
    return (f'<div style="height:1px;background:{th["line"]};margin:0 0 22px;"></div>' + logo()
            + f'<div style="font-family:{F};font-size:12px;font-weight:800;letter-spacing:.32em;color:{th["fg"]};margin-top:10px;padding-left:.32em;">PEPTRIUM</div>'
            + f'<div style="font-size:11px;color:{th["ft"]};margin-top:12px;line-height:1.6;">Alle Produkte ausschließlich für Laborforschungszwecke.<br>Nicht für den menschlichen oder veterinärmedizinischen Gebrauch.</div>'
            + f'<div style="font-size:11px;color:{th["ft"]};margin-top:12px;line-height:1.6;">Du bekommst diese Mail, weil du den Peptrium-Newsletter abonniert hast.<br><a href="https://peptrium.com/impressum/" style="color:{th["ft"]};">Impressum</a> · <a href="[[unsubscribe_link]]" style="color:{th["ft"]};">Abmelden</a></div>')


def wrap(rows, th):
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:{th["bg"]};"><tr><td align="center" style="padding:0;">'
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:600px;background:{th["bg"]};">' + rows
            + R(foot(th), '14px 22px 30px', th, 'center') + '</table></td></tr></table>')


def steps(th, items):
    t = ''.join(
        f'<tr><td width="44" valign="top" style="padding:9px 0;"><div style="width:32px;height:32px;line-height:32px;border-radius:50%;background:{th["ac"]};color:{"#1A1205" if th is TH["dark"] else "#FFFFFF"};text-align:center;font-family:{F};font-size:14px;font-weight:800;">{n}</div></td>'
        f'<td style="padding:9px 0;font-family:{F};text-align:left;"><div style="font-size:15px;font-weight:700;color:{th["fg"]};">{a}</div><div style="font-size:13px;line-height:1.5;color:{th["mu"]};">{b}</div></td></tr>'
        for n, (a, b) in enumerate(items, 1))
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{t}</table>'


def flakes(th):
    rows = ''.join(f'<tr><td style="padding:7px 0;border-bottom:1px solid {th["line"]};font-family:{F};font-size:13.5px;color:{th["lt"]};text-align:left;">{a}</td>'
                   f'<td align="right" style="padding:7px 0;border-bottom:1px solid {th["line"]};font-family:{F};font-size:14px;font-weight:800;color:{th["ac"]};">{b}</td></tr>'
                   for a, b in [('3 Schneeflocken', 'Bac Water gratis'), ('5 Schneeflocken', '20 % Januar-Guthaben'), ('7 Schneeflocken', 'GHK-Cu 50 mg gratis'), ('10 Schneeflocken', 'Wunschflasche + 25 %')])
    return card(EY('❄ SCHNEEFLOCKEN SAMMELN', th)
                + f'<div style="font-size:14px;line-height:1.55;color:{th["lt"]};">Jede Tür, die du öffnest und abholst, bringt dir <b style="color:{th["fg"]}">eine Schneeflocke</b>. Mit jeder Stufe gibt’s mehr:</div>'
                + f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin-top:8px;">{rows}</table>'
                + f'<div style="font-size:12.5px;line-height:1.5;color:{th["mu"]};margin-top:10px;">Geschenke kommen automatisch in deine nächste Bestellung ab 99 € (bis 31.1.). Januar-Guthaben: 10 % vom Wert deiner Kalender-Bestellungen, ab 5 Flocken 20 %, ab 10 Flocken 25 % (max. 50 €). Deine Flocken siehst du im Kalender und im Kundenkonto.</div>', th)


def info(th, txt): return f'<div style="font-family:{F};font-size:13.5px;line-height:1.6;color:{th["lt"]};text-align:left;border-left:3px solid {th["ac"]};padding:4px 0 4px 14px;">{txt}</div>'


# ---------------------------------------------------------------- Mails
def m_teaser():
    th = TH['dark']; c = 'winter-teaser'; L = utm(K, c)
    return th, L, (
        R(H('Morgen geht’s los.', th, 23, 'center') + P('Vom <b style="color:#fff">13. bis 24. Dezember</b> öffnet sich jeden Tag eine Tür. Dahinter: ganze Flaschen Retatrutide, GHK-Cu, MOTS-c, GLOW – oder ein Gutschein. '
            '<b style="color:#fff">Ab 99 € Bestellwert</b> ist das Geschenk von heute gratis dabei.', th), '26px 24px 6px', th)
        + img('nl-wk4-strip.jpg', L, 'Was hinter den Türen steckt', th)
        + R(EY('SO FUNKTIONIERT’S', th) + steps(th, [('Tür von heute öffnen', 'Auf peptrium.com/winterkalender – antippen, dann geht sie auf.'),
                                                      ('Los freirubbeln', '6 Felder – finde 3 gleiche, dann siehst du dein Geschenk.'),
                                                      ('Geschenk abholen', 'Mit deiner E-Mail reservieren. Bestellst du heute ab 99 €, liegt es automatisch mit im Paket.'),
                                                      ('Schneeflocken sammeln', 'Jede abgeholte Tür = 1 Flocke – ab 3 Flocken gibt’s Extra-Geschenke, ab 10 eine Wunschflasche.')]), '22px 22px 6px', th)
        + R(flakes(th), '14px 20px 6px', th)
        + R(info(th, '<b style="color:#fff">Vor Heiligabend da:</b> Bestellungen bis Fr 18.12. sind sicher rechtzeitig bei dir – Versand in 2 Werktagen, diskret verpackt.'), '20px 24px 6px', th)
        + R(btn('Kalender ansehen →', L, th), '20px 22px 8px', th)
        + R(P('Tür 13 öffnet sich heute Nacht um 0 Uhr.', th, 12.5, c=th['mu']), '6px 24px 26px', th))


def m_start():
    th = TH['dark']; c = 'winter-start'; L = utm(K, c)
    return th, L, (
        R(P('Der Winterkalender ist offen. Hinter <b style="color:#fff">Tür 13</b> wartet heute ein Geschenk auf dich – was es ist, siehst du erst beim Freirubbeln. '
            '<b style="color:#fff">Bestellst du heute ab 99 €</b>, ist es automatisch mit im Paket.', th), '26px 24px 6px', th)
        + R(btn('Tür 13 öffnen 🎁', L, th), '18px 22px 6px', th)
        + R(P('Nur heute bis 23:59 – morgen wartet Tür 15.', th, 12.5, c=th['mu']), '8px 24px 6px', th)
        + img('nl-wk4-strip.jpg', L, 'Was hinter den Türen steckt', th)
        + R(flakes(th), '18px 20px 6px', th)
        + R(info(th, '<b style="color:#fff">Vor Heiligabend da:</b> Bestell bis Fr 18.12. – wir versenden in 2 Werktagen, diskret verpackt. Bei Vorkasse zählt der Bestelltag.'), '20px 24px 6px', th)
        + R(btn2('Alle Produkte ansehen', utm('https://peptrium.com/alle-produkte/', c), th), '20px 22px 28px', th))


def m_nachkauf():
    th = TH['light']; c = 'winter-nachkauf'
    L = '[[contact.custom_properties.nachkauf_link]]'
    prod = (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border-collapse:separate;"><tr>'
            f'<td width="104" style="background:#0B1630;border-radius:16px 0 0 16px;padding:10px;text-align:center;"><img src="[[contact.custom_properties.nachkauf_bild_1]]" width="84" alt="" style="display:block;width:84px;height:auto;margin:0 auto;border:0;border-radius:10px;"></td>'
            f'<td style="background:#0B1630;border-radius:0 16px 16px 0;padding:16px 18px 16px 6px;font-family:{F};text-align:left;">'
            f'<div style="font-size:10px;font-weight:700;letter-spacing:.2em;color:#9CC3FF;">DEINE LETZTE BESTELLUNG</div>'
            f'<div style="font-size:18px;font-weight:800;color:#FFFFFF;margin-top:6px;">[[contact.custom_properties.nachkauf_name_1]]</div>'
            f'<div style="font-size:13px;color:#9FB2D3;margin-top:3px;">[[contact.custom_properties.nachkauf_info_1]]</div>'
            f'<a href="{L}" style="display:inline-block;margin-top:12px;background:#FFFFFF;color:#0B1630;text-decoration:none;font-size:14px;font-weight:800;padding:11px 16px;border-radius:999px;">Nochmal bestellen →</a></td></tr></table>')
    rows = ''.join(f'<tr><td width="38" valign="top" style="padding:11px 0;border-bottom:1px solid {th["line"]};font-size:20px;">{e}</td><td style="padding:11px 0;border-bottom:1px solid {th["line"]};font-family:{F};text-align:left;"><div style="font-size:14.5px;font-weight:700;color:{th["fg"]};">{a}</div><div style="font-size:12.5px;color:{th["mu"]};">{b}</div></td></tr>'
                   for e, a, b in [('🎄', 'Tür 13: ein Geschenk gratis', 'ab 99 € Bestellwert – Tür öffnen, freirubbeln, abholen'),
                                   ('❄️', 'Schneeflocken sammeln', 'ab 3 Flocken Extra-Geschenke, ab 10 eine Wunschflasche'),
                                   ('🚚', 'Gratisversand ab 150 €', 'in 2 Werktagen bei dir, diskret verpackt')])
    return th, L, (
        R(P('Deine letzte Bestellung ist eine Weile her – wahrscheinlich wird es bald knapp. Mit einem Klick liegt alles wieder im Warenkorb.', th, al='left'), '24px 24px 6px', th)
        + R(prod, '14px 20px 6px', th)
        + R(EY('DAZU BEKOMMST DU HEUTE', th) + f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{rows}</table>', '20px 22px 6px', th)
        + R(btn('Jetzt nachbestellen →', L, th), '20px 22px 8px', th)
        + R(f'<a href="{utm(K, c)}" style="font-family:{F};font-size:14px;font-weight:700;color:{th["fg"]};">Erst Tür 13 öffnen 🎁</a>', '10px 24px 6px', th, 'center')
        + R(P('Bei Vorkasse zählt das Bestelldatum – überweisen kannst du danach.', th, 12.5, c=th['mu']), '10px 24px 26px', th))


def m_code():
    th = TH['dark']; c = 'winter-code'; L = utm('https://peptrium.com/alle-produkte/', c)
    code = (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border-collapse:separate;"><tr>'
            f'<td width="104" style="background:#F2D08A;border-radius:16px 0 0 16px;text-align:center;font-family:{F};padding:16px 0;"><div style="font-size:30px;font-weight:800;color:#1A1205;line-height:1;">10%</div><div style="font-size:9px;font-weight:800;letter-spacing:.18em;color:#1A1205;margin-top:4px;">RABATT</div></td>'
            f'<td style="background:#0D1A36;border:1px solid #1A2C55;border-left:2px dashed #F2D08A;border-radius:0 16px 16px 0;padding:14px 16px;font-family:{F};text-align:left;">'
            f'<div style="font-size:10px;font-weight:700;letter-spacing:.2em;color:#8FA3C7;">DEIN CODE</div><div style="font-size:21px;font-weight:800;letter-spacing:.08em;color:#F2D08A;margin-top:4px;">[[contact.custom_properties.hallo_code]]</div>'
            f'<div style="font-size:12px;color:#8FA3C7;margin-top:3px;">gültig bis [[contact.custom_properties.hallo_gueltig_bis]]</div></td></tr></table>')
    trust = ''.join(f'<td width="50%" style="padding:4px;"><div style="background:#0D1A36;border:1px solid #1A2C55;border-radius:12px;padding:11px 12px;font-family:{F};font-size:12.5px;font-weight:600;color:#C9D6EE;text-align:left;">{t}</div></td>'
                    for t in ['🚚 In 2 Werktagen da', '📦 Diskret verpackt'])
    trust2 = ''.join(f'<td width="50%" style="padding:4px;"><div style="background:#0D1A36;border:1px solid #1A2C55;border-radius:12px;padding:11px 12px;font-family:{F};font-size:12.5px;font-weight:600;color:#C9D6EE;text-align:left;">{t}</div></td>'
                     for t in ['🔬 HPLC-geprüft', '💳 Vorkasse oder Krypto'])
    return th, L, (
        R(P('Du hast dich für den Newsletter angemeldet, deinen Willkommens-Code aber noch nicht genutzt. Wir haben ihn für dich <b style="color:#fff">bis 3. Januar verlängert</b>.', th), '24px 24px 6px', th)
        + R(code, '16px 20px 6px', th)
        + R(P('Code kopieren und im Warenkorb bei „Rabattcode“ einfügen.', th, 12.5, c=th['mu']), '8px 24px 6px', th)
        + R(card(EY('🎄 UND DAZU: DER WINTERKALENDER', th) + f'<div style="font-size:14px;line-height:1.55;color:#C9D6EE;">Bis Heiligabend jeden Tag eine Tür – ab 99 € Bestellwert ist das Geschenk dahinter gratis dabei. Zusätzlich zu deinem Code.</div>'
                + f'<a href="{utm(K, c)}" style="display:inline-block;margin-top:12px;color:#F2D08A;font-size:14px;font-weight:800;text-decoration:none;">Tür von heute öffnen →</a>', th, '#F2D08A'), '16px 20px 6px', th)
        + R(f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>{trust}</tr><tr>{trust2}</tr></table>', '14px 16px 6px', th)
        + R(btn('Code einlösen & shoppen →', L, th), '18px 22px 28px', th))


def m_abend():
    th = TH['dark']; c = 'winter-abend'; L = utm('[[contact.custom_properties.kal_link]]', c)
    gift = (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border-collapse:separate;"><tr>'
            f'<td width="104" style="background:#0D1A36;border:1px solid #F2D08A;border-right:0;border-radius:16px 0 0 16px;padding:10px;text-align:center;"><img src="[[contact.custom_properties.kal_bild]]" width="84" alt="" style="display:block;width:84px;height:auto;margin:0 auto;border:0;"></td>'
            f'<td style="background:#0D1A36;border:1px solid #F2D08A;border-left:0;border-radius:0 16px 16px 0;padding:16px 18px 16px 6px;font-family:{F};text-align:left;">'
            f'<div style="font-size:10px;font-weight:700;letter-spacing:.2em;color:#F2D08A;">TÜR [[contact.custom_properties.kal_tuer]] · FÜR DICH RESERVIERT</div>'
            f'<div style="font-size:19px;font-weight:800;color:#FFFFFF;margin-top:6px;">[[contact.custom_properties.kal_geschenk]]</div>'
            f'<div style="font-size:13px;color:#9FB2D3;margin-top:3px;">gratis ab 99 € Bestellwert · nur heute</div></td></tr></table>')
    return th, L, (
        R(P('Du hast heute dein Geschenk aus dem Winterkalender reserviert, aber noch nicht bestellt. <b style="color:#fff">Bis 23:59 Uhr</b> ist es für dich da – danach öffnet sich die nächste Tür und das heutige Geschenk ist weg.', th), '24px 24px 6px', th)
        + R(gift, '16px 20px 6px', th)
        + R(btn('Jetzt bestellen – Geschenk sichern →', L, th), '18px 22px 6px', th)
        + R(P('Ab 99 € liegt es automatisch im Warenkorb. Bei Vorkasse zählt der Bestelltag.', th, 12.5, c=th['mu']), '8px 24px 6px', th)
        + R(info(th, '❄ Deine Schneeflocke von heute ist schon gespeichert – ab 3 Flocken gibt’s Extra-Geschenke, ab 10 eine Wunschflasche.'), '18px 24px 28px', th))


MAILS = {
    'teaser': (m_teaser, 'Heute Nacht öffnet sich die erste Tür 🎄', '12 Türen bis Heiligabend – ab 99 € steckt hinter jeder ein Geschenk.', '2026-12-12T17:00:00Z', 'all', 'Winterkalender 1 – Teaser (Sa 12.12. 18 Uhr)'),
    'start': (m_start, 'Hinter Tür 13 steckt was 👀', 'Öffne sie heute – freirubbeln, Geschenk abholen. Ab 99 € gratis dabei.', '2026-12-13T09:00:00Z', 'all_but_due', 'Winterkalender 2 – Start (So 13.12. 10 Uhr)'),
    'nachkauf': (m_nachkauf, 'Zeit für Nachschub? Tür 13 ist offen 🎄', 'Mit einem Klick nachbestellen – und heute ein Geschenk gratis dazu.', '2026-12-14T09:00:00Z', 'due', 'Winterkalender 3 – Nachkauf fällige Kunden (Mo 14.12. 10 Uhr)'),
    'code': (m_code, 'Dein 10-%-Code gilt jetzt bis 3.1.', 'Noch nicht eingelöst – und der Winterkalender legt ein Geschenk obendrauf.', '2026-12-15T17:00:00Z', 'nobuy', 'Winterkalender 4 – Code verlängert (Di 15.12. 18 Uhr)'),
    'abend': (m_abend, 'Dein Geschenk wartet nur noch bis Mitternacht ⏳', 'Heute reserviert – bis 23:59 bestellen, dann ist es mit im Paket.', 'automation 19:00', 'event', 'Winterkalender – Erinnerung 19 Uhr (Automation)'),
}
SAMPLE = {'[[contact.custom_properties.nachkauf_link]]': '#', '[[contact.custom_properties.nachkauf_bild_1]]': '../img/reta.png',
          '[[contact.custom_properties.nachkauf_name_1]]': 'Retatrutide 10 mg', '[[contact.custom_properties.nachkauf_info_1]]': 'Menge: 2 · 159,80 €',
          '[[contact.custom_properties.hallo_code]]': 'HALLO-K7P2X', '[[contact.custom_properties.hallo_gueltig_bis]]': '03.01.2027',
          '[[contact.custom_properties.kal_link]]': 'https://peptrium.com/winterkalender/', '[[contact.custom_properties.kal_bild]]': '../img/mt2.png',
          '[[contact.custom_properties.kal_tuer]]': '16', '[[contact.custom_properties.kal_geschenk]]': 'MT-2'}
if __name__ == '__main__':
    meta = {}
    for k, (fn, s, ph, at, aud, nm) in MAILS.items():
        th, L, rows = fn()
        body = wrap(head(k, L) + rows, th)
        open(k + '.body', 'w').write(body)
        meta[k] = dict(subject=s, preheader=ph, at=at, aud=aud, name=nm)
        prev = body.replace(f'{E}nl-wk5-{k}.jpg', f'hero/s-{k}.png').replace(LOGO, 'hero/logo.png').replace(f'{E}nl-wk4-strip.jpg', 'hero/strip.png')
        for a, b in SAMPLE.items(): prev = prev.replace(a, b)
        open(f'm-{k}.html', 'w').write('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><body style="margin:0;background:%s">'
                                        '<div style="background:#fff;padding:12px 16px;border-bottom:1px solid #e5e5e5;font:14px -apple-system,Inter"><b>Peptrium</b><div style="font-weight:700;margin-top:3px">%s</div><div style="color:#6b7076;font-size:13px">%s</div></div>%s</body>' % (th['bg'], s, ph, prev))
    json.dump(meta, open('meta.json', 'w'), ensure_ascii=False, indent=1)
    print('ok')
