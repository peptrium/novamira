# Partner-Aktivierungsmail Cyber Week (wp_mail, transaktional an Partner). python3 gen.py -> vorschau.html (Beispiel Leon)
F="-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,Helvetica,Arial,sans-serif"
U='https://peptrium.com/wp-content/uploads/';C=U+'sp-partner/cw/'
def mail(vorname,code,aff):
    link=f'https://peptrium.com/?ref={aff}'
    li=lambda t:f'<tr><td width="26" valign="top" style="padding:6px 0;color:#3BE8FF;font-weight:800;">✓</td><td style="padding:6px 0;font-size:15px;line-height:1.5;color:#C3CBE0;">{t}</td></tr>'
    story=lambda f,t:f'<td width="25%" valign="top" style="padding:0 4px;"><a href="{C}{f}.jpg" style="text-decoration:none;"><img src="{C}{f}.jpg" width="130" alt="{t}" style="display:block;width:100%;height:auto;border-radius:10px;border:1px solid #1A2240;"><div style="font-size:11px;color:#8C97B3;text-align:center;margin-top:6px;">{t}</div></a></td>'
    return f'''<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body style="margin:0;background:#05070F;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#05070F;"><tr><td align="center"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:600px;font-family:{F};">
<tr><td style="padding:22px 22px 0;"><img src="{U}2026/08/IMG_2644-cropped-300x300.png" width="30" height="30" alt="" style="vertical-align:middle;"><span style="vertical-align:middle;margin-left:8px;font-size:12px;font-weight:800;letter-spacing:.3em;color:#E6E8EB;">PEPTRIUM · PARTNER</span></td></tr>
<tr><td style="padding:30px 22px 6px;"><div style="font-size:11px;font-weight:700;letter-spacing:.28em;color:#3BE8FF;">CYBER WEEK · MI 2.12. – SO 6.12.</div>
<div style="font-size:30px;line-height:1.15;font-weight:800;color:#FFFFFF;margin-top:10px;">Hey {vorname}, ab Mittwoch gilt 2+1 auf alles.</div>
<div style="font-size:15px;line-height:1.6;color:#C3CBE0;margin-top:12px;">Die Black Week war unsere bisher stärkste Aktion. Direkt danach geht es weiter: In der Cyber Week ist jede 3. Flasche gratis – auf Peptide, Pens und Zubehör. Für dich ist das die beste Woche, um deine Follower auf Peptrium zu bringen. Alles, was du dafür brauchst, findest du hier.</div></td></tr>
<tr><td style="padding:14px 22px 0;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#0C1226;border:1px solid #1A2240;border-radius:16px;"><tr><td style="padding:16px 18px;">
<div style="font-size:11px;font-weight:700;letter-spacing:.24em;color:#3BE8FF;margin-bottom:6px;">DEINE VORTEILE</div><table role="presentation" width="100%" cellpadding="0" cellspacing="0">
{li('<b style="color:#fff">Früher Zugang über deinen Link:</b> Wer am Dienstag, 1.12. über deinen Link kommt, kann schon ab 18 Uhr mit 2+1 bestellen – alle anderen erst ab Mittwoch.')}
{li('<b style="color:#fff">+5 % Provision</b> auf jede Bestellung mit 2+1.')}
{li('Beispiel bei 20 %: 3× Retatrutide-Pen 20 mg für 529,80 € → <b style="color:#fff">132,45 € für dich</b>.')}
{li('Dein Code sorgt dafür, dass jede Bestellung sicher bei dir landet – auch wenn jemand das Gerät wechselt.')}
</table></td></tr></table></td></tr>
<tr><td style="padding:16px 22px 0;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border:1.5px dashed #3BE8FF;border-radius:14px;"><tr><td style="padding:14px 16px;">
<div style="font-size:11px;font-weight:700;letter-spacing:.2em;color:#8C97B3;">DEIN LINK</div><div style="font-size:16px;font-weight:700;color:#FFFFFF;margin-top:4px;word-break:break-all;">{link}</div>
<div style="font-size:11px;font-weight:700;letter-spacing:.2em;color:#8C97B3;margin-top:12px;">DEIN CODE</div><div style="font-size:22px;font-weight:800;letter-spacing:.06em;color:#FFFFFF;margin-top:4px;">{code}</div></td></tr></table></td></tr>
<tr><td style="padding:22px 22px 0;"><div style="font-size:11px;font-weight:700;letter-spacing:.24em;color:#8C97B3;margin-bottom:10px;">STORY-VORLAGEN (ZUM SPEICHERN ANTIPPEN)</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>{story('Story-1-Frueher-Zugang','Di: Früher Zugang')}{story('Story-2-Jetzt-live','Mi: Jetzt live')}{story('Story-3-Pens','Do/Fr: Pens')}{story('Story-4-Nikolaus','So: Letzter Tag')}</tr></table>
<div style="font-size:13px;line-height:1.55;color:#8C97B3;margin-top:12px;">Auf Story 2 und 3 steht „DEIN-CODE“ – einfach mit <b style="color:#fff">{code}</b> überkleben. Auf TikTok bitte keine Wirkstoffnamen nennen, die Vorlagen zeigen sie nur angedeutet.</div></td></tr>
<tr><td style="padding:20px 22px 0;"><a href="{C}Partner-Info-Cyber-Week.jpg" style="display:block;background:#FFFFFF;color:#05070F;text-align:center;text-decoration:none;font-size:16px;font-weight:800;padding:17px;border-radius:999px;">Infoblatt mit allen Details ansehen →</a></td></tr>
<tr><td style="padding:22px 22px 0;"><div style="font-size:11px;font-weight:700;letter-spacing:.24em;color:#8C97B3;margin-bottom:6px;">WANN WAS POSTEN</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="font-size:14px;color:#C3CBE0;">
<tr><td style="padding:7px 0;border-bottom:1px solid #1A2240;color:#fff;font-weight:700;width:110px;">Di 1.12.</td><td style="padding:7px 0;border-bottom:1px solid #1A2240;">Ab Mittag: „Über meinen Link schon heute 18 Uhr“</td></tr>
<tr><td style="padding:7px 0;border-bottom:1px solid #1A2240;color:#fff;font-weight:700;">Mi 2.12.</td><td style="padding:7px 0;border-bottom:1px solid #1A2240;">„Jetzt live: jede 3. gratis“</td></tr>
<tr><td style="padding:7px 0;border-bottom:1px solid #1A2240;color:#fff;font-weight:700;">Do/Fr</td><td style="padding:7px 0;border-bottom:1px solid #1A2240;">„3 Pens, einer gratis“</td></tr>
<tr><td style="padding:7px 0;color:#fff;font-weight:700;">So 6.12.</td><td style="padding:7px 0;">„Nikolaus: heute letzter Tag“ – bis 23:59</td></tr></table></td></tr>
<tr><td style="padding:22px 22px 30px;"><div style="font-size:14px;line-height:1.6;color:#C3CBE0;">Fragen oder Wünsche für eigene Vorlagen? Antworte einfach auf diese Mail oder melde dich bei deinem Creator Manager.</div>
<div style="font-size:11px;line-height:1.6;color:#5E6886;margin-top:22px;">Alle Produkte ausschließlich für Laborforschungszwecke. Nicht für den menschlichen oder veterinärmedizinischen Gebrauch.</div></td></tr>
</table></td></tr></table></body></html>'''
if __name__=='__main__':
    open('vorschau.html','w').write(mail('Leon','LEEON10',46))
    import json,sys
    if len(sys.argv)>1: print(json.dumps({'tpl':mail('{{VORNAME}}','{{CODE}}','{{AFF}}')}))
