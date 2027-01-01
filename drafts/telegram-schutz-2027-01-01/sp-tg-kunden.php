<?php
/**
 * Peptrium Community nur für Kunden (2026-12-30).
 * Beitrittsanfrage → Bot fragt privat Bestellnummer + PLZ → bezahlte Bestellung gefunden → Regeln + Beitreten-Knopf.
 * Ein: Option sp_tgk_on = 1. Wird von sp-telegram.php aufgerufen (Beitrittsanfrage, Privatchat, Knopf "join", Callbacks "k:").
 */
if (!defined('ABSPATH')) exit;

const SP_TGK_MAXFAIL = 5;      // Fehlversuche pro Konto und Tag
const SP_TGK_PER_ORDER = 2;    // Telegram-Konten pro Bestellung
const SP_TGK_TTL = 7 * DAY_IN_SECONDS;

function sp_tgk_on() { return (bool) get_option('sp_tgk_on'); }

function sp_tgk_state($uid) { return get_transient('sp_tgk_s_' . (int) $uid) ?: null; }
function sp_tgk_set($uid, $s) { set_transient('sp_tgk_s_' . (int) $uid, $s, SP_TGK_TTL); }
function sp_tgk_clear($uid) { delete_transient('sp_tgk_s_' . (int) $uid); }

function sp_tgk_ok($uid) { $ok = (array) get_option('sp_tgk_ok', []); return isset($ok[(int) $uid]); }

function sp_tgk_log($ev, $extra = []) {
    $l = (array) get_option('sp_tgk_log', []);
    $l[] = ['t' => time(), 'ev' => $ev] + $extra;
    update_option('sp_tgk_log', array_slice($l, -300), false);
}

function sp_tgk_send($chat, $text, $kb = null) {
    $p = ['chat_id' => (int) $chat, 'text' => $text, 'parse_mode' => 'HTML', 'link_preview_options' => ['is_disabled' => true]];
    if ($kb) $p['reply_markup'] = ['inline_keyboard' => $kb];
    return sp_tg_api('sendMessage', $p);
}

function sp_tgk_kb_noorder() {
    return [[['text' => '🛍 Ich habe noch nicht bestellt', 'callback_data' => 'k:neu']]];
}

/** Beitrittsanfrage: statt der Regeln zuerst nach der Bestellung fragen. */
function sp_tgk_join_request($jr) {
    $uid = (int) $jr['from']['id'];
    $chat = (int) ($jr['user_chat_id'] ?? $uid);
    if (sp_tgk_ok($uid)) return false; // schon geprüft → normaler Ablauf mit Regeln
    sp_tgk_set($uid, ['step' => 'nr', 'chat' => $chat]);
    $r = sp_tgk_send($chat,
        "👋 Schön, dass du in die <b>Peptrium Community</b> möchtest!\n\n"
        . "Die Community ist <b>nur für Kunden</b>. Ich prüfe kurz deine Bestellung, das dauert keine Minute.\n\n"
        . "<b>Schritt 1 von 2:</b> Wie lautet deine <b>Bestellnummer</b>? Sie steht in deiner Bestätigungsmail, z. B. <code>3425</code>.",
        sp_tgk_kb_noorder());
    sp_tgk_log('anfrage', ['dm' => !empty($r['ok']) ? 'ok' : ($r['description'] ?? '?')]);
    return true;
}

