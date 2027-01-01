<?php
/**
 * Peptrium Telegram – Schutz (Phase 1, 2027-01-01)
 * - Verdächtige Privatnachrichten melden (Weiterleiten/Screenshot an den Assistenten → Team prüft, Sperre per Knopf)
 * - Erweiterte Erkennung: Tarn-Schreibweisen, neue Abwerbe-Muster, Telefonnummern
 * - /impressum, /datenschutz (/privacy)
 * - Kürzere Aufbewahrung: Nachrichtenauszüge im Moderationsprotokoll 30 Tage, Feedback + Meldungen 90 Tage
 */
if (!defined('ABSPATH')) exit;

function sp_tgs_imp_url() { return 'https://peptrium.com/impressum/'; }
function sp_tgs_ds_url() { return 'https://peptrium.com/datenschutz/'; }

/* ---------- Normalisierung gegen Tarn-Schreibweisen ---------- */

/** Kleinbuchstaben, unsichtbare Zeichen raus, Doppelgänger-Buchstaben (kyrillisch/griechisch), Leetspeak, Akzente. */
function sp_tgs_norm($s) {
    $s = (string) $s;
    $s = preg_replace('/[\x{00AD}\x{034F}\x{061C}\x{115F}\x{1160}\x{17B4}\x{17B5}\x{180B}-\x{180E}\x{200B}-\x{200F}\x{202A}-\x{202E}\x{2060}-\x{206F}\x{3164}\x{FE00}-\x{FE0F}\x{FEFF}\x{FFA0}]/u', '', $s);
    if (class_exists('Normalizer')) $s = Normalizer::normalize($s, Normalizer::FORM_KC);
    $s = mb_strtolower($s);
    $map = [
        'а' => 'a', 'в' => 'b', 'е' => 'e', 'ё' => 'e', 'к' => 'k', 'м' => 'm', 'н' => 'h', 'о' => 'o', 'р' => 'p', 'с' => 'c', 'т' => 't', 'у' => 'y', 'х' => 'x', 'і' => 'i', 'ј' => 'j', 'ѕ' => 's', 'ԁ' => 'd', 'ɡ' => 'g', 'ո' => 'n', 'ս' => 'u',
        'α' => 'a', 'β' => 'b', 'ε' => 'e', 'η' => 'n', 'ι' => 'i', 'κ' => 'k', 'ν' => 'v', 'ο' => 'o', 'ρ' => 'p', 'τ' => 't', 'υ' => 'u', 'χ' => 'x',
        'á' => 'a', 'à' => 'a', 'â' => 'a', 'é' => 'e', 'è' => 'e', 'ê' => 'e', 'í' => 'i', 'ì' => 'i', 'ó' => 'o', 'ò' => 'o', 'ô' => 'o', 'ú' => 'u', 'ù' => 'u', 'ç' => 'c', 'ñ' => 'n',
    ];
    return strtr($s, $map);
}

/** Zusätzlich Leetspeak aufgelöst und alle Nicht-Buchstaben entfernt ("s.h-0 p" → "shop"). */
function sp_tgs_squash($s) {
    $s = strtr(sp_tgs_norm($s), ['0' => 'o', '1' => 'i', '3' => 'e', '4' => 'a', '5' => 's', '7' => 't', '@' => 'a', '$' => 's', '€' => 'e', '|' => 'i', '!' => 'i']);
    return preg_replace('/[^a-zäöüß]+/u', '', $s);
}

/**
 * Zusätzliche Prüfung (aufgerufen aus sp_tg_check nach den bestehenden Regeln).
 * Rückgabe ['ban'|'warn', Grund] oder null.
 */
