# Winterkalender LIVE: erzeugt sp-winter.php (mu-plugin) + kalender.html (mu-plugins/sp-winter/)
# python3 live.py   (Quelle des Spiels: ../tuer-spiel.html aus proto.py)
import re, os
H = os.path.dirname(os.path.abspath(__file__))
proto = open(os.path.join(H, '..', 'tuer-spiel.html')).read()
css = proto.split('<style>')[1].split('</style>')[0]
body = proto.split('<body>')[1].split('<script>')[0]
js = proto.split('<script>')[1].split('</script>')[0]
pvphp = open(os.path.join(H, 'sp-winter-vorschau.php')).read()
LOOKCSS = pvphp.split('<style id="sp-wkv-css">')[1].split('</style>')[0]


def scope(css, pre='#sp-wk '):
    out, depth, inkf, buf = [], 0, False, ''
    for ch in css:
        if ch == '{':
            sel = buf.strip()
            if depth == 0:
                inkf = sel.startswith('@keyframes')
                if not sel.startswith('@'):
                    sel = ','.join(('#sp-wk' if x.strip() in ('html', 'body', 'html,body', ':root') else pre + x.strip()) for x in sel.split(','))
            elif depth == 1 and not inkf:
                sel = ','.join(pre + x.strip() for x in sel.split(','))
            out.append(sel + '{'); buf = ''; depth += 1
        elif ch == '}':
            out.append(buf + '}'); buf = ''; depth -= 1
        else:
            buf += ch
    return ''.join(out)


C = scope(css).replace('#sp-wk html{overflow-x:clip}', '')
C += ('#sp-wk{position:relative;isolation:isolate;width:100vw;margin-left:calc(50% - 50vw);background-attachment:scroll!important;min-height:auto!important;overflow:hidden}'
      '#sp-wk .wrap{padding-top:22px}'
      '#sp-wk .ov{z-index:2147480000!important}#sp-wk canvas#fx{z-index:2147480001!important}#sp-wk .toast{z-index:2147480002!important}'
      '#sp-wk #snow{position:absolute!important;height:100%}'
      '#sp-wk button{text-transform:none;letter-spacing:normal;box-shadow:none;min-height:0;line-height:normal;font-family:Inter,sans-serif}'
      '#sp-wk h1,#sp-wk h2{color:#fff}#sp-wk a{text-decoration:none}'
      '#sp-wk .door.missed .face{transform:rotateY(-112deg)}#sp-wk .door.missed .in{filter:grayscale(1) brightness(.4)}'
      '#sp-wk .door.missed:after{content:"–";position:absolute;right:-4px;top:-4px;width:20px;height:20px;border-radius:50%;background:#4A5878;color:#fff;font:800 12px/20px Inter;text-align:center;z-index:4}'
      '#sp-wk .soon{margin:14px 0 0;padding:12px 14px;border-radius:14px;background:rgba(242,208,138,.1);border:1px solid rgba(242,208,138,.45);font:600 13.5px/1.45 Inter;color:#F2D08A;text-align:center}'
      '#sp-wk .gdpr{font-size:11px!important;color:#7D8FB3!important;margin-top:8px!important}#sp-wk .gdpr a{color:#9FB2D3;text-decoration:underline}'
      '.sp-wk-page .site-content>.ast-container{max-width:none;padding:0}'
      '.sp-wk-page #content{background:#050A16}'
      '.sp-wk-page #sp-social-fab{display:none!important}'
      'body:has(#sp-wk .ov.on) #sp-cart-fab,body:has(#sp-wk .ov.on) #wk-pv{display:none!important}')

# ---------- Markup
body = re.sub(r'\s*<div class="hd">.*?</div><span>WINTERKALENDER</span></div>', '', body, count=1, flags=re.S)
body = re.sub(r'\s*<button class="reset".*?</button>', '', body, count=1, flags=re.S)
WHY = ('<p><b>1 abgeholte Tür = 1 Schneeflocke.</b> Bestellst du mit einem Partner-Code oder über einen Partner-Link, gibt’s pro Bestellung eine Extra-Flocke (max. 1 pro Tag).</p>'
       '<table><tr><td>3 Flocken</td><td><b>Bac Water</b> gratis</td></tr><tr><td>5 Flocken</td><td><b>20 %</b> Januar-Guthaben</td></tr>'
       '<tr><td>7 Flocken</td><td><b>GHK-Cu 50 mg</b> gratis</td></tr><tr><td>10 Flocken</td><td><b>Wunschflasche</b> + 25 %</td></tr></table>'
       '<p>Die Geschenke kommen automatisch in deine nächste Bestellung ab 99 € (bis 31.1.). Die Wunschflasche suchst du dir im Warenkorb aus.</p>'
       '<p><b>Januar-Guthaben:</b> 10 % vom Wert deiner Kalender-Bestellungen (13.–24.12.), ab 5 Flocken 20 %, ab 10 Flocken 25 % – max. 50 €. Kommt am 4.1. als Code per Mail, einlösbar bis 31.1. ab 100 € Bestellwert.</p>'
       '<p><b>Wo finde ich meine Flocken?</b> Oben hier im Kalender. Sie hängen an deiner E-Mail: Auf einem anderen Handy einfach beim nächsten Türöffnen dieselbe E-Mail eingeben – dann sind alle Flocken wieder da.</p>')
