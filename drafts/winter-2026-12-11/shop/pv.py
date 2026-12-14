# Shop-Vorschau Winter: erzeugt sp-winter-vorschau.php (mu-plugin) + kalender-frag.html (mu-plugins/sp-winter/)
# python3 pv.py
import re, sys, os
sys.path.insert(0, '..')
H = os.path.dirname(os.path.abspath(__file__))
proto = open(os.path.join(H, '..', 'tuer-spiel.html')).read()
css = proto.split('<style>')[1].split('</style>')[0]
body = proto.split('<body>')[1].split('<script>')[0]
js = proto.split('<script>')[1].split('</script>')[0]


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


C = scope(css)
C = C.replace('#sp-wk html{overflow-x:clip}', '')
C += ('#sp-wk{position:relative;isolation:isolate;width:100vw;margin-left:calc(50% - 50vw);background-attachment:scroll!important;min-height:auto!important;overflow:hidden}'
      '#sp-wk .wrap{padding-top:22px}'
      '#sp-wk .ov{z-index:2147480000!important}#sp-wk canvas#fx{z-index:2147480001!important}#sp-wk .toast{z-index:2147480002!important}'
      '#sp-wk #snow{position:absolute!important;height:100%}'
      '#sp-wk button{text-transform:none;letter-spacing:normal;box-shadow:none;min-height:0;line-height:normal;font-family:Inter,sans-serif}'
      '#sp-wk h1,#sp-wk h2{color:#fff}#sp-wk a{text-decoration:none}'
      '.sp-wk-page .site-content>.ast-container{max-width:none;padding:0}'
      '.sp-wk-page #content{background:#050A16}'
      '.sp-wk-page #sp-social-fab{display:none!important}'
      'body:has(#sp-wk .ov.on) #sp-cart-fab,body:has(#sp-wk .ov.on) #wk-pv{display:none!important}')
# Markup: Logo-Zeile weg (Shop-Kopf hat das Logo), Reset-Text
body = re.sub(r'\s*<div class="hd">.*?</div><span>WINTERKALENDER</span></div>', '', body, count=1, flags=re.S)
body = body.replace('Prototyp zurücksetzen', 'Vorschau zurücksetzen')
body = body.replace("localStorage.removeItem('spw_v5')", "localStorage.removeItem('spw_pv_'+(window.SPWK_TAG||14))")
body = body.replace('Bestätigungslink kommt per Mail – das Geschenk von heute gilt trotzdem sofort.</p>',
                    'Bestätigungslink kommt per Mail – das Geschenk von heute gilt trotzdem sofort.<br><b style="color:#F2D08A">Vorschau: es wird nichts gespeichert oder gesendet.</b></p>')
assert 'class="hd"' not in body
# JS: Tag aus der Vorschau, eigener Speicher pro Tag, echter Shop-Link
i = js.index('const KEY=')
js = js[:i] + "const TAG=window.SPWK_TAG||14;D.forEach(d=>{const n=+d.l;d.st=n<TAG?'past':n==TAG?'today':'future'});\n" + js[i:]
js = js.replace("const KEY='spw_v5'", "const KEY='spw_pv_'+TAG")
js = js.replace("c.onclick=()=>toast('→ würde jetzt den Shop öffnen')", "c.onclick=()=>{location.href='/alle-produkte/'}")
assert "würde jetzt" not in js
# D (Türdaten mit Bildern) steht im Body-Script ganz oben -> unverändert
frag = '<style id="sp-wk-css">' + C + '</style><div id="sp-wk">' + body + '</div><script>{' + js + '}</script>'
open(os.path.join(H, 'kalender-frag.html'), 'w').write(frag)