function sp_tgs_check($msg) {
    $raw = (string) ($msg['text'] ?? $msg['caption'] ?? '');
    if ($raw === '') return null;
    $n = sp_tgs_norm($raw);
    $sq = sp_tgs_squash($raw);

    // Shop-Namen auch in Tarn-Schreibweise ("P e p-W0rk")
    if (function_exists('sp_tg_ban_words')) {
        foreach (sp_tg_ban_words() as $w) {
            $ws = sp_tgs_squash($w);
            if (mb_strlen($ws) >= 5 && mb_strpos($sq, $ws) !== false) return ['ban', 'Anderer Shop genannt (' . $w . ')'];
            if ($w !== '' && mb_strpos($n, $w) !== false) return ['ban', 'Anderer Shop genannt (' . $w . ')'];
        }
    }
    // "schreib mir privat" usw. auch mit Leerzeichen/Punkten zwischen den Buchstaben
    if (preg_match('/schreibmirprivat|meldedichprivat|meldetmichprivat|schreibtmirprivat|schreibmirpn|schreibmireinepn|schreibmirdm|pnanmich|dmanmich/u', $sq)) return ['ban', 'Privater Verkauf / Abwerben'];

    // Neue Abwerbe-Muster
    $pat = [
        '/\b(check|schau|guck|sieh)\w*\s+(mal\s+)?(in\s+)?(meine[mn]?|mein)\s+(bio|profil|kanal|channel|story|status)\b/u',
        '/\b(link|infos?|kontakt|preisliste|liste)\s+(steht\s+|ist\s+|findest\s+du\s+)?(in|auf)\s+(meiner|meinem|der)\s+(bio|profil|kanal)\b/u',
        '/\bkenn\w*\s+(einen|ne|nen|eine|einige|paar|da\s+einen|wen|jemanden)?\s*(günstiger|billiger|besser|guten|zuverlässig)\w*\s+(shop|laden|händler|anbieter|quelle|seite|vendor|lieferant|typ|kontakt)/u',
        '/\b(günstiger|billiger|preiswerter)\w*\s+(bekommst|kriegst|gibt(\'?s)?|geht(\'?s)?|findest)\s+(du\s+|es\s+|man\s+)?(es\s+|das\s+|die\s+)?(bei|über|auf|woanders|anders)\b(?!\s+(uns|peptrium))/u',
        '/\b(verkaufe|vertick|biete|tausche|gebe\s+ab|abzugeben)\w*\b.{0,40}\b(vial|vials|flasche|flaschen|pen|pens|reta|tirz|sema|bpc|ghk|peptid|mg)\b/u',
        '/\b(schick|send)\w*\s+(dir|euch|ihm|ihr)\s+(gern\s+|gerne\s+)?(den|nen|einen|die|meinen)?\s*(link|kontakt|nummer|quelle|shop)\s+(privat|per\s*(pn|dm)|in\s+der\s+pn)/u',
        '/\b(quelle|bezugsquelle|connect|plug)\s+(per|via|über|in\s+der)\s+(pn|dm|privat)/u',
        '/\b(whatsapp|signal|threema|wickr|session|snapchat|snap)\s*(:|nummer|kontakt|mir|an|→|->)/u',
    ];
    foreach ($pat as $p) if (preg_match($p, $n)) return ['ban', 'Abwerben / Verweis auf private Quelle'];
    // Reste abgeben: nur mit Verkaufs-Signal ("hab 2 Vials übrig" allein ist erlaubt)
    if (preg_match('/\b(übrig|abzugeben|zu\s+verkaufen|loswerden)\b/u', $n)
        && preg_match('/\b(vial|vials|flasche|flaschen|pen|pens|reta|tirz|sema|bpc|ghk|peptid\w*)\b/u', $n)
        && preg_match('/\b(abzugeben|zu\s+verkaufen|verkauf\w*|wer\s+(will|braucht|möchte|hat\s+interesse)|interesse\?|interessiert|pn|dm|privat|\d+\s*(€|euro|eur)\b|€\s*\d+|für\s+\d+)/u', $n)) return ['ban', 'Privater Verkauf / Abwerben'];

    // Telefonnummern öffentlich → löschen + Verwarnung
    if (preg_match('/(?:\+|00)\s?\d{2}[\s\-\/]?\d{2,4}[\s\-\/]?\d{3,}[\s\-\/]?\d{0,6}|\b0\s?1[5-7]\d[\s\-\/]?\d{3,4}[\s\-\/]?\d{3,5}\b/u', $raw)) return ['warn', 'Telefonnummer'];

    // Erwähnung eines fremden Kontos + Kauf-/Quellen-Wörter → Verwarnung
    if (preg_match_all('/@([a-z0-9_]{4,32})/i', $raw, $m)) {
        $own = ['peptrium', 'peptriumassistentbot', 'peptriumhilfebot', strtolower(defined('SP_TG_SUPPORT') ? SP_TG_SUPPORT : 'peptrium')];
        foreach ($m[1] as $u) {
            if (in_array(strtolower($u), $own, true)) continue;
            if (preg_match('/\b(kauf|kaufen|bestell|bezieh|bezug|quelle|günstig|billig|verkauf|preis|liefer|anbieter|hol\s+dir|schreib)/u', $n)) return ['warn', 'Fremdes Konto als Quelle genannt'];
        }
    }
    return null;
}

/** Text für Verwarnungen der neuen Gründe. */
function sp_tgs_warn_hint($why) {
    if ($why === 'Telefonnummer') return 'Bitte keine Telefonnummern in der Gruppe posten, zu deinem eigenen Schutz.';
    if ($why === 'Fremdes Konto als Quelle genannt') return 'Empfehlungen für andere Verkäufer oder Kontakte sind hier nicht erlaubt.';
    return '';
}

/* ---------- Verdächtige Privatnachricht melden ---------- */

function sp_tgs_report_intro_html() {
    return "<b>🚩 Verdächtige Nachricht melden</b>\n\n"
        . "Hat dich jemand privat angeschrieben, der dir etwas verkaufen will oder sich als Peptrium ausgibt?\n\n"
        . "<b>So meldest du es:</b>\n"
        . "1. Halte die Nachricht gedrückt → <b>Weiterleiten</b> → <b>Peptrium Assistent</b>\n"
        . "   oder schick mir einen <b>Screenshot</b>.\n"
        . "2. Fertig. Unser Team prüft das und sperrt das Konto in der Community.\n\n"
        . "🛡 Wir schreiben dich <b>nie zuerst</b> an und fragen nie per Telegram nach Zahlungen. Antworte dem Konto nicht und blockiere es am besten.";
}

function sp_tgs_report_kb() {
    return [[['text' => '✖️ Abbrechen', 'callback_data' => 'rp:x']]];
}

