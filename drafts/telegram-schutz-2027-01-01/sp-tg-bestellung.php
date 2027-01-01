<?php
/**
 * Plugin Name: Peptrium – Bestellstatus im Telegram-Bot
 * Description: Der Bot fragt Bestellnummer, E-Mail und Vorname ab, prüft sie gegen die Bestellung und
 *              antwortet mit dem Stand. Auf Wunsch (Knopf) automatische Updates: Zahlung da, Verzögerung
 *              nach 2 Werktagen, Paket unterwegs mit DHL-Nummer, Storno. Braucht sp-telegram.php.
 */
if (!defined('ABSPATH')) exit;

define('SP_TGO_TTL', 20 * MINUTE_IN_SECONDS);   // Abfrage-Dialog
define('SP_TGO_MAXFAIL', 5);                     // Fehlversuche pro Telegram-Konto und Tag
define('SP_TGO_SUB_DAYS', 30);                   // Updates höchstens so lange

/* ---------- Hilfsfunktionen ---------- */

function sp_tgo_send($chat, $text, $kb = null) {
    $m = ['chat_id' => $chat, 'text' => $text, 'parse_mode' => 'HTML', 'link_preview_options' => ['is_disabled' => true]];
    if ($kb) $m['reply_markup'] = ['inline_keyboard' => $kb];
    return sp_tg_api('sendMessage', $m);
}

function sp_tgo_norm_name($s) {
    $s = remove_accents(mb_strtolower(trim((string) $s)));
    return preg_replace('/[^a-z]/', '', $s);
}

function sp_tgo_find_order($nr) {
    $nr = (int) preg_replace('/\D/', '', (string) $nr);
    if ($nr <= 0) return null;
    $ids = wc_get_orders(['limit' => 1, 'return' => 'ids', 'meta_key' => '_sp_order_number', 'meta_value' => (string) $nr, 'status' => array_keys(wc_get_order_statuses())]);
    if ($ids) return wc_get_order($ids[0]);
    $o = wc_get_order($nr);
    if ($o && $o instanceof WC_Order && !$o->get_meta('_sp_order_number') && $o->get_type() === 'shop_order') return $o;
    return null;
}

function sp_tgo_nr($o) { return (string) ($o->get_meta('_sp_order_number') ?: $o->get_id()); }

function sp_tgo_matches($o, $mail, $name) {
    if (!$o) return false;
    if (strtolower(trim($mail)) !== strtolower(trim((string) $o->get_billing_email()))) return false;
    $n = sp_tgo_norm_name($name);
    if ($n === '') return false;
    foreach ([$o->get_billing_first_name(), $o->get_shipping_first_name()] as $fn) {
        if ($fn === '') continue;
        if (sp_tgo_norm_name($fn) === $n) return true;
        $first = preg_split('/[\s\-]+/', trim($fn))[0] ?? '';
        if ($first !== '' && sp_tgo_norm_name($first) === $n) return true;
    }
    return false;
}

/** Werktage (Mo–Fr ohne bundesweite Feiertage) ab $ts weiterzählen. */
function sp_tgo_holidays($y) {
    $e = easter_date_safe($y);
    $d = ["$y-01-01", "$y-05-01", "$y-10-03", "$y-12-25", "$y-12-26"];
    foreach ([-2, 1, 39, 50] as $off) $d[] = wp_date('Y-m-d', $e + $off * DAY_IN_SECONDS);
    return $d;
}
function easter_date_safe($y) {
    // Gauß'sche Osterformel (ohne ext-calendar)
    $a = $y % 19; $b = intdiv($y, 100); $c = $y % 100; $d = intdiv($b, 4); $e = $b % 4;
    $f = intdiv($b + 8, 25); $g = intdiv($b - $f + 1, 3); $h = (19 * $a + $b - $d - $g + 15) % 30;
    $i = intdiv($c, 4); $k = $c % 4; $l = (32 + 2 * $e + 2 * $i - $h - $k) % 7; $m = intdiv($a + 11 * $h + 22 * $l, 451);
    $mo = intdiv($h + $l - 7 * $m + 114, 31); $da = (($h + $l - 7 * $m + 114) % 31) + 1;
    return (new DateTime("$y-$mo-$da 12:00", wp_timezone()))->getTimestamp();
}
function sp_tgo_is_workday($ts) {
    $w = (int) wp_date('N', $ts);
    if ($w >= 6) return false;
    return !in_array(wp_date('Y-m-d', $ts), sp_tgo_holidays((int) wp_date('Y', $ts)), true);
}
function sp_tgo_add_workdays($ts, $n) {
    while ($n > 0) { $ts += DAY_IN_SECONDS; if (sp_tgo_is_workday($ts)) $n--; }
    return $ts;
}
function sp_tgo_day($ts) {
    $tage = ['', 'Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa', 'So'];
    return $tage[(int) wp_date('N', $ts)] . ' ' . wp_date('j.n.', $ts);
}