body = re.sub(r'(<details class="why"><summary>.*?</summary><div>).*?(</div></details>)', lambda m: m.group(1) + WHY + m.group(2), body, count=1, flags=re.S)
body = body.replace('Geschenk gilt bei Bestellung am selben Tag ab dem Mindestwert.', 'Das Geschenk gilt bei Bestellung am selben Tag ab 99 € Warenwert.')
body = body.replace('<input id="gm" type="email"', '<input type="text" id="ghp" name="website" tabindex="-1" autocomplete="off" style="position:absolute;left:-9999px;width:1px;height:1px;opacity:0"><input id="gm" type="email" autocomplete="email"')
body = re.sub(r'(<p style="font-size:11.5px;color:#8FA3C7">)Abmelden jederzeit mit einem Klick\.',
              r'\1Mit der Anmeldung bekommst du unseren Newsletter – Abmelden jederzeit mit einem Klick. <a href="/datenschutzerklaerung/" style="color:#9FB2D3;text-decoration:underline">Datenschutz</a>.', body, count=1)
assert 'class="hd"' not in body and 'Wunschflasche' in body and 'id="ghp"' in body

# ---------- JS
i = js.index('const KEY=')
js = js[:i] + ("const W=window.SPWK||{};const TAG=W.tag||0;W.claimed=W.claimed||[];"
               "D.forEach(d=>{const n=+d.l;d.st=n<TAG?(W.claimed.indexOf(n)>=0?'past':'missed'):n==TAG?'today':'future'});\n") + js[i:]
js = js.replace("const KEY='spw_v5'", "const KEY='spw_live_'+TAG")
js = js.replace("const PAST=D.filter(d=>d.st=='past').length;\nfunction flakes(){return PAST+(st.bonus?1:0)}",
                "function flakes(){return (W.flakes||0)+((st.bonus&&!W.today)?1:0)}\n"
                "function nextTxt(n){return n<3?'Noch '+(3-n)+' bis Bac Water gratis.':n<5?'Noch '+(5-n)+' bis 20 % Januar-Guthaben.':n<7?'Noch '+(7-n)+' bis GHK-Cu 50 mg gratis.':n<10?'Noch '+(10-n)+' bis zur Wunschflasche.':'Alle Stufen erreicht 🎉'}")
assert 'nextTxt' in js, 'flakes'
js = js.replace("if(k==4){e.classList.add('ms');e.dataset.p='20 %'}if(k==9){e.classList.add('ms');e.dataset.p='25 %'}",
                "const M={2:'🎁',4:'20 %',6:'🎁',9:'🎁 25 %'};if(M[k]){e.classList.add('ms');e.dataset.p=M[k]}")
assert "const M={2:" in js
js = re.sub(r"document\.getElementById\('fls'\)\.textContent=[^;]*?;\n", "document.getElementById('fls').textContent=nextTxt(n);\n", js, count=1)
assert "textContent=nextTxt(n)" in js
js = js.replace("el.className='door '+d.sh+' c'+d.c+' '+d.sz+(d.st=='past'?' past':'')", "el.className='door '+d.sh+' c'+d.c+' '+d.sz+(d.st=='past'?' past':'')+(d.st=='missed'?' missed':'')")
js = js.replace("if(d.st=='past'){toast('Tür '+d.l+' hast du schon geöffnet ✓');return}",
                "if(d.st=='past'){toast('Tür '+d.l+' hast du schon abgeholt ✓');return}\n if(d.st=='missed'){toast('Tür '+d.l+' ist vorbei – heute wartet eine neue.');return}")
assert "ist vorbei" in js
# flkLine neu
js = re.sub(r"function flkLine\(\)\{.*?\n(?=function setClaim)",
            "function flkLine(){const n=Math.min(10,flakes()),p=n>=10?25:n>=5?20:10;\n"
            " document.getElementById('ls').textContent='❄ +1 Schneeflocke – jetzt '+flakes()+'.';\n"
            " document.getElementById('flkinfo').innerHTML='❄ <b style=\"color:#fff\">'+flakes()+' Schneeflocke'+(flakes()==1?'':'n')+'</b> · '+nextTxt(n)+' Januar-Guthaben aktuell '+p+' %.<br>'+(W.today?'Gespeichert – du siehst sie immer hier oben im Kalender.':'Wird mit deiner E-Mail gespeichert, sobald du das Geschenk abholst.')}\n",
            js, count=1, flags=re.S)
