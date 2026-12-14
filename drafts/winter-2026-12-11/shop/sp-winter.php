<?php
/**
 * Plugin Name: SP Winterkalender 2026
 * Description: (2026-12-12) Adventskalender 13.–24.12.: Seite /winterkalender/ (Tür öffnen, Los rubbeln, mit E-Mail abholen),
 *   Tagesgeschenk ab 99 € Warenwert (Flasche als Gratis-Zeile bzw. 10-€-Gutschein als Gebühr), 0:30 Kulanz, 1 Geschenk pro Person/Tag
 *   (E-Mail + Adresse), Schneeflocken pro E-Mail (Tabelle wp_sp_wk: kind door|partner|r3|r7|r10),
 *   Partner-Code/-Link: im Kalender kein 10-%-Rabatt, dafür +1 Flocke pro bezahlter Bestellung (max 1/Tag),
 *   Flocken-Leiter: 3 = Bac Water, 7 = GHK-Cu 50 mg 10 = Wunschflasche (Auswahl im Warenkorb), 5/10 Flocken = 20/25 % Januar-Guthaben (Codes am 4.1.), 19-Uhr-Erinnerung (Omnisend-Event sp_wk_erinnerung), Winter-Look (Leiste, Hero, Button, Warenkorb-Box).
 *   Vorschau (Tag simulieren, auch Warenkorb-Logik): /?sp_wk=vorschau&k=<sp_wkv_token>&tag=12..24 (12 = Teaser) ; /?sp_wk=aus beendet.
 *   Quelle: drafts/winter-2026-12-11/shop/live.py (+ sp-winter.tpl.php). Spiel: mu-plugins/sp-winter/kalender.html.
 */
if (!defined('ABSPATH')) exit;

define('SP_WK_MIN', 99);

function sp_wk_tz() { return new DateTimeZone('Europe/Berlin'); }
function sp_wk_now() { return new DateTime('now', sp_wk_tz()); }
function sp_wkv_token() {
    $t = get_option('sp_wkv_token');
    if (!$t) { $t = strtolower(wp_generate_password(10, false, false)); update_option('sp_wkv_token', $t, false); }
    return $t;
}
function sp_wk_sig($s, $len = 16) { return substr(hash_hmac('sha256', (string) $s, wp_salt('auth')), 0, $len); }
/** Vorschau-Tag (signiertes Cookie) – nur für den Betreiber. */
function sp_wk_pv_day() {
    $c = isset($_COOKIE['sp_wk_pv']) ? (string) $_COOKIE['sp_wk_pv'] : '';
    if (preg_match('/^(\d{2})-([a-f0-9]{10})$/', $c, $m) && hash_equals(sp_wk_sig('wkpv' . $m[1], 10), $m[2])) {
        $d = (int) $m[1];
        if ($d >= 12 && $d <= 25) return $d;
    }
    return 0;
}
/** 0 = vor dem Start, 13..24 = Kalendertag, 25 = vorbei. */
function sp_wk_day() {
    $pv = sp_wk_pv_day();
    if ($pv) return $pv === 12 ? 0 : $pv;
    $n = sp_wk_now();
    $ymd = (int) $n->format('Ymd');
    if ($ymd < 20261213) return 0;
    if ($ymd > 20261224) return 25;
    return (int) $n->format('j');
}
/** Gestriger Tag bis 0:30 (Reservierung gilt bis 0:30). */
function sp_wk_grace_day() {
    if (sp_wk_pv_day()) return 0;
    $n = sp_wk_now();
    if ((int) $n->format('G') !== 0 || (int) $n->format('i') >= 30) return 0;
    $y = (clone $n)->modify('-1 day');
    $ymd = (int) $y->format('Ymd');
    return ($ymd >= 20261213 && $ymd <= 20261224) ? (int) $y->format('j') : 0;
}
function sp_wk_active() { $d = sp_wk_day(); return $d >= 13 && $d <= 24; }

function sp_wk_doors() {
    return [
        13 => ['p', 68, 1011, 'GHK-Cu 50 mg'], 14 => ['p', 65, 555, 'Retatrutide 10 mg'], 15 => ['v', 10, 0, '10-€-Gutschein'], 16 => ['p', 1053, 0, 'MT-2'],
        17 => ['p', 68, 1011, 'GHK-Cu 50 mg'], 18 => ['v', 10, 0, '10-€-Gutschein'], 19 => ['p', 71, 0, 'MOTS-c 10 mg'],
        20 => ['p', 65, 556, 'Retatrutide 20 mg'], 21 => ['p', 428, 0, 'BPC-157'], 22 => ['v', 10, 0, '10-€-Gutschein'],
        23 => ['p', 65, 555, 'Retatrutide 10 mg'], 24 => ['p', 1055, 0, 'GLOW 70 mg'],
    ];
}
/** Flocken-Leiter: Geschenke (Schwelle => [kind, pid, vid, label]). 10 = Wunschflasche (Auswahl folgt). */
function sp_wk_rewards() {
    return [3 => ['r3', 74, 0, 'Bac Water'], 7 => ['r7', 68, 1011, 'GHK-Cu 50 mg']];
}

/* ---------- Tabelle ---------- */
function sp_wk_table() { global $wpdb; return $wpdb->prefix . 'sp_wk'; }
add_action('init', function () {
    if (get_option('sp_wk_db') === '1') return;
    global $wpdb;
    require_once ABSPATH . 'wp-admin/includes/upgrade.php';
    $t = sp_wk_table();
    dbDelta("CREATE TABLE $t (
  id bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  email varchar(190) NOT NULL,
  day tinyint(3) unsigned NOT NULL,
  kind varchar(12) NOT NULL DEFAULT 'door',
  t datetime NOT NULL,
  order_id bigint(20) unsigned NOT NULL DEFAULT 0,
  PRIMARY KEY  (id),
  UNIQUE KEY u (email,day,kind),
  KEY e (email)
) " . $wpdb->get_charset_collate() . ';');
    update_option('sp_wk_db', '1', true);
}, 5);

function sp_wk_norm($e) { return strtolower(trim((string) $e)); }
function sp_wk_flakes($email) {
    global $wpdb;
    if (!$email) return 0;
    return (int) $wpdb->get_var($wpdb->prepare('SELECT COUNT(*) FROM ' . sp_wk_table() . " WHERE email=%s AND kind IN ('door','partner')", $email));
}
function sp_wk_row($email, $day, $kind = 'door') {
    global $wpdb;
    return $wpdb->get_row($wpdb->prepare('SELECT * FROM ' . sp_wk_table() . ' WHERE email=%s AND day=%d AND kind=%s', $email, $day, $kind));
}
function sp_wk_claimed_days($email) {
    global $wpdb;
    if (!$email) return [];
    return array_map('intval', $wpdb->get_col($wpdb->prepare('SELECT day FROM ' . sp_wk_table() . " WHERE email=%s AND kind='door'", $email)));
}
function sp_wk_insert($email, $day, $kind) {
    global $wpdb;
    return $wpdb->query($wpdb->prepare('INSERT IGNORE INTO ' . sp_wk_table() . ' (email,day,kind,t,order_id) VALUES (%s,%d,%s,%s,0)', $email, $day, $kind, current_time('mysql')));
}
function sp_wk_mask($e) {
    $p = explode('@', $e);
    if (count($p) !== 2) return '';
    return mb_substr($p[0], 0, 2) . '•••@' . $p[1];
}
function sp_wk_order_void($oid) {
    $o = wc_get_order($oid);
    return !$o || in_array($o->get_status(), ['cancelled', 'failed', 'refunded', 'trash', 'checkout-draft'], true);
}

