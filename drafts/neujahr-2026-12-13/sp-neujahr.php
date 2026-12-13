<?php
/**
 * Plugin Name: SP Neujahrs-Rabatt (Treppe 25.12.–3.1.)
 * Automatisch im Warenkorb: ab 99 € −10 %, ab 150 € −15 %, ab 200 € −20 % (Silvester 31.12. +5 Prozentpunkte).
 * Basis = Warenwert zum Normalpreis (ohne Geschenke, Guthaben-Aufladung 729, Abo-Zeilen).
 * Kein Doppelrabatt: bestehende Rabatte (Mengenrabatt, Codes, Empfehlungs-Rabatt) werden angerechnet –
 * die Gebühr stockt nur bis zur Treppen-Stufe auf (Kunde bekommt immer den höheren Rabatt).
 * Gutschrift-Codes (_sp_gutschrift) zählen nicht als Rabatt.
 * Vorschau: /?sp_nj=vorschau&k=<sp_nj['pv']>[&tag=31]  ·  /?sp_nj=aus   ·  Notschalter: sp_nj['off']=1
 */
if (!defined('ABSPATH')) exit;

function sp_nj_opt() {
    $o = get_option('sp_nj');
    if (!is_array($o)) {
        $o = ['start' => 1798153200, 'silv' => 1798671600, 'silv_end' => 1798758000, 'end' => 1799017199,
              'tiers' => [[99, 10], [150, 15], [200, 20]], 'bonus' => 5, 'off' => 0, 'pv' => wp_generate_password(12, false, false)];
        update_option('sp_nj', $o, false);
    }
    return $o;
}
function sp_nj_pv() {
    $c = $_COOKIE['sp_nj_pv'] ?? '';
    if (!$c) return '';
    $o = sp_nj_opt();
    list($v, $sig) = array_pad(explode('.', $c, 2), 2, '');
    return hash_equals(substr(hash_hmac('sha256', $v, $o['pv'] . AUTH_KEY), 0, 16), $sig) ? $v : '';
}
/** 'live' | 'silvester' | '' */
function sp_nj_state() {
    $o = sp_nj_opt();
    $pv = sp_nj_pv();
    if ($pv) return $pv === '31' ? 'silvester' : 'live';
    if (!empty($o['off'])) return '';
    $t = time();
    if ($t < $o['start'] || $t > $o['end']) return '';
    return ($t >= $o['silv'] && $t < $o['silv_end']) ? 'silvester' : 'live';
}
function sp_nj_pct($basis, $state = null) {
    $state = $state ?? sp_nj_state();
    if (!$state) return 0;
    $o = sp_nj_opt(); $p = 0;
    foreach ($o['tiers'] as $tr) if ($basis >= $tr[0]) $p = $tr[1];
    if ($p && $state === 'silvester') $p += (int) $o['bonus'];
    return $p;
}
function sp_nj_line_ok($ci) {
    if (!empty($ci['sp_is_gift']) || !empty($ci['sp_wk_gift']) || !empty($ci['sp_wk_reward']) || !empty($ci['sp_abo_interval_days'])) return false;
    return (int) ($ci['product_id'] ?? 0) !== 729;
}

/* Vorschau-Links */
add_action('init', function () {
    if (empty($_GET['sp_nj'])) return;
    $o = sp_nj_opt(); $n = 'sp_nj_pv';
    if ($_GET['sp_nj'] === 'aus') { setcookie($n, '', time() - 3600, '/', '', true, true); wp_safe_redirect(home_url('/')); exit; }
    if ($_GET['sp_nj'] === 'vorschau' && hash_equals($o['pv'], (string) ($_GET['k'] ?? ''))) {
        $v = (($_GET['tag'] ?? '') === '31') ? '31' : '1';
        $sig = substr(hash_hmac('sha256', $v, $o['pv'] . AUTH_KEY), 0, 16);
        setcookie($n, $v . '.' . $sig, time() + DAY_IN_SECONDS, '/', '', true, true);
        wp_safe_redirect(home_url('/alle-produkte/')); exit;
    }
}, 3);
add_action('template_redirect', function () { if (sp_nj_pv() && !defined('DONOTCACHEPAGE')) define('DONOTCACHEPAGE', true); }, 0);