/** Privatchat-Einstieg. true = Nachricht wurde behandelt. */
function sp_tgs_private($msg) {
    $chat = (int) $msg['chat']['id'];
    $uid = (int) ($msg['from']['id'] ?? 0);
    $t = trim((string) ($msg['text'] ?? ''));
    if (!$uid) return false;

    if (sp_tgs_appeal_private($msg)) return true;
    if (preg_match('~^/(impressum)\b~i', $t)) {
        sp_tg_api('sendMessage', ['chat_id' => $chat, 'parse_mode' => 'HTML', 'link_preview_options' => ['is_disabled' => true],
            'text' => "<b>Impressum</b>\n\nSTM Prime Holdings LLC\n30 N Gould St, Ste N\nSheridan, WY 82801, USA\n\nE-Mail: info@peptrium.com\nTelegram: @" . SP_TG_SUPPORT . "\n\nVollständig: " . sp_tgs_imp_url()]);
        return true;
    }
    if (preg_match('~^/(datenschutz|privacy)\b~i', $t)) {
        sp_tg_api('sendMessage', ['chat_id' => $chat, 'parse_mode' => 'HTML', 'link_preview_options' => ['is_disabled' => true],
            'text' => "<b>Datenschutz</b>\n\nDer Assistent verarbeitet deine Telegram-ID und deinen Namen, um dir zu antworten, die Community zu moderieren und – wenn du es einschaltest – Updates zu deiner Bestellung zu schicken. Was genau gespeichert wird und wie lange, steht in unserer Datenschutzerklärung im Abschnitt „Telegram-Community, Kanal und Bot“:\n" . sp_tgs_ds_url() . "\n\nFragen, Auskunft oder Löschung: info@peptrium.com"]);
        return true;
    }
    if (preg_match('~^/(melden)\b~i', $t) || preg_match('~^/start\s+melden\b~i', $t)) {
        set_transient('sp_tgs_rep_' . $uid, 1, 30 * MINUTE_IN_SECONDS);
        sp_tg_api('sendMessage', ['chat_id' => $chat, 'parse_mode' => 'HTML', 'text' => sp_tgs_report_intro_html(), 'reply_markup' => ['inline_keyboard' => sp_tgs_report_kb()]]);
        return true;
    }

    $fw = $msg['forward_origin'] ?? null;
    $is_fw_user = $fw && in_array($fw['type'] ?? '', ['user', 'hidden_user'], true);
    $waiting = (bool) get_transient('sp_tgs_rep_' . $uid);

    if ($waiting && ($is_fw_user || !empty($msg['photo']) || !empty($msg['document']) || ($t !== '' && strpos($t, '/') !== 0) || $fw)) {
        sp_tgs_report_store($msg);
        return true;
    }
    // Weitergeleitete Nachricht eines anderen Nutzers ohne Kontext → fragen, ob gemeldet werden soll
    if ($is_fw_user) {
        $who = ($fw['type'] === 'user') ? (int) ($fw['sender_user']['id'] ?? 0) : 0;
        if ($who && $who === $uid) return false; // eigene Nachricht
        sp_tg_api('sendMessage', ['chat_id' => $chat, 'parse_mode' => 'HTML',
            'text' => 'Möchtest du diese Nachricht als <b>verdächtig melden</b>? Unser Team prüft sie dann.',
            'reply_parameters' => ['message_id' => (int) $msg['message_id'], 'allow_sending_without_reply' => true],
            'reply_markup' => ['inline_keyboard' => [[['text' => '🚩 Ja, melden', 'callback_data' => 'rp:m:' . (int) $msg['message_id'], 'style' => 'danger'], ['text' => 'Nein', 'callback_data' => 'rp:x']]]]]);
        set_transient('sp_tgs_fw_' . $uid . '_' . (int) $msg['message_id'], $msg, HOUR_IN_SECONDS);
        return true;
    }
    return false;
}

/** Meldung speichern und an alle Admins der Gruppe schicken. */
function sp_tgs_report_store($msg) {
    $chat = (int) $msg['chat']['id'];
    $uid = (int) ($msg['from']['id'] ?? 0);
    delete_transient('sp_tgs_rep_' . $uid);
    $fw = $msg['forward_origin'] ?? [];
    $sus_id = 0; $sus_name = '';
    if (($fw['type'] ?? '') === 'user') {
        $su = $fw['sender_user'];
        $sus_id = (int) $su['id'];
        $sus_name = trim(($su['first_name'] ?? '') . ' ' . ($su['last_name'] ?? '')) . (!empty($su['username']) ? ' @' . $su['username'] : '');
    } elseif (($fw['type'] ?? '') === 'hidden_user') {
        $sus_name = (string) ($fw['sender_user_name'] ?? '') . ' (Konto verborgen)';
    }
    $rep_name = trim(($msg['from']['first_name'] ?? '') . (!empty($msg['from']['username']) ? ' @' . $msg['from']['username'] : ''));
    $text = (string) ($msg['text'] ?? $msg['caption'] ?? '');
    $id = substr(md5($uid . '|' . $msg['message_id'] . '|' . microtime()), 0, 10);

    $reps = sp_tgs_reports();
    array_unshift($reps, ['id' => $id, 't' => time(), 'by' => $uid, 'by_name' => $rep_name, 'sus' => $sus_id, 'sus_name' => $sus_name, 'txt' => mb_substr($text, 0, 500), 'media' => empty($msg['text']), 'st' => 'offen']);
    update_option('sp_tgs_reports', array_slice($reps, 0, 200), false);

    $gid = sp_tg_group_id();
    $in_group = false;
    if ($sus_id && $gid) {
        $m = sp_tg_api('getChatMember', ['chat_id' => $gid, 'user_id' => $sus_id]);
        $in_group = in_array($m['result']['status'] ?? '', ['member', 'restricted'], true);
    }
    $head = "🚩 <b>Verdächtige Privatnachricht gemeldet</b>\n\n"
        . 'Gemeldet von: <a href="tg://user?id=' . $uid . '">' . esc_html($rep_name ?: 'Mitglied') . "</a>\n"
        . 'Absender: ' . ($sus_id ? '<a href="tg://user?id=' . $sus_id . '">' . esc_html($sus_name) . '</a> (ID ' . $sus_id . ')' : esc_html($sus_name ?: 'unbekannt (Screenshot/Text)')) . "\n"
        . ($sus_id ? ('In der Community: ' . ($in_group ? '<b>ja</b>' : 'nein') . "\n") : '')
        . "\nDie Nachricht folgt darunter.";
    $kb = [];
    if ($sus_id && $in_group) $kb[] = [['text' => '🚫 In der Community sperren', 'callback_data' => 'rp:b:' . $id, 'style' => 'danger']];
    $kb[] = [['text' => '✓ Erledigt', 'callback_data' => 'rp:d:' . $id, 'style' => 'success']];
    $sent = 0;
    if ($gid) {
        $admins = sp_tg_api('getChatAdministrators', ['chat_id' => $gid]);
        foreach ((array) ($admins['result'] ?? []) as $a) {
            if (!empty($a['user']['is_bot'])) continue;
            $aid = (int) $a['user']['id'];
            $h = sp_tg_api('sendMessage', ['chat_id' => $aid, 'parse_mode' => 'HTML', 'text' => $head, 'reply_markup' => ['inline_keyboard' => $kb]]);
            if (!empty($h['ok'])) { sp_tg_api('copyMessage', ['chat_id' => $aid, 'from_chat_id' => $chat, 'message_id' => (int) $msg['message_id']]); $sent++; }
        }
    }
    sp_tg_api('sendMessage', ['chat_id' => $chat, 'parse_mode' => 'HTML',
        'text' => "✅ Danke, deine Meldung ist beim Team.\n\nWir prüfen das und sperren das Konto, falls es in der Community ist. Bitte antworte dem Absender nicht, schick kein Geld und blockiere ihn am besten.",
        'reply_markup' => ['inline_keyboard' => [[['text' => '🧭 Menü', 'callback_data' => 'm:home']]]]]);
    if (function_exists('sp_tg_log')) sp_tg_log(['ev' => 'report', 'dm' => $sent]);
}