/** Bis wann soll das Paket raus? (Zahlung + 2 Werktage, Tagesende) */
function sp_tgo_ship_by($o) {
    $p = $o->get_date_paid();
    if (!$p) return 0;
    $t = sp_tgo_add_workdays($p->getTimestamp(), 2);
    return (new DateTime(wp_date('Y-m-d 23:59:59', $t), wp_timezone()))->getTimestamp();
}

function sp_tgo_items_line($o) {
    $p = [];
    foreach ($o->get_items() as $it) {
        if ($it->get_meta('Geschenk') || $it->get_meta('_sp_gift') || (float) $it->get_total() <= 0) continue;
        $p[] = $it->get_quantity() . '× ' . $it->get_name();
    }
    return $p ? esc_html(implode(', ', array_slice($p, 0, 4)) . (count($p) > 4 ? ' …' : '')) : '';
}

/* ---------- Status-Texte ---------- */

function sp_tgo_status_html($o, $first = '') {
    $nr = sp_tgo_nr($o);
    $st = $o->get_status();
    $created = $o->get_date_created() ? wp_date('j.n.Y', $o->get_date_created()->getTimestamp()) : '';
    $head = "<b>📦 Bestellung #$nr</b> · $created\n" . (($il = sp_tgo_items_line($o)) ? "<i>$il</i>\n" : '') . "\n";
    $kb = [];
    $hi = $first !== '' ? esc_html($first) . ', ' : '';

    if (in_array($st, ['on-hold', 'pending'], true)) {
        $sum = wc_price($o->get_total());
        $sum = html_entity_decode(wp_strip_all_tags($sum), ENT_QUOTES, 'UTF-8');
        if ($o->get_payment_method() === 'nowpayments') {
            $t = $head . "<b>Status: ⏳ Krypto-Zahlung noch nicht bestätigt</b>\n\n"
               . "Sobald die Zahlung im Netzwerk bestätigt ist, geht deine Bestellung automatisch weiter. Das dauert je nach Coin meist nur Minuten.\n\nBetrag: <b>$sum</b>";
        } else {
            $t = $head . "<b>Status: ⏳ Wartet auf deine Zahlung</b>\n\n"
               . "Deine Bestellung ist bei uns, die Überweisung aber noch nicht. Überweisungen brauchen meist 1 Werktag. Sobald das Geld da ist, packen wir dein Paket.\n\n"
               . "Betrag: <b>$sum</b>\nBankdaten und Verwendungszweck findest du in deiner Bestellbestätigung per E-Mail.\n\n"
               . "🛡 Wir fragen nie per Telegram nach Zahlungen oder Bankdaten.";
        }
        return [$t, $kb, true];
    }

    if ($st === 'processing') {
        $paid = $o->get_date_paid() ? wp_date('j.n.', $o->get_date_paid()->getTimestamp()) : '';
        $by = sp_tgo_ship_by($o);
        if ($by && time() > $by) {
            $t = $head . "<b>Status: 📦 Wird gepackt</b>\n\n"
               . "Deine Zahlung ist am $paid eingegangen ✓\n\n"
               . "{$hi}gerade haben wir sehr viele Bestellungen, deshalb dauert es bei dir etwas länger als sonst. Dein Paket ist fest eingeplant und geht in Kürze raus. Sorry für die Wartezeit 🙏\n\n"
               . "Sobald es unterwegs ist, bekommst du die DHL-Sendungsnummer per E-Mail.";
        } else {
            $t = $head . "<b>Status: 📦 Zahlung eingegangen, wird gepackt</b>\n\n"
               . ($by ? "Deine Zahlung ist am $paid eingegangen ✓ Dein Paket geht spätestens am <b>" . sp_tgo_day($by) . "</b> raus.\n\n" : "Deine Zahlung ist eingegangen ✓ Wir packen dein Paket.\n\n")
               . "Sobald es unterwegs ist, bekommst du die DHL-Sendungsnummer per E-Mail.";
        }
        return [$t, $kb, true];
    }

    if ($st === 'completed') {
        $trk = trim((string) $o->get_meta('_sp_tracking_number'));
        $done = $o->get_date_completed() ? $o->get_date_completed()->getTimestamp() : 0;
        $t = $head . "<b>Status: 🚚 Unterwegs zu dir</b>\n\n" . ($done ? "Verschickt am " . sp_tgo_day($done) . " mit DHL.\n" : '');
        if ($trk !== '') {
            $t .= "Sendungsnummer: <code>" . esc_html($trk) . "</code>\n";
            if (function_exists('sp_tracking_dhl_url')) $kb[] = [['text' => '🔎 Sendung bei DHL verfolgen', 'url' => sp_tracking_dhl_url($trk)]];
        }
        if ($done && time() > sp_tgo_add_workdays($done, 4)) {
            $t .= "\nNoch nicht angekommen? Schreib uns an @" . SP_TG_SUPPORT . " mit deiner Bestellnummer, dann kümmern wir uns.";
        } else {
            $t .= "\nDHL liefert meist in 1 bis 2 Werktagen.";
        }
        return [$t, $kb, false];
    }

    if ($st === 'cancelled' || $st === 'failed') {
        return [$head . "<b>Status: ❌ Storniert</b>\n\nDiese Bestellung wurde storniert. Fragen dazu? Schreib an @" . SP_TG_SUPPORT . ".", $kb, false];
    }
    if ($st === 'refunded') {
        return [$head . "<b>Status: ↩️ Erstattet</b>\n\nDer Betrag wurde erstattet. Fragen dazu? Schreib an @" . SP_TG_SUPPORT . ".", $kb, false];
    }
    return [$head . "<b>Status:</b> " . esc_html(wc_get_order_status_name($st)) . "\n\nFragen? Schreib an @" . SP_TG_SUPPORT . ".", $kb, false];
}