/* ---------- Wer ist der Besucher ---------- */
function sp_wk_cookie_email() {
    $c = isset($_COOKIE['sp_wk_e']) ? (string) $_COOKIE['sp_wk_e'] : '';
    if (strpos($c, '|') === false) return '';
    list($b, $h) = explode('|', $c, 2);
    $e = sp_wk_norm(base64_decode($b));
    return (is_email($e) && hash_equals(sp_wk_sig('wke' . $e), $h)) ? $e : '';
}
function sp_wk_set_cookies($email, $day) {
    setcookie('sp_wk_e', base64_encode($email) . '|' . sp_wk_sig('wke' . $email), time() + 60 * DAY_IN_SECONDS, '/', '', is_ssl(), true);
    setcookie('sp_wk_d', (string) $day, time() + 2 * DAY_IN_SECONDS, '/', '', is_ssl(), false);
}
function sp_wk_visitor_email() {
    if (is_user_logged_in()) { $u = wp_get_current_user(); if ($u && $u->user_email) return sp_wk_norm($u->user_email); }
    return sp_wk_cookie_email();
}
function sp_wk_cart_email() {
    if (function_exists('WC') && WC()->customer) {
        $b = WC()->customer->get_billing_email();
        if ($b && is_email($b)) return sp_wk_norm($b);
    }
    return sp_wk_visitor_email();
}
function sp_wk_is_sub($email) {
    if (!function_exists('FluentCrmApi')) return false;
    $c = FluentCrmApi('contacts')->getContact($email);
    return $c && $c->status === 'subscribed';
}

/* ---------- Vorschau-Schalter ---------- */
add_action('init', function () {
    if (empty($_GET['sp_wk'])) return;
    $v = sanitize_key($_GET['sp_wk']);
    if ($v === 'aus') {
        setcookie('sp_wk_pv', '', time() - 3600, '/', '', is_ssl(), true);
        wp_safe_redirect(home_url('/')); exit;
    }
    if ($v === 'vorschau' && isset($_GET['k']) && hash_equals(sp_wkv_token(), (string) $_GET['k'])) {
        $t = isset($_GET['tag']) ? max(13, min(25, (int) $_GET['tag'])) : 14;
        $val = sprintf('%02d', $t) . '-' . sp_wk_sig('wkpv' . sprintf('%02d', $t), 10);
        setcookie('sp_wk_pv', $val, time() + DAY_IN_SECONDS, '/', '', is_ssl(), true);
        nocache_headers();
        wp_safe_redirect((isset($_GET['zu']) && $_GET['zu'] === 'kalender') ? home_url('/winterkalender/') : home_url('/')); exit;
    }
}, 1);
add_action('template_redirect', function () {
    if ((isset($_COOKIE['sp_wk_pv']) || sp_wk_is_page()) && !defined('DONOTCACHEPAGE')) define('DONOTCACHEPAGE', true);
}, 0);

/* ---------- Seite /winterkalender/ ---------- */
function sp_wk_is_page() {
    $p = isset($_SERVER['REQUEST_URI']) ? strtok((string) $_SERVER['REQUEST_URI'], '?') : '';
    return (bool) preg_match('~^/winterkalender/?$~', $p);
}
add_filter('body_class', function ($c) {
    if (sp_wk_is_page()) { $c[] = 'sp-wk-page'; $c = array_diff($c, ['error404']); }
    return $c;
});
add_action('template_redirect', function () {
    if (!sp_wk_is_page()) return;
    global $wp_query;
    $wp_query->is_404 = false;
    status_header(200);
    add_filter('pre_get_document_title', function () { return 'Winterkalender – 12 Türen bis Heiligabend | Peptrium'; }, 99);
    add_action('wp_head', function () {
        echo '<meta name="description" content="Der Peptrium-Winterkalender: vom 13. bis 24.12. jeden Tag eine Tür – Los freirubbeln, Geschenk abholen, ab 99 € gratis dabei.">';
        echo '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Sora:wght@600;700;800&family=Playfair+Display:ital,wght@1,700&display=swap">';
    }, 5);
    $email = sp_wk_visitor_email();
    $day = sp_wk_day();
    $claimed = sp_wk_claimed_days($email);
    $user = '';
    if (is_user_logged_in()) { $u = wp_get_current_user(); $user = sp_wk_norm($u->user_email); }
    $cfg = [
        'tag' => $day, 'claimed' => $claimed, 'flakes' => sp_wk_flakes($email), 'today' => in_array($day, $claimed, true),
        'email' => $email ? sp_wk_mask($email) : '', 'user' => $user, 'ajax' => admin_url('admin-ajax.php'), 'nonce' => wp_create_nonce('sp_wk'),
    ];
    $f = WPMU_PLUGIN_DIR . '/sp-winter/kalender.html';
    get_header();
    echo '<script>window.SPWK=' . wp_json_encode($cfg) . ';</script>';
    echo is_readable($f) ? file_get_contents($f) : '<p style="padding:40px;text-align:center">Der Kalender lädt gerade nicht – bitte später nochmal.</p>';
    get_footer();
    exit;
}, 2);

/* ---------- Abholen (AJAX) ---------- */
add_action('wp_ajax_sp_wk_claim', 'sp_wk_ajax_claim');
add_action('wp_ajax_nopriv_sp_wk_claim', 'sp_wk_ajax_claim');
function sp_wk_ajax_claim() {
    $day = sp_wk_day();
    if ($day < 13 || $day > 24) wp_send_json(['ok' => 0, 'msg' => 'Der Kalender ist gerade nicht geöffnet.']);
    if (!empty($_POST['website'])) wp_send_json(['ok' => 0]);
    if (!wp_verify_nonce(isset($_POST['n']) ? (string) $_POST['n'] : '', 'sp_wk')) wp_send_json(['ok' => 0, 'msg' => 'Bitte lade die Seite neu und versuch es nochmal.']);
    if (isset($_POST['day']) && (int) $_POST['day'] !== $day) wp_send_json(['ok' => 0, 'msg' => 'Es ist schon ein neuer Tag – bitte lade die Seite neu.']);
    $ip = isset($_SERVER['HTTP_CF_CONNECTING_IP']) ? $_SERVER['HTTP_CF_CONNECTING_IP'] : (isset($_SERVER['REMOTE_ADDR']) ? $_SERVER['REMOTE_ADDR'] : '');
    $rk = 'sp_wk_rl_' . md5($ip);
    $n = (int) get_transient($rk);
    if ($n >= 15) wp_send_json(['ok' => 0, 'msg' => 'Zu viele Versuche – bitte in einer Stunde nochmal.']);
    set_transient($rk, $n + 1, HOUR_IN_SECONDS);
    $email = sp_wk_norm(wp_unslash(isset($_POST['email']) ? $_POST['email'] : ''));
    if (!$email && is_user_logged_in()) $email = sp_wk_norm(wp_get_current_user()->user_email);
    if (!is_email($email)) wp_send_json(['ok' => 0, 'msg' => 'Bitte gib eine gültige E-Mail-Adresse ein.']);
    $st = 'already';
    if (!sp_wk_is_sub($email) && function_exists('sp_nl_subscribe')) $st = sp_nl_subscribe($email, '', '', 'winterkalender');
    sp_wk_insert($email, $day, 'door');
    sp_wk_set_cookies($email, $day);
    do_action('sp_wk_claimed', $email, $day);
    $msg = ($st === 'pending' || $st === 'wait') ? '✓ Reserviert – bestätige bitte noch kurz die Mail in deinem Postfach.' : '✓ Für dich reserviert – bestell heute ab 99 €.';
    wp_send_json(['ok' => 1, 'flakes' => sp_wk_flakes($email), 'email' => sp_wk_mask($email), 'msg' => $msg]);
}