function sp_tgs_reports() {
    $r = (array) get_option('sp_tgs_reports', []);
    return array_values(array_filter($r, function ($x) { return is_array($x) && ($x['t'] ?? 0) > time() - 90 * DAY_IN_SECONDS; }));
}

/** Callbacks "rp:…" (Privatchat). */
function sp_tgs_callback($cq) {
    $d = (string) ($cq['data'] ?? '');
    $uid = (int) $cq['from']['id'];
    $chat = (int) $cq['message']['chat']['id'];
    $mid = (int) $cq['message']['message_id'];
    $ans = function ($txt = '', $alert = false) use ($cq) { sp_tg_api('answerCallbackQuery', ['callback_query_id' => $cq['id'], 'text' => $txt, 'show_alert' => $alert]); };

    if ($d === 'rp:s') {
        set_transient('sp_tgs_rep_' . $uid, 1, 30 * MINUTE_IN_SECONDS);
        $ans();
        sp_tg_api('sendMessage', ['chat_id' => $chat, 'parse_mode' => 'HTML', 'text' => sp_tgs_report_intro_html(), 'reply_markup' => ['inline_keyboard' => sp_tgs_report_kb()]]);
        return;
    }
    if ($d === 'rp:x') {
        delete_transient('sp_tgs_rep_' . $uid);
        $ans('Abgebrochen');
        sp_tg_api('deleteMessage', ['chat_id' => $chat, 'message_id' => $mid]);
        return;
    }
    if (strpos($d, 'rp:m:') === 0) {
        $fmid = (int) substr($d, 5);
        $m = get_transient('sp_tgs_fw_' . $uid . '_' . $fmid);
        if (!is_array($m)) { $ans('Bitte leite die Nachricht noch einmal weiter.', true); return; }
        delete_transient('sp_tgs_fw_' . $uid . '_' . $fmid);
        sp_tg_api('deleteMessage', ['chat_id' => $chat, 'message_id' => $mid]);
        $ans();
        sp_tgs_report_store($m);
        return;
    }
    if (preg_match('/^rp:(ua|ur):(\d+)$/', $d, $mm)) { sp_tgs_appeal_callback($cq, $mm[1], (int) $mm[2]); return; }
    // Admin-Knöpfe
    if (preg_match('/^rp:(b|d):([a-f0-9]{10})$/', $d, $mm)) {
        $gid = sp_tg_group_id();
        if (!$gid || !sp_tg_is_admin($gid, $uid)) { $ans('Nur für Admins.', true); return; }
        $reps = (array) get_option('sp_tgs_reports', []);
        foreach ($reps as &$r) {
            if (($r['id'] ?? '') !== $mm[2]) continue;
            if ($mm[1] === 'b' && !empty($r['sus'])) {
                $res = sp_tg_api('banChatMember', ['chat_id' => $gid, 'user_id' => (int) $r['sus'], 'revoke_messages' => true]);
                $r['st'] = !empty($res['ok']) ? 'gesperrt' : 'fehler';
                if (function_exists('sp_tg_modlog')) sp_tg_modlog('ban', $r['sus_name'], 'Gemeldete Privatnachricht (Admin-Entscheidung)', $r['txt']);
                sp_tgs_note_ban((int) $r['sus'], 'ban', 'Gemeldete Privatnachricht', $r['sus_name'], $r['txt']);
                $ans(!empty($res['ok']) ? 'Gesperrt ✓' : 'Sperren fehlgeschlagen', empty($res['ok']));
            } else {
                $r['st'] = 'erledigt';
                $ans('Als erledigt markiert');
            }
            $r['by_admin'] = $uid;
            sp_tg_api('editMessageReplyMarkup', ['chat_id' => $chat, 'message_id' => $mid, 'reply_markup' => ['inline_keyboard' => [[['text' => ($r['st'] === 'gesperrt' ? '🚫 Gesperrt' : '✓ Erledigt'), 'callback_data' => 'rp:n']]]]]);
            break;
        }
        unset($r);
        update_option('sp_tgs_reports', $reps, false);
        return;
    }
    $ans();
}