/* ---------- Dialog ---------- */

function sp_tgo_state($uid) { return get_transient('sp_tgo_s_' . (int) $uid); }
function sp_tgo_set_state($uid, $s) { set_transient('sp_tgo_s_' . (int) $uid, $s, SP_TGO_TTL); }
function sp_tgo_clear($uid) { delete_transient('sp_tgo_s_' . (int) $uid); }

function sp_tgo_cancel_kb() { return [[['text' => '✕ Abbrechen', 'callback_data' => 'o:x']]]; }

function sp_tgo_start($chat, $uid, $nr = '') {
    $fails = (int) get_transient('sp_tgo_f_' . $uid);
    if ($fails >= SP_TGO_MAXFAIL) {
        sp_tgo_send($chat, "Zu viele Versuche für heute. Schreib bitte direkt an @" . SP_TG_SUPPORT . " mit deiner Bestellnummer, dann schauen wir nach.", [[['text' => '🙋 @' . SP_TG_SUPPORT . ' schreiben', 'url' => 'https://t.me/' . SP_TG_SUPPORT]]]);
        return;
    }
    if ($nr !== '') {
        sp_tgo_set_state($uid, ['step' => 'mail', 'nr' => $nr]);
        sp_tgo_send($chat, "<b>📦 Bestellung #" . esc_html($nr) . " prüfen</b>\n\n<b>Schritt 2 von 3:</b> Mit welcher <b>E-Mail-Adresse</b> hast du bestellt?", sp_tgo_cancel_kb());
        return;
    }
    sp_tgo_set_state($uid, ['step' => 'nr']);
    sp_tgo_send($chat, "<b>📦 Wo ist meine Bestellung?</b>\n\nIch schaue direkt im Shop nach. Dafür brauche ich drei Angaben, damit nur du deine Bestellung sehen kannst.\n\n<b>Schritt 1 von 3:</b> Wie lautet deine <b>Bestellnummer</b>? Sie steht in deiner Bestätigungsmail, z. B. <code>3425</code>.", sp_tgo_cancel_kb());
}