/* ---------- Warenkorb ---------- */
function sp_wk_addr_hash() {
    if (!function_exists('WC') || !WC()->customer) return '';
    $c = WC()->customer;
    $a = $c->get_shipping_address_1() ?: $c->get_billing_address_1();
    $z = $c->get_shipping_postcode() ?: $c->get_billing_postcode();
    $a = preg_replace('/[^a-z0-9]/', '', str_replace(['ß', 'straße', 'strasse', 'str.'], ['ss', 'str', 'str', 'str'], mb_strtolower((string) $a)));
    $z = preg_replace('/\D/', '', (string) $z);
    return ($a && $z) ? md5($a . '|' . $z) : '';
}
function sp_wk_addr_used($day, $email, $hash) {
    if (!$hash) return false;
    $ids = wc_get_orders(['limit' => 5, 'return' => 'ids', 'status' => ['pending', 'on-hold', 'processing', 'completed'],
        'meta_query' => [['key' => '_sp_wk_day', 'value' => (string) $day], ['key' => '_sp_wk_addr', 'value' => $hash]]]);
    foreach ($ids as $id) { $o = wc_get_order($id); if ($o && sp_wk_norm($o->get_billing_email()) !== $email) return true; }
    return false;
}
/** [day, door] wenn dieser Warenkorb ein Tagesgeschenk bekommt (ohne Mindestwert-Prüfung). */
function sp_wk_eligible() {
    static $memo = null;
    if ($memo !== null && empty($GLOBALS['sp_wk_nomemo'])) return $memo ?: null;
    $memo = false;
    $days = [];
    $d = sp_wk_day();
    if ($d >= 13 && $d <= 24) $days[] = $d;
    $g = sp_wk_grace_day();
    if ($g) $days[] = $g;
    if (!$days) return null;
    $email = sp_wk_cart_email();
    if (!$email) return null;
    $hash = sp_wk_addr_hash();
    $doors = sp_wk_doors();
    foreach ($days as $day) {
        $row = sp_wk_row($email, $day);
        if (!$row) continue;
        if ($row->order_id && !sp_wk_order_void($row->order_id)) continue;
        if (sp_wk_addr_used($day, $email, $hash)) continue;
        $memo = [$day, $doors[$day]];
        return $memo;
    }
    return null;
}
function sp_wk_is_line($item) { return !empty($item['sp_wk_gift']) || !empty($item['sp_wk_reward']); }
function sp_wk_basis($cart) {
    $wallet = function_exists('sp_wallet_get_topup_product_id') ? (int) sp_wallet_get_topup_product_id() : 0;
    $s = 0.0;
    foreach ($cart->get_cart() as $it) {
        if (!empty($it['sp_is_gift']) || sp_wk_is_line($it) || empty($it['data'])) continue;
        if ($wallet && (int) $it['product_id'] === $wallet) continue;
        $s += (float) $it['data']->get_price() * (int) $it['quantity'];
    }
    // Grenze zählt nach Rabattcodes (user 14.12.): Code-Rabatte auf die gezählten Zeilen abziehen
    if ($s > 0 && class_exists('WC_Discounts') && $cart->get_applied_coupons()) {
        try {
            $disc = new WC_Discounts($cart);
            foreach ($cart->get_applied_coupons() as $code) {
                $c = new WC_Coupon($code);
                if ($c->get_id()) $disc->apply_coupon($c, false);
            }
            $cc = $cart->get_cart();
            foreach ($disc->get_discounts_by_item(false) as $key => $amt) {
                $it = $cc[$key] ?? null;
                if (!$it || !empty($it['sp_is_gift']) || sp_wk_is_line($it)) continue;
                if ($wallet && (int) $it['product_id'] === $wallet) continue;
                $s -= (float) $amt;
            }
        } catch (Throwable $e) {}
    }
    return max(0.0, $s);
}
/** Flocken-Leiter-Geschenke, die dieser Warenkorb bekommt: kind => [pid, vid, label]. */
function sp_wk_reward_due($email) {
    global $wpdb;
    if (!$email) return [];
    $n = sp_wk_flakes($email);
    $out = [];
    foreach (sp_wk_rewards() as $thr => $r) {
        if ($n < $thr) continue;
        $row = $wpdb->get_row($wpdb->prepare('SELECT * FROM ' . sp_wk_table() . ' WHERE email=%s AND day=0 AND kind=%s', $email, $r[0]));
        if ($row && $row->order_id && !sp_wk_order_void($row->order_id)) continue;
        $out[$r[0]] = $r;
    }
    return $out;
}
function sp_wk_rewards_open() { $d = (int) sp_wk_now()->format('Ymd'); return ($d >= 20261213 && $d <= 20270131) || sp_wk_pv_day(); }