/* ---------- Aufbewahrung ---------- */

add_action('sp_tgs_cleanup', function () {
    // Moderationsprotokoll: Nachrichtenauszug nach 30 Tagen entfernen
    $log = (array) get_option('sp_tg_modlog', []);
    $ch = false;
    foreach ($log as $i => $e) {
        if (!is_array($e)) { unset($log[$i]); $ch = true; continue; }
        if (($e['t'] ?? 0) < time() - 30 * DAY_IN_SECONDS && ($e['txt'] ?? '') !== '') { $log[$i]['txt'] = ''; $ch = true; }
    }
    if ($ch) update_option('sp_tg_modlog', array_values($log), false);
    // Feedback nach 90 Tagen löschen
    $fb = (array) get_option('sp_tg_feedback', []);
    $fb2 = array_values(array_filter($fb, function ($f) { return is_array($f) && ($f['t'] ?? 0) > time() - 90 * DAY_IN_SECONDS; }));
    if (count($fb2) !== count($fb)) update_option('sp_tg_feedback', $fb2, false);
    // Meldungen nach 90 Tagen löschen
    $r = (array) get_option('sp_tgs_reports', []);
    $r2 = sp_tgs_reports();
    if (count($r2) !== count($r)) update_option('sp_tgs_reports', $r2, false);
    $b = (array) get_option('sp_tgs_bans', []);
    $b2 = sp_tgs_bans();
    if (count($b2) !== count($b)) update_option('sp_tgs_bans', $b2, false);
});
add_action('init', function () {
    if (!wp_next_scheduled('sp_tgs_cleanup')) wp_schedule_event(time() + 600, 'daily', 'sp_tgs_cleanup');
});

/** Einmalig: Beschreibungen von Gruppe, Kanal, Bot um Impressum/Datenschutz ergänzen + Befehle setzen. */
function sp_tgs_setup_texts() {
    $out = [];
    $g = sp_tg_group_id(); $c = sp_tg_channel_id();
    $out['group'] = sp_tg_api('setChatDescription', ['chat_id' => $g, 'description' => "Die Community von Peptrium – Austausch & Wissen rund um Forschungspeptide. Nur für Kunden.\nRegeln: Thema „Start & Regeln“ · Shop: peptrium.com\nImpressum: peptrium.com/impressum · Datenschutz: peptrium.com/datenschutz\nNur für Laborforschungszwecke."])['ok'] ?? false;
    $out['channel'] = sp_tg_api('setChatDescription', ['chat_id' => $c, 'description' => "Neuheiten, Wieder-da & Aktionen von Peptrium.\nShop: peptrium.com · Nur für Laborforschungszwecke.\nImpressum: peptrium.com/impressum · Datenschutz: peptrium.com/datenschutz"])['ok'] ?? false;
    $out['bot'] = sp_tg_api('setMyDescription', ['description' => "Der Assistent von Peptrium.\n\nFür alle: aktuelle Aktionen, Neuheiten und der Stand deiner Bestellung.\nFür Community-Mitglieder: Peptid-Lexikon, Lagerung, Material und das Gruppen-Menü.\n\nVerdächtige Privatnachricht bekommen? Schreib /melden.\n\nImpressum: peptrium.com/impressum\nDatenschutz: peptrium.com/datenschutz\n\nAlle Produkte ausschließlich für Laborforschungszwecke."])['ok'] ?? false;
    $cur = sp_tg_api('getMyCommands');
    $cmds = (array) ($cur['result'] ?? []);
    $have = array_column($cmds, 'command');
    foreach ([['melden', 'Verdächtige Privatnachricht melden'], ['einspruch', 'Einspruch gegen Sperre'], ['impressum', 'Impressum'], ['datenschutz', 'Datenschutz']] as $x) {
        if (!in_array($x[0], $have, true)) $cmds[] = ['command' => $x[0], 'description' => $x[1]];
    }
    $out['cmds'] = sp_tg_api('setMyCommands', ['commands' => $cmds])['ok'] ?? false;
    return $out;
}

/* =====================================================================
 * Phase 2 (2027-01-01): unsichtbare Hinweise, Verwarnsystem mit Verfall,
 * 24-h-Schreibpause, Einspruch, Abzeichen Kunde/Stammkunde
 * ===================================================================== */

define('SP_TGS_WARN_DAYS', 30);

/**
 * Nachricht, die in der Gruppe nur $uid sieht (Bot ist Admin → jederzeit erlaubt).
 * Fallback (z. B. ältere API-Antwort): öffentlich senden und nach $fallback_ttl Sekunden löschen.
 */
function sp_tgs_eph($gid, $uid, $text, $thread = 0, $kb = null, $fallback_ttl = 90) {
    $p = ['chat_id' => (int) $gid, 'text' => $text, 'parse_mode' => 'HTML', 'link_preview_options' => ['is_disabled' => true],
          'ephemeral_message_parameters' => ['receiver_user_id' => (int) $uid]];
    if ($thread) $p['message_thread_id'] = (int) $thread;
    if ($kb) $p['reply_markup'] = ['inline_keyboard' => $kb];
    $r = sp_tg_api('sendMessage', $p);
    if (!empty($r['ok'])) return true;
    update_option('sp_tgs_eph_err', ['t' => time(), 'e' => (string) ($r['description'] ?? '?')], false);
    if ($fallback_ttl <= 0) return false;
    unset($p['ephemeral_message_parameters']);
    $p['disable_notification'] = true;
    $r = sp_tg_api('sendMessage', $p);
    if (!empty($r['ok'])) wp_schedule_single_event(time() + $fallback_ttl, 'sp_tg_delete_later', [(int) $gid, (int) $r['result']['message_id']]);
    return false;
}