/** Wird von sp_tg_on_private zuerst aufgerufen. true = Nachricht erledigt. */
function sp_tgo_private($msg) {
    $chat = (int) $msg['chat']['id'];
    $uid = (int) ($msg['from']['id'] ?? 0);
    $t = trim((string) ($msg['text'] ?? ''));
    if (!$uid) return false;

    if (preg_match('~^/(bestellung|status|bestellstatus)\b~iu', $t) || preg_match('~^/start\s+bestellung~i', $t)) { sp_tgo_start($chat, $uid); return true; }

    $s = sp_tgo_state($uid);
    if ($s) {
        if ($t === '' ) { sp_tgo_send($chat, 'Bitte schick mir die Angabe als Text.', sp_tgo_cancel_kb()); return true; }
        if ($t[0] === '/') { sp_tgo_clear($uid); return false; } // anderer Befehl bricht ab
        if ($s['step'] === 'nr') {
            $nr = preg_replace('/\D/', '', $t);
            if (strlen($nr) < 3 || strlen($nr) > 7) { sp_tgo_send($chat, "Das sieht nicht nach einer Bestellnummer aus. Schick mir nur die Zahl, z. B. <code>3425</code>.", sp_tgo_cancel_kb()); return true; }
            sp_tgo_set_state($uid, ['step' => 'mail', 'nr' => $nr]);
            sp_tgo_send($chat, "<b>Schritt 2 von 3:</b> Mit welcher <b>E-Mail-Adresse</b> hast du bestellt?", sp_tgo_cancel_kb());
            return true;
        }
        if ($s['step'] === 'mail') {
            if (!is_email($t)) { sp_tgo_send($chat, "Das ist keine gültige E-Mail-Adresse. Versuch es nochmal, z. B. <code>name@beispiel.de</code>.", sp_tgo_cancel_kb()); return true; }
            $s['step'] = 'name'; $s['mail'] = $t;
            sp_tgo_set_state($uid, $s);
            sp_tgo_send($chat, "<b>Schritt 3 von 3:</b> Wie lautet dein <b>Vorname</b> in der Bestellung?", sp_tgo_cancel_kb());
            return true;
        }
        if ($s['step'] === 'name') {
            sp_tgo_clear($uid);
            sp_tgo_check($chat, $uid, $s['nr'], $s['mail'], $t);
            return true;
        }
    }

    // Natürliche Fragen ("wo ist meine Bestellung", "wann kommt mein Paket") starten den Dialog
    if ($t !== '' && $t[0] !== '/' && preg_match('~(wo\s+(ist|bleibt)\s+(meine?|mein)\s+(bestellung|paket|sendung|lieferung))|(meine?\s+bestellung)|(mein\s+paket)|(bestellstatus)|(sendungsnummer)|(wann\s+kommt)|(noch\s+nicht\s+(da|angekommen))|(schon\s+versendet)|(verschickt)~iu', $t)) {
        sp_tgo_start($chat, $uid);
        return true;
    }
    // Nur eine Zahl wie 3425 → als Bestellnummer verstehen
    if (preg_match('~^#?\s*(3\d{3}|\d{4,5})$~', $t, $m)) {
        sp_tgo_start($chat, $uid, $m[1]);
        return true;
    }
    return false;
}