/* Preis 0 VOR Mengenrabatt (20) und Geschenkstufen (30), damit sie nicht mitzählen */
add_action('woocommerce_before_calculate_totals', function ($cart) {
    foreach ($cart->get_cart() as $it) if (sp_wk_is_line($it) && !empty($it['data'])) $it['data']->set_price(0);
}, 15);
add_action('woocommerce_before_calculate_totals', function ($cart) {
    foreach ($cart->get_cart() as $it) if (sp_wk_is_line($it) && !empty($it['data'])) $it['data']->set_price(0);
}, 29);
add_action('woocommerce_before_calculate_totals', function ($cart) {
    static $run = false;
    if ($run || (is_admin() && !wp_doing_ajax())) return;
    $run = true;
    $basis = sp_wk_basis($cart);
    $el = sp_wk_eligible();
    $want = [];   // key => [pid, vid, data]
    if ($el && $el[1][0] === 'p' && $basis >= SP_WK_MIN) $want['g' . $el[0]] = [$el[1][1], $el[1][2], ['sp_wk_gift' => $el[0]]];
    if (sp_wk_rewards_open() && $basis >= SP_WK_MIN) {
        foreach (sp_wk_reward_due(sp_wk_cart_email()) as $k => $r) $want['r' . $k] = [$r[1], $r[2], ['sp_wk_reward' => $k]];
        $pk = sp_wk_r10_pick();
        if ($pk && sp_wk_r10_due(sp_wk_cart_email())) {
            $pp = wc_get_product($pk);
            if ($pp) $want['rr10'] = [$pp->get_parent_id() ?: $pk, $pp->get_parent_id() ? $pk : 0, ['sp_wk_reward' => 'r10']];
        }
    }
    $have = [];
    foreach ($cart->get_cart() as $key => $it) {
        if (!sp_wk_is_line($it)) continue;
        $k = !empty($it['sp_wk_gift']) ? 'g' . $it['sp_wk_gift'] : 'r' . $it['sp_wk_reward'];
        if (!isset($want[$k]) || isset($have[$k])) { $cart->remove_cart_item($key); continue; }
        if ($k === 'rr10' && (int) ($it['variation_id'] ?: $it['product_id']) !== (int) ($want[$k][1] ?: $want[$k][0])) { $cart->remove_cart_item($key); continue; }
        if ((int) $it['quantity'] !== 1) $cart->set_quantity($key, 1, false);
        $have[$k] = 1;
    }
    foreach ($want as $k => $w) {
        if (isset($have[$k])) continue;
        $attrs = [];
        if ($w[1]) { $v = wc_get_product($w[1]); if ($v) $attrs = $v->get_variation_attributes(); }
        try { $cart->add_to_cart($w[0], 1, $w[1], $attrs, $w[2]); } catch (Exception $e) {}
    }
    foreach ($cart->get_cart() as $it) if (sp_wk_is_line($it) && !empty($it['data'])) $it['data']->set_price(0);
    $run = false;
}, 31);
add_action('woocommerce_after_calculate_totals', function ($cart) {
    foreach ($cart->get_cart() as $key => $it) {
        if (!sp_wk_is_line($it) || empty($it['data'])) continue;
        $rp = (float) $it['data']->get_regular_price();
        if ($rp > 0) $cart->cart_contents[$key]['line_subtotal'] = round($rp, 2);
    }
}, 26);
/* Gutschein-Türen: −10 € */
add_action('woocommerce_cart_calculate_fees', function ($cart) {
    $el = sp_wk_eligible();
    if (!$el || $el[1][0] !== 'v' || sp_wk_basis($cart) < SP_WK_MIN) return;
    $cart->add_fee('Winterkalender Tür ' . $el[0] . ': 10-€-Gutschein', -1 * (float) $el[1][1], false);
}, 40);
add_filter('woocommerce_get_item_data', function ($d, $it) {
    if (!empty($it['sp_wk_gift'])) $d[] = ['key' => 'Geschenk', 'value' => '🎄 Winterkalender · Tür ' . (int) $it['sp_wk_gift']];
    if (!empty($it['sp_wk_reward'])) $d[] = ['key' => 'Geschenk', 'value' => $it['sp_wk_reward'] === 'r10' ? '❄ Deine Wunschflasche (10 Flocken)' : '❄ Schneeflocken-Geschenk'];
    return $d;
}, 10, 2);
add_filter('woocommerce_cart_item_remove_link', function ($l, $key) {
    $it = WC()->cart ? WC()->cart->get_cart_item($key) : null;
    return ($it && sp_wk_is_line($it)) ? '' : $l;
}, 10, 2);
add_filter('woocommerce_store_api_product_quantity_editable', function ($ed, $p, $it) { return (is_array($it) && sp_wk_is_line($it)) ? false : $ed; }, 10, 3);
add_action('woocommerce_checkout_create_order_line_item', function ($li, $key, $v) {
    if (!empty($v['sp_wk_gift'])) { $li->add_meta_data('Geschenk', '🎄 Winterkalender · Tür ' . (int) $v['sp_wk_gift'], true); $li->add_meta_data('_sp_wk_gift', (int) $v['sp_wk_gift'], true); }
    if (!empty($v['sp_wk_reward'])) { $li->add_meta_data('Geschenk', '❄ Schneeflocken-Geschenk', true); $li->add_meta_data('_sp_wk_reward', (string) $v['sp_wk_reward'], true); }
}, 10, 3);

/* Bestellung: Tür + Adresse merken, Reservierung als eingelöst markieren */
function sp_wk_set_order_meta($order) {
    if (!$order || !WC()->cart) return;
    $el = sp_wk_eligible();
    $has = false;
    foreach (WC()->cart->get_cart() as $it) if (!empty($it['sp_wk_gift'])) $has = true;
    foreach (WC()->cart->get_fees() as $f) if (strpos((string) $f->name, 'Winterkalender Tür') === 0) $has = true;
    if ($el && $has) {
        $order->update_meta_data('_sp_wk_day', (string) $el[0]);
        $order->update_meta_data('_sp_wk_email', sp_wk_cart_email());
        $order->update_meta_data('_sp_wk_addr', sp_wk_addr_hash());
    }
    $rw = [];
    foreach (WC()->cart->get_cart() as $it) if (!empty($it['sp_wk_reward'])) $rw[] = $it['sp_wk_reward'];
    if ($rw) $order->update_meta_data('_sp_wk_rewards', implode(',', $rw));
    $d = sp_wk_day();
    if ($d >= 13 && $d <= 24) $order->update_meta_data('_sp_wk_cal', (string) $d);
}
add_action('woocommerce_checkout_create_order', 'sp_wk_set_order_meta', 25);
add_action('woocommerce_store_api_checkout_update_order_meta', 'sp_wk_set_order_meta', 25);
function sp_wk_mark_used($order_id) {
    global $wpdb;
    $o = wc_get_order($order_id);
    if (!$o) return;
    $email = sp_wk_norm($o->get_meta('_sp_wk_email') ?: $o->get_billing_email());
    $day = (int) $o->get_meta('_sp_wk_day');
    if ($day) $wpdb->update(sp_wk_table(), ['order_id' => $o->get_id()], ['email' => $email, 'day' => $day, 'kind' => 'door']);
    foreach (array_filter(explode(',', (string) $o->get_meta('_sp_wk_rewards'))) as $k) {
        sp_wk_insert($email, 0, $k);
        $wpdb->update(sp_wk_table(), ['order_id' => $o->get_id()], ['email' => $email, 'day' => 0, 'kind' => $k]);
    }
}
add_action('woocommerce_checkout_order_processed', function ($id) { sp_wk_mark_used($id); }, 30);
add_action('woocommerce_store_api_checkout_order_processed', function ($o) { sp_wk_mark_used(is_object($o) ? $o->get_id() : $o); }, 30);
add_action('woocommerce_order_status_changed', function ($id, $from, $to, $order) {
    global $wpdb;
    if (in_array($to, ['cancelled', 'failed', 'refunded'], true)) {
        $wpdb->update(sp_wk_table(), ['order_id' => 0], ['order_id' => (int) $id]);   // Geschenk wieder frei
        return;
    }
    if (in_array($to, ['processing', 'completed'], true)) sp_wk_partner_flake($order);
}, 30, 4);

