# Cyber Week 2026 (2+1 auf alles) – Mail-Entwürfe.
# Jede Mail: oberer Teil (.hero, wird später als Bild ausgeschnitten) + mailtauglicher Tabellen-Body.
# python3 gen.py  ->  m-<key>.html (Vorschau, Bilder lokal)  +  <key>.body (Omnisend, Bilder aus uploads/sp-email/)
F = "-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,Helvetica,Arial,sans-serif"
U = 'https://peptrium.com/wp-content/uploads/'
E = U + 'sp-email/'
import os
EA = open(os.path.join(os.path.dirname(__file__) or '.', 'ea.txt')).read().strip() if os.path.exists(os.path.join(os.path.dirname(__file__) or '.', 'ea.txt')) else 'EA_TOKEN'  # sp_cw['ea'], ea.txt nicht im Repo


def eur(x): return f"{x:,.2f} €".replace(',', 'X').replace('.', ',').replace('X', '.')
def utm(path, c): return f'https://peptrium.com{path}{"&" if "?" in path else "?"}utm_source=newsletter&utm_medium=email&utm_campaign={c}'


TH = {
    'dark': dict(bg='#05070F', card='#0C1226', fg='#FFFFFF', mu='#8C97B3', lt='#C3CBE0', line='#1A2240', ac='#3BE8FF', btnbg='#FFFFFF', btnfg='#05070F', ft='#5E6886'),
    'light': dict(bg='#F2F5FA', card='#FFFFFF', fg='#05070F', mu='#5F6A80', lt='#2E3547', line='#DCE2EC', ac='#2A5BFF', btnbg='#05070F', btnfg='#FFFFFF', ft='#8B94A6'),
}


def R(inner, pad, th, al='left'): return f'<tr><td style="padding:{pad};background:{th["bg"]};text-align:{al};font-family:{F};">{inner}</td></tr>'
def P(t, th, sz=15, al='center', c=None, w=400): return f'<div style="font-size:{sz}px;line-height:1.6;color:{c or th["lt"]};text-align:{al};font-weight:{w};">{t}</div>'
def H(t, th, sz=24, al='left'): return f'<div style="font-size:{sz}px;line-height:1.2;font-weight:800;color:{th["fg"]};text-align:{al};letter-spacing:-.01em;">{t}</div>'
def EY(t, th, al='left'): return f'<div style="font-size:11px;font-weight:700;letter-spacing:.24em;color:{th["ac"]};text-align:{al};margin:0 0 8px;">{t}</div>'
def btn(t, u, th): return f'<a href="{u}" style="display:block;background:{th["btnbg"]};color:{th["btnfg"]};text-align:center;text-decoration:none;font-family:{F};font-size:16px;font-weight:800;padding:18px;border-radius:999px;">{t} &rarr;</a>'


def logo(): return f'<img src="{U}2026/08/IMG_2644-cropped-300x300.png" width="44" height="44" alt="Peptrium" style="display:block;margin:0 auto;width:44px;height:44px;border:0;">'


def foot(th, extra=''):
    return (f'<div style="height:1px;background:{th["line"]};margin:0 0 22px;"></div>' + logo()
            + f'<div style="font-family:{F};font-size:12px;font-weight:800;letter-spacing:.32em;color:{th["fg"]};margin-top:10px;padding-left:.32em;">PEPTRIUM</div>'
            + f'<div style="font-size:11px;color:{th["ft"]};margin-top:12px;line-height:1.6;">{extra}Alle Produkte ausschließlich für Laborforschungszwecke.<br>Nicht für den menschlichen oder veterinärmedizinischen Gebrauch.</div>'
            + f'<div style="font-size:11px;color:{th["ft"]};margin-top:12px;line-height:1.6;">Du bekommst diese Mail, weil du den Peptrium-Newsletter abonniert hast.<br><a href="https://peptrium.com/impressum/" style="color:{th["ft"]};">Impressum</a> · <a href="[[unsubscribe_link]]" style="color:{th["ft"]};">Abmelden</a></div>')


def wrap(rows, th):
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:{th["bg"]};"><tr><td align="center" style="padding:0;">'
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:600px;background:{th["bg"]};">' + rows
            + R(foot(th), '14px 22px 30px', th, 'center') + '</table></td></tr></table>')


def img(name, link, alt, th): return f'<tr><td style="padding:0;line-height:0;background:{th["bg"]};"><a href="{link}" style="display:block;line-height:0;"><img src="{E}{name}" width="600" alt="{alt}" style="display:block;width:100%;max-width:600px;height:auto;border:0;"></a></td></tr>'