function sp_tgo_check($chat, $uid, $nr, $mail, $name) {
    $fkey = 'sp_tgo_f_' . $uid;
    $okey = 'sp_tgo_fo_' . md5($nr);
    if ((int) get_transient($fkey) >= SP_TGO_MAXFAIL || (int) get_transient($okey) >= 8) { sp_tgo_start($chat, $uid); return; }
    $o = sp_tgo_find_order($nr);
    if (!sp_tgo_matches($o, $mail, $name)) {
        set_transient($fkey, (int) get_transient($fkey) + 1, DAY_IN_SECONDS);
        set_transient($okey, (int) get_transient($okey) + 1, DAY_IN_SECONDS);
        sp_tgo_logit('fail', $nr);
        $left = max(0, SP_TGO_MAXFAIL - (int) get_transient($fkey));
        sp_tgo_send($chat, "Dazu habe ich leider keine Bestellung gefunden 🤔\n\nBitte prüf Bestellnummer, E-Mail und Vorname, genau so wie in der Bestätigungsmail." . ($left ? " Du hast noch $left Versuche." : ''), [
            [['text' => '🔁 Nochmal versuchen', 'callback_data' => 'o:start']],
            [['text' => '🙋 @' . SP_TG_SUPPORT . ' schreiben', 'url' => 'https://t.me/' . SP_TG_SUPPORT]],
        ]);
        return;
    }
    delete_transient($fkey);
    $ok = (array) get_transient('sp_tgo_ok_' . $uid);
    $ok[] = $o->get_id();
    set_transient('sp_tgo_ok_' . $uid, array_values(array_unique($ok)), HOUR_IN_SECONDS);
    list($t, $kb, $open) = sp_tgo_status_html($o, trim($name));
    $subs = (array) get_option('sp_tgo_subs', []);
    if ($open) {
        if (!empty($subs[$o->get_id()]) && (int) $subs[$o->get_id()]['c'] === $chat) {
            $t .= "\n\n🔔 Updates sind aktiv. Ich melde mich hier, sobald sich etwas ändert.";
            $kb[] = [['text' => '🔕 Updates ausschalten', 'callback_data' => 'o:off:' . $o->get_id()]];
        } else {
            $kb[] = [['text' => '🔔 Updates hier per Telegram', 'callback_data' => 'o:sub:' . $o->get_id()]];
        }
    }
    $kb[] = [['text' => '🙋 Frage an @' . SP_TG_SUPPORT, 'url' => 'https://t.me/' . SP_TG_SUPPORT], ['text' => '🧭 Menü', 'callback_data' => 'm:home']];
    sp_tgo_send($chat, $t, $kb);
    sp_tgo_logit('ok', sp_tgo_nr($o), $o->get_status());
}

function sp_tgo_callback($cq) {
    $uid = (int) $cq['from']['id'];
    $chat = (int) ($cq['message']['chat']['id'] ?? 0);
    $d = (string) ($cq['data'] ?? '');
    $ans = '';
    if ($d === 'o:x') {
        sp_tgo_clear($uid);
        sp_tg_api('editMessageText', ['chat_id' => $chat, 'message_id' => $cq['message']['message_id'], 'parse_mode' => 'HTML', 'text' => 'Abgebrochen. Mit /bestellung kannst du jederzeit neu starten.', 'reply_markup' => ['inline_keyboard' => [[['text' => '🧭 Menü', 'callback_data' => 'm:home']]]]]);
    } elseif ($d === 'o:start') {
        sp_tgo_start($chat, $uid);
    } elseif (preg_match('~^o:(sub|off):(\d+)$~', $d, $m)) {
        $id = (int) $m[2];
        $ok = (array) get_transient('sp_tgo_ok_' . $uid);
        $subs = (array) get_option('sp_tgo_subs', []);
        if ($m[1] === 'sub') {
            if (!in_array($id, $ok, true)) { $ans = 'Bitte frag den Status kurz neu ab.'; }
            else {
                $o = wc_get_order($id);
                $subs[$id] = ['c' => $chat, 'u' => $uid, 't' => time(), 'st' => $o ? $o->get_status() : '', 'late' => 0];
                update_option('sp_tgo_subs', $subs, false);
                $ans = 'Updates sind an 🔔';
                sp_tgo_send($chat, "🔔 <b>Updates für #" . esc_html($o ? sp_tgo_nr($o) : $id) . " sind aktiv.</b>\n\nIch schreibe dir hier, wenn deine Zahlung eingegangen ist, wenn es länger dauert und sobald dein Paket mit DHL unterwegs ist. Nach dem Versand enden die Updates von selbst.");
                sp_tgo_logit('sub', $o ? sp_tgo_nr($o) : $id);
            }
        } else {
            if (isset($subs[$id]) && (int) $subs[$id]['u'] === $uid) { unset($subs[$id]); update_option('sp_tgo_subs', $subs, false); }
            $ans = 'Updates sind aus 🔕';
        }
    }
    sp_tg_api('answerCallbackQuery', ['callback_query_id' => $cq['id'], 'text' => $ans]);
}

function sp_tgo_logit($ev, $nr, $st = '') {
    $l = (array) get_option('sp_tgo_log', []);
    $l[] = ['t' => time(), 'ev' => $ev, 'nr' => (string) $nr, 'st' => $st];
    update_option('sp_tgo_log', array_slice($l, -200), false);
}

/* ---------- Automatische Updates ---------- */

