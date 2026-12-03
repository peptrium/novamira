<?php
/**
 * Plugin Name: SP Kasse – Schritte messen
 * Description: (2026-12-03, user: "starte mit Ladezeit und Kasse") Misst pro Kassenbesuch, wie weit ein Besucher kommt:
 *   geöffnet → E-Mail → Adresse → Bestellen geklickt (+ Zahlungsart beim Klick) und beim Verlassen ohne Klick
 *   den letzten Schritt, die Zeit auf der Seite und den Warenkorbwert. Nur Messung, ändert nichts an der Kasse.
 *   Daten: wp_sp_stats type='kf', campaign = Schritt bzw. 'exit:<schritt>:<sek>:<wert>' / 'klick:<zahlungsart>'.
 *   Auswertung: Peptrium Dashboard → Analyse → Karte "Kasse Schritt für Schritt".
 */
if (!defined('ABSPATH')) exit;

function sp_ks_steps() { return ['view', 'mail', 'adresse', 'klick']; }

add_action('wp_footer', function () {
    if (is_admin() || !function_exists('is_checkout') || !is_checkout() || is_order_received_page()) return;
    if (function_exists('is_wc_endpoint_url') && is_wc_endpoint_url('order-pay')) return;
    if (function_exists('sp_an_should_track') && !sp_an_should_track()) return;
    ?>
<script id="sp-kasse-schritte">
(function(){
  var A=<?php echo wp_json_encode(admin_url('admin-ajax.php')); ?>,sent={},t0=Date.now(),last='view',clicked=0,total=0,pm='';
  function send(s,beacon){try{var fd=new FormData();fd.append('action','sp_ks');fd.append('s',s);
    if(beacon&&navigator.sendBeacon){navigator.sendBeacon(A,fd);}else{fetch(A,{method:'POST',body:fd,credentials:'same-origin',keepalive:true});}}catch(e){}}
  function step(s){if(sent[s])return;sent[s]=1;last=s;send(s);}
  step('view');
  var th=0;function check(){if(th)return;th=setTimeout(function(){th=0;if(!window.wp||!wp.data)return;
    try{var c=wp.data.select('wc/store/cart').getCartData()||{};var b=c.billingAddress||{},s=c.shippingAddress||{};
      var m=Math.pow(10,((c.totals||{}).currency_minor_unit)||2);total=Math.round((+((c.totals||{}).total_price||0))/m);
      if(/^[^@\s]+@[^@\s]+\.[a-z]{2,}$/i.test(b.email||''))step('mail');
      var a=s.first_name?s:b;if(a.first_name&&a.last_name&&a.address_1&&a.postcode&&a.city)step('adresse');
      var ps=wp.data.select('wc/store/payment');if(ps&&ps.getActivePaymentMethod)pm=ps.getActivePaymentMethod()||pm;
    }catch(e){}},400);}
  var iv=setInterval(function(){if(window.wp&&wp.data&&wp.data.select('wc/store/cart')){clearInterval(iv);wp.data.subscribe(check);check();}},300);
  document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('.wc-block-components-checkout-place-order-button');
    if(!b)return;clicked=1;if(!sent.klick){sent.klick=1;last='klick';send('klick:'+(pm||'?').replace(/[^a-z0-9_-]/gi,'').slice(0,20));}},true);
  var gone=0;function leave(){if(gone||clicked)return;gone=1;var sec=Math.min(3600,Math.round((Date.now()-t0)/1000));send('exit:'+last+':'+sec+':'+total,true);}
  window.addEventListener('pagehide',leave);
  document.addEventListener('visibilitychange',function(){if(document.visibilityState==='hidden'&&(Date.now()-t0)>15000)leave();});
})();
</script>
    <?php
}, 140);

function sp_ks_ajax() {
    $s = isset($_POST['s']) ? sanitize_text_field(wp_unslash($_POST['s'])) : '';
    $ok = in_array($s, ['view', 'mail', 'adresse'], true)
        || preg_match('/^klick:[a-z0-9_-]{1,20}$/i', $s) || $s === 'klick:?'
        || preg_match('/^exit:(view|mail|adresse):\d{1,4}:\d{1,5}$/', $s);
    if (!$ok || !function_exists('sp_an_insert')) wp_die('', '', ['response' => 204]);
    if (function_exists('sp_an_should_track') && !sp_an_should_track()) wp_die('', '', ['response' => 204]);
    $k = 'sp_ks_' . md5((function_exists('sp_an_visitor_hash') ? sp_an_visitor_hash() : '') . wp_date('Ymd'));
    $n = (int) get_transient($k);
    if ($n >= 40) wp_die('', '', ['response' => 204]);
    set_transient($k, $n + 1, DAY_IN_SECONDS);
    sp_an_insert(['type' => 'kf', 'ptype' => 'checkout', 'campaign' => substr($s, 0, 50)]);
    wp_die('', '', ['response' => 204]);
}
add_action('wp_ajax_sp_ks', 'sp_ks_ajax');
add_action('wp_ajax_nopriv_sp_ks', 'sp_ks_ajax');