def examples(items, th, title='So viel sparst du'):
    """items: (Titel, Untertitel, normal, du_zahlst, gratis-Text)"""
    t = ''.join(
        f'<tr><td style="padding:13px 0;border-bottom:1px solid {th["line"]};font-family:{F};font-size:14.5px;font-weight:600;color:{th["fg"]};">{n}'
        f'<br><span style="font-size:12.5px;font-weight:500;color:{th["ac"]};">{g}</span> <span style="font-size:12.5px;color:{th["mu"]};">{v}</span></td>'
        f'<td align="right" style="padding:13px 0;border-bottom:1px solid {th["line"]};font-family:{F};white-space:nowrap;">'
        f'<span style="font-size:12px;color:{th["mu"]};text-decoration:line-through;">{eur(a)}</span><br><span style="font-size:17px;font-weight:800;color:{th["fg"]};">{eur(b)}</span></td></tr>'
        for n, v, a, b, g in items)
    return EY(title.upper(), th) + f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border-top:1px solid {th["line"]};">{t}</table>'


def steps(th):
    s = [('1', 'Leg 3 Artikel in den Warenkorb', 'Egal welche – Peptide, Pens und Zubehör lassen sich mischen.'),
         ('2', 'Der günstigste ist gratis', 'Wird automatisch abgezogen, ganz ohne Code.'),
         ('3', 'Bei 6 Artikeln sind 2 gratis', 'Und so weiter – jede 3. geht aufs Haus.')]
    t = ''.join(
        f'<tr><td width="44" valign="top" style="padding:10px 0;"><div style="width:32px;height:32px;line-height:32px;border-radius:50%;background:{th["ac"]};color:{th["bg"] if th is TH["dark"] else "#FFFFFF"};text-align:center;font-family:{F};font-size:14px;font-weight:800;">{n}</div></td>'
        f'<td style="padding:10px 0;font-family:{F};"><div style="font-size:15px;font-weight:700;color:{th["fg"]};">{a}</div><div style="font-size:13px;line-height:1.5;color:{th["mu"]};">{b}</div></td></tr>'
        for n, a, b in s)
    return EY('SO FUNKTIONIERT 2+1', th) + f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{t}</table>'


def bonus(th):
    it = ['<b style="color:%s">2+1 auf alles</b> – auch auf Pens und Zubehör' % th['fg'],
          '<b style="color:%s">Geschenke obendrauf:</b> Injektionskit ab 200 €, GHK-Cu ab 350 €, Retatrutide ab 500 €' % th['fg'],
          '<b style="color:%s">Gratisversand</b> ab 150 € · in 2 Werktagen bei dir, diskret verpackt' % th['fg'],
          '<b style="color:%s">Frei kombinierbar</b> – misch Sorten, Größen, Pens und Zubehör wie du willst' % th['fg']]
    rows = ''.join(f'<div style="font-size:14px;line-height:1.55;color:{th["lt"]};padding:6px 0;text-align:left;"><span style="color:{th["ac"]};font-weight:800;">✓</span>&nbsp; {i}</div>' for i in it)
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border-collapse:separate;"><tr><td style="background:{th["card"]};border:1px solid {th["line"]};border-radius:16px;padding:16px 18px;font-family:{F};">'
            + EY('DEIN BONUS-PAKET', th) + rows + '</td></tr></table>')


EX_ALL = [
    ('3× Retatrutide 10 mg', '', 239.70, 159.80, '1 gratis ·'),
    ('3× Retatrutide 20 mg', '+ Injektionskit gratis', 449.70, 299.80, '1 gratis ·'),
    ('Retatrutide 20 + GLOW + GHK-Cu 50', '+ Injektionskit gratis', 329.70, 289.80, 'GHK-Cu gratis ·'),
    ('3× Retatrutide-Pen 20 mg', '+ 3 Geschenke', 794.70, 529.80, '1 Pen gratis ·'),
]

# ---------------------------------------------------------------- Mails


