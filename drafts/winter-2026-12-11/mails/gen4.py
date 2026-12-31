# Silvester-Erinnerung (31.12. abends) an Abonnenten ohne Bestellung heute. python3 gen4.py -> tnj3_silv_rest.body + m-nj3_silv_rest.html
import json
import gen as G
import gen2 as G2
from gen import F, E, TH, utm, R, P, btn, LOGO
from gen3 import pick, clock, _hb, topbtn, steps
from gen import info
from gen2 import PEN

HB = '#140B22'


def bottles(th):
    B = [('Retatrutide 20 mg', '149,90'), ('GLOW 70 mg', '139,90'), ('Cagrilintid 10 mg', '104,90'), ('GHK-Cu 100 mg', '74,90')]
    rows = ''.join(f'<tr><td style="padding:11px 0;border-top:1px solid {th["line"]};font-family:{F};font-size:14.5px;font-weight:700;color:#fff;">✓&nbsp; {n}</td>'
                   f'<td align="right" style="padding:11px 0;border-top:1px solid {th["line"]};font-family:{F};font-size:13px;color:{th["mu"]};white-space:nowrap;">'
                   f'<s>{p}&nbsp;€</s>&nbsp; <b style="color:#F2D08A">0&nbsp;€</b></td></tr>' for n, p in B)
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{rows}</table>'


def compare(th):
    c = lambda lab, val, col, bd: (f'<td width="50%" valign="top" style="padding:0 5px;"><div style="border:1px solid {bd};border-radius:16px;padding:14px 8px;text-align:center;font-family:{F};">'
                                    f'<div style="font-size:10.5px;font-weight:700;letter-spacing:.2em;color:{th["mu"]};">{lab}</div>'
                                    f'<div style="font-size:24px;font-weight:800;color:{col};margin-top:6px;">{val}</div></div></td>')
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>'
            + c('AB MORGEN', 'ab 250&nbsp;€', th['mu'], th['line']) + c('NUR NOCH HEUTE', 'ab 150&nbsp;€', '#F2D08A', '#8A7444') + '</tr></table>')


def m_nj3_silv_rest():
    th = TH['dark']; c = 'neujahr-silvester-rest'; L = utm('https://peptrium.com/alle-produkte/', c)
    rows = _hb(G2.head('SILVESTER', '⏳&nbsp; DIE LETZTEN STUNDEN', 'Um Mitternacht', 'ist es vorbei.', '#F2D08A',
                       'Heute legen wir dir schon ab 150&nbsp;€ eine große Flasche gratis dazu – bis 149,90&nbsp;€ Wert.'), HB)
    rows += R(clock(th, '23:59', 'SILVESTER-SPECIAL ENDET HEUTE UM', '#F2D08A'), '0 24px 18px', th).replace(f'background:{th["bg"]}', f'background:{HB}')
    rows += topbtn('Jetzt noch sichern →', L, th, HB)
    rows += _hb(pick('nl-nj3-pick-silv.jpg', 'nj-pick-silv.png', L, 'Nur heute ab 150 €: Retatrutide 20 mg, GHK-Cu 100 mg, Cagrilintid oder GLOW gratis'), HB)
    rows += R(compare(th), '26px 19px 6px', th)
    rows += R(G.EY('IN 2 MINUTEN ERLEDIGT', th, 'center'), '26px 24px 10px', th)
    rows += R(steps(th), '0 16px 8px', th)
    rows += R(info(th, PEN), '20px 24px 4px', th)
    rows += R(btn('Große Flasche aussuchen →', L, th), '22px 22px 8px', th)
    rows += R(P('Bei Vorkasse zählt der Bestelltag: bestellen bis 23:59, überweisen kannst du danach. Solange der Vorrat reicht.', th, 12.5, c=th['mu']), '8px 24px 6px', th)
    rows += R(P('Guten Rutsch – wir sehen uns 2027. 🥂', th, 14.5, c=th['lt']), '10px 24px 28px', th)
    return th, rows


MAILS = {'nj3_silv_rest': (m_nj3_silv_rest, 'Nur noch bis Mitternacht ⏳', 'Die große Flasche ab 150 € – danach erst wieder ab 250 €.')}

if __name__ == '__main__':
    for k, (fn, s, ph) in MAILS.items():
        th, rows = fn(); body = G.wrap(rows, th)
        open(f't{k}.body', 'w').write(body)
        prev = body.replace(LOGO, 'hero/logo.png').replace(f'{E}nl-nj3-pick-silv.jpg', 'hero/nj-pick-silv.png')
        open(f'm-{k}.html', 'w').write('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><body style="margin:0;background:%s">'
            '<div style="background:#fff;padding:12px 16px;border-bottom:1px solid #e5e5e5;font:14px -apple-system,Inter"><b>Peptrium</b><div style="font-weight:700;margin-top:3px">%s</div><div style="color:#6b7076;font-size:13px">%s</div></div>%s</body>' % (th['bg'], s, ph, prev))
        json.dump({'subject': s, 'preheader': ph}, open(f'meta-{k}.json', 'w'), ensure_ascii=False)
    print('ok')