function sp_tgo_notify($order_id, $text, $kb = null, $end = false) {
    $subs = (array) get_option('sp_tgo_subs', []);
    if (empty($subs[$order_id])) return;
    $r = sp_tgo_send((int) $subs[$order_id]['c'], $text, $kb);
    if (empty($r['ok']) && stripos((string) ($r['description'] ?? ''), 'blocked') !== false) $end = true;
    if ($end) unset($subs[$order_id]);
    update_option('sp_tgo_subs', $subs, false);
}

add_action('woocommerce_order_status_changed', function ($id, $from, $to) {
    $subs = (array) get_option('sp_tgo_subs', []);
    if (empty($subs[$id])) return;
    // Sendungsnummer wird vor dem Statuswechsel gespeichert; kurz warten, damit alles fertig ist
    wp_schedule_single_event(time() + 30, 'sp_tgo_status_ev', [(int) $id, (string) $to]);
}, 50, 3);

add_action('sp_tgo_status_ev', function ($id, $to) {
    $o = wc_get_order($id);
    if (!$o) return;
    $nr = sp_tgo_nr($o);
    if ($to === 'processing') {
        $by = sp_tgo_ship_by($o);
        sp_tgo_notify($id, "✅ <b>Zahlung eingegangen</b> · Bestellung #$nr\n\nDanke! Wir packen dein Paket" . ($by ? ", es geht spätestens am <b>" . sp_tgo_day($by) . "</b> raus" : '') . ". Ich melde mich, sobald es unterwegs ist.");
    } elseif ($to === 'completed') {
        list($t, $kb) = sp_tgo_status_html($o);
        sp_tgo_notify($id, "🚚 <b>Dein Paket ist unterwegs!</b>\n\n" . $t . "\n\n<i>Damit enden die Updates für diese Bestellung.</i>", $kb ?: null, true);
    } elseif (in_array($to, ['cancelled', 'refunded', 'failed'], true)) {
        list($t) = sp_tgo_status_html($o);
        sp_tgo_notify($id, $t, null, true);
    }
}, 10, 2);

/** Stündlich: Verzögerung melden (einmal) und alte Abos aufräumen. */
add_action('sp_tgo_hourly', 'sp_tgo_hourly_run');
function sp_tgo_hourly_run() {
    $subs = (array) get_option('sp_tgo_subs', []);
    $changed = false;
    foreach ($subs as $id => $s) {
        $o = wc_get_order($id);
        if (!$o || time() - (int) $s['t'] > SP_TGO_SUB_DAYS * DAY_IN_SECONDS || in_array($o->get_status(), ['completed', 'cancelled', 'refunded', 'failed', 'trash'], true)) {
            unset($subs[$id]); $changed = true; continue;
        }
        if ($o->get_status() === 'processing' && empty($s['late'])) {
            $by = sp_tgo_ship_by($o);
            $h = (int) wp_date('G');
            if ($by && time() > $by && $h >= 9 && $h <= 20) {
                $r = sp_tgo_send((int) $s['c'], "⏳ <b>Kurzes Update</b> · Bestellung #" . sp_tgo_nr($o) . "\n\nGerade haben wir sehr viele Bestellungen, deshalb dauert es bei dir etwas länger als sonst. Dein Paket ist fest eingeplant und geht in Kürze raus. Sorry für die Wartezeit 🙏\n\nSobald es unterwegs ist, schicke ich dir hier die DHL-Sendungsnummer.");
                $subs[$id]['late'] = time(); $changed = true;
                sp_tgo_logit('late', sp_tgo_nr($o), !empty($r['ok']) ? 'ok' : 'err');
            }
        }
    }
    if ($changed) update_option('sp_tgo_subs', $subs, false);
}
add_action('init', function () {
    if (!wp_next_scheduled('sp_tgo_hourly')) wp_schedule_event(time() + 300, 'hourly', 'sp_tgo_hourly');
});

/* ---------- Wege zum privaten Bestellstatus: Gruppe, Kanal, Wegweiser ---------- */

function sp_tgo_link() { return 'https://t.me/' . sp_tg_bot_username() . '?start=bestellung'; }
function sp_tgo_kb() { return [[['text' => '📦 Privat prüfen', 'url' => sp_tgo_link()]]]; }