def m_frueh(local=False):
    th = TH['dark']; L = f'https://peptrium.com/?sp_cw=frueh&k={EA}&utm_source=newsletter&utm_medium=email&utm_campaign=cyberweek-frueh'
    return th, L, (
        R(P('Danke, dass du dabei bist. Darum darfst du <b style="color:#fff">schon jetzt</b> los – alle anderen erst ab Mittwoch. Leg 3 Artikel in den Warenkorb, '
            'der günstigste geht aufs Haus. Auf alles: Peptide, Pens und Zubehör.', th), '26px 24px 6px', th)
        + R(btn('Früher Zugang: jetzt starten', L, th), '18px 22px 6px', th)
        + R(P('Der Button schaltet 2+1 auf diesem Gerät sofort frei.', th, 12.5, c=th['mu']), '8px 24px 10px', th)
        + R(examples(EX_ALL, th), '18px 22px 6px', th)
        + R(bonus(th), '18px 20px 6px', th)
        + R(steps(th), '20px 22px 6px', th)
        + R(btn('Jetzt 3 für 2 sichern', L, th), '18px 22px 28px', th))


def m_live(local=False):
    th = TH['dark']; L = utm('/alle-produkte/', 'cyberweek-start')
    return th, L, (
        R(H('Bonus-Woche: 2+1 auf alles.', th, 24, 'center') + P('Bis Nikolaus ist jede 3. gratis – der günstigste Artikel im Warenkorb kostet nichts. '
            'Ideal, um den Vorrat aufzufüllen oder etwas Neues mitzunehmen.', th), '26px 24px 6px', th)
        + R(steps(th), '14px 22px 6px', th)
        + R(examples(EX_ALL, th, 'Beispiele'), '16px 22px 6px', th)
        + R(bonus(th), '18px 20px 6px', th)
        + R(btn('Jetzt 3 für 2 sichern', L, th), '20px 22px 8px', th)
        + R(P('Nur bis So 6.12., 23:59 – und nur solange der Vorrat reicht.', th, 12.5, c=th['mu']), '8px 24px 26px', th))


def m_nachkauf(local=False):
    th = TH['light']; L = utm('/alle-produkte/', 'cyberweek-nachkauf')
    ex = [('3× Retatrutide 10 mg', '', 239.70, 159.80, '1 gratis ·'),
          ('2× Retatrutide 20 mg + Bac Water', '+ Injektionskit gratis', 309.70, 299.80, 'Bac Water gratis ·'),
          ('GLOW + 2× GHK-Cu 100 mg', '+ Injektionskit gratis', 289.70, 214.80, '1× GHK-Cu gratis ·'),
          ('6× Retatrutide 10 mg', '+ Injektionskit gratis', 479.40, 319.60, '2 gratis ·')]
    return th, L, (
        R(H('Danke für deine Black-Week-Bestellung! 🙌', th, 21) + P('Dein Paket ist unterwegs oder schon da. Wenn du ohnehin nachbestellen willst: '
            '<b style="color:#05070F">Jetzt ist der beste Moment.</b> Bis Nikolaus gilt 2+1 auf alles – bei 3 Artikeln ist der günstigste gratis, bei 6 Artikeln zwei.', th, al='left'), '26px 24px 6px', th)
        + R(examples(ex, th, 'Für deinen Vorrat'), '16px 22px 6px', th)
        + R(bonus(th), '18px 20px 6px', th)
        + R(btn('Vorrat auffüllen', L, th), '20px 22px 8px', th)
        + R(P('Bei Vorkasse zählt das Bestelldatum – überweisen kannst du danach.', th, 12.5, c=th['mu']), '8px 24px 26px', th))


def m_erinnerung(local=False):
    th = TH['dark']; L = utm('/alle-produkte/', 'cyberweek-erinnerung')
    return th, L, (
        R(P('Noch bis morgen Abend gilt <b style="color:#fff">2+1 auf alles</b>. Danach geht es zurück auf die normalen Preise – '
            'die nächste Aktion dieser Größe gibt es erst wieder im neuen Jahr.', th), '26px 24px 6px', th)
        + R(examples(EX_ALL[:3], th, 'Beliebt diese Woche'), '16px 22px 6px', th)
        + R(bonus(th), '18px 20px 6px', th)
        + R(btn('Jetzt 3 für 2 sichern', L, th), '20px 22px 8px', th)
        + R(P('Fragen vor der Bestellung? Schreib uns auf Telegram (@peptrium) – wir antworten schnell.', th, 12.5, c=th['mu']), '8px 24px 26px', th))


def m_nikolaus(local=False):
    th = TH['dark']; L = utm('/alle-produkte/', 'cyberweek-nikolaus')
    return th, L, (
        R(P('Heute ist Nikolaus – und <b style="color:#fff">der letzte Tag von 2+1 auf alles</b>. Um 23:59 ist Schluss. '
            'Was du heute bestellst, ist in 2 Werktagen bei dir.', th), '26px 24px 6px', th)
        + R(btn('Letzte Chance nutzen', L, th), '18px 22px 6px', th)
        + R(examples(EX_ALL, th, 'Heute noch'), '18px 22px 6px', th)
        + R(bonus(th), '18px 20px 6px', th)
        + R(btn('Jetzt 3 für 2 sichern', L, th), '20px 22px 8px', th)
        + R(P('Es zählt deine Bestellung, nicht der Zahlungseingang.', th, 12.5, c=th['mu']), '8px 24px 26px', th))


