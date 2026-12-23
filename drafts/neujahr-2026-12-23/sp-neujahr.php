<?php
/**
 * Plugin Name: SP Neujahrs-Aktion – Gratis-Flasche zur Wahl (25.12.–3.1.)
 * Ab 150 € Warenwert: eine Flasche gratis aus der kleinen Auswahl, ab 250 € aus der großen Auswahl.
 * Silvester (31.12.): große Auswahl schon ab 150 €.
 * Basis = tatsächlich gezahlter Warenwert (nach Mengenrabatt und Codes), ohne Geschenke, Kalender-Zeilen,
 * Guthaben-Aufladung. Kunde wählt im Warenkorb (Drawer), Standard = erste Flasche der Liste (Retatrutide).
 * Vorschau: /?sp_nj=vorschau&k=<sp_nj['pv']>[&tag=31]  ·  /?sp_nj=aus   ·  Notschalter: sp_nj['off']=1
 * (Ersetzt die Rabatt-Treppe vom 13.12.; Kopie der alten Version: drafts/neujahr-2026-12-23/sp-neujahr.live.php)
 */
if (!defined('ABSPATH')) exit;

function sp_nj_opt() {
    $d = ['start' => 1798153200, 'silv' => 1798671600, 'silv_end' => 1798758000, 'end' => 1799017199,
          't1' => 150, 't2' => 250, 'small' => [555, 1011, 71, 428], 'big' => [556, 1012, 1051, 1055], 'bonus' => 5, 'pen_pct' => 15, 'partner_eur' => 5, 'off' => 0, 'pv' => ''];
    $o = get_option('sp_nj');
    $o = is_array($o) ? array_merge($d, $o) : $d;
    if (!$o['pv']) { $o['pv'] = wp_generate_password(12, false, false); update_option('sp_nj', $o, false); }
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
function sp_nj_is_line($ci) { return !empty($ci['sp_nj_gift']); }
function sp_nj_pen_ids() { return [393, 395, 396]; }
function sp_nj_is_pen($ci) {
    return in_array((int) ($ci['product_id'] ?? 0), sp_nj_pen_ids(), true) && !sp_nj_is_line($ci) && empty($ci['sp_is_gift'])
        && empty($ci['sp_wk_gift']) && empty($ci['sp_wk_reward']) && empty($ci['sp_abo_interval_days']);
}
/** Zählt für die Gratis-Flasche (Pens nicht – die haben −15 %) */
function sp_nj_line_ok($ci) {
    if (sp_nj_is_line($ci) || !empty($ci['sp_is_gift']) || !empty($ci['sp_wk_gift']) || !empty($ci['sp_wk_reward'])) return false;
    if (in_array((int) ($ci['product_id'] ?? 0), sp_nj_pen_ids(), true)) return false;
    return (int) ($ci['product_id'] ?? 0) !== 729;
}
function sp_nj_is_partner_coupon($code) {
    $c = new WC_Coupon($code);
    return $c->get_id() && $c->get_meta('_sp_affiliate_id');
}
/** Gezahlter Warenwert (nach Mengenrabatt + Codes). */
function sp_nj_basis($cart) {
    $s = 0.0;
    foreach ($cart->get_cart() as $it) {
        if (!sp_nj_line_ok($it) || empty($it['data'])) continue;
        $s += (float) $it['data']->get_price() * (int) $it['quantity'];
    }
    if ($s > 0 && class_exists('WC_Discounts') && $cart->get_applied_coupons()) {
        try {
            $disc = new WC_Discounts($cart);
            foreach ($cart->get_applied_coupons() as $code) {
                $c = new WC_Coupon($code);
                // Partner-Codes zählen nicht gegen die Grenze (Code = 10 % UND Gratis-Flasche), Gutschriften auch nicht
                if ($c->get_id() && !$c->get_meta('_sp_gutschrift') && !$c->get_meta('_sp_affiliate_id')) $disc->apply_coupon($c, false);
            }
            $cc = $cart->get_cart();
            foreach ($disc->get_discounts_by_item(false) as $key => $amt) {
                $it = $cc[$key] ?? null;
                if (!$it || !sp_nj_line_ok($it)) continue;
                $s -= (float) $amt;
            }
        } catch (Throwable $e) {}
    }
    return max(0.0, round($s, 2));
}
/** 0 = keine, 1 = kleine Auswahl, 2 = große Auswahl */
function sp_nj_tier($basis, $state = null) {
    $state = $state ?? sp_nj_state();
    if (!$state) return 0;
    $o = sp_nj_opt();
    if ($basis >= $o['t2']) return 2;
    if ($basis >= $o['t1']) return $state === 'silvester' ? 2 : 1;
    return 0;
}
/** Flaschen der Stufe (nur kaufbar + vorrätig): id => [pid, vid, name, wert, bild] */
function sp_nj_options($tier) {
    if (!$tier) return [];
    $o = sp_nj_opt();
    $out = [];
    foreach ($o[$tier === 2 ? 'big' : 'small'] as $id) {
        $p = wc_get_product($id);
        if (!$p || !$p->is_purchasable() || !$p->is_in_stock()) continue;
        $par = $p->get_parent_id() ? wc_get_product($p->get_parent_id()) : $p;
        if (!$par || $par->get_status() !== 'publish') continue;
        $name = $par->get_name();
        if ($p->get_parent_id()) { $vol = $p->get_attribute('volumen'); if ($vol) $name .= ' ' . preg_replace('/(\d)\s*mg/i', '$1 mg', $vol); }
        $name = str_ireplace(['Mots-C'], ['MOTS-c'], $name);
        if ($id === 71) $name = 'MOTS-c 10 mg';
        $img = wp_get_attachment_image_url($p->get_image_id() ?: $par->get_image_id(), 'woocommerce_thumbnail');
        $out[$id] = [$p->get_parent_id() ?: $id, $p->get_parent_id() ? $id : 0, $name, (float) $p->get_regular_price(), $img ?: ''];
    }
    return $out;
}
function sp_nj_pick($tier) {
    $opts = sp_nj_options($tier);
    if (!$opts) return 0;
    $picks = (WC()->session) ? (array) WC()->session->get('sp_nj_pick') : [];
    $id = (int) ($picks[$tier] ?? 0);
    return isset($opts[$id]) ? $id : (int) array_key_first($opts);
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

/* ---------- Warenkorb: Geschenkzeile ---------- */
$sp_nj_zero = function ($cart) { foreach ($cart->get_cart() as $it) if (sp_nj_is_line($it) && !empty($it['data'])) $it['data']->set_price(0); };
add_action('woocommerce_before_calculate_totals', $sp_nj_zero, 15);
add_action('woocommerce_before_calculate_totals', $sp_nj_zero, 29);
add_action('woocommerce_before_calculate_totals', function ($cart) {
    static $run = false;
    if ($run || (is_admin() && !wp_doing_ajax())) return;
    $run = true;
    $tier = sp_nj_tier(sp_nj_basis($cart));
    $want = null;
    if ($tier) {
        $id = sp_nj_pick($tier);
        $op = sp_nj_options($tier);
        if ($id && isset($op[$id])) $want = [$op[$id][0], $op[$id][1], $tier];
    }
    $have = false;
    foreach ($cart->get_cart() as $key => $it) {
        if (!sp_nj_is_line($it)) continue;
        $same = $want && !$have && (int) ($it['variation_id'] ?: $it['product_id']) === (int) ($want[1] ?: $want[0]) && (int) $it['sp_nj_gift'] === $want[2];
        if (!$same) { $cart->remove_cart_item($key); continue; }
        if ((int) $it['quantity'] !== 1) $cart->set_quantity($key, 1, false);
        $have = true;
    }
    if ($want && !$have) {
        $attrs = [];
        if ($want[1]) { $v = wc_get_product($want[1]); if ($v) $attrs = $v->get_variation_attributes(); }
        try { $cart->add_to_cart($want[0], 1, $want[1], $attrs, ['sp_nj_gift' => $want[2]]); } catch (Exception $e) {}
    }
    foreach ($cart->get_cart() as $it) if (sp_nj_is_line($it) && !empty($it['data'])) $it['data']->set_price(0);
    $run = false;
}, 32);
add_action('woocommerce_after_calculate_totals', function ($cart) {
    foreach ($cart->get_cart() as $key => $it) {
        if (!sp_nj_is_line($it) || empty($it['data'])) continue;
        $rp = (float) $it['data']->get_regular_price();
        if ($rp > 0) $cart->cart_contents[$key]['line_subtotal'] = round($rp, 2);
    }
}, 26);
add_filter('woocommerce_get_item_data', function ($d, $it) {
    if (sp_nj_is_line($it)) $d[] = ['key' => 'Geschenk', 'value' => '🎆 Neujahrs-Geschenk – deine Wahl'];
    return $d;
}, 10, 2);
add_filter('woocommerce_cart_item_remove_link', function ($l, $key) {
    $it = WC()->cart ? WC()->cart->get_cart_item($key) : null;
    return ($it && sp_nj_is_line($it)) ? '' : $l;
}, 10, 2);
add_filter('woocommerce_store_api_product_quantity_editable', function ($ed, $p, $it) { return (is_array($it) && sp_nj_is_line($it)) ? false : $ed; }, 10, 3);
add_action('woocommerce_checkout_create_order_line_item', function ($li, $key, $v) {
    if (!empty($v['sp_nj_gift'])) { $li->add_meta_data('Geschenk', '🎆 Neujahrs-Geschenk', true); $li->add_meta_data('_sp_nj_gift', (int) $v['sp_nj_gift'], true); }
}, 10, 3);
function sp_nj_order_meta($order) {
    if (!$order || !WC()->cart || !sp_nj_state()) return;
    foreach (WC()->cart->get_cart() as $it) if (sp_nj_is_line($it)) {
        $order->update_meta_data('_sp_nj', ['tier' => (int) $it['sp_nj_gift'], 'id' => (int) ($it['variation_id'] ?: $it['product_id']), 'state' => sp_nj_state()]);
    }
}
add_action('woocommerce_checkout_create_order', 'sp_nj_order_meta', 20);
add_action('woocommerce_store_api_checkout_update_order_meta', 'sp_nj_order_meta', 20);

/* Pens: −pen_pct % auf den Normalpreis (nach Mengenrabatt 20, vor Geschenkstufen 30) */
add_action('woocommerce_before_calculate_totals', function ($cart) {
    if (!sp_nj_state()) return;
    $pct = (float) sp_nj_opt()['pen_pct'];
    foreach ($cart->get_cart() as $key => $ci) {
        if (!sp_nj_is_pen($ci) || empty($ci['data'])) continue;
        $reg = (float) $ci['data']->get_regular_price('edit');
        if ($reg > 0) { $ci['data']->set_price(round($reg * (1 - $pct / 100), 2)); $cart->cart_contents[$key]['sp_nj_pen'] = 1; }
    }
}, 27);
add_action('woocommerce_after_calculate_totals', function ($cart) {
    if (!sp_nj_state()) return;
    foreach ($cart->get_cart() as $key => $ci) {
        if (!sp_nj_is_pen($ci) || empty($ci['data'])) continue;
        $reg = (float) $ci['data']->get_regular_price('edit');
        if ($reg > 0) $cart->cart_contents[$key]['line_subtotal'] = round($reg * (int) $ci['quantity'], 2);
    }
}, 27);
add_filter('woocommerce_get_item_data', function ($d, $it) {
    if (sp_nj_state() && sp_nj_is_pen($it)) $d[] = ['key' => 'Neujahr', 'value' => '−' . (int) sp_nj_opt()['pen_pct'] . ' % auf Pens'];
    return $d;
}, 10, 2);
add_action('woocommerce_checkout_create_order_line_item', function ($li, $key, $v) {
    if (sp_nj_state() && sp_nj_is_pen($v)) $li->add_meta_data('Neujahr', '−' . (int) sp_nj_opt()['pen_pct'] . ' % auf Pens', true);
}, 10, 3);

/* Partner-Code / Partner-Link: statt 10 % fest partner_eur € Nachlass auf die Bestellung */
add_filter('woocommerce_coupon_get_discount_amount', function ($d, $dis, $ci, $single, $coupon) {
    if (!sp_nj_state() || !$coupon->get_meta('_sp_affiliate_id')) return $d;
    return 0;
}, 50, 5);
add_filter('woocommerce_coupon_message', function ($msg, $code, $coupon) {
    if ($code !== WC_Coupon::WC_COUPON_SUCCESS || !$coupon || !sp_nj_state() || !$coupon->get_meta('_sp_affiliate_id')) return $msg;
    return strtoupper($coupon->get_code()) . ' gespeichert ✓ – zur Neujahrs-Aktion gibt’s damit ' . (int) sp_nj_opt()['partner_eur'] . ' € Nachlass auf deine Bestellung 🎆';
}, 80, 3);
add_action('woocommerce_cart_calculate_fees', function ($cart) {
    if (!sp_nj_state()) return;
    $fees = $cart->fees_api()->get_fees(); $ref = false;
    foreach ($fees as $k => $fee) if ((float) $fee->amount < 0 && strpos((string) $fee->name, 'Empfehlungs-Rabatt') === 0) { unset($fees[$k]); $ref = true; }
    if ($ref) $cart->fees_api()->set_fees($fees);
    $code = false;
    foreach ($cart->get_applied_coupons() as $c) if (sp_nj_is_partner_coupon($c)) $code = true;
    if (!$code && !$ref) return;
    $items = 0.0;
    foreach ($cart->get_cart() as $ci) if ((int) $ci['product_id'] !== 729) $items += (float) ($ci['line_total'] ?? 0) + (float) ($ci['line_tax'] ?? 0);
    $eur = min((float) sp_nj_opt()['partner_eur'], $items);
    if ($eur > 0) $cart->add_fee('Partner-Vorteil Neujahr', -$eur, false);
}, 99);

/* Partner: +bonus Prozentpunkte Provision während der Aktion (Code oder Link) */
add_filter('slicewp_calculate_commission_amount', function ($commission, $amount, $args) {
    if (!sp_nj_state() || empty($args['affiliate_id']) || ($args['type'] ?? '') !== 'sale') return $commission;
    return round((float) $commission + (float) $amount * (float) sp_nj_opt()['bonus'] / 100, 2);
}, 33, 3);

/* AJAX: Status + Auswahl */
add_action('wp_ajax_sp_nj', 'sp_nj_ajax');
add_action('wp_ajax_nopriv_sp_nj', 'sp_nj_ajax');
function sp_nj_ajax() {
    if (!sp_nj_state() || !WC()->cart) wp_send_json(['on' => 0]);
    $cart = WC()->cart;
    $cart->calculate_totals();
    $basis = sp_nj_basis($cart);
    $tier = sp_nj_tier($basis);
    $pick = (int) ($_POST['pick'] ?? 0);
    if ($tier && $pick && isset(sp_nj_options($tier)[$pick])) {
        $p = (array) WC()->session->get('sp_nj_pick');
        $p[$tier] = $pick;
        WC()->session->set('sp_nj_pick', $p);
        $cart->calculate_totals();
    }
    $o = sp_nj_opt(); $st = sp_nj_state();
    $map = function ($ops) { $r = []; foreach ($ops as $id => $x) $r[] = ['id' => $id, 'n' => $x[2], 'v' => $x[3], 'img' => $x[4]]; return $r; };
    $next = $tier === 0 ? $o['t1'] : ($tier === 1 ? $o['t2'] : 0);
    wp_send_json(['on' => 1, 'silv' => $st === 'silvester' ? 1 : 0, 'tier' => $tier, 'basis' => $basis, 't1' => $o['t1'], 't2' => $o['t2'],
        'next' => $next, 'need' => $next ? round($next - $basis, 2) : 0, 'picked' => $tier ? sp_nj_pick($tier) : 0,
        'opts' => $map(sp_nj_options($tier)), 'preview' => $tier < 2 ? $map(sp_nj_options($tier === 0 && $st !== 'silvester' ? 1 : 2)) : []]);
}

/* Seiten-Cache zu den Umschaltzeiten leeren (Termine aus der ersten Version laufen weiter) */
add_action('init', function () {
    if (get_option('sp_nj_cron') === '2') return;
    $o = sp_nj_opt();
    foreach ([$o['start'] - 86400, $o['start'], $o['silv'], $o['silv_end'], $o['end'] + 1] as $ts) if ($ts > time()) wp_schedule_single_event($ts + 5, 'sp_nj_purge', [$ts]);
    update_option('sp_nj_cron', '2', false);
});
add_action('sp_nj_purge', function () { update_option('sp_pc_gen', (int) get_option('sp_pc_gen') + 1); });

/* ---------- Look: Leiste oben, Kategorie-Streifen, Kaufbox-Zeile, Drawer-Auswahl ---------- */
add_action('wp_footer', function () {
    if (is_admin() || is_account_page()) return;
    $o = sp_nj_opt(); $pv = sp_nj_pv();
    if (!$pv && (!empty($o['off']) || time() < $o['start'] - 86400 || time() > $o['end'] + 86400)) return;
    $pen = function_exists('is_product') && is_product() && in_array((int) get_queried_object_id(), sp_nj_pen_ids(), true);
    $cfg = ['pv' => $pv, 't1' => (int) $o['t1'], 't2' => (int) $o['t2'], 'pp' => (int) $o['pen_pct'], 'pe' => (int) $o['partner_eur'], 'pen' => $pen ? 1 : 0, 'ajax' => admin_url('admin-ajax.php')];
    ?>
<style id="sp-nj-css">
#sp-top-banner.nj{background:linear-gradient(90deg,#0B0F1E,#1E1B3A,#0B0F1E)!important;border-bottom:1px solid rgba(242,208,138,.28)}
#sp-top-banner.nj>*:not(.nj-tb){display:none!important}
.nj-tb{display:flex;align-items:center;justify-content:center;gap:8px;height:100%;font:700 10.5px/1 Sora,Inter,sans-serif;letter-spacing:.14em;text-transform:uppercase;white-space:nowrap;color:#E6E9F5;text-decoration:none!important}
.nj-tb b{color:#F2D08A}
.nj-strip{display:flex;gap:12px;align-items:center;margin:0 0 16px;padding:14px 16px;border-radius:16px;background:linear-gradient(120deg,#12142A,#25204A);color:#fff;text-decoration:none!important;font-family:Sora,Inter,sans-serif}
.nj-strip .i{font-size:26px}.nj-strip .t{flex:1;font-weight:800;font-size:14px}.nj-strip small{display:block;font-weight:500;font-size:12px;color:#C9CDE3;margin-top:3px}
.nj-bb{margin:10px 0 4px;padding:10px 12px;border-radius:12px;background:#12142A;color:#E6E9F5;font:600 12.5px/1.45 Sora,Inter,sans-serif}
.nj-bb b{color:#F2D08A}
.nj-box{margin:10px 0;padding:12px 14px;border-radius:14px;background:#12142A;color:#E6E9F5;font:500 13px/1.4 Sora,Inter,sans-serif}
.nj-box .h{display:flex;justify-content:space-between;gap:8px;align-items:baseline}
.nj-box b{color:#fff}.nj-box .g{color:#F2D08A;font-weight:800;white-space:nowrap}
.nj-box .s{color:#AEB4CF;font-size:12px;margin-top:3px}
.nj-box .bar{height:6px;border-radius:9px;background:rgba(255,255,255,.12);margin-top:9px;overflow:hidden}
.nj-box .bar i{display:block;height:100%;background:linear-gradient(90deg,#F7DE9E,#E7B85A);border-radius:9px}
.nj-box .ch{display:grid;grid-template-columns:1fr 1fr;gap:7px;margin-top:10px}
.nj-box .c{display:flex;align-items:center;gap:7px;min-width:0;padding:6px 7px;border-radius:11px;border:1px solid #2A2E52;background:#0C0E20;color:#E6E9F5;font:600 11.5px/1.25 Sora,Inter,sans-serif;text-align:left;cursor:pointer;box-shadow:none!important}
.nj-box .c img{width:34px;height:34px;border-radius:7px;object-fit:cover;flex:0 0 34px;background:#1B1E3A}
.nj-box .c span{min-width:0}.nj-box .c small{display:block;color:#8E93B4;font-weight:500;font-size:10.5px;margin-top:2px}
.nj-box .c.on{border-color:#F2D08A;background:#1F1B36}.nj-box .c.on small{color:#F2D08A}
.nj-box .c.off{opacity:.45;cursor:default}
.nj-box .c[disabled]{opacity:.6}
</style>
<script id="sp-nj-js">
(function(){var C=<?php echo wp_json_encode($cfg); ?>;
function st(){if(C.pv)return C.pv==='31'?'silvester':'live';try{var p=new Intl.DateTimeFormat('de-DE',{timeZone:'Europe/Berlin',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(new Date()),o={};p.forEach(function(x){o[x.type]=x.value;});var y=+(o.year+o.month+o.day);if(y<20261225||y>20270103)return '';return y===20261231?'silvester':'live';}catch(e){return '';}}
var S=st();if(!S)return;var SV=S==='silvester';
function fm(n){return (+n).toFixed(2).replace('.',',')+' €';}
function banner(){var tb=document.getElementById('sp-top-banner');if(!tb||tb.querySelector('.nj-tb'))return;tb.classList.add('nj');tb.classList.remove('wk');var a=document.createElement('a');a.className='nj-tb';a.href='/alle-produkte/';
 a.innerHTML=SV?'🎆 <b>Nur heute: große Gratis-Flasche ab '+C.t1+' €</b> · Pens −'+C.pp+' %':'🎆 <b>Ab '+C.t1+' € Flasche gratis</b> · Pens −'+C.pp+' %';tb.appendChild(a);}
function strip(){var cat=document.querySelector('#sp-cat .body');if(!cat||document.querySelector('.nj-strip'))return;var a=document.createElement('a');a.className='nj-strip';a.href='/alle-produkte/';
 a.innerHTML='<span class="i">🎁</span><span class="t">'+(SV?'Silvester: große Gratis-Flasche ab '+C.t1+' €':'Neujahr: eine Flasche gratis – du wählst')+'<small>'+(SV?'Nur heute: Retatrutide 20 mg, GHK-Cu 100 mg, Cagrilintid oder GLOW gratis ab '+C.t1+' € Bestellwert.':'Ab '+C.t1+' € z. B. Retatrutide 10 mg · ab '+C.t2+' € z. B. Retatrutide 20 mg. Auswahl im Warenkorb, bis 3.1.')+' Pens −'+C.pp+' %.</small></span>';cat.insertBefore(a,cat.firstChild);}
function bb(){if(document.querySelector('.nj-bb'))return;var p=document.querySelector('#rx-buybox .rx-price-row');if(!p)return;var d=document.createElement('div');d.className='nj-bb';
 if(C.pen){d.innerHTML='🎆 Neujahr: <b>−'+C.pp+' % auf diesen Pen</b> – wird im Warenkorb abgezogen, bis 3.1.';p.parentNode.insertBefore(d,p.nextSibling);return;}
 d.innerHTML=SV?'🎆 Nur heute: <b>ab '+C.t1+' € eine große Flasche gratis</b> (z. B. Retatrutide 20 mg) – du wählst im Warenkorb':'🎁 Neujahr: <b>ab '+C.t1+' € eine Flasche gratis</b> (z. B. Retatrutide 10 mg) · ab '+C.t2+' € eine große (z. B. Retatrutide 20 mg) – du wählst im Warenkorb';p.parentNode.insertBefore(d,p.nextSibling);}
var D=null,dt=0,busy=0;
function load(force){if(busy)return;if(!force&&D&&Date.now()-dt<20000)return;if(!force&&dt&&Date.now()-dt<3000)return;busy=1;dt=Date.now();
 fetch(C.ajax,{method:'POST',credentials:'same-origin',body:new URLSearchParams({action:'sp_nj'})}).then(function(r){return r.json();}).then(function(j){D=j;dt=Date.now();busy=0;draw();}).catch(function(){busy=0;});}
if(window.jQuery)jQuery(document.body).on('added_to_cart removed_from_cart wc_fragments_refreshed',function(){setTimeout(function(){load(true);},900);});
function card(o,on,dis){return '<button type="button" class="c'+(on?' on':'')+(dis?' off':'')+'" data-id="'+o.id+'">'+(o.img?'<img src="'+o.img+'" alt="">':'')+'<span>'+o.n+'<small>'+(on?'✓ gratis dabei':'Wert '+fm(o.v))+'</small></span></button>';}
function draw(){var dr=document.getElementById('sp-cart-drawer');if(!dr)return;var it=document.getElementById('sp-cd-items');if(!it)return;var box=dr.querySelector('.nj-box');
 if(!D||!D.on||(!D.basis&&!D.tier)){if(box)box.remove();return;}
 if(!box){box=document.createElement('div');box.className='nj-box';it.parentNode.insertBefore(box,it.nextSibling);}
 var h;
 if(!D.tier){h='<div class="h"><span>🎁 <b>Gratis-Flasche'+(D.silv?' (Silvester)':'')+'</b></span><span class="g">ab '+D.t1+' €</span></div><div class="s">Noch <b>'+fm(D.need)+'</b>, dann darfst du dir eine Flasche aussuchen.</div><div class="bar"><i style="width:'+Math.min(100,D.basis/D.t1*100).toFixed(0)+'%"></i></div><div class="ch">'+D.preview.map(function(o){return card(o,false,true);}).join('')+'</div>';}
 else{h='<div class="h"><span>🎁 <b>Wähle deine Gratis-Flasche</b></span><span class="g">'+(D.tier===2?'große Auswahl':'ab '+D.t1+' € ✓')+'</span></div>';
  h+='<div class="ch">'+D.opts.map(function(o){return card(o,o.id===D.picked,false);}).join('')+'</div>';
  if(D.tier===1)h+='<div class="s" style="margin-top:9px">Noch <b>'+fm(D.need)+'</b> bis zur großen Auswahl (z. B. Retatrutide 20 mg).</div>';
  else h+='<div class="s" style="margin-top:9px">Tippe auf eine Flasche, um zu wechseln.</div>';}
 if(box.dataset.h===h)return;box.innerHTML=h;box.dataset.h=h;
 Array.prototype.forEach.call(box.querySelectorAll('.c:not(.off)'),function(b){b.onclick=function(){var id=+b.dataset.id;if(!D.tier||id===D.picked)return;Array.prototype.forEach.call(box.querySelectorAll('.c'),function(x){x.disabled=true;});
  fetch(C.ajax,{method:'POST',credentials:'same-origin',body:new URLSearchParams({action:'sp_nj',pick:id})}).then(function(r){return r.json();}).then(function(j){D=j;dt=Date.now();box.dataset.h='';draw();if(window.jQuery)jQuery(document.body).trigger('wc_fragment_refresh').trigger('added_to_cart',[{},'',null]);}).catch(function(){box.dataset.h='';draw();});};});}
function drawer(){if(document.body.classList.contains('sp-cd-on'))load(false);draw();}
function run(){try{banner();strip();bb();drawer();}catch(e){}}
run();document.addEventListener('DOMContentLoaded',run);setInterval(run,900);})();
</script>
<?php
}, 120);