PHP = r'''<?php
/**
 * Plugin Name: SP Winter – Vorschau
 * Description: (2026-12-12) Nur-Ansicht-Vorschau der Winteraktion (Adventskalender 14.–24.12.) für den Betreiber.
 *   Aktiv nur mit Vorschau-Cookie: /?sp_wk=vorschau&k=<token>&tag=14..24 ; /?sp_wk=aus beendet.
 *   Zeigt Winter-Look (Leiste, Startseiten-Hero, Kategorie-Streifen, Kaufbox-Hinweis, Warenkorb-Fortschritt, Kalender-Button)
 *   und die Seite /winterkalender/ (Spiel aus mu-plugins/sp-winter/kalender-frag.html). Keine echten Reservierungen/Preise.
 *   Normale Besucher sehen nichts (Cookie umgeht den Seiten-Cache).
 */
if (!defined('ABSPATH')) exit;

function sp_wkv_token() {
    $t = get_option('sp_wkv_token');
    if (!$t) { $t = strtolower(wp_generate_password(10, false, false)); update_option('sp_wkv_token', $t, false); }
    return $t;
}
function sp_wkv_tag() {
    $c = isset($_COOKIE['sp_wk_pv']) ? (int) $_COOKIE['sp_wk_pv'] : 0;
    return ($c >= 14 && $c <= 24) ? $c : 0;
}
function sp_wkv_is_page() {
    $p = isset($_SERVER['REQUEST_URI']) ? strtok((string) $_SERVER['REQUEST_URI'], '?') : '';
    return (bool) preg_match('~^/winterkalender/?$~', $p);
}

add_action('init', function () {
    if (empty($_GET['sp_wk'])) return;
    $v = sanitize_key($_GET['sp_wk']);
    if ($v === 'aus') {
        setcookie('sp_wk_pv', '', time() - 3600, '/', '', is_ssl(), true);
        wp_safe_redirect(home_url('/')); exit;
    }
    if ($v === 'vorschau' && isset($_GET['k']) && hash_equals(sp_wkv_token(), (string) $_GET['k'])) {
        $t = isset($_GET['tag']) ? max(14, min(24, (int) $_GET['tag'])) : 14;
        setcookie('sp_wk_pv', (string) $t, time() + DAY_IN_SECONDS, '/', '', is_ssl(), true);
        $_COOKIE['sp_wk_pv'] = (string) $t;
        nocache_headers();
        $to = (isset($_GET['zu']) && $_GET['zu'] === 'kalender') ? home_url('/winterkalender/') : home_url('/');
        wp_safe_redirect($to); exit;
    }
}, 1);

add_action('template_redirect', function () {
    if (isset($_COOKIE['sp_wk_pv']) && !defined('DONOTCACHEPAGE')) define('DONOTCACHEPAGE', true);
}, 0);

add_filter('body_class', function ($c) {
    if (sp_wkv_tag()) { $c[] = 'sp-wkv'; if (sp_wkv_is_page()) { $c[] = 'sp-wk-page'; $c = array_diff($c, ['error404']); } }
    return $c;
});

/* /winterkalender/ in der Vorschau */
add_action('template_redirect', function () {
    if (!sp_wkv_tag() || !sp_wkv_is_page()) return;
    global $wp_query;
    $wp_query->is_404 = false;
    status_header(200);
    add_filter('pre_get_document_title', function () { return 'Winterkalender – 11 Türen bis Heiligabend | Peptrium'; }, 99);
    add_filter('wp_robots', function ($r) { $r['noindex'] = true; $r['nofollow'] = true; return $r; }, 99);
    add_action('wp_head', function () {
        echo '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Sora:wght@600;700;800&family=Playfair+Display:ital,wght@1,700&display=swap">';
    }, 5);
    $f = WPMU_PLUGIN_DIR . '/sp-winter/kalender-frag.html';
    get_header();
    echo '<script>window.SPWK_TAG=' . (int) sp_wkv_tag() . ';</script>';
    echo is_readable($f) ? file_get_contents($f) : '<p style="padding:40px;text-align:center">Kalender-Datei fehlt.</p>';
    get_footer();
    exit;
}, 2);

add_action('wp_footer', function () {
    $tag = sp_wkv_tag();
    if (!$tag || is_admin()) return;
    $base = home_url('/?sp_wk=vorschau&k=' . sp_wkv_token() . '&tag=');
    $cfg = [
        'tag'  => $tag,
        'home' => is_front_page(),
        'page' => sp_wkv_is_page(),
        'co'   => function_exists('is_checkout') && (is_checkout() || is_cart()),
        'off'  => home_url('/?sp_wk=aus'),
        'base' => $base,
        'min'  => 99,
        'v1'   => content_url('uploads/sp-hw/v-1056.webp'),
        'v2'   => content_url('uploads/sp-hw/v-r20.webp'),
    ];
    ?>
<style id="sp-wkv-css">
#sp-top-banner.wk{background:linear-gradient(90deg,#0B1630,#16306A,#0B1630)!important;color:#DCE9FF!important;border-bottom:1px solid rgba(242,208,138,.25)}
#sp-top-banner.wk>*:not(.wk-tb){display:none!important}
.wk-tb{display:flex;align-items:center;justify-content:center;gap:8px;height:100%;font:700 10.5px/1 Sora,Inter,sans-serif;letter-spacing:.18em;text-transform:uppercase;white-space:nowrap;color:#DCE9FF;text-decoration:none!important}
.wk-tb b{color:#F2D08A}
.wkh{position:relative;overflow:hidden;text-align:center;color:#fff;background:radial-gradient(120% 70% at 70% 0%,#1C3566 0%,#0B1630 48%,#070D1C 100%);padding:34px 18px 0;min-height:620px}
.wkh canvas{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;z-index:1}
.wkh>*{position:relative;z-index:2}
.wkh .pl{display:inline-flex;gap:8px;border:1px solid rgba(242,208,138,.55);border-radius:999px;padding:8px 13px;font:700 10px/1 Sora,sans-serif;letter-spacing:.24em;color:#F2D08A;background:rgba(242,208,138,.08)}
.wkh h2{font:800 40px/1.02 Sora,sans-serif!important;letter-spacing:-.045em;margin:18px 0 0!important;color:#fff!important}
.wkh h2 span{background:linear-gradient(100deg,#FFF1C9,#F2D08A 40%,#D9A84A 75%,#F7DE9E);-webkit-background-clip:text;background-clip:text;color:transparent}
.wkh .sb{font:500 15px/1.5 Sora,sans-serif;color:#C9D6EE;margin:12px auto 0;max-width:330px}
.wkh .sc{position:relative;height:250px;margin-top:10px}
.wkh .dr{position:absolute;left:50%;top:20px;width:120px;height:160px;margin-left:-60px;perspective:500px;z-index:3}
.wkh .dr i{position:absolute;inset:0;border-radius:14px;background:radial-gradient(circle at 50% 45%,#FFF3D2,#E7B85A 55%,#8A6420);box-shadow:0 0 70px rgba(242,208,138,.6)}
.wkh .dr b{position:absolute;inset:0;border-radius:14px;border:2px solid rgba(242,208,138,.85);background:linear-gradient(160deg,#1C3A70,#0E1E42);transform-origin:left center;transform:rotateY(-48deg);display:flex;align-items:center;justify-content:center;font:800 52px Sora,sans-serif;color:#fff;animation:wkdoor 3.2s ease-in-out infinite}
@keyframes wkdoor{0%,100%{transform:rotateY(-40deg)}50%{transform:rotateY(-62deg)}}
.wkh .sc img{position:absolute!important;bottom:34px;height:150px!important;width:auto!important;max-width:none!important;margin:0!important;filter:drop-shadow(0 14px 18px rgba(0,0,0,.6));opacity:.75;z-index:2}
.wkh .sc img.va{left:4%!important;right:auto!important}.wkh .sc img.vb{right:4%!important;left:auto!important}
.wkh .hl{position:absolute;left:-10%;right:-10%;bottom:-48px;height:110px;border-radius:50% 50% 0 0;background:#DDE8F8;opacity:.92;z-index:4}
.wkh .hl2{position:absolute;left:-20%;right:30%;bottom:-26px;height:100px;border-radius:50% 50% 0 0;background:#1A2E58;z-index:1}
.wkh .bt{background:#070D1C;margin:0 -18px;padding:20px 18px 26px;position:relative;z-index:5}
.wkh .cta,.wkh .cta:hover{display:flex;align-items:center;justify-content:center;height:56px;border-radius:999px;background:linear-gradient(90deg,#F7DE9E,#E7B85A);color:#2A1C05!important;font:800 16px/1 Sora,sans-serif;text-decoration:none!important;max-width:420px;margin:0 auto}
.wkh .cd{font:600 12.5px/1 Sora,sans-serif;color:#9FB2D3;margin-top:13px;font-variant-numeric:tabular-nums}.wkh .cd b{color:#fff}
.wkh .fk,.wkh .fk:hover{display:block;max-width:420px;margin:16px auto 0;padding:12px 12px 13px;border:1px solid rgba(185,204,238,.22);border-radius:16px;background:rgba(255,255,255,.04);text-decoration:none!important;color:#B9CCEE}.wkh .fk .fh{display:block;font:700 13px/1.3 Sora,sans-serif;color:#fff;margin-bottom:9px}.wkh .fk .fl{display:grid;grid-template-columns:1fr 1fr;gap:6px}.wkh .fk .fl i{font:600 11.5px/1.2 Sora,sans-serif;font-style:normal;color:#DCE6F7;background:rgba(185,204,238,.1);border-radius:10px;padding:8px 4px}.wkh .fk .fl i b{color:#F3D58A}@media(min-width:768px){.wkh .fk .fl{grid-template-columns:repeat(4,auto)}.wkh.wkd .fk{margin-left:0;display:inline-block;max-width:none}.wkh .fk .fl i{white-space:nowrap;padding:8px 10px}}.sp-hero2 .wkh .bt{padding-bottom:84px}
.wkh.wkd{min-height:0;padding-top:46px}.wkh.wkd .in{max-width:1100px;margin:0 auto;display:flex;align-items:center;gap:40px;text-align:left}
.wkh.wkd .in>div:first-child{flex:1}.wkh.wkd .sb{margin-left:0}.wkh.wkd .sc{flex:0 0 420px;height:340px}.wkh.wkd .bt{background:none;margin:22px 0 0;padding:0}.wkh.wkd .cta{margin:0;max-width:340px}
.wkh.wkd h2{font-size:58px!important}
.sp-hero2.wk .sp-hero2-img-wrap>picture,.sp-hero2.wk .sp-hero2-text,.sp-hero2.wk .sp-hero2-cta-wrap{display:none!important}
.sp-hero2.wk .sp-hero2-img-wrap{height:auto!important;background:#070D1C!important}
.wk-strip{display:flex;align-items:center;gap:12px;margin:0 0 16px;background:radial-gradient(90% 140% at 50% 0%,#1C3566,#0B1630 70%);color:#fff;border-radius:18px;padding:14px 16px;border:1px solid rgba(242,208,138,.3);text-decoration:none!important}
.wk-strip .n{flex:0 0 46px;height:56px;border-radius:10px;background:linear-gradient(135deg,#F7DE9E,#C99A3D);color:#2A1C05;font:800 20px/56px Sora,sans-serif;text-align:center;box-shadow:0 0 24px rgba(242,208,138,.45)}
.wk-strip .t{flex:1;font:700 14px/1.3 Sora,sans-serif}.wk-strip .t small{display:block;font:500 12px/1.4 Sora,sans-serif;color:#B9CCEE;margin-top:3px}
.wk-strip .a{font:800 13px Sora,sans-serif;color:#F2D08A;white-space:nowrap}
.wk-bb{display:flex;gap:12px;align-items:center;margin:14px 0 6px;background:radial-gradient(90% 140% at 50% 0%,#1C3566,#0B1630 72%);color:#fff;border-radius:16px;padding:14px 15px;text-decoration:none!important}
.wk-bb .n{flex:0 0 40px;height:50px;border-radius:9px;background:linear-gradient(135deg,#F7DE9E,#C99A3D);color:#2A1C05;font:800 17px/50px Sora,sans-serif;text-align:center}
.wk-bb .t{flex:1;font:700 13.5px/1.35 Sora,sans-serif}.wk-bb .t small{display:block;font:500 12px/1.4 Sora,sans-serif;color:#B9CCEE;margin-top:2px}
.wk-bb .a{font:800 12.5px Sora,sans-serif;color:#F2D08A;white-space:nowrap}
.wk-cbox{margin:0 0 12px;background:#0B1630;color:#fff;border-radius:14px;padding:12px 13px}
.wk-cbox .r{display:flex;gap:10px;align-items:center}.wk-cbox .n{flex:0 0 34px;height:42px;border-radius:8px;background:linear-gradient(135deg,#F7DE9E,#C99A3D);color:#2A1C05;font:800 15px/42px Sora,sans-serif;text-align:center}
.wk-cbox .t{flex:1;font:700 13.5px/1.35 Sora,sans-serif}.wk-cbox .t small{display:block;font:500 12px/1.4 Sora,sans-serif;color:#B9CCEE}
.wk-cbox .bar{height:6px;border-radius:9px;background:#1A2C55;margin-top:10px;overflow:hidden}.wk-cbox .bar i{display:block;height:100%;background:linear-gradient(90deg,#F7DE9E,#E7B85A);border-radius:9px}
.wk-cbox a{color:#F2D08A!important;font-weight:800;text-decoration:none!important;white-space:nowrap}
.wk-cbox.ok .bar i{background:#3DDC84}
#wk-fab{position:fixed;left:10px;bottom:calc(86px + env(safe-area-inset-bottom,0px));z-index:9990;width:50px;height:58px;border-radius:12px;background:linear-gradient(135deg,#F7DE9E,#C99A3D);color:#2A1C05!important;text-decoration:none!important;display:flex;flex-direction:column;align-items:center;justify-content:center;box-shadow:0 0 0 3px rgba(11,22,48,.9),0 10px 26px rgba(0,0,0,.4),0 0 30px rgba(242,208,138,.55);animation:wkfab 2.6s ease-in-out infinite}
#wk-fab b{font:800 19px/1 Sora,sans-serif}#wk-fab small{font:800 8px/1 Sora,sans-serif;letter-spacing:.14em;margin-top:4px}
@keyframes wkfab{0%,100%{transform:translateY(0) rotate(-3deg)}50%{transform:translateY(-4px) rotate(3deg)}}
body.sp-cd-on #wk-fab,body.sp-bar-on #wk-fab{display:none}
#wk-pv{position:fixed;right:10px;top:calc(env(safe-area-inset-top,0px) + 120px);z-index:9995;font:800 10px/1 Sora,sans-serif;letter-spacing:.1em}
#wk-pv>button{background:#F2D08A!important;color:#2A1C05!important;border:0!important;border-radius:999px!important;padding:8px 11px!important;box-shadow:0 6px 18px rgba(0,0,0,.35)!important;font:800 10px/1 Sora,sans-serif!important;letter-spacing:.08em!important;text-transform:none!important;min-height:0!important;cursor:pointer}
#wk-pv .dd{display:none;position:absolute;right:0;top:34px;background:#0B1630;border:1px solid rgba(242,208,138,.4);border-radius:14px;padding:10px;width:214px;box-shadow:0 14px 34px rgba(0,0,0,.45)}
#wk-pv.on .dd{display:block}#wk-pv .dd p{margin:0 0 8px;color:#B9CCEE;font:600 11px/1.4 Sora,sans-serif;letter-spacing:0}
#wk-pv .g{display:grid;grid-template-columns:repeat(4,1fr);gap:5px}
#wk-pv .g a{display:block;text-align:center;padding:8px 0;border-radius:8px;background:#16306A;color:#fff!important;text-decoration:none!important;font:800 12px/1 Sora,sans-serif}
#wk-pv .g a.on{background:#F2D08A;color:#2A1C05!important}
#wk-pv .o{display:block;margin-top:9px;text-align:center;color:#9FB2D3!important;font:600 11px Sora,sans-serif;letter-spacing:0;text-decoration:none!important}
</style>
<script id="sp-wkv-js">
(function(){var C=<?php echo wp_json_encode($cfg); ?>;var T=C.tag;
function fm(n){return n.toFixed(2).replace('.',',')+' €';}
function cdTxt(){var s=(function(){try{var o={};new Intl.DateTimeFormat('en-GB',{timeZone:'Europe/Berlin',hour:'2-digit',minute:'2-digit',second:'2-digit',hourCycle:'h23'}).formatToParts(new Date()).forEach(function(x){o[x.type]=+x.value;});return Math.max(0,86400-(o.hour*3600+o.minute*60+o.second));}catch(e){var n=new Date(),m=new Date(n);m.setHours(24,0,0,0);return Math.max(0,Math.floor((m-n)/1000));}})();function p(v){return (v<10?'0':'')+v;}return p(Math.floor(s/3600))+':'+p(Math.floor(s%3600/60))+':'+p(s%60);}
function claimed(){try{var s=JSON.parse(localStorage.getItem('spw_pv_'+T)||'{}');return !!s.mail;}catch(e){return false;}}
var NEXT=T<24?('Morgen: Tür '+(T+1)):'Heute: die letzte Tür';
function pv(){if(document.getElementById('wk-pv'))return;var d=document.createElement('div');d.id='wk-pv';var g='';for(var i=14;i<=24;i++)g+='<a class="'+(i==T?'on':'')+'" href="'+C.base+i+(C.page?'&zu=kalender':'')+'">'+i+'.</a>';
 d.innerHTML='<button type="button">❄ VORSCHAU · '+T+'.12. ▾</button><div class="dd"><p>Tag simulieren (nur für dich sichtbar):</p><div class="g">'+g+'</div><a class="o" href="'+C.off+'">Vorschau beenden ✕</a></div>';document.body.appendChild(d);d.querySelector('button').onclick=function(){d.classList.toggle('on');};}
function banner(){var tb=document.getElementById('sp-top-banner');if(!tb)return;tb.classList.add('wk');if(!tb.querySelector('.wk-tb')){var a=document.createElement('a');a.className='wk-tb';a.href='/winterkalender/';a.innerHTML='❄ <b>Tür '+T+' ist offen</b> · ab 99 € gratis →';tb.appendChild(a);}}
function fab(){if(C.page||C.co||document.getElementById('wk-fab'))return;var a=document.createElement('a');a.id='wk-fab';a.href='/winterkalender/';a.innerHTML='<b>'+T+'</b><small>ÖFFNEN</small>';a.setAttribute('aria-label','Winterkalender – Tür '+T+' öffnen');document.body.appendChild(a);}
function snow(cv){var x=cv.getContext('2d'),k=devicePixelRatio||1,f=[];function rs(){cv.width=cv.offsetWidth*k;cv.height=cv.offsetHeight*k;f=[];for(var i=0;i<46;i++)f.push({x:Math.random()*cv.width,y:Math.random()*cv.height,r:(Math.random()*1.8+.6)*k,v:(Math.random()*.5+.2)*k,o:Math.random()*.6+.25});}rs();addEventListener('resize',rs);
 (function a(){x.clearRect(0,0,cv.width,cv.height);f.forEach(function(p){p.y+=p.v;p.x+=Math.sin(p.y/40)*.3;if(p.y>cv.height){p.y=-4;p.x=Math.random()*cv.width;}x.globalAlpha=p.o;x.beginPath();x.arc(p.x,p.y,p.r,0,7);x.fillStyle='#fff';x.fill();});requestAnimationFrame(a);})();}
function heroHtml(){var gold=T==20,xmas=T==24;var l2=xmas?'die letzte Tür.':gold?'die goldene Tür.':'wartet dein Geschenk.';
 return '<canvas></canvas><div class="in"><div><span class="pl">❄ WINTERKALENDER · '+T+'.12.</span><h2>'+(xmas||gold?'Heute öffnest du':'Hinter Tür '+T)+'<br><span>'+l2+'</span></h2><div class="sb">Tür öffnen, Los freirubbeln, Geschenk abholen – ab 99 € Bestellwert gratis dabei.</div><div class="bt"><a class="cta" href="/winterkalender/">Tür '+T+' öffnen 🎁</a><div class="cd">Nur heute · noch <b class="c">'+cdTxt()+'</b></div><div class="fk">❄ Jede Tür = 1 Schneeflocke → bis zu 25 % zurück im Januar</div></div></div>'
 +'<div class="sc"><img class="va" src="'+C.v1+'" alt=""><img class="vb" src="'+C.v2+'" alt=""><div class="dr"><i></i><b>'+T+'</b></div><div class="hl2"></div><div class="hl"></div></div></div>';}
function heroM(){if(!C.home)return;var h=document.querySelector('.sp-hero2');if(!h||h.offsetParent===null)return;var w=h.querySelector('.sp-hero2-img-wrap');if(!w)return;h.classList.add('wk');var x=w.querySelector('.wkh');
 if(!x){x=document.createElement('div');x.className='wkh';x.innerHTML=heroHtml();
  // mobil: Szene zwischen Text und Button
  var sc=x.querySelector('.sc'),bt=x.querySelector('.bt');x.querySelector('.in').appendChild(sc);x.querySelector('.in').appendChild(bt);
  w.insertBefore(x,w.firstChild);var top=h.getBoundingClientRect().top+scrollY;var tb=document.getElementById('sp-top-banner');var tbh=tb?tb.offsetHeight:32;x.style.marginTop=(tbh-top)+'px';var hd=document.querySelector('#masthead,header.site-header,.elementor-location-header');var hb=hd?Math.max(0,hd.getBoundingClientRect().bottom+scrollY-top+(top-tbh)):100;x.style.paddingTop=(Math.max(96,hb)+14)+'px';snow(x.querySelector('canvas'));}
 var c=x.querySelector('.c');if(c)c.textContent=cdTxt();}
function heroD(){if(!C.home||innerWidth<768)return;var hb=document.getElementById('sp-hero-banner');if(!hb)return;var x=document.querySelector('.wkh.wkd');
 if(!x){x=document.createElement('div');x.className='wkh wkd';x.innerHTML=heroHtml();hb.parentNode.insertBefore(x,hb);hb.style.display='none';snow(x.querySelector('canvas'));}
 var c=x.querySelector('.c');if(c)c.textContent=cdTxt();}
function strip(){var cat=document.querySelector('#sp-cat .body');if(!cat||document.querySelector('.wk-strip'))return;var a=document.createElement('a');a.className='wk-strip';a.href='/winterkalender/';
 a.innerHTML='<span class="n">'+T+'</span><span class="t">Tür '+T+' ist offen<small>Ab 99 € Bestellwert ist das Geschenk von heute gratis dabei.</small></span><span class="a">Öffnen →</span>';cat.insertBefore(a,cat.firstChild);}
function buybox(){if(document.querySelector('.wk-bb'))return;var prr=document.querySelector('#rx-buybox .rx-price-row');if(!prr)return;var a=document.createElement('a');a.className='wk-bb';a.href='/winterkalender/';
 a.innerHTML='<span class="n">'+T+'</span><span class="t">Heute im Winterkalender<small>Ab 99 € gibt’s das Geschenk hinter Tür '+T+' gratis dazu.</small></span><span class="a">Tür öffnen →</span>';prr.parentNode.insertBefore(a,prr.nextSibling);}
var CART=null,cf=0;function getCart(){if(cf&&Date.now()-cf<2500)return;cf=Date.now();fetch('/wp-json/wc/store/v1/cart',{credentials:'include'}).then(function(r){return r.json();}).then(function(d){CART=d;drawer();}).catch(function(){});}
if(window.jQuery)jQuery(document.body).on('added_to_cart removed_from_cart wc_fragments_refreshed',function(){cf=0;setTimeout(getCart,600);});
function drawer(){var dr=document.getElementById('sp-cart-drawer');if(!dr)return;var it=document.getElementById('sp-cd-items');if(!it)return;
 if(document.body.classList.contains('sp-cd-on'))getCart();if(!CART)return;var m=Math.pow(10,(CART.totals||{}).currency_minor_unit||2),sum=0,n=0;(CART.items||[]).forEach(function(i){var p=+i.prices.price/m;if(p>0){sum+=p*i.quantity;n++;}});
 var box=dr.querySelector('.wk-cbox');if(!n){if(box)box.remove();return;}
 var sub=document.getElementById('sp-cd-subtotal-row');if(!box){box=document.createElement('div');box.className='wk-cbox';if(sub)sub.parentNode.insertBefore(box,sub);else it.parentNode.insertBefore(box,it.nextSibling);}
 var ok=sum>=C.min,cl=claimed(),pc=Math.min(100,sum/C.min*100),h;
 if(ok&&cl)h='<div class="r"><span class="n">'+T+'</span><span class="t">✓ Tür-'+T+'-Geschenk ist dabei<small>Kommt gratis mit ins Paket.</small></span></div>';
 else if(ok)h='<div class="r"><span class="n">'+T+'</span><span class="t">99 € erreicht 🎁<small>Tür '+T+' noch nicht geöffnet – hol dir dein Geschenk.</small></span><a href="/winterkalender/">Öffnen →</a></div>';
 else h='<div class="r"><span class="n">'+T+'</span><span class="t">Noch '+fm(C.min-sum)+' bis zu deinem Geschenk<small>Ab 99 € ist das Geschenk hinter Tür '+T+' gratis dabei.</small></span>'+(cl?'':'<a href="/winterkalender/">Tür öffnen</a>')+'</div>';
 h+='<div class="bar"><i style="width:'+pc.toFixed(0)+'%"></i></div>';
 box.classList.toggle('ok',ok);if(box.dataset.h!==h){box.innerHTML=h;box.dataset.h=h;}}
function run(){try{pv();banner();fab();heroD();heroM();strip();buybox();drawer();}catch(e){}}
run();document.addEventListener('DOMContentLoaded',run);setInterval(run,800);
})();
</script>
    <?php
}, 260);
'''
open(os.path.join(H, 'sp-winter-vorschau.php'), 'w').write(PHP)
print('ok', len(frag))