assert "Januar-Guthaben aktuell" in js
# setClaim neu (bis zur window.closeOv-Zeile)
js = re.sub(r"function setClaim\(\)\{.*?\n(?=window\.closeOv)",
            r"""function setClaim(){if(st.bonus)flkLine();const c=document.getElementById('claim'),l=document.getElementById('lock');c.disabled=false;
 if(W.today){c.textContent='Zum Shop – Geschenk einlösen';l.textContent='✓ Für dich reserviert'+(W.email?' · '+W.email:'');l.style.cssText='';c.onclick=()=>{location.href='/alle-produkte/'};return}
 l.textContent='⏳ Noch nicht reserviert';l.style.cssText='background:rgba(242,208,138,.12);border-color:rgba(242,208,138,.5);color:#F2D08A';
 if(W.user){c.textContent='Mit '+W.user+' abholen 🎁';c.onclick=()=>claim(W.user);return}
 c.textContent='Geschenk abholen 🎁';c.onclick=()=>{const g=document.getElementById('gate');g.classList.add('on');setTimeout(()=>{try{document.getElementById('gm').focus()}catch(e){}},200);
  document.getElementById('gok').onclick=()=>{const v=document.getElementById('gm').value.trim();if(!/.+@.+\..+/.test(v)){toast('Bitte E-Mail eingeben');return}claim(v)}}}
function claim(v){const c=document.getElementById('claim'),b=document.getElementById('gok');c.disabled=true;if(b)b.disabled=true;
 const fd=new URLSearchParams({action:'sp_wk_claim',email:v,day:TAG,n:W.nonce||'',website:(document.getElementById('ghp')||{}).value||''});
 fetch(W.ajax,{method:'POST',credentials:'same-origin',body:fd}).then(r=>r.json()).then(j=>{c.disabled=false;if(b)b.disabled=false;
  if(!j||!j.ok){toast((j&&j.msg)||'Das hat nicht geklappt – bitte nochmal.');return}
  W.today=true;W.flakes=j.flakes;W.email=j.email;st.mail=v;save();document.getElementById('gate').classList.remove('on');drawFlakes(-1);setClaim();buzz([30,30,60]);toast(j.msg||'✓ Reserviert')})
 .catch(()=>{c.disabled=false;if(b)b.disabled=false;toast('Keine Verbindung – bitte nochmal.')})}
""", js, count=1, flags=re.S)
assert "function claim(v)" in js and "würde jetzt" not in js
js += "\nif(!(window.SPWK||{}).tag){const s=document.createElement('div');s.className='soon';s.textContent='🔒 Der Kalender startet am Sonntag, 13.12. um 0 Uhr – Tür 13 wartet schon auf dich.';const t=document.querySelector('#sp-wk .top');if(t)t.appendChild(s)}"
js += "\nif(((window.SPWK||{}).tag||0)>24){const s=document.createElement('div');s.className='soon';s.textContent='Der Winterkalender ist vorbei – danke fürs Mitmachen! Deine Flocken-Geschenke kannst du bis 31.1. einlösen.';const t=document.querySelector('#sp-wk .top');if(t)t.appendChild(s)}"
js = js.replace("function rs(){sc0.width=innerWidth*devicePixelRatio;sc0.height=innerHeight*devicePixelRatio;fl=Array.from({length:70}", "function rs(){const k=Math.min(devicePixelRatio,2),hh=Math.min(sc0.offsetHeight||innerHeight,6000);sc0.width=(sc0.offsetWidth||innerWidth)*k;sc0.height=hh*k;fl=Array.from({length:Math.round(70*hh/innerHeight)}")
assert "hh=Math.min" in js
js += "\nsetTimeout(rs,1200);addEventListener('load',rs);"
frag = '<style id="sp-wk-css">' + C + '</style><div id="sp-wk">' + body + '</div><script>{' + js + '}</script>'
open(os.path.join(H, 'kalender.html'), 'w').write(frag)

PHP = open(os.path.join(H, 'sp-winter.tpl.php')).read().replace('/*LOOKCSS*/', LOOKCSS)
assert '.wkh.wkd{min-height:0;padding-top:46px}' in PHP
PHP = PHP.replace('.wkh.wkd{min-height:0;padding-top:46px}', '.wkh.wkd{min-height:0;padding-top:178px;padding-bottom:34px}')
open(os.path.join(H, 'sp-winter.php'), 'w').write(PHP)
print('ok', len(frag), len(PHP))