/* ---------- Partner: im Kalender Flocke statt 10 % ---------- */
function sp_wk_is_partner_code($c) {
    static $m = [];
    $code = wc_strtolower(is_object($c) ? $c->get_code() : (string) $c);
    if (!isset($m[$code])) { $id = wc_get_coupon_id_by_code($code); $m[$code] = $id && get_post_meta($id, '_sp_affiliate_id', true) && get_post_meta($id, 'discount_type', true) === 'percent'; }
    return $m[$code];
}
add_filter('woocommerce_coupon_get_discount_amount', function ($amount, $disc, $item, $single, $coupon) {
    return (sp_wk_active() && sp_wk_is_partner_code($coupon)) ? 0 : $amount;
}, 70, 5);
add_filter('woocommerce_coupon_message', function ($msg, $code, $coupon) {
    if ($code !== WC_Coupon::WC_COUPON_SUCCESS || !$coupon || !sp_wk_active() || !sp_wk_is_partner_code($coupon)) return $msg;
    return strtoupper($coupon->get_code()) . ' gespeichert ✓ – im Winterkalender gibt’s statt 10 % eine Extra-Schneeflocke ❄';
}, 70, 3);
add_action('woocommerce_cart_calculate_fees', function ($cart) {
    if (!sp_wk_active()) return;
    $fees = $cart->fees_api()->get_fees();
    $ch = false;
    foreach ($fees as $k => $fee) if ((float) $fee->amount < 0 && strpos((string) $fee->name, 'Empfehlungs-Rabatt') === 0) { unset($fees[$k]); $ch = true; }
    if ($ch) $cart->fees_api()->set_fees($fees);
}, 99);
function sp_wk_partner_flake($order) {
    global $wpdb;
    if (!$order || $order->get_meta('_sp_is_test') || $order->get_meta('_sp_wk_pflake')) return;
    $d = $order->get_date_created();
    if (!$d) return;
    $loc = (new DateTime('@' . $d->getTimestamp()))->setTimezone(sp_wk_tz());
    $ymd = (int) $loc->format('Ymd');
    $pv = (int) $order->get_meta('_sp_wk_cal');
    if ($ymd >= 20261213 && $ymd <= 20261224) $day = (int) $loc->format('j');
    elseif ($pv >= 13 && $pv <= 24 && $order->get_meta('_sp_wk_pvtest')) $day = $pv;
    else return;
    $partner = false;
    foreach ($order->get_coupon_codes() as $c) if (sp_wk_is_partner_code($c)) $partner = true;
    if (!$partner) {
        $t = $wpdb->prefix . 'slicewp_commissions';
        $partner = (bool) $wpdb->get_var($wpdb->prepare("SELECT COUNT(*) FROM $t WHERE reference=%s AND status<>'rejected'", (string) $order->get_id()));
    }
    if (!$partner) return;
    $email = sp_wk_norm($order->get_billing_email());
    if (!is_email($email)) return;
    sp_wk_insert($email, $day, 'partner');
    $order->update_meta_data('_sp_wk_pflake', (string) $day);
    $order->save_meta_data();
    $order->add_order_note('Winterkalender: Partner-Bestellung → +1 Schneeflocke (Tag ' . $day . ').');
}


/* ---------- Flocke 10: Wunschflasche (Auswahl im Warenkorb) ---------- */
function sp_wk_r10_options() {
    $o = get_transient('sp_wk_r10_opts_v1');
    if (is_array($o)) return $o;
    $o = [];
    $pre = function_exists('sp_preorder_product_ids') ? array_map('intval', (array) sp_preorder_product_ids()) : [];
    $ids = wc_get_products(['status' => 'publish', 'limit' => 80, 'return' => 'ids', 'visibility' => 'catalog', 'stock_status' => 'instock']);
    foreach ($ids as $pid) {
        $p = wc_get_product($pid);
        if (!$p || in_array($pid, [729, 745, 817, 908, 74, 80, 393, 395, 396], true) || in_array($pid, $pre, true)) continue;
        if (has_term(20, 'product_cat', $pid) || preg_match('/\bPen\b/i', $p->get_name())) continue;
        if ($p->is_type('variable')) {
            foreach ($p->get_children() as $vid) {
                $v = wc_get_product($vid);
                if (!$v || !$v->is_purchasable() || !$v->is_in_stock() || $v->get_status() !== 'publish') continue;
                $at = implode(' ', array_map('strval', $v->get_variation_attributes()));
                $o[$vid] = trim($p->get_name() . ' ' . preg_replace('/(\d)mg/i', '$1 mg', $at));
            }
        } elseif ($p->is_purchasable()) {
            $o[$pid] = $p->get_name();
        }
    }
    asort($o);
    set_transient('sp_wk_r10_opts_v1', $o, 10 * MINUTE_IN_SECONDS);
    return $o;
}
add_action('woocommerce_product_set_stock_status', function () { delete_transient('sp_wk_r10_opts_v1'); });
add_action('save_post_product', function () { delete_transient('sp_wk_r10_opts_v1'); });
function sp_wk_r10_due($email) {
    global $wpdb;
    if (!$email || !sp_wk_rewards_open() || sp_wk_flakes($email) < 10) return false;
    $row = $wpdb->get_row($wpdb->prepare('SELECT * FROM ' . sp_wk_table() . " WHERE email=%s AND day=0 AND kind='r10'", $email));
    return !($row && $row->order_id && !sp_wk_order_void($row->order_id));
}
function sp_wk_r10_pick() {
    if (!function_exists('WC') || !WC()->session) return 0;
    $id = (int) WC()->session->get('sp_wk_r10');
    return ($id && isset(sp_wk_r10_options()[$id])) ? $id : 0;
}
add_action('wp_ajax_sp_wk_r10', 'sp_wk_ajax_r10');
add_action('wp_ajax_nopriv_sp_wk_r10', 'sp_wk_ajax_r10');
function sp_wk_ajax_r10() {
    if (!function_exists('WC') || !WC()->session) wp_send_json(['due' => 0]);
    $email = sp_wk_cart_email();
    if (!sp_wk_r10_due($email)) wp_send_json(['due' => 0]);
    $opts = sp_wk_r10_options();
    if (isset($_POST['pick'])) {
        $id = (int) $_POST['pick'];
        if (!isset($opts[$id])) wp_send_json(['due' => 1, 'err' => 1]);
        if (!WC()->session->has_session()) WC()->session->set_customer_session_cookie(true);
        WC()->session->set('sp_wk_r10', $id);
        if (WC()->cart) WC()->cart->calculate_totals();
    }
    $list = [];
    foreach ($opts as $id => $l) $list[] = [$id, $l];
    wp_send_json(['due' => 1, 'picked' => sp_wk_r10_pick(), 'opts' => $list, 'basis' => WC()->cart ? round(sp_wk_basis(WC()->cart), 2) : 0]);
}