/* ---------- Auswertung im Analyse-Tab ---------- */
add_action('sp_an_render_insights', function ($start, $end, $since = '') {
    global $wpdb;
    $t = $wpdb->prefix . 'sp_stats';
    $rows = $wpdb->get_results($wpdb->prepare("SELECT vh, day, campaign FROM $t WHERE type='kf' AND day BETWEEN %s AND %s", $start, $end));
    $ord = $wpdb->get_results($wpdb->prepare("SELECT DISTINCT vh, day FROM $t WHERE type='order' AND day BETWEEN %s AND %s", $start, $end));
    $V = [];
    foreach ($rows as $r) {
        $k = $r->vh . '|' . $r->day;
        $V[$k] = $V[$k] ?? ['s' => [], 'pm' => '', 'exit' => null];
        $c = (string) $r->campaign;
        if (in_array($c, ['view', 'mail', 'adresse'], true)) $V[$k]['s'][$c] = 1;
        elseif (strpos($c, 'klick:') === 0) { $V[$k]['s']['klick'] = 1; $V[$k]['pm'] = substr($c, 6); }
        elseif (strpos($c, 'exit:') === 0) { $p = explode(':', $c); $V[$k]['exit'] = [$p[1] ?? '', (int) ($p[2] ?? 0), (int) ($p[3] ?? 0)]; }
    }
    foreach ($ord as $o) { $k = $o->vh . '|' . $o->day; if (isset($V[$k])) $V[$k]['s']['order'] = 1; }
    $n = count($V);
    echo '<div class="sp-dash-card"><h3>Kasse Schritt für Schritt</h3>';
    if (!$n) { echo '<p style="color:#666">Noch keine Daten (Messung läuft seit 03.12.2026).</p></div>'; return; }
    $lab = ['view' => 'Kasse geöffnet', 'mail' => 'E-Mail eingegeben', 'adresse' => 'Adresse vollständig', 'klick' => 'Auf „Bestellen“ getippt', 'order' => 'Bestellung abgeschlossen'];
    echo '<table class="widefat striped" style="max-width:640px"><thead><tr><th>Schritt</th><th style="text-align:right">Besucher</th><th style="text-align:right">von allen</th><th style="text-align:right">vom Schritt davor</th></tr></thead><tbody>';
    $prev = null;
    foreach ($lab as $s => $l) {
        $c = 0;
        foreach ($V as $v) if (!empty($v['s'][$s]) || ($s === 'view')) $c++;
        if ($s === 'view') $c = $n;
        printf('<tr><td>%s</td><td style="text-align:right">%d</td><td style="text-align:right">%d %%</td><td style="text-align:right">%s</td></tr>', esc_html($l), $c, round($c / $n * 100), $prev ? round($c / max(1, $prev) * 100) . ' %' : '–');
        $prev = $c;
    }
    echo '</tbody></table>';
    $ex = [];
    $pm = [];
    foreach ($V as $v) {
        if (!empty($v['s']['klick'])) $pm[$v['pm'] ?: '?'] = ($pm[$v['pm'] ?: '?'] ?? 0) + 1;
        if ($v['exit'] && empty($v['s']['order'])) {
            $e = $v['exit'][0];
            $ex[$e] = $ex[$e] ?? ['n' => 0, 'sec' => [], 'val' => 0];
            $ex[$e]['n']++; $ex[$e]['sec'][] = $v['exit'][1]; $ex[$e]['val'] += $v['exit'][2];
        }
    }
    if ($ex) {
        echo '<h4 style="margin:16px 0 6px">Verlassen ohne zu bestellen – wo?</h4><table class="widefat striped" style="max-width:640px"><thead><tr><th>Zuletzt erreicht</th><th style="text-align:right">Besucher</th><th style="text-align:right">Zeit (Median)</th><th style="text-align:right">Warenkorb gesamt</th></tr></thead><tbody>';
        foreach (['view', 'mail', 'adresse'] as $e) {
            if (empty($ex[$e])) continue;
            $s = $ex[$e]['sec']; sort($s); $med = $s[(int) floor((count($s) - 1) / 2)];
            printf('<tr><td>%s</td><td style="text-align:right">%d</td><td style="text-align:right">%s</td><td style="text-align:right">%s</td></tr>',
                esc_html($lab[$e]), $ex[$e]['n'], $med >= 60 ? floor($med / 60) . ' min ' . ($med % 60) . ' s' : $med . ' s', esc_html(number_format_i18n($ex[$e]['val'], 0) . ' €'));
        }
        echo '</tbody></table>';
    }
    if ($pm) {
        $pl = ['bacs' => 'Vorkasse', 'nowpayments' => 'Krypto', 'sp_wallet' => 'Guthaben'];
        echo '<p style="margin-top:12px;color:#444">Zahlungsart beim Tippen auf „Bestellen“: ';
        $o = [];
        foreach ($pm as $k => $c) $o[] = esc_html(($pl[$k] ?? $k) . ' ' . $c);
        echo implode(' · ', $o) . '</p>';
    }
    echo '<p style="color:#888;font-size:12px">Ein Besucher = ein Gerät pro Tag. "Verlassen" wird beim Schließen oder Wegwechseln gemessen (nicht jeder Browser meldet das zuverlässig).</p></div>';
}, 16, 3);
