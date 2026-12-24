# Neujahr v3 (24.12.): neue Start-Mail mit Flaschen-Auswahl als Bild. python3 gen3.py -> tnj3_start.body + m-nj3_start.html
# Bilder: hero/nj-pick.html?small|big -> hero/nj-pick-*.png -> uploads/sp-email/nl-nj3-pick-small.jpg / -big.jpg
import json, os
import gen as G
import gen2 as G2
from gen import F, E, TH, utm, R, P, btn, info, LOGO
from gen2 import head, HB, PEN

def pick(name, src, link, alt):
    return G2.scene(name, src, link, alt)

def steps(th):
    S = [('1', 'Ab 150&nbsp;€ einkaufen', 'Ganz normal, wie immer.'), ('2', 'Flasche wählen', 'Im Warenkorb erscheint deine Auswahl.'), ('3', 'Für 0 € dabei', 'Sie kommt mit in dein Paket.')]
    cells = ''.join(f'<td width="33%" valign="top" style="padding:0 5px;text-align:center;font-family:{F};">'
                    f'<div style="width:34px;height:34px;line-height:34px;border-radius:50%;margin:0 auto;background:#F2D08A;color:#1A1406;font-weight:800;font-size:15px;">{n}</div>'
                    f'<div style="font-size:13.5px;font-weight:700;color:#fff;margin-top:9px;line-height:1.25;">{t}</div>'
                    f'<div style="font-size:12px;color:{th["mu"]};margin-top:4px;line-height:1.4;">{d}</div></td>' for n, t, d in S)
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>{cells}</tr></table>'

def m_nj3_start():
    th = TH['dark']; c = 'neujahr-start'; L = utm('https://peptrium.com/alle-produkte/', c)
    rows = head('NEUJAHRS-AKTION', '🎁&nbsp; 25.12. – 3.1.', 'Such dir eine', 'Flasche aus.', '#F2D08A', 'Ab 150 € legen wir eine gratis dazu – du entscheidest, welche.')
    rows += R(btn('Jetzt aussuchen →', L, th), '0 22px 22px', th).replace(f'bgcolor="{th["bg"]}"', f'bgcolor="{HB}"').replace(f'background:{th["bg"]}', f'background:{HB}')
    rows += pick('nl-nj3-pick-small.jpg', 'nj-pick-small.png', L, 'Ab 150 €: Retatrutide 10 mg, GHK-Cu 50 mg, MOTS-c 10 mg oder BPC-157 gratis')
    rows += pick('nl-nj3-pick-big.jpg', 'nj-pick-big.png', L, 'Ab 250 €: Retatrutide 20 mg, GHK-Cu 100 mg, Cagrilintid oder GLOW gratis')
    rows += R(G.EY('SO EINFACH GEHT’S', th, 'center'), '26px 24px 10px', th)
    rows += R(steps(th), '0 16px 8px', th)
    rows += R(info(th, '🎆 <b style="color:#fff">Silvester:</b> Am 31.12. haben wir noch ein kleines Special für dich – schau an dem Tag in dein Postfach.'), '22px 24px 6px', th)
    rows += R(info(th, PEN), '12px 24px 6px', th)
    rows += R(btn('Flasche aussuchen →', L, th), '20px 22px 8px', th)
    rows += R(P('Gilt bis 3.1., solange der Vorrat reicht. Bei Vorkasse zählt der Bestelltag. Versand in 2 Werktagen, diskret verpackt.', th, 12.5, c=th['mu']), '8px 24px 28px', th)
    return th, rows

MAILS = {'nj3_start': (m_nj3_start, 'Such dir eine Flasche aus 🎁', 'Ab 150 € gratis dazu – bis 149,90 € Wert. Nur bis 3.1.')}

if __name__ == '__main__':
    for k, (fn, s, ph) in MAILS.items():
        th, rows = fn(); body = G.wrap(rows, th)
        open(f't{k}.body', 'w').write(body)
        prev = body.replace(LOGO, 'hero/logo.png').replace(f'{E}nl-nj3-pick-small.jpg', 'hero/nj-pick-small.png').replace(f'{E}nl-nj3-pick-big.jpg', 'hero/nj-pick-big.png')
        open(f'm-{k}.html', 'w').write('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><body style="margin:0;background:%s">'
            '<div style="background:#fff;padding:12px 16px;border-bottom:1px solid #e5e5e5;font:14px -apple-system,Inter"><b>Peptrium</b><div style="font-weight:700;margin-top:3px">%s</div><div style="color:#6b7076;font-size:13px">%s</div></div>%s</body>' % (th['bg'], s, ph, prev))
        json.dump({'subject': s, 'preheader': ph}, open(f'meta-{k}.json', 'w'), ensure_ascii=False)
    print('ok')