/* ---------- Januar-Guthaben (10 % / ab 5 Flocken 20 % / ab 10 Flocken 25 %, max 50 €) ---------- */
function sp_wk_jan_pct($flakes) { return $flakes >= 10 ? 25 : ($flakes >= 5 ? 20 : 10); }
/** [email => ['sum'=>Warenwert, 'orders'=>[ids]]] aller bezahlten Kalender-Bestellungen 13.–24.12. */
function sp_wk_jan_orders() {
    $ids = wc_get_orders(['limit' => -1, 'return' => 'ids', 'status' => ['processing', 'completed'], 'meta_query' => [['key' => '_sp_wk_cal', 'compare' => 'EXISTS']]]);
    $out = [];
    foreach ($ids as $id) {
        $o = wc_get_order($id);
        if (!$o || $o->get_meta('_sp_is_test')) continue;
        $e = sp_wk_norm($o->get_billing_email());
        if (!is_email($e)) continue;
        $sum = 0.0;
        foreach ($o->get_items() as $it) {
            if ($it->get_meta('Geschenk') || (int) $it->get_product_id() === 729) continue;
            $sum += (float) $it->get_total() + (float) $it->get_total_tax();
        }
        foreach ($o->get_fees() as $f) if ((float) $f->get_total() < 0) $sum += (float) $f->get_total();
        if (!isset($out[$e])) $out[$e] = ['sum' => 0.0, 'orders' => []];
        $out[$e]['sum'] += max(0, $sum);
        $out[$e]['orders'][] = $id;
    }
    return $out;
}
function sp_wk_jan_preview() {
    $r = [];
    foreach (sp_wk_jan_orders() as $e => $d) {
        $f = sp_wk_flakes($e); $p = sp_wk_jan_pct($f);
        $r[$e] = ['sum' => round($d['sum'], 2), 'flakes' => $f, 'pct' => $p, 'amount' => min(50, round($d['sum'] * $p / 100, 2))];
    }
    return $r;
}
/** Erstellt am 4.1. die Codes (WINTER-XXXXXX, fester Betrag, an die E-Mail gebunden, ab 100 €, bis 31.1.). */
function sp_wk_jan_run() {
    $map = (array) get_option('sp_wk_jan', []);
    $exp = (new DateTime('2027-01-31 23:59:59', sp_wk_tz()))->getTimestamp();
    foreach (sp_wk_jan_preview() as $e => $d) {
        if (isset($map[$e]) || $d['amount'] < 1) continue;
        $code = 'WINTER-' . strtoupper(wp_generate_password(6, false, false));
        $c = new WC_Coupon();
        $c->set_code($code); $c->set_discount_type('fixed_cart'); $c->set_amount($d['amount']);
        $c->set_individual_use(false); $c->set_usage_limit(1); $c->set_usage_limit_per_user(1);
        $c->set_email_restrictions([$e]); $c->set_minimum_amount(100); $c->set_date_expires($exp);
        $c->set_excluded_product_ids([729]);
        $c->update_meta_data('_sp_gutschrift', 1); $c->update_meta_data('_sp_wk_jan', $e);
        $c->set_description('Winterkalender Januar-Guthaben ' . $d['pct'] . ' % von ' . $d['sum'] . ' €');
        $cid = $c->save();
        $map[$e] = ['id' => $cid, 'code' => $code, 'amount' => $d['amount'], 'pct' => $d['pct'], 'sent' => 0];
        update_option('sp_wk_jan', $map, false);
    }
    if (get_option('sp_wk_jan_send') && function_exists('sp_os_event')) {
        foreach ($map as $e => $m) {
            if (!empty($m['sent'])) continue;
            $ok = sp_os_event($e, 'sp_wk_guthaben', ['wk_code' => $m['code'], 'wk_betrag' => number_format($m['amount'], 2, ',', '.') . ' €', 'wk_prozent' => $m['pct'] . ' %', 'wk_bis' => '31.01.2027'], 'nonSubscribed');
            if ($ok === true) { $map[$e]['sent'] = time(); update_option('sp_wk_jan', $map, false); }
        }
    }
}
add_action('sp_wk_jan_run', 'sp_wk_jan_run');
add_action('init', function () {
    if (get_option('sp_wk_jan_cron') === '1') return;
    $ts = (new DateTime('2027-01-04 10:00:00', sp_wk_tz()))->getTimestamp();
    if (!wp_next_scheduled('sp_wk_jan_run')) wp_schedule_single_event($ts, 'sp_wk_jan_run');
    update_option('sp_wk_jan_cron', '1', false);
});

/* ---------- 19-Uhr-Erinnerung: heute reserviert, noch nicht bestellt ---------- */
function sp_wk_door_img($door) {
    if ($door[0] === 'p') {
        $u = get_the_post_thumbnail_url($door[1], 'woocommerce_thumbnail');
        if ($u) return $u;
    }
    return content_url('uploads/sp-email/nl-logo-88.png');
}
function sp_wk_abend_run($dry = false) {
    global $wpdb;
    $day = sp_wk_day();
    if ($day < 13 || $day > 24) return [];
    if (!$dry && !get_option('sp_wk_abend_on')) return [];
    $doors = sp_wk_doors(); $door = $doors[$day];
    $sent = (array) get_option('sp_wk_abend_sent', []);
    $start = (new DateTime('today', sp_wk_tz()))->getTimestamp();
    $rows = $wpdb->get_col($wpdb->prepare('SELECT email FROM ' . sp_wk_table() . " WHERE day=%d AND kind='door' AND order_id=0", $day));
    $out = [];
    foreach ($rows as $e) {
        if (isset($sent[$day][$e])) continue;
        $has = wc_get_orders(['limit' => 1, 'return' => 'ids', 'billing_email' => $e, 'date_created' => '>=' . $start, 'status' => ['pending', 'on-hold', 'processing', 'completed']]);
        if ($has) continue;
        $out[] = $e;
        if ($dry) continue;
        $props = ['kal_link' => home_url('/alle-produkte/'), 'kal_bild' => sp_wk_door_img($door), 'kal_tuer' => (string) $day, 'kal_geschenk' => $door[3]];
        $ok = function_exists('sp_os_event') ? sp_os_event($e, 'sp_wk_erinnerung', $props, 'nonSubscribed') : false;
        if ($ok === true) $sent[$day][$e] = time();
    }
    if (!$dry) update_option('sp_wk_abend_sent', $sent, false);
    return $out;
}
add_action('sp_wk_abend', function () { sp_wk_abend_run(false); });
add_action('init', function () {
    if (wp_next_scheduled('sp_wk_abend')) return;
    $t = new DateTime('today 19:00', sp_wk_tz());
    if ($t->getTimestamp() <= time()) $t->modify('+1 day');
    wp_schedule_event($t->getTimestamp(), 'daily', 'sp_wk_abend');
});

/* ---------- Seiten-Cache um Mitternacht leeren (Tageswechsel) ---------- */
add_action('init', function () {
    if (get_option('sp_wk_cron_v') === '2') return;
    for ($d = 13; $d <= 25; $d++) {
        $ts = (new DateTime(sprintf('2026-12-%02d 00:00:20', $d), sp_wk_tz()))->getTimestamp();
        if ($ts > time() && !wp_next_scheduled('sp_wk_purge', [$d])) wp_schedule_single_event($ts, 'sp_wk_purge', [$d]);
    }
    update_option('sp_wk_cron_v', '2', false);
});
add_action('sp_wk_purge', function () { update_option('sp_pc_gen', (int) get_option('sp_pc_gen') + 1); });