/* Rabatt als Gebühr */
add_action('woocommerce_cart_calculate_fees', function ($cart) {
    $state = sp_nj_state();
    if (!$state) return;
    $basis = 0.0; $paid = 0.0;
    foreach ($cart->get_cart() as $ci) {
        if (!sp_nj_line_ok($ci)) continue;
        // Normalpreis (Mengenrabatt setzt den Preis schon vorher herab → nicht line_subtotal nehmen)
        $p = wc_get_product(!empty($ci['variation_id']) ? $ci['variation_id'] : $ci['product_id']);
        $reg = $p ? (float) $p->get_regular_price('edit') : 0;
        $basis += $reg > 0 ? $reg * (int) $ci['quantity'] : (float) ($ci['line_subtotal'] ?? 0) + (float) ($ci['line_subtotal_tax'] ?? 0);
        $paid  += (float) ($ci['line_total'] ?? 0) + (float) ($ci['line_tax'] ?? 0);
    }
    $pct = sp_nj_pct($basis, $state);
    if (!$pct) return;
    $existing = max(0, $basis - $paid);
    // Gutschrift-Codes sind Geld, kein Rabatt
    foreach ($cart->get_applied_coupons() as $code) {
        $c = new WC_Coupon($code);
        if ($c->get_id() && $c->get_meta('_sp_gutschrift')) $existing -= (float) $cart->get_coupon_discount_amount($code, false);
    }
    $existing = max(0, $existing);
    foreach ($cart->fees_api()->get_fees() as $fee) if ((float) $fee->amount < 0) $existing += -(float) $fee->amount;
    $target = round($basis * $pct / 100, 2);
    $add = round($target - $existing, 2);
    if ($add < 0.01) return;
    $cart->add_fee('Neujahrs-Rabatt −' . $pct . ' %', -$add, false);
}, 120);

/* Bestell-Meta */
function sp_nj_order_meta($order) {
    if (!sp_nj_state()) return;
    foreach ($order->get_fees() as $f) if (strpos($f->get_name(), 'Neujahrs-Rabatt') === 0) {
        $order->update_meta_data('_sp_nj', ['pct' => (int) preg_replace('/\D/', '', $f->get_name()), 'amount' => -(float) $f->get_total(), 'state' => sp_nj_state()]);
    }
}
add_action('woocommerce_checkout_create_order', 'sp_nj_order_meta', 20);
add_action('woocommerce_store_api_checkout_update_order_meta', function ($order) { sp_nj_order_meta($order); $order->save(); }, 20);

/* Seiten-Cache zu den Umschaltzeiten leeren */
add_action('init', function () {
    if (get_option('sp_nj_cron') === '2') return;
    $o = sp_nj_opt();
    foreach ([$o['start'] - 86400, $o['start'], $o['silv'], $o['silv_end'], $o['end'] + 1] as $ts) if ($ts > time()) wp_schedule_single_event($ts + 5, 'sp_nj_purge', [$ts]);
    update_option('sp_nj_cron', '2', false);
});
add_action('sp_nj_purge', function () { update_option('sp_pc_gen', (int) get_option('sp_pc_gen') + 1); });