def m_letzte(local=False):
    th = TH['dark']; L = utm('/alle-produkte/', 'cyberweek-letzte')
    return th, L, (
        R(H('Der Countdown läuft.', th, 24, 'center') + P('Nur noch heute bis <b style="color:#fff">23:59</b> gilt <b style="color:#fff">2+1 auf alles</b>: Leg 3 Artikel in den Warenkorb – '
            'der günstigste geht aufs Haus. Danach gelten wieder die normalen Preise.', th), '26px 24px 6px', th)
        + R(btn('Jetzt noch zugreifen', L, th), '18px 22px 6px', th)
        + R(examples(EX_ALL, th, 'Deine Preise – nur heute'), '18px 22px 6px', th)
        + R(bonus(th), '18px 20px 6px', th)
        + R(btn('Rabatt jetzt sichern', L, th), '20px 22px 8px', th)
        + R(P('Bei Vorkasse zählt deine Bestellung bis 23:59 – überweisen kannst du danach.', th, 12.5, c=th['mu']), '8px 24px 26px', th))


def deal(t, sub, a, b, tag, link, th, hot=''):
    h = (f'<div style="display:inline-block;font-size:10px;font-weight:800;letter-spacing:.16em;color:#05070F;background:{th["ac"]};border-radius:999px;padding:5px 9px;margin-bottom:8px;">{hot}</div><br>' if hot else '')
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border-collapse:separate;margin:0 0 12px;"><tr><td style="background:{th["card"]};border:1px solid {th["line"]};border-radius:16px;padding:16px 18px;font-family:{F};">'
            + h + f'<div style="font-size:16px;font-weight:800;color:{th["fg"]};">{t}</div><div style="font-size:12.5px;color:{th["ac"]};margin-top:3px;">{sub}</div>'
            + f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin-top:12px;"><tr><td style="font-family:{F};"><span style="font-size:13px;color:{th["mu"]};text-decoration:line-through;">{eur(a)}</span> <span style="font-size:24px;font-weight:800;color:{th["fg"]};">{eur(b)}</span>'
            + f'<br><span style="font-size:12px;font-weight:700;color:#FF6B85;">du sparst {eur(a-b)}</span></td>'
            + f'<td align="right" valign="middle"><a href="{link}" style="display:inline-block;background:{th["btnbg"]};color:{th["btnfg"]};text-decoration:none;font-family:{F};font-size:14px;font-weight:800;padding:12px 16px;border-radius:999px;white-space:nowrap;">{tag} &rarr;</a></td></tr></table></td></tr></table>')


def m_letzte2(local=False):
    th = TH['dark']; c = 'cyberweek-letzte'
    L = utm('/alle-produkte/', c)
    k = lambda q: utm('/warenkorb/?' + q, c)
    d1 = k('add-to-cart=65&variation_id=555&attribute_volumen=10mg&quantity=3')
    d2 = k('add-to-cart=65&variation_id=556&attribute_volumen=20mg&quantity=3')
    d3 = k('add-to-cart=393&variation_id=549&attribute_volumen=40mg&quantity=3')
    return th, L, (
        R(H('Dein Warenkorb ist schon fertig.', th, 23, 'center') + P('Ein Klick – die Gratis-Flasche ist bereits abgezogen, die Geschenke liegen schon drin. '
            'Du musst nur noch bestellen. <b style="color:#fff">Bis 23:59.</b>', th), '26px 24px 10px', th)
        + R(deal('3× Retatrutide 10 mg', '1 Flasche gratis', 239.70, 159.80, 'Sichern', d1, th, 'MEISTGEKAUFT DIESE WOCHE')
            + deal('3× Retatrutide 20 mg', '1 Flasche gratis + Injektionskit geschenkt', 449.70, 299.80, 'Sichern', d2, th)
            , '8px 20px 0', th)
        + img('nl-cw-letzte2-pens.jpg', d3, '3 Pens – du zahlst 2', th)
        + R(deal('3× Retatrutide-Pen 40 mg', '1 Pen gratis + Injektionskit, GHK-Cu & Retatrutide geschenkt', 1019.70, 679.80, 'Sichern', d3, th, 'GRÖSSTE ERSPARNIS'), '12px 20px 6px', th)
        + R(P('Lieber selbst zusammenstellen? Jede 3. ist gratis – auf <b style="color:#fff">alles</b>, frei kombinierbar.', th, 14), '8px 24px 6px', th)
        + R(btn('Alle Produkte ansehen', L, th), '12px 22px 8px', th)
        + R(bonus(th), '18px 20px 6px', th)
        + R(f'<div style="font-family:{F};font-size:14px;line-height:1.6;color:{th["lt"]};text-align:left;border-left:3px solid #FF3B5C;padding:4px 0 4px 14px;">'
            f'<b style="color:#fff">P.S.</b> Bei Vorkasse zählt nur, dass du bis 23:59 bestellst – überweisen kannst du morgen. '
            f'Die nächste Aktion dieser Größe gibt es erst im neuen Jahr.</div>', '18px 24px 28px', th))