/** Kurzer Hinweis, höchstens 1× pro Stunde und Art. */
function sp_tgs_hint($gid, $uid, $thread, $kind) {
    $k = 'sp_tgs_h_' . $kind . '_' . (int) $uid;
    if (get_transient($k)) return;
    set_transient($k, 1, HOUR_IN_SECONDS);
    $txt = [
        'readonly' => 'ℹ️ In diesem Thema schreibt nur das Team. Für Fragen und Austausch nutze bitte den <b>Allgemeinen Chat</b> oder das Thema <b>FAQ</b>.',
        'media'    => 'ℹ️ In den ersten 24 Stunden kannst du noch keine Bilder, Videos oder Dateien posten. Text geht natürlich sofort.',
    ][$kind] ?? '';
    if ($txt !== '') sp_tgs_eph($gid, $uid, $txt, $kind === 'readonly' ? 0 : $thread, null, 60);
}

/** Verwarnungen: Liste von Zeitpunkten, zählt nur die letzten 30 Tage. */
function sp_tgs_warn_add($uid) {
    $w = (array) get_option('sp_tg_warns', []);
    $list = $w[$uid] ?? [];
    if (!is_array($list)) $list = array_fill(0, (int) $list, time()); // altes Format (Zahl)
    $list = array_values(array_filter($list, function ($t) { return $t > time() - SP_TGS_WARN_DAYS * DAY_IN_SECONDS; }));
    $list[] = time();
    $w[$uid] = $list;
    update_option('sp_tg_warns', $w, false);
    return count($list);
}

function sp_tgs_warn_clear($uid) {
    $w = (array) get_option('sp_tg_warns', []);
    if (isset($w[$uid])) { unset($w[$uid]); update_option('sp_tg_warns', $w, false); }
}

/** Sperre/Schreibpause merken (für Einspruch), Grund max. 90 Tage. */
function sp_tgs_note_ban($uid, $kind, $why, $name, $txt = '', $until = 0) {
    $b = sp_tgs_bans();
    $b[(int) $uid] = ['t' => time(), 'kind' => $kind, 'why' => $why, 'name' => $name, 'txt' => mb_substr((string) $txt, 0, 140), 'until' => (int) $until, 'appeal' => ''];
    update_option('sp_tgs_bans', $b, false);
}
function sp_tgs_bans() {
    $b = (array) get_option('sp_tgs_bans', []);
    return array_filter($b, function ($x) { return is_array($x) && ($x['t'] ?? 0) > time() - 90 * DAY_IN_SECONDS; });
}

/** Privatnachricht an das betroffene Mitglied (klappt, wenn es den Assistenten schon einmal gestartet hat). */
function sp_tgs_dm_sanction($uid, $kind, $why) {
    $head = $kind === 'mute'
        ? "⏸ <b>Du kannst 24 Stunden nicht in der Peptrium Community schreiben.</b>"
        : "🚫 <b>Du wurdest aus der Peptrium Community ausgeschlossen.</b>";
    sp_tg_api('sendMessage', ['chat_id' => (int) $uid, 'parse_mode' => 'HTML', 'link_preview_options' => ['is_disabled' => true],
        'text' => "$head\n\nGrund: " . esc_html($why) . "\n\nWenn das ein Fehler war, schreib mir <b>/einspruch</b> und erklär kurz, was passiert ist. Ein Mensch aus dem Team schaut sich das an.\n\nRegeln nachlesen: /regeln"]);
}

/**
 * Durchsetzen (aus sp_tg_moderate, nachdem die Nachricht gelöscht wurde).
 * Stufen: Hinweis 1/3 → 24 h Schreibpause (2/3) → Ausschluss (3/3). Sofort-Bann bleibt für Abwerben/fremde Shops.
 */
function sp_tgs_enforce($msg, $act, $why, $name, $text, $thread) {
    $gid = (int) $msg['chat']['id'];
    $uid = (int) $msg['from']['id'];
    if ($act === 'delete') {
        sp_tg_modlog('delete', $name, $why, $text);
        if (strpos($why, 'Medien') !== false) sp_tgs_hint($gid, $uid, $thread, 'media');
        return;
    }
    if ($act === 'warn') {
        $n = sp_tgs_warn_add($uid);
        $hint = sp_tgs_warn_hint($why);
        if ($hint === '') $hint = $why === 'Fremder Link' ? 'Fremde Links sind hier nicht erlaubt. Erlaubt sind peptrium.com und Fachquellen wie PubMed.'
            : ($why === 'Weitergeleiteter Beitrag' ? 'Weitergeleitete Beiträge anderer Kanäle sind hier nicht erlaubt.' : 'Bitte beachte die Regeln im Thema „Start &amp; Regeln“.');
        if ($n <= 1) {
            sp_tgs_eph($gid, $uid, "⚠️ Deine Nachricht wurde entfernt. $hint\n\n<i>Hinweis 1 von 3 · Hinweise verfallen nach " . SP_TGS_WARN_DAYS . " Tagen.</i>", $thread);
            sp_tg_modlog('warn', $name, "$why (1/3)", $text);
            return;
        }
        if ($n === 2) {
            $until = time() + DAY_IN_SECONDS;
            $no = ['can_send_messages' => false, 'can_send_audios' => false, 'can_send_documents' => false, 'can_send_photos' => false, 'can_send_videos' => false, 'can_send_video_notes' => false, 'can_send_voice_notes' => false, 'can_send_polls' => false, 'can_send_other_messages' => false, 'can_add_web_page_previews' => false, 'can_react_to_messages' => true];
            sp_tg_api('restrictChatMember', ['chat_id' => $gid, 'user_id' => $uid, 'permissions' => $no, 'use_independent_chat_permissions' => true, 'until_date' => $until]);
            sp_tgs_eph($gid, $uid, "⏸ Deine Nachricht wurde entfernt. $hint\n\n<b>Verwarnung 2 von 3:</b> Du kannst 24 Stunden nicht schreiben. Beim nächsten Verstoß folgt der Ausschluss.", $thread);
            sp_tgs_note_ban($uid, 'mute', $why, $name, $text, $until);
            sp_tgs_dm_sanction($uid, 'mute', $why);
            sp_tg_modlog('mute', $name, "$why (2/3, 24 h)", $text);
            return;
        }
        $why .= ' (3. Verwarnung)';
    }
    // Ausschluss
    sp_tg_api('banChatMember', ['chat_id' => $gid, 'user_id' => $uid, 'revoke_messages' => true]);
    $p = ['chat_id' => $gid, 'parse_mode' => 'HTML', 'disable_notification' => true, 'text' => "🚫 Ein Mitglied wurde ausgeschlossen: " . esc_html($why) . "."];
    if ($thread) $p['message_thread_id'] = $thread;
    $r = sp_tg_api('sendMessage', $p);
    if (!empty($r['ok'])) wp_schedule_single_event(time() + 90, 'sp_tg_delete_later', [$gid, (int) $r['result']['message_id']]);
    sp_tg_modlog('ban', $name, $why, $text);
    sp_tgs_note_ban($uid, 'ban', $why, $name, $text);
    sp_tgs_dm_sanction($uid, 'ban', $why);
}