/* ---------- Look: Leiste oben, Warenkorb-Box, Kategorie-Streifen, Kaufbox-Zeile ---------- */
add_action('wp_footer', function () {
    if (is_admin() || is_account_page()) return;
    $o = sp_nj_opt(); $pv = sp_nj_pv();
    if (!$pv && (!empty($o['off']) || time() < $o['start'] - 86400 || time() > $o['end'] + 86400)) return;
    $cfg = ['pv' => $pv, 'tiers' => $o['tiers'], 'bonus' => (int) $o['bonus'], 'co' => is_checkout()];
    ?>
<style id="sp-nj-css">
#sp-top-banner.nj{background:linear-gradient(90deg,#0B0F1E,#1E1B3A,#0B0F1E)!important;border-bottom:1px solid rgba(242,208,138,.28)}
#sp-top-banner.nj>*:not(.nj-tb){display:none!important}
.nj-tb{display:flex;align-items:center;justify-content:center;gap:8px;height:100%;font:700 10.5px/1 Sora,Inter,sans-serif;letter-spacing:.16em;text-transform:uppercase;white-space:nowrap;color:#E6E9F5;text-decoration:none!important}
.nj-tb b{color:#F2D08A}
.nj-box{margin:10px 0;padding:12px 14px;border-radius:14px;background:#12142A;color:#E6E9F5;font:500 13px/1.4 Sora,Inter,sans-serif}
.nj-box .h{display:flex;justify-content:space-between;gap:8px;align-items:baseline}
.nj-box b{color:#fff}.nj-box .g{color:#F2D08A;font-weight:800}
.nj-box .s{color:#AEB4CF;font-size:12px;margin-top:3px}
.nj-box .bar{height:6px;border-radius:9px;background:rgba(255,255,255,.12);margin-top:9px;overflow:hidden}
.nj-box .bar i{display:block;height:100%;background:linear-gradient(90deg,#F7DE9E,#E7B85A);border-radius:9px}
.nj-box .st{display:flex;justify-content:space-between;font-size:10.5px;color:#AEB4CF;margin-top:5px}
.nj-box .st .on{color:#F2D08A;font-weight:700}
.nj-strip{display:flex;gap:12px;align-items:center;margin:0 0 16px;padding:14px 16px;border-radius:16px;background:linear-gradient(120deg,#12142A,#25204A);color:#fff;text-decoration:none!important;font-family:Sora,Inter,sans-serif}
.nj-strip .i{font-size:26px}.nj-strip .t{flex:1;font-weight:800;font-size:14px}.nj-strip small{display:block;font-weight:500;font-size:12px;color:#C9CDE3;margin-top:3px}
.nj-bb{margin:10px 0 4px;padding:10px 12px;border-radius:12px;background:#12142A;color:#E6E9F5;font:600 12.5px/1.4 Sora,Inter,sans-serif}
.nj-bb b{color:#F2D08A}
</style>
<script id="sp-nj-js">
(function(){var C=<?php echo wp_json_encode($cfg); ?>;
function st(){if(C.pv)return C.pv==='31'?'silvester':'live';try{var p=new Intl.DateTimeFormat('de-DE',{timeZone:'Europe/Berlin',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(new Date()),o={};p.forEach(function(x){o[x.type]=x.value;});var y=+(o.year+o.month+o.day);if(y<20261225||y>20270103)return '';return y===20261231?'silvester':'live';}catch(e){return '';}}
var S=st();if(!S)return;var B=S==='silvester'?C.bonus:0;
function T(i){return C.tiers[i][1]+B;}
function fm(n){return n.toFixed(2).replace('.',',')+' €';}
function banner(){var tb=document.getElementById('sp-top-banner');if(!tb||tb.querySelector('.nj-tb'))return;tb.classList.add('nj');tb.classList.remove('wk');var a=document.createElement('a');a.className='nj-tb';a.href='/alle-produkte/';
 a.innerHTML=(S==='silvester'?'🎆 <b>Nur heute: bis −'+T(2)+' %</b>':'🎆 <b>Neujahrs-Rabatt bis −'+T(2)+' %</b>')+' · automatisch →';tb.appendChild(a);}
function strip(){var cat=document.querySelector('#sp-cat .body');if(!cat||document.querySelector('.nj-strip'))return;var a=document.createElement('a');a.className='nj-strip';a.href='/alle-produkte/';
 a.innerHTML='<span class="i">🎆</span><span class="t">'+(S==='silvester'?'Silvester: +5 % obendrauf':'Neujahrs-Rabatt bis 3.1.')+'<small>Ab 99 € −'+T(0)+' % · ab 150 € −'+T(1)+' % · ab 200 € −'+T(2)+' % – automatisch im Warenkorb, kein Code nötig.</small></span>';cat.insertBefore(a,cat.firstChild);}
function bb(){if(document.querySelector('.nj-bb'))return;var p=document.querySelector('#rx-buybox .rx-price-row');if(!p)return;var d=document.createElement('div');d.className='nj-bb';
 d.innerHTML='🎆 Neujahrs-Rabatt: <b>ab 99 € −'+T(0)+' %</b> · ab 150 € −'+T(1)+' % · ab 200 € −'+T(2)+' % – automatisch im Warenkorb';p.parentNode.insertBefore(d,p.nextSibling);}
var CART=null,cf=0;function getCart(){if(cf&&Date.now()-cf<2500)return;cf=Date.now();fetch('/wp-json/wc/store/v1/cart',{credentials:'include'}).then(function(r){return r.json();}).then(function(d){CART=d;drawer();}).catch(function(){});}
if(window.jQuery)jQuery(document.body).on('added_to_cart removed_from_cart wc_fragments_refreshed',function(){cf=0;setTimeout(getCart,700);});
function drawer(){var dr=document.getElementById('sp-cart-drawer');if(!dr)return;var it=document.getElementById('sp-cd-items');if(!it)return;if(document.body.classList.contains('sp-cd-on'))getCart();if(!CART||!CART.items)return;
 var m=Math.pow(10,(CART.totals||{}).currency_minor_unit||2),sum=0,n=0,save=0;
 (CART.items||[]).forEach(function(i){var g=false;(i.item_data||[]).forEach(function(x){if(x.key==='Geschenk'||x.name==='Geschenk')g=true;});if(i.id===729)g=true;var rp=+(i.prices.regular_price||i.prices.price)/m;if(!g&&rp>0){sum+=rp*i.quantity;n++;}});
 (CART.fees||[]).forEach(function(f){if(/^Neujahrs/.test(f.name||''))save=-(+f.totals.total)/m;});
 var t=CART.totals||{};if(save>0)save=Math.max(save,sum-((+t.total_items-(+t.total_discount||0))/m-save));
 var box=dr.querySelector('.nj-box');if(!n){if(box)box.remove();return;}
 var sub=document.getElementById('sp-cd-subtotal-row');if(!box){box=document.createElement('div');box.className='nj-box';if(sub)sub.parentNode.insertBefore(box,sub);else it.parentNode.insertBefore(box,it.nextSibling);}
 var cur=-1;C.tiers.forEach(function(t,i){if(sum>=t[0])cur=i;});var nx=C.tiers[cur+1];
 var h='<div class="h"><span>🎆 <b>Neujahrs-Rabatt</b></span><span class="g">'+(cur>=0?'−'+T(cur)+' % aktiv':'ab 99 €')+'</span></div>';
 h+='<div class="s">'+(nx?'Noch <b>'+fm(nx[0]-sum)+'</b> bis −'+T(cur+1)+' %':'Höchste Stufe erreicht ✓')+(save>0?' · du sparst '+fm(save):(cur>=0?' · dein Rabatt ist schon eingerechnet':''))+'</div>';
 h+='<div class="bar"><i style="width:'+Math.min(100,sum/C.tiers[2][0]*100).toFixed(0)+'%"></i></div><div class="st">'+C.tiers.map(function(t,i){return '<span class="'+(i<=cur?'on':'')+'">'+t[0]+' € · −'+T(i)+' %</span>';}).join('')+'</div>';
 if(box.dataset.h!==h){box.innerHTML=h;box.dataset.h=h;}}
function run(){banner();strip();bb();drawer();}
run();document.addEventListener('DOMContentLoaded',run);setInterval(run,900);})();
</script>
<?php
}, 120);