/* ---------- Look (Leiste, Hero, Button, Kategorie, Kaufbox, Warenkorb) ---------- */
add_action('wp_footer', function () {
    if (is_admin()) return;
    $pv = sp_wk_pv_day();
    $cfg = [
        'pv' => $pv, 'home' => is_front_page(), 'page' => sp_wk_is_page(),
        'co' => function_exists('is_checkout') && (is_checkout() || is_cart()),
        'off' => home_url('/?sp_wk=aus'), 'base' => $pv ? home_url('/?sp_wk=vorschau&k=' . sp_wkv_token() . '&tag=') : '',
        'min' => SP_WK_MIN, 'v1' => content_url('uploads/sp-hw/v-1056.webp'), 'v2' => content_url('uploads/sp-hw/v-r20.webp'),
    ];
    ?>
<style id="sp-wk-look">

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
.wkh.wkd{min-height:0;padding-top:178px;padding-bottom:34px}.wkh.wkd .in{max-width:1100px;margin:0 auto;display:flex;align-items:center;gap:40px;text-align:left}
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
<script id="sp-wk-js">
(function(){var C=<?php echo wp_json_encode($cfg); ?>;
function berlinDay(){try{var p=new Intl.DateTimeFormat('de-DE',{timeZone:'Europe/Berlin',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(new Date()),o={};p.forEach(function(x){o[x.type]=x.value;});var ymd=+(o.year+o.month+o.day);if(ymd===20261212)return 12;if(ymd<20261212)return 0;if(ymd>20261224)return 25;return +o.day;}catch(e){return 0;}}
var T=C.pv||berlinDay();if(T<12||T>25)return;var TEASER=T===12,AFTER=T===25;
function fm(n){return n.toFixed(2).replace('.',',')+' €';}
function cdTxt(){var s=(function(){try{var o={};new Intl.DateTimeFormat('en-GB',{timeZone:'Europe/Berlin',hour:'2-digit',minute:'2-digit',second:'2-digit',hourCycle:'h23'}).formatToParts(new Date()).forEach(function(x){o[x.type]=+x.value;});return Math.max(0,86400-(o.hour*3600+o.minute*60+o.second));}catch(e){var n=new Date(),m=new Date(n);m.setHours(24,0,0,0);return Math.max(0,Math.floor((m-n)/1000));}})();function p(v){return (v<10?'0':'')+v;}return p(Math.floor(s/3600))+':'+p(Math.floor(s%3600/60))+':'+p(s%60);}
function ck(n){var m=document.cookie.match(new RegExp('(?:^|; )'+n+'=([^;]*)'));return m?decodeURIComponent(m[1]):'';}
function claimed(){return +ck('sp_wk_d')===T;}
function pv(){if(!C.pv||document.getElementById('wk-pv'))return;var d=document.createElement('div');d.id='wk-pv';var g='';for(var i=12;i<=24;i++)g+='<a class="'+(i==T?'on':'')+'" href="'+C.base+i+(C.page?'&zu=kalender':'')+'">'+(i==12?'Vor':i+'.')+'</a>';
 d.innerHTML='<button type="button">❄ VORSCHAU · '+(TEASER?'12.12.':T+'.12.')+' ▾</button><div class="dd"><p>Tag simulieren (nur für dich, auch Warenkorb):</p><div class="g">'+g+'</div><a class="o" href="'+C.off+'">Vorschau beenden ✕</a></div>';document.body.appendChild(d);d.querySelector('button').onclick=function(){d.classList.toggle('on');};}
function banner(){var tb=document.getElementById('sp-top-banner');if(!tb)return;tb.classList.add('wk');if(!tb.querySelector('.wk-tb')){var a=document.createElement('a');a.className='wk-tb';a.href='/winterkalender/';a.innerHTML=TEASER?'❄ <b>Morgen startet der Winterkalender</b> · 12 Türen →':'❄ <b>Tür '+T+' ist offen</b> · ab 99 € gratis →';tb.appendChild(a);}}
function fab(){if(C.page||C.co||document.getElementById('wk-fab'))return;var a=document.createElement('a');a.id='wk-fab';a.href='/winterkalender/';a.innerHTML=TEASER?'<b>13</b><small>MORGEN</small>':'<b>'+T+'</b><small>ÖFFNEN</small>';a.setAttribute('aria-label','Winterkalender');document.body.appendChild(a);}
function snow(cv){var x=cv.getContext('2d'),k=devicePixelRatio||1,f=[];function rs(){cv.width=cv.offsetWidth*k;cv.height=cv.offsetHeight*k;f=[];for(var i=0;i<46;i++)f.push({x:Math.random()*cv.width,y:Math.random()*cv.height,r:(Math.random()*1.8+.6)*k,v:(Math.random()*.5+.2)*k,o:Math.random()*.6+.25});}rs();addEventListener('resize',rs);
 (function a(){x.clearRect(0,0,cv.width,cv.height);f.forEach(function(p){p.y+=p.v;p.x+=Math.sin(p.y/40)*.3;if(p.y>cv.height){p.y=-4;p.x=Math.random()*cv.width;}x.globalAlpha=p.o;x.beginPath();x.arc(p.x,p.y,p.r,0,7);x.fillStyle='#fff';x.fill();});requestAnimationFrame(a);})();}
function heroHtml(){var n=TEASER?13:T,gold=T==20,xmas=T==24;var h1=TEASER?'Ab morgen:<br><span>12 Türen bis Heiligabend.</span>':(xmas||gold?'Heute öffnest du':'Hinter Tür '+T)+'<br><span>'+(xmas?'die letzte Tür.':gold?'die goldene Tür.':'wartet dein Geschenk.')+'</span>';
 var cta=TEASER?'Kalender ansehen →':'Tür '+T+' öffnen 🎁',cd=TEASER?'Tür 13 öffnet sich um 0 Uhr':'Nur heute · noch <b class="c">'+cdTxt()+'</b>';
 return '<canvas></canvas><div class="in"><div><span class="pl">❄ WINTERKALENDER · 13.–24.12.</span><h2>'+h1+'</h2><div class="sb">Jeden Tag eine Tür: öffnen, Los freirubbeln, Geschenk abholen – ab 99 € Bestellwert gratis dabei.</div><div class="bt"><a class="cta" href="/winterkalender/">'+cta+'</a><div class="cd">'+cd+'</div><a class="fk" href="/winterkalender/"><span class="fh">❄ Dazu Schneeflocken sammeln</span><span class="fl"><i>Jede Tür = <b>1 ❄</b></i><i><b>3 ❄</b> Bac Water</i><i><b>7 ❄</b> GHK-Cu</i><i><b>10 ❄</b> Wunschflasche</i></span></a></div></div>'
 +'<div class="sc"><img class="va" src="'+C.v1+'" alt=""><img class="vb" src="'+C.v2+'" alt=""><div class="dr"><i></i><b>'+n+'</b></div><div class="hl2"></div><div class="hl"></div></div></div>';}
function heroM(){if(!C.home)return;var h=document.querySelector('.sp-hero2');if(!h||h.offsetParent===null)return;var w=h.querySelector('.sp-hero2-img-wrap');if(!w)return;h.classList.add('wk');var x=w.querySelector('.wkh');
 if(!x){x=document.createElement('div');x.className='wkh';x.innerHTML=heroHtml();var sc=x.querySelector('.sc'),bt=x.querySelector('.bt');x.querySelector('.in').appendChild(sc);x.querySelector('.in').appendChild(bt);
  w.insertBefore(x,w.firstChild);var top=h.getBoundingClientRect().top+scrollY;var tb=document.getElementById('sp-top-banner');var tbh=tb?tb.offsetHeight:32;x.style.marginTop=(tbh-top)+'px';var hd=document.querySelector('#masthead,header.site-header,.elementor-location-header');var hb=hd?Math.max(0,hd.getBoundingClientRect().bottom+scrollY-top+(top-tbh)):100;x.style.paddingTop=(Math.max(96,hb)+14)+'px';snow(x.querySelector('canvas'));}
 var c=x.querySelector('.c');if(c)c.textContent=cdTxt();}
function heroD(){if(!C.home||innerWidth<768)return;var hb=document.getElementById('sp-hero-banner');if(!hb)return;var x=document.querySelector('.wkh.wkd');
 if(!x){x=document.createElement('div');x.className='wkh wkd';x.innerHTML=heroHtml();hb.parentNode.insertBefore(x,hb);hb.style.display='none';snow(x.querySelector('canvas'));}
 var c=x.querySelector('.c');if(c)c.textContent=cdTxt();}
function strip(){if(TEASER)return;var cat=document.querySelector('#sp-cat .body');if(!cat||document.querySelector('.wk-strip'))return;var a=document.createElement('a');a.className='wk-strip';a.href='/winterkalender/';
 a.innerHTML='<span class="n">'+T+'</span><span class="t">Tür '+T+' ist offen<small>Ab 99 € Bestellwert ist das Geschenk von heute gratis dabei.</small></span><span class="a">Öffnen →</span>';cat.insertBefore(a,cat.firstChild);}
function buybox(){if(TEASER||document.querySelector('.wk-bb'))return;var prr=document.querySelector('#rx-buybox .rx-price-row');if(!prr)return;var a=document.createElement('a');a.className='wk-bb';a.href='/winterkalender/';
 a.innerHTML='<span class="n">'+T+'</span><span class="t">Heute im Winterkalender<small>Ab 99 € gibt’s das Geschenk hinter Tür '+T+' gratis dazu.</small></span><span class="a">Tür öffnen →</span>';prr.parentNode.insertBefore(a,prr.nextSibling);}
var CART=null,cf=0;function getCart(){if(cf&&Date.now()-cf<2500)return;cf=Date.now();fetch('/wp-json/wc/store/v1/cart',{credentials:'include'}).then(function(r){return r.json();}).then(function(d){CART=d;drawer();}).catch(function(){});}
if(window.jQuery)jQuery(document.body).on('added_to_cart removed_from_cart wc_fragments_refreshed',function(){cf=0;setTimeout(getCart,700);});
function drawer(){if(TEASER||AFTER)return;var dr=document.getElementById('sp-cart-drawer');if(!dr)return;var it=document.getElementById('sp-cd-items');if(!it)return;
 if(document.body.classList.contains('sp-cd-on'))getCart();if(!CART||!CART.items)return;var m=Math.pow(10,(CART.totals||{}).currency_minor_unit||2),sum=0,n=0,got=false;
 (CART.items||[]).forEach(function(i){var gift=false;(i.item_data||[]).forEach(function(x){if(x.key==='Geschenk'){gift=true;if(/Winterkalender/.test(x.value))got=true;}});var p=+i.prices.price/m;if(!gift&&p>0){sum+=p*i.quantity;n++;}});
 (CART.fees||[]).forEach(function(f){if(/Winterkalender/.test(f.name||''))got=true;});
 var box=dr.querySelector('.wk-cbox');if(!n){if(box)box.remove();return;}
 var sub=document.getElementById('sp-cd-subtotal-row');if(!box){box=document.createElement('div');box.className='wk-cbox';if(sub)sub.parentNode.insertBefore(box,sub);else it.parentNode.insertBefore(box,it.nextSibling);}
 var ok=sum>=C.min,cl=claimed()||got,pc=Math.min(100,sum/C.min*100),h;
 if(got)h='<div class="r"><span class="n">'+T+'</span><span class="t">✓ Dein Tür-'+T+'-Geschenk ist dabei<small>Gratis – liegt mit im Paket.</small></span></div>';
 else if(ok&&!cl)h='<div class="r"><span class="n">'+T+'</span><span class="t">99 € erreicht 🎁<small>Tür '+T+' noch nicht geöffnet? Hol dir dein Geschenk.</small></span><a href="/winterkalender/">Öffnen →</a></div>';
 else if(ok&&cl)h='<div class="r"><span class="n">'+T+'</span><span class="t">Geschenk reserviert ✓<small>Es erscheint an der Kasse mit der E-Mail, mit der du es abgeholt hast.</small></span></div>';
 else h='<div class="r"><span class="n">'+T+'</span><span class="t">Noch '+fm(C.min-sum)+' bis zu deinem Geschenk<small>Ab 99 € ist das Geschenk hinter Tür '+T+' gratis dabei.</small></span>'+(cl?'':'<a href="/winterkalender/">Tür öffnen</a>')+'</div>';
 h+='<div class="bar"><i style="width:'+(got?100:pc).toFixed(0)+'%"></i></div>';
 box.classList.toggle('ok',got||ok);if(box.dataset.h!==h){box.innerHTML=h;box.dataset.h=h;}}
var R10=null,r10t=0;function r10(){var dr=document.getElementById('sp-cart-drawer');if(!dr||!document.body.classList.contains('sp-cd-on'))return;var it=document.getElementById('sp-cd-items');if(!it)return;
 if(!R10||Date.now()-r10t>20000){if(r10t&&Date.now()-r10t<3000)return;r10t=Date.now();fetch('/wp-admin/admin-ajax.php',{method:'POST',credentials:'same-origin',body:new URLSearchParams({action:'sp_wk_r10'})}).then(function(r){return r.json();}).then(function(j){R10=j;r10t=Date.now();r10draw();}).catch(function(){});return;}r10draw();}
function r10draw(){var dr=document.getElementById('sp-cart-drawer');if(!dr)return;var b=dr.querySelector('.wk-r10');if(!R10||!R10.due){if(b)b.remove();return;}var it=document.getElementById('sp-cd-items');
 if(!b){b=document.createElement('div');b.className='wk-cbox ok wk-r10';it.parentNode.insertBefore(b,it.nextSibling);}
 var o=R10.opts.map(function(x){return '<option value="'+x[0]+'"'+(x[0]==R10.picked?' selected':'')+'>'+x[1]+'</option>';}).join('');
 var h='<div class="r"><span class="n">❄</span><span class="t">'+(R10.picked?'✓ Wunschflasche gewählt':'Du hast 10 Schneeflocken!')+'<small>'+(R10.picked?(R10.basis>=C.min?'Liegt gratis in deinem Warenkorb.':'Kommt ab 99 € Warenwert gratis dazu.'):'Such dir eine Flasche aus – sie kommt ab 99 € gratis dazu.')+'</small></span></div>'
  +'<div style="display:flex;gap:8px;margin-top:10px"><select class="wk-r10s" style="flex:1;min-width:0;height:40px;border-radius:10px;border:1px solid #2B4479;background:#0B1630;color:#fff;padding:0 10px;font:600 13px Inter,sans-serif">'+(R10.picked?'':'<option value="">Flasche wählen …</option>')+o+'</select><button type="button" class="wk-r10b" style="height:40px;border-radius:10px;border:0;background:#F2D08A;color:#1A1205;font:800 13px Inter,sans-serif;padding:0 14px;box-shadow:none">'+(R10.picked?'Ändern':'Übernehmen')+'</button></div>';
 if(b.dataset.h!==h){b.innerHTML=h;b.dataset.h=h;b.querySelector('.wk-r10b').onclick=function(){var v=b.querySelector('.wk-r10s').value;if(!v)return;this.disabled=true;
  fetch('/wp-admin/admin-ajax.php',{method:'POST',credentials:'same-origin',body:new URLSearchParams({action:'sp_wk_r10',pick:v})}).then(function(r){return r.json();}).then(function(j){R10=j;r10t=Date.now();b.dataset.h='';r10draw();if(window.jQuery)jQuery(document.body).trigger('added_to_cart',[{},'',null]);}).catch(function(){});};}}
if(window.jQuery)jQuery(document.body).on('added_to_cart removed_from_cart',function(){r10t=Date.now()-17000;});
function run(){if(AFTER){try{r10();}catch(e){}return;}try{pv();banner();fab();heroD();heroM();strip();buybox();drawer();r10();}catch(e){}}
run();document.addEventListener('DOMContentLoaded',run);setInterval(run,800);
})();
</script>
    <?php
}, 260);