/* ---------- Einspruch ---------- */

/** Privatchat: /einspruch. true = behandelt. */
function sp_tgs_appeal_private($msg) {
    $chat = (int) $msg['chat']['id'];
    $uid = (int) ($msg['from']['id'] ?? 0);
    $t = trim((string) ($msg['text'] ?? ''));
    $waiting = (bool) get_transient('sp_tgs_ap_' . $uid);
    $is_cmd = (bool) preg_match('~^/einspruch\b~i', $t);
    if (!$is_cmd && !$waiting) return false;
    if ($waiting && $t !== '' && strpos($t, '/') === 0 && !$is_cmd) { delete_transient('sp_tgs_ap_' . $uid); return false; }
    $bans = sp_tgs_bans();
    $b = $bans[$uid] ?? null;
    if (!$b) {
        delete_transient('sp_tgs_ap_' . $uid);
        sp_tg_api('sendMessage', ['chat_id' => $chat, 'text' => 'Für dein Konto liegt gerade keine Sperre oder Schreibpause vor. 👍']);
        return true;
    }
    if ($b['kind'] === 'mute' && $b['until'] && $b['until'] < time()) {
        delete_transient('sp_tgs_ap_' . $uid);
        sp_tg_api('sendMessage', ['chat_id' => $chat, 'text' => 'Deine Schreibpause ist schon abgelaufen, du kannst wieder schreiben. 👍']);
        return true;
    }
    if (!empty($b['appeal'])) {
        delete_transient('sp_tgs_ap_' . $uid);
        sp_tg_api('sendMessage', ['chat_id' => $chat, 'text' => 'Dein Einspruch liegt dem Team schon vor. Du bekommst hier eine Antwort, sobald jemand ihn geprüft hat.']);
        return true;
    }
    $reason = trim(preg_replace('~^/einspruch(@\w+)?~i', '', $t));
    if ($reason === '') {
        set_transient('sp_tgs_ap_' . $uid, 1, 30 * MINUTE_IN_SECONDS);
        sp_tg_api('sendMessage', ['chat_id' => $chat, 'parse_mode' => 'HTML', 'text' => "⚖️ <b>Einspruch</b>\n\nGrund der Maßnahme: " . esc_html($b['why']) . "\n\nSchreib mir in einer Nachricht, warum das ein Fehler war. Ein Mensch aus dem Team prüft das."]);
        return true;
    }
    delete_transient('sp_tgs_ap_' . $uid);
    $bans[$uid]['appeal'] = mb_substr($reason, 0, 800);
    $bans[$uid]['appeal_t'] = time();
    update_option('sp_tgs_bans', $bans, false);
    $gid = sp_tg_group_id();
    $head = "⚖️ <b>Einspruch</b> von <a href=\"tg://user?id=$uid\">" . esc_html($b['name'] ?: 'Mitglied') . "</a>\n\n"
        . 'Maßnahme: ' . ($b['kind'] === 'mute' ? '24 h Schreibpause' : 'Ausschluss') . ' am ' . wp_date('d.m. H:i', $b['t']) . "\n"
        . 'Grund: ' . esc_html($b['why']) . "\n"
        . ($b['txt'] !== '' ? 'Nachricht: <i>' . esc_html($b['txt']) . "</i>\n" : '')
        . "\nBegründung: " . esc_html($bans[$uid]['appeal']);
    $kb = [[['text' => '✅ Aufheben', 'callback_data' => 'rp:ua:' . $uid, 'style' => 'success'], ['text' => '❌ Ablehnen', 'callback_data' => 'rp:ur:' . $uid, 'style' => 'danger']]];
    $admins = sp_tg_api('getChatAdministrators', ['chat_id' => $gid]);
    foreach ((array) ($admins['result'] ?? []) as $a) {
        if (!empty($a['user']['is_bot'])) continue;
        sp_tg_api('sendMessage', ['chat_id' => (int) $a['user']['id'], 'parse_mode' => 'HTML', 'text' => $head, 'reply_markup' => ['inline_keyboard' => $kb]]);
    }
    sp_tg_api('sendMessage', ['chat_id' => $chat, 'text' => '✅ Danke, dein Einspruch ist beim Team. Du bekommst hier eine Antwort.']);
    return true;
}