MAILS = {
    #  key: (fn, Betreff, Preheader, Versand UTC, Zielgruppe, Name)
    'frueh': (m_frueh, 'Du bist früher dran: 2+1 auf alles ⚡', 'Für dich ab jetzt – für alle anderen erst ab Mittwoch.', '2026-12-01T17:00:00Z', 'all', 'Cyber Week 1 – Früher Zugang (Di 1.12. 18 Uhr)'),
    'live': (m_live, 'Jetzt live: 2+1 auf alles ⚡', 'Jede 3. gratis – Peptide, Pens und Zubehör. Bis Nikolaus.', '2026-12-02T07:00:00Z', 'all', 'Cyber Week 2 – Start (Mi 2.12. 8 Uhr)'),
    'nachkauf': (m_nachkauf, 'Leg nach – der 3. geht aufs Haus', 'Danke für deine Black-Week-Bestellung. Jetzt Vorrat auffüllen mit 2+1.', '2026-12-03T17:00:00Z', 'bw', 'Cyber Week 3 – Nachkauf Black-Week-Käufer (Do 3.12. 18 Uhr)'),
    'erinnerung': (m_erinnerung, 'Noch bis morgen: 2+1 auf alles', 'Danach gelten wieder die normalen Preise.', '2026-12-05T10:00:00Z', 'nb', 'Cyber Week 4 – Erinnerung (Sa 5.12. 11 Uhr)'),
    'letzte': (m_letzte, 'Noch 4 Stunden: 2+1 auf alles ⏳', 'Um 23:59 ist Schluss – jetzt noch zugreifen.', '2026-12-06T19:00:00Z', 'all', 'Cyber Week 6 – Letzte 4 Stunden (So 6.12. 20 Uhr)'),
    'letzte2': (m_letzte2, '⏳ Ab 0 Uhr zahlst du wieder voll', 'Noch 4 Stunden 2+1 – dein Warenkorb ist mit 1 Klick fertig.', '2026-12-06T19:00:00Z', 'all', 'Cyber Week 6 – Letzte 4 Stunden (So 6.12. 20 Uhr)'),
    'nikolaus': (m_nikolaus, 'Nikolaus: heute letzter Tag 2+1 🎅', 'Um 23:59 ist Schluss – jede 3. gratis.', '2026-12-06T09:00:00Z', 'all', 'Cyber Week 5 – Nikolaus (So 6.12. 10 Uhr)'),
}

if __name__ == '__main__':
    import json
    meta = {}
    for k, (fn, s, ph, at, aud, nm) in MAILS.items():
        th, L, rows = fn()
        body = wrap(img(f'nl-cw-{k}.jpg', L, s, th) + rows, th)
        open(k + '.body', 'w').write(body)
        meta[k] = dict(subject=s, preheader=ph, at=at, aud=aud, name=nm)
        hero = open(f'hero/{k}.html').read() if __import__('os').path.exists(f'hero/{k}.html') else ''
        prev = body.replace(f'<img src="{E}nl-cw-{k}.jpg"', f'<img src="hero/{k}.png"')
        open(f'm-{k}.html', 'w').write('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><body style="margin:0;background:%s">'
                                        '<div style="background:#fff;padding:12px 16px;border-bottom:1px solid #e5e5e5;font:14px -apple-system,Inter"><b>Peptrium</b><div style="font-weight:700;margin-top:3px">%s</div><div style="color:#6b7076;font-size:13px">%s</div></div>%s</body>' % (th['bg'], s, ph, prev))
    json.dump(meta, open('meta.json', 'w'), ensure_ascii=False, indent=1)
    print('ok')