/** Gruppe: Bestellfragen und persönliche Daten nicht öffentlich stehen lassen. true = erledigt. */
function sp_tgo_group($msg, $is_admin) {
    $text = trim((string) ($msg['text'] ?? $msg['caption'] ?? ''));
    if ($text === '') return false;
    $order = preg_match('~(wo\s+(ist|bleibt)\s+(meine?|mein)\s+(bestellung|paket|sendung|lieferung))|(meine\s+bestellung)|(mein\s+paket)|(bestellstatus)|(sendungsnummer)|((bestellnummer|bestellung|order)\s*(nr\.?|nummer)?\s*#?\s*3\d{3})|(^#?\s*3\d{3}$)~iu', $text);
    $mail = preg_match('~[A-Z0-9._%+\-]+@[A-Z0-9.\-]+\.[A-Z]{2,}~i', $text);
    if (!$order && !$mail) return false;
    $gid = (int) $msg['chat']['id'];
    $uid = (int) ($msg['from']['id'] ?? 0);
    if (!$is_admin) sp_tg_api('deleteMessage', ['chat_id' => $gid, 'message_id' => $msg['message_id']]);
    $who = '<a href="tg://user?id=' . $uid . '">' . esc_html($msg['from']['first_name'] ?? 'Hey') . '</a>';
    $t = $order
        ? "📦 $who, deine Bestellung prüfe ich dir privat, damit niemand deine Daten sieht. Tipp unten auf den Knopf, ich frage dich dann nach Bestellnummer, E-Mail und Vorname."
        : "🔒 $who, ich habe deine Nachricht entfernt, weil eine E-Mail-Adresse darin stand. Persönliche Daten bitte nie in die Gruppe schreiben. Für Fragen zu deiner Bestellung tipp unten auf den Knopf.";
    if (function_exists('sp_tgs_eph') && $uid) {
        sp_tgs_eph($gid, $uid, $t . "\n\n<i>Nur du siehst diese Nachricht.</i>", (int) ($msg['message_thread_id'] ?? 0), sp_tgo_kb(), 180);
    } else {
        $p = ['chat_id' => $gid, 'text' => $t, 'parse_mode' => 'HTML', 'reply_markup' => ['inline_keyboard' => sp_tgo_kb()], 'disable_notification' => true];
        if (!empty($msg['message_thread_id'])) $p['message_thread_id'] = (int) $msg['message_thread_id'];
        $r = sp_tg_api('sendMessage', $p);
        if (!empty($r['ok'])) wp_schedule_single_event(time() + 180, 'sp_tg_delete_later', [$gid, (int) $r['result']['message_id']]);
    }
    sp_tgo_logit($order ? 'gruppe' : 'gruppe-mail', '');
    return true;
}

/** Kanal: angepinnter Beitrag mit Knopf (erneut aufrufen ersetzt den alten). */
function sp_tgo_channel_post() {
    $cid = sp_tg_channel_id();
    if (!$cid) return 'kein Kanal';
    $old = (int) get_option('sp_tgo_channel_msg', 0);
    if ($old) { sp_tg_api('unpinChatMessage', ['chat_id' => $cid, 'message_id' => $old]); sp_tg_api('deleteMessage', ['chat_id' => $cid, 'message_id' => $old]); }
    $r = sp_tg_api('sendMessage', [
        'chat_id' => $cid, 'parse_mode' => 'HTML', 'disable_notification' => true, 'link_preview_options' => ['is_disabled' => true],
        'text' => "<b>📦 Wo ist meine Bestellung?</b>\n\nDas prüft dir unser Assistent sofort und privat: Bestellnummer, E-Mail und Vorname eingeben, fertig. Auf Wunsch meldet er sich auch von selbst, sobald dein Paket unterwegs ist.\n\n🛡 Wir fragen nie per Telegram nach Zahlungen oder Bankdaten.",
        'reply_markup' => ['inline_keyboard' => [[['text' => '📦 Bestellung prüfen', 'url' => sp_tgo_link()]]]],
    ]);
    if (empty($r['ok'])) return $r['description'] ?? 'Fehler';
    $id = (int) $r['result']['message_id'];
    update_option('sp_tgo_channel_msg', $id, false);
    $p = sp_tg_api('pinChatMessage', ['chat_id' => $cid, 'message_id' => $id, 'disable_notification' => true]);
    return 'ok ' . $id . (!empty($p['ok']) ? ' angepinnt' : ' (Pin: ' . ($p['description'] ?? '?') . ')');
}