/** Admin-Knöpfe zum Einspruch (aus sp_tgs_callback). */
function sp_tgs_appeal_callback($cq, $what, $target) {
    $gid = sp_tg_group_id();
    $uid = (int) $cq['from']['id'];
    $ans = function ($txt, $alert = false) use ($cq) { sp_tg_api('answerCallbackQuery', ['callback_query_id' => $cq['id'], 'text' => $txt, 'show_alert' => $alert]); };
    if (!$gid || !sp_tg_is_admin($gid, $uid)) { $ans('Nur für Admins.', true); return; }
    $bans = (array) get_option('sp_tgs_bans', []);
    $b = $bans[$target] ?? null;
    if (!$b) { $ans('Schon erledigt.'); return; }
    if ($what === 'ua') {
        if ($b['kind'] === 'mute') {
            sp_tg_api('restrictChatMember', ['chat_id' => $gid, 'user_id' => $target, 'permissions' => sp_tg_default_perms(), 'use_independent_chat_permissions' => true]);
            $txt = "✅ Dein Einspruch war erfolgreich. Du kannst wieder in der Peptrium Community schreiben.";
        } else {
            sp_tg_api('unbanChatMember', ['chat_id' => $gid, 'user_id' => $target, 'only_if_banned' => true]);
            $links = (array) get_option('sp_tg_links', []);
            $txt = "✅ Dein Einspruch war erfolgreich, die Sperre ist aufgehoben." . (!empty($links['g_direkt']) ? "\n\nHier kannst du wieder beitreten: " . $links['g_direkt'] : '');
        }
        sp_tgs_warn_clear($target);
        unset($bans[$target]);
        sp_tg_modlog('unban', $b['name'], 'Einspruch angenommen');
        $label = '✅ Aufgehoben';
    } else {
        $bans[$target]['appeal'] = $bans[$target]['appeal'] . ' [abgelehnt]';
        $txt = "Dein Einspruch wurde geprüft. Die Maßnahme bleibt leider bestehen.";
        sp_tg_modlog('appeal', $b['name'], 'Einspruch abgelehnt');
        $label = '❌ Abgelehnt';
    }
    update_option('sp_tgs_bans', $bans, false);
    sp_tg_api('sendMessage', ['chat_id' => $target, 'text' => $txt, 'link_preview_options' => ['is_disabled' => true]]);
    sp_tg_api('editMessageReplyMarkup', ['chat_id' => (int) $cq['message']['chat']['id'], 'message_id' => (int) $cq['message']['message_id'], 'reply_markup' => ['inline_keyboard' => [[['text' => $label, 'callback_data' => 'rp:n']]]]]);
    $ans($label);
}

/* ---------- Abzeichen Kunde / Stammkunde ---------- */

/** Abzeichen aus der bestätigten Bestellung: ab 3 bezahlten Bestellungen "Stammkunde", sonst "Kunde". */
function sp_tgs_tag_for($uid) {
    $ok = (array) get_option('sp_tgk_ok', []);
    $oid = (int) ($ok[(int) $uid]['o'] ?? 0);
    if (!$oid || !function_exists('wc_get_order')) return '';
    $o = wc_get_order($oid);
    if (!$o) return 'Kunde';
    $email = strtolower((string) $o->get_billing_email());
    if ($email === '') return 'Kunde';
    $ids = wc_get_orders(['billing_email' => $email, 'status' => ['processing', 'completed'], 'limit' => 20, 'return' => 'ids']);
    $n = 0;
    foreach ($ids as $id) { $x = wc_get_order($id); if ($x && !$x->get_meta('_sp_is_test')) $n++; }
    return $n >= 3 ? 'Stammkunde' : 'Kunde';
}

function sp_tgs_apply_tag($uid) {
    $gid = sp_tg_group_id();
    if (!$gid || sp_tg_is_admin($gid, $uid)) return '';
    $tag = sp_tgs_tag_for($uid);
    if ($tag === '') return '';
    $tags = (array) get_option('sp_tgs_tags', []);
    if (($tags[$uid] ?? '') === $tag) return $tag;
    $r = sp_tg_api('setChatMemberTag', ['chat_id' => $gid, 'user_id' => (int) $uid, 'tag' => $tag]);
    if (!empty($r['ok'])) { $tags[$uid] = $tag; update_option('sp_tgs_tags', $tags, false); return $tag; }
    return 'fehler: ' . ($r['description'] ?? '?');
}

/** Täglich: Abzeichen aktualisieren (z. B. Kunde → Stammkunde nach der 3. Bestellung). */
add_action('sp_tgs_cleanup', function () {
    if (!function_exists('sp_tg_group_id') || !sp_tg_group_id()) return;
    $gid = sp_tg_group_id();
    foreach (array_keys((array) get_option('sp_tgk_ok', [])) as $uid) {
        $m = sp_tg_api('getChatMember', ['chat_id' => $gid, 'user_id' => (int) $uid]);
        if (!in_array($m['result']['status'] ?? '', ['member', 'restricted'], true)) continue;
        sp_tgs_apply_tag((int) $uid);
    }
    // abgelaufene Schreibpausen aus der Liste nehmen
    $b = (array) get_option('sp_tgs_bans', []);
    $ch = false;
    foreach ($b as $k => $x) if (($x['kind'] ?? '') === 'mute' && !empty($x['until']) && $x['until'] < time() - DAY_IN_SECONDS && empty($x['appeal'])) { unset($b[$k]); $ch = true; }
    if ($ch) update_option('sp_tgs_bans', $b, false);
}, 20);