/** Privatnachricht während der Prüfung. true = erledigt. */
function sp_tgk_private($msg) {
    $uid = (int) ($msg['from']['id'] ?? 0);
    $chat = (int) $msg['chat']['id'];
    $s = $uid ? sp_tgk_state($uid) : null;
    if (!$s) return false;
    $t = trim((string) ($msg['text'] ?? ''));
    if ($t !== '' && $t[0] === '/') return false; // Befehle laufen normal weiter, Prüfung bleibt offen
    if ($t === '') { sp_tgk_send($chat, 'Bitte schick mir die Angabe als Text.'); return true; }

    $fk = 'sp_tgk_f_' . $uid;
    $fails = (int) get_transient($fk);
    if ($fails >= SP_TGK_MAXFAIL) { sp_tgk_send($chat, "Zu viele Versuche. Bitte versuch es morgen nochmal oder schreib an @" . SP_TG_SUPPORT . "."); return true; }

    if ($s['step'] === 'nr') {
        $nr = preg_replace('/\D/', '', $t);
        if (strlen($nr) < 3 || strlen($nr) > 7) { sp_tgk_send($chat, "Das sieht nicht nach einer Bestellnummer aus. Schick mir nur die Zahl, z. B. <code>3425</code>.", sp_tgk_kb_noorder()); return true; }
        sp_tgk_set($uid, ['step' => 'plz', 'nr' => $nr, 'chat' => $chat]);
        sp_tgk_send($chat, "<b>Schritt 2 von 2:</b> Wie lautet die <b>Postleitzahl</b> deiner Liefer- oder Rechnungsadresse?");
        return true;
    }

    if ($s['step'] === 'plz') {
        $plz = preg_replace('/\D/', '', $t);
        $o = function_exists('sp_tgo_find_order') ? sp_tgo_find_order($s['nr']) : null;
        $match = false;
        if ($o && !$o->get_meta('_sp_is_test') && $plz !== '') {
            foreach ([$o->get_billing_postcode(), $o->get_shipping_postcode()] as $p) {
                if ($p !== '' && preg_replace('/\D/', '', $p) === $plz) { $match = true; break; }
            }
        }
        if (!$match) {
            set_transient($fk, $fails + 1, DAY_IN_SECONDS);
            sp_tgk_set($uid, ['step' => 'nr', 'chat' => $chat]);
            $left = SP_TGK_MAXFAIL - $fails - 1;
            sp_tgk_send($chat, "Dazu habe ich leider keine Bestellung gefunden. Prüf bitte Bestellnummer und Postleitzahl."
                . ($left > 0 ? " Noch $left Versuche.\n\nSchick mir nochmal deine <b>Bestellnummer</b>." : "\n\nBitte versuch es morgen nochmal oder schreib an @" . SP_TG_SUPPORT . "."),
                $left > 0 ? sp_tgk_kb_noorder() : null);
            sp_tgk_log('falsch');
            return true;
        }
        $st = $o->get_status();
        if (in_array($st, ['on-hold', 'pending'], true)) {
            sp_tgk_set($uid, ['step' => 'nr', 'chat' => $chat]);
            sp_tgk_send($chat, "Deine Bestellung ist da ✓, aber die Zahlung ist noch nicht eingegangen. Sobald sie bezahlt ist, schick mir einfach nochmal deine <b>Bestellnummer</b>, dann geht's los.");
            sp_tgk_log('unbezahlt', ['o' => $o->get_id()]);
            return true;
        }
        if (!in_array($st, ['processing', 'completed'], true)) {
            sp_tgk_set($uid, ['step' => 'nr', 'chat' => $chat]);
            sp_tgk_send($chat, "Diese Bestellung ist nicht aktiv (z. B. storniert). Hast du eine andere Bestellnummer? Dann schick sie mir einfach.", sp_tgk_kb_noorder());
            sp_tgk_log('inaktiv', ['o' => $o->get_id()]);
            return true;
        }
        $map = (array) get_option('sp_tgk_orders', []);
        $uids = array_values(array_unique(array_map('intval', (array) ($map[$o->get_id()] ?? []))));
        if (!in_array($uid, $uids, true) && count($uids) >= SP_TGK_PER_ORDER) {
            sp_tgk_send($chat, "Mit dieser Bestellung sind schon zwei Telegram-Konten beigetreten. Wenn das ein Fehler ist, schreib bitte an @" . SP_TG_SUPPORT . ".");
            sp_tgk_log('voll', ['o' => $o->get_id()]);
            return true;
        }
        $uids[] = $uid;
        $map[$o->get_id()] = array_values(array_unique($uids));
        update_option('sp_tgk_orders', $map, false);
        $ok = (array) get_option('sp_tgk_ok', []);
        $ok[$uid] = ['o' => $o->get_id(), 't' => time()];
        update_option('sp_tgk_ok', $ok, false);
        sp_tgk_clear($uid);
        delete_transient($fk);
        sp_tgk_log('ok', ['o' => $o->get_id()]);
        sp_tgk_send($chat, "✅ Bestellung gefunden, danke! Jetzt noch kurz die Regeln:");
        sp_tg_api('sendMessage', [
            'chat_id' => $chat, 'parse_mode' => 'HTML', 'link_preview_options' => ['is_disabled' => true],
            'text' => sp_tg_greeting_html('dm'),
            'reply_markup' => ['inline_keyboard' => [[['text' => '✅ Regeln gelesen – beitreten', 'callback_data' => 'join', 'style' => 'success']]]],
        ]);
        return true;
    }
    return false;
}

/** Callbacks "k:". */
function sp_tgk_callback($cq) {
    $d = (string) ($cq['data'] ?? '');
    $chat = (int) $cq['message']['chat']['id'];
    sp_tg_api('answerCallbackQuery', ['callback_query_id' => $cq['id']]);
    if ($d === 'k:neu') {
        $links = (array) get_option('sp_tg_links', []);
        $kb = [[['text' => '🛍 Zum Shop', 'url' => home_url('/alle-produkte/?utm_source=telegram&utm_medium=bot&utm_campaign=community')]]];
        if (!empty($links['c_main'])) $kb[] = [['text' => '📣 Peptrium Kanal (für alle)', 'url' => $links['c_main']]];
        sp_tgk_send($chat,
            "Kein Problem! Die Community ist für Kunden gedacht. Nach deiner ersten Bestellung schickst du mir hier einfach deine <b>Bestellnummer</b>, dann bist du dabei.\n\n"
            . "Bis dahin findest du Aktionen und Neuigkeiten im <b>Peptrium Kanal</b>, der ist für alle offen.", $kb);
        sp_tgk_log('noch-nicht-bestellt');
    }
}

/** Knopf "Regeln gelesen – beitreten" nur nach erfolgreicher Prüfung. */
function sp_tgk_may_join($uid) { return !sp_tgk_on() || sp_tgk_ok($uid); }
