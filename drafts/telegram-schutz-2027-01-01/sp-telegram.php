<?php
/**
 * Plugin Name: SP Telegram
 * Description: Eigener Peptrium-Telegram-Bot (@PeptriumAssistentBot) für die Gruppe "Peptrium Community"
 * (Supergruppe mit Themen) und den Kanal "Peptrium". Webhook auf diese Seite.
 * - Einrichtung (sp_tg_setup()): Beschreibung, Bild, Rechte, Themen, Regeln/Begrüßung angepinnt, Einladungslinks.
 * - Beitritt per Anfrage: Bot nimmt sofort auf, aber stumm; freigeschaltet wird per Emoji-Reaktion auf die
 *   angepinnte Willkommensnachricht in "Start & Regeln" (sp_tg_greeting_post()), Erinnerung nach 24 h.
 * - Moderation: fremde Shops/Telegram-Links → sofort Bann; fremde Links, Weiterleitungen aus Kanälen,
 *   → löschen + Verwarnung (3. = Bann); Dosierungsthemen werden NICHT moderiert; neue Mitglieder 24 h ohne Links/Medien;
 *   in "Start & Regeln" und "News" schreiben nur Admins.
 * Token liegt in Option sp_tg_token (autoload aus) und wird nie ausgegeben.
 */

if (!defined('ABSPATH')) exit;

define('SP_TG_SUPPORT', 'peptrium'); // Support-Account @peptrium

function sp_tg_token() { return (string) get_option('sp_tg_token', ''); }

/** Bot-API-Aufruf. Liefert das decodierte Ergebnis oder ['ok'=>false,'description'=>…]. */
function sp_tg_api($method, $params = []) {
    $t = sp_tg_token();
    if ($t === '') return ['ok' => false, 'description' => 'kein Token'];
    $r = wp_remote_post('https://api.telegram.org/bot' . $t . '/' . $method, [
        'timeout' => 15,
        'headers' => ['Content-Type' => 'application/json'],
        'body'    => wp_json_encode($params),
    ]);
    if (is_wp_error($r)) return ['ok' => false, 'description' => $r->get_error_message()];
    $j = json_decode(wp_remote_retrieve_body($r), true);
    return is_array($j) ? $j : ['ok' => false, 'description' => 'HTTP ' . wp_remote_retrieve_response_code($r)];
}

/** Bot-API-Aufruf mit Datei-Upload (multipart). */
function sp_tg_api_file($method, $params, $field, $path) {
    $t = sp_tg_token();
    if ($t === '' || !file_exists($path) || !function_exists('curl_init')) return ['ok' => false, 'description' => 'kein Token/Datei'];
    $params[$field] = new CURLFile($path);
    $ch = curl_init('https://api.telegram.org/bot' . $t . '/' . $method);
    curl_setopt_array($ch, [CURLOPT_POST => true, CURLOPT_POSTFIELDS => $params, CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 30]);
    $b = curl_exec($ch);
    curl_close($ch);
    $j = json_decode((string) $b, true);
    return is_array($j) ? $j : ['ok' => false, 'description' => 'Upload fehlgeschlagen'];
}

function sp_tg_log($entry) {
    $log = (array) get_option('sp_tg_log', []);
    array_unshift($log, ['t' => time()] + $entry);
    update_option('sp_tg_log', array_slice($log, 0, 30), false);
}

/** Moderations-Protokoll (fürs Dashboard). */
function sp_tg_modlog($action, $user, $why, $text = '') {
    $log = (array) get_option('sp_tg_modlog', []);
    array_unshift($log, ['t' => time(), 'a' => $action, 'u' => $user, 'why' => $why, 'txt' => mb_substr((string) $text, 0, 140)]);
    update_option('sp_tg_modlog', array_slice($log, 0, 100), false);
}

/** IDs von Gruppe/Kanal (aus den my_chat_member-Updates). */
function sp_tg_group_id() {
    foreach ((array) get_option('sp_tg_chats', []) as $id => $c) if ($c['type'] === 'supergroup') return (int) $id;
    return 0;
}
function sp_tg_channel_id() {
    foreach ((array) get_option('sp_tg_chats', []) as $id => $c) if ($c['type'] === 'channel') return (int) $id;
    return 0;
}

/** Link auf ein Thema in der (privaten) Gruppe. */
function sp_tg_topic_link($key) {
    $topics = (array) get_option('sp_tg_topics', []);
    $gid = sp_tg_group_id();
    if (!$gid || empty($topics[$key])) return '';
    return 'https://t.me/c/' . substr((string) $gid, 4) . '/' . (int) $topics[$key];
}

/* ---------- Texte ---------- */

function sp_tg_topic_defs() {
    // key => [Name, Icon-Emoji-ID]; 'allgemein' = umbenanntes General-Thema (ohne Icon)
    return [
        'start'     => ['Start & Regeln', '5379748062124056162'],
        'news'      => ['News', '5309984423003823246'],
        'allgemein' => ['Allgemeiner Chat', ''],
        'erfahrung' => ['Erfahrungen & Fortschritte', '5350305691942788490'],
        'faq'       => ['FAQ', '5377316857231450742'],
        'lagerung'  => ['Lagerung & Haltbarkeit', '5377580546748588396'],
        'material'  => ['Material & Zubehör', '5373251851074415873'],
        'wunsch'    => ['Wunschliste', '5411138633765757782'],
        'feedback'  => ['Feedback ans Team', '5312536423851630001'],
    ];
}

/** Themen, in denen nur das Team schreibt (geschlossen). */
function sp_tg_closed_keys() { return ['start', 'news', 'lagerung', 'material']; }

function sp_tg_rules_html() {
    return "<b>📌 Regeln der Peptrium Community</b>\n\n"
        . "Willkommen! Hier tauschen sich Forschende rund um Peptide aus. Damit das so bleibt:\n\n"
        . "<b>🚫 Sofortiger Bann – ohne Verwarnung</b>\n"
        . "• Werbung oder Empfehlung für andere Shops, Händler oder Quellen (Namen, Links, Codes, „schreib mir privat“)\n"
        . "• Mitglieder privat anschreiben, um etwas zu verkaufen\n"
        . "• Sich als Peptrium-Team ausgeben\n"
        . "• Spam, Bots, Betrug\n\n"
        . "<b>⚠️ Löschen + Verwarnung (beim 3. Mal Bann)</b>\n"
        . "• Fragen oder Tipps zu Dosierung oder Anwendung am Menschen, Einnahme-Erfahrungen, Gesundheitsversprechen – unsere Produkte sind <b>ausschließlich für Laborforschungszwecke</b>\n"
        . "• Beleidigungen, Streit, Politik\n"
        . "• Fremde Links und weitergeleitete Beiträge anderer Kanäle\n"
        . "• Bestelldaten öffentlich posten (Bestellnummer, Adresse, Zahlung) – dafür bitte privat an @" . SP_TG_SUPPORT . "\n\n"
        . "<b>🛡 Wichtig</b>\n"
        . "Wir schreiben dich <b>niemals zuerst privat an</b> und fragen nie per Telegram nach Zahlungen. Wer das tut, ist ein Betrüger – bitte melde ihn einem Admin.";
}

/** Angepinnte Willkommensnachricht mit Regeln – Bestätigung per Emoji-Reaktion schaltet frei. */
function sp_tg_greeting_html($ctx = 'group') {
    return "<b>👋 Herzlich willkommen in der Peptrium Community!</b>\n\n"
        . "Schön, dass du da bist.\n\n"
        . "Diese Gruppe ist der Treffpunkt rund um Peptide und Peptid-Forschung: zum Austauschen, Fragen stellen und Wissen teilen. Je länger du dabei bist, desto mehr kannst du an Neue weitergeben. Teile Studien und Erfahrungen mit Lagerung &amp; Handling und hilf anderen weiter. Wir gestalten diesen Raum gemeinsam.\n\n"
        . "<b>1️⃣ Umgangston &amp; Gemeinschaft</b>\n"
        . "Respekt ist hier die Grundregel. Abwertende Kommentare, Auslachen (auch per Emoji), Provokationen oder Angriffe auf Mitglieder oder Moderatoren haben hier keinen Platz. Keine Frage ist zu einfach, jeder hat mal angefangen.\n\n"
        . "<b>2️⃣ Unsere Ausrichtung: Wissenschaft &amp; Sorgfalt</b>\n"
        . "Wir sind wissenschaftlich ausgerichtet. Teilt gern Studien und Quellen (z. B. PubMed) und trennt klar zwischen belegtem Wissen und Vermutungen.\n"
        . "Unsere Produkte sind <b>ausschließlich für Laborforschungszwecke</b> bestimmt.\n\n"
        . "<b>3️⃣ Kaufen, Verkaufen &amp; Werbung</b>\n"
        . "Diese Gruppe ist die Community von Peptrium. Werbung oder Empfehlungen für <b>andere Shops, Händler oder Quellen</b> führen zum <b>sofortigen Ausschluss</b>, egal ob per Name, Link, Code oder „schreib mir privat“. Auch privater Weiterverkauf oder Tausch unter Mitgliedern ist hier nicht erlaubt.\n"
        . "⚠️ Wer dich ungefragt privat anschreibt und Peptide verkaufen will, ist fast immer ein Betrüger, auch wenn er sich als Peptrium ausgibt. <b>Wir schreiben dich niemals zuerst an</b> und fragen nie per Telegram nach Zahlungen. Fragen zu deiner Bestellung bitte nur an @" . SP_TG_SUPPORT . ".\n\n"
        . "<b>4️⃣ Thematische Grenzen</b>\n"
        . "Bodybuilding, Steroide, Doping, HGH, Testosteron und andere Medikamente sind nicht Thema dieser Gruppe.\n\n"
        . "<b>5️⃣ Medizinischer Hinweis</b>\n"
        . "Die Inhalte dieser Gruppe sind keine medizinische Beratung und ersetzen keinen Arzt. Bei gesundheitlichen Fragen wende dich bitte an medizinisches Fachpersonal.\n\n"
        . "<b>6️⃣ Teilnahme</b>\n"
        . "Das Mindestalter ist <b>18 Jahre</b>.\n"
        . "In jedem Thema findest du oben angepinnte Infos. Bitte nutze vor einer Frage kurz die Suche 🔍, viele Fragen wurden schon beantwortet. Angepinnte Inhalte bitte nicht in andere Gruppen weitergeben.\n"
        . "Moderatoren erkennst du am Titel neben dem Namen. Melde dich bei ihnen, wenn du belästigt, bedroht oder betrogen wirst.\n\n"
        . "<b>7️⃣ Konsequenzen</b>\n"
        . "Verstöße werden gelöscht. Beim ersten Mal gibt es einen Hinweis, beim zweiten Mal 24 Stunden Schreibpause, beim dritten Mal den Ausschluss. Hinweise verfallen nach 30 Tagen. Bei Werbung für andere Shops, Betrug oder Verkauf gibt es den <b>sofortigen Ausschluss ohne Vorwarnung</b>. War eine Maßnahme ein Fehler, schreib dem Assistenten <b>/einspruch</b>.\n\n"
        . "Wir wünschen dir einen spannenden Austausch! 🧪\n\n"
        . ($ctx === 'dm'
            ? "👉 <b>Wenn du mit den Regeln einverstanden bist, tippe unten auf den Button – dann bist du sofort drin.</b>"
            : "✅ <i>Mit deinem Beitritt hast du diese Regeln bestätigt.</i>");
}

/** Wegweiser in "Start & Regeln": alle Themen mit Direktlinks. */
function sp_tg_guide_html() {
    $l = function ($k, $label) { $u = sp_tg_topic_link($k); return $u ? '<a href="' . esc_url($u) . '">' . $label . '</a>' : $label; };
    $site = 'https://peptrium.com';
    $utm = '?utm_source=telegram&utm_medium=community&utm_campaign=wegweiser';
    return "<b>🧭 So findest du dich zurecht</b>\n\n"
        . "Tippe auf ein Thema, um direkt hinzuspringen:\n\n"
        . "📣 " . $l('news', '<b>News</b>') . " – Neuheiten, „wieder da“ und Aktionen\n"
        . "💬 " . $l('allgemein', '<b>Allgemeiner Chat</b>') . " – Austausch &amp; Vorstellen\n"
        . "📈 " . $l('erfahrung', '<b>Erfahrungen &amp; Fortschritte</b>') . " – Lieferung, Qualität, Handling, Forschung\n"
        . "❓ " . $l('faq', '<b>FAQ</b>') . " – hier Peptid-Namen schreiben, der Bot erklärt\n"
        . "🔬 " . $l('lagerung', '<b>Lagerung &amp; Haltbarkeit</b>') . " – zum Nachlesen\n"
        . "📝 " . $l('material', '<b>Material &amp; Zubehör</b>') . " – zum Nachlesen\n"
        . "🧪 " . $l('wunsch', '<b>Wunschliste</b>') . " – welches Peptid fehlt dir?\n"
        . "💡 " . $l('feedback', '<b>Feedback ans Team</b>') . " – sieht nur das Team\n\n"
        . "<b>So funktioniert's</b>\n"
        . "• 📣 Kanal: Neuheiten und Aktionen\n"
        . "• 💬 Gruppe: Austausch, Wissen und Fragen in Themen\n"
        . "• 🤖 @" . sp_tg_bot_username() . ": dein Assistent mit Menü, Lexikon und Aktionen, privat\n\n"
        . "<b>Gut zu wissen</b>\n"
        . "• Im Thema FAQ oder privat beim Assistenten einen Peptid-Namen schreiben, z. B. <i>GHK-Cu</i>, und du bekommst den Lexikon-Eintrag.\n"
        . "• Mit der Lupe 🔍 oben findest du ältere Beiträge.\n"
        . "• Wo deine Bestellung ist, prüft dir der Assistent privat: Knopf unten. Andere Fragen bitte privat an @" . SP_TG_SUPPORT . ", nie in die Gruppe.\n\n"
        . "🛍 <a href=\"$site/alle-produkte/$utm\">Shop</a> · 📖 <a href=\"$site/peptid-lexikon/$utm\">Lexikon</a> · 🧮 <a href=\"$site/peptid-rechner/$utm\">Rechner</a> · 📝 <a href=\"$site/ratgeber/$utm\">Ratgeber</a>";
}

/** Link auf die angepinnte Willkommensnachricht. */
function sp_tg_guide_kb() {
    $bot = 'https://t.me/' . sp_tg_bot_username();
    return [[['text' => '🤖 Assistent öffnen', 'url' => $bot . '?start=menu']], [['text' => '📦 Wo ist meine Bestellung?', 'url' => $bot . '?start=bestellung']], [['text' => '🚩 Verdächtige Privatnachricht melden', 'url' => $bot . '?start=melden']]];
}

/** Knopf unter der Begrüßung neuer Mitglieder. */
function sp_tg_welcome_kb() {
    return [[['text' => '🚩 Verdächtige Privatnachricht melden', 'url' => 'https://t.me/' . sp_tg_bot_username() . '?start=melden']]];
}

function sp_tg_greeting_link() {
    $posted = (array) get_option('sp_tg_posted', []);
    $topics = (array) get_option('sp_tg_topics', []);
    if (empty($posted['greeting']) || empty($topics['start'])) return '';
    return 'https://t.me/c/' . substr((string) abs(sp_tg_group_id()), 3) . '/' . (int) $topics['start'] . '/' . (int) $posted['greeting'];
}

/** Postet (oder ersetzt) die Willkommensnachricht in "Start & Regeln" und pinnt sie. Alte Begrüßung/Regeln werden gelöscht. */
function sp_tg_greeting_post() {
    $gid = sp_tg_group_id();
    $topics = (array) get_option('sp_tg_topics', []);
    if (!$gid || empty($topics['start'])) return 'Gruppe/Thema fehlt';
    $posted = (array) get_option('sp_tg_posted', []);
    $out = [];
    foreach (['welcome', 'rules', 'greeting'] as $k) {
        if (empty($posted[$k])) continue;
        $r = sp_tg_api('deleteMessage', ['chat_id' => $gid, 'message_id' => (int) $posted[$k]]);
        $out[] = "alt $k gelöscht: " . (!empty($r['ok']) ? 'ok' : ($r['description'] ?? '?'));
        unset($posted[$k]);
    }
    $r = sp_tg_api('sendMessage', ['chat_id' => $gid, 'message_thread_id' => (int) $topics['start'], 'text' => sp_tg_greeting_html(), 'parse_mode' => 'HTML', 'link_preview_options' => ['is_disabled' => true]]);
    if (!empty($r['ok'])) {
        $posted['greeting'] = (int) $r['result']['message_id'];
        sp_tg_api('pinChatMessage', ['chat_id' => $gid, 'message_id' => $posted['greeting'], 'disable_notification' => true]);
    }
    update_option('sp_tg_posted', $posted, false);
    $out[] = 'Willkommen: ' . (!empty($r['ok']) ? 'ok #' . $posted['greeting'] : ($r['description'] ?? '?'));
    return implode("\n", $out);
}

/* ---------- Schutz vor falschen Admins ---------- */

/** Liefert einen Grund, wenn Name/Benutzername nach Peptrium-Team oder Support aussieht, sonst ''. */
function sp_tg_impostor($user) {
    if (empty($user['id']) || !empty($user['is_bot'])) return '';
    $raw = trim(($user['first_name'] ?? '') . ' ' . ($user['last_name'] ?? '') . ' ' . ($user['username'] ?? ''));
    $t = mb_strtolower($raw);
    $t = strtr($t, ['0' => 'o', '1' => 'i', '3' => 'e', '4' => 'a', '5' => 's', '7' => 't', '|' => 'i', '!' => 'i', 'ı' => 'i', 'і' => 'i', 'е' => 'e', 'р' => 'p', 'о' => 'o', 'а' => 'a', 'т' => 't', 'м' => 'm', 'υ' => 'u']);
    $flat = preg_replace('~[^a-z]~', '', $t);
    $t = str_replace(['_', '.', '-'], ' ', $t);
    if (strpos($flat, 'peptrium') !== false || strpos($flat, 'peptrum') !== false || strpos($flat, 'peptriun') !== false) return 'Name enthält „Peptrium“';
    if (preg_match('~\b(support|admin|administrator|moderator|moderation|kundenservice|kundendienst|customer\s*service|helpdesk|offiziell|official)\b~u', $t)) return 'Name gibt sich als Team/Support aus';
    if (preg_match('~(support|admin|official|offiziell)~', $flat) && preg_match('~(pept|shop|store)~', $flat)) return 'Name gibt sich als Shop-Support aus';
    return '';
}

/** Sperrt einen falschen Admin sofort. */
function sp_tg_ban_impostor($user, $why) {
    $gid = sp_tg_group_id();
    sp_tg_api('banChatMember', ['chat_id' => $gid, 'user_id' => (int) $user['id'], 'revoke_messages' => true]);
    $name = trim(($user['first_name'] ?? '') . ' ' . ($user['last_name'] ?? '')) . (!empty($user['username']) ? ' @' . $user['username'] : '');
    sp_tg_modlog('ban', $name, 'Falscher Admin: ' . $why);
    if (function_exists('sp_tgs_note_ban')) sp_tgs_note_ban((int) $user['id'], 'ban', 'Name wirkt wie Peptrium-Team/Support (' . $why . ')', $name);
}

/* ---------- Begrüßung im Allgemeinen Chat ---------- */

/** Begrüßt frisch freigeschaltete Mitglieder; innerhalb von 15 min werden mehrere in einer Nachricht gesammelt. */
function sp_tg_welcome_member($user) {
    $gid = sp_tg_group_id();
    $uid = (int) $user['id'];
    $last = (array) get_option('sp_tg_lastwelcome', []);
    $names = (!empty($last['mid']) && ($last['t'] ?? 0) > time() - 15 * MINUTE_IN_SECONDS) ? (array) $last['names'] : [];
    $names[$uid] = (string) ($user['first_name'] ?? 'Neues Mitglied');
    $links = [];
    foreach ($names as $id => $n) $links[] = '<a href="tg://user?id=' . (int) $id . '">' . esc_html($n) . '</a>';
    $txt = '👋 Willkommen in der Community, ' . implode(', ', $links) . "!\n\n"
        . "Erzähl uns gern kurz, wer du bist – zum Beispiel:\n"
        . "• wie wir dich nennen dürfen\n• wofür du dich interessierst\n• seit wann du dich mit Peptiden beschäftigst\n• wie du auf uns gekommen bist\n\n"
        . "So lernen wir uns kennen, und du findest schneller Leute, mit denen du dich austauschen kannst. Ein Spitzname reicht – Klarname oder Wohnort brauchst du nicht.\n\n"
        . "🛡 Unser Team schreibt dich <b>nie zuerst privat</b> an. Bekommst du so eine Nachricht, melde sie mit dem Knopf unten.";
    $r = null;
    if ($names && count($names) > 1 && !empty($last['mid'])) {
        $r = sp_tg_api('editMessageText', ['chat_id' => $gid, 'message_id' => (int) $last['mid'], 'text' => $txt, 'parse_mode' => 'HTML', 'reply_markup' => ['inline_keyboard' => sp_tg_welcome_kb()]]);
        if (!empty($r['ok'])) { $last['names'] = $names; update_option('sp_tg_lastwelcome', $last, false); }
    }
    if (empty($r['ok'])) {
        $r = sp_tg_api('sendMessage', ['chat_id' => $gid, 'text' => $txt, 'parse_mode' => 'HTML', 'reply_markup' => ['inline_keyboard' => sp_tg_welcome_kb()]]); // General-Thema = ohne thread id
        if (!empty($r['ok'])) update_option('sp_tg_lastwelcome', ['mid' => (int) $r['result']['message_id'], 't' => time(), 'names' => [$uid => $names[$uid]]], false);
    }
    // erste Nachricht im Allgemeinen Chat (innerhalb 7 Tagen) bekommt ein ❤️
    $intro = (array) get_option('sp_tg_intro', []);
    $intro[$uid] = time();
    $intro = array_filter($intro, function ($t) { return $t > time() - 7 * DAY_IN_SECONDS; });
    update_option('sp_tg_intro', $intro, false);
}

/* ---------- Freischaltung per Emoji ---------- */

function sp_tg_pending() { return (array) get_option('sp_tg_pending', []); }

/** Standardrechte der Gruppe (für das Aufheben der Stummschaltung), 1 h gecacht. */
function sp_tg_default_perms() {
    $p = get_transient('sp_tg_defperms');
    if (is_array($p)) return $p;
    $r = sp_tg_api('getChat', ['chat_id' => sp_tg_group_id()]);
    $p = !empty($r['ok']) && !empty($r['result']['permissions']) ? $r['result']['permissions']
        : ['can_send_messages' => true, 'can_send_photos' => true, 'can_send_videos' => true, 'can_send_other_messages' => true];
    set_transient('sp_tg_defperms', $p, HOUR_IN_SECONDS);
    return $p;
}

/** Neues Mitglied: lesen ja, schreiben erst nach Emoji auf die Willkommensnachricht. */
function sp_tg_hold($uid, $user = null) {
    $uid = (int) $uid;
    $gid = sp_tg_group_id();
    if (!$uid || !$gid || sp_tg_is_admin($gid, $uid)) return;
    if ($user && ($why = sp_tg_impostor($user))) { sp_tg_ban_impostor($user, $why); return; }
    if (!get_option('sp_tg_hold_mode')) { sp_tg_mark_joined($uid); return; } // Bestätigung läuft seit 2026-10-17 vor dem Beitritt per Privatnachricht
    $pend = sp_tg_pending();
    if (isset($pend[$uid])) return;
    $pend[$uid] = time();
    update_option('sp_tg_pending', $pend, false);
    $no = ['can_send_messages' => false, 'can_send_audios' => false, 'can_send_documents' => false, 'can_send_photos' => false, 'can_send_videos' => false, 'can_send_video_notes' => false, 'can_send_voice_notes' => false, 'can_send_polls' => false, 'can_send_other_messages' => false, 'can_add_web_page_previews' => false, 'can_react_to_messages' => true]; // Reaktion = Bestätigung, muss erlaubt bleiben
    $r = sp_tg_api('restrictChatMember', ['chat_id' => $gid, 'user_id' => $uid, 'permissions' => $no, 'use_independent_chat_permissions' => true]);
    sp_tg_log(['ev' => 'hold', 'uid' => $uid, 'r' => !empty($r['ok']) ? 'ok' : ($r['description'] ?? '?')]);
    wp_schedule_single_event(time() + DAY_IN_SECONDS, 'sp_tg_remind', [$uid]);
}

/** Reaktion auf die Willkommensnachricht → freischalten. */
function sp_tg_on_reaction($mr) {
    $gid = sp_tg_group_id();
    if ((int) ($mr['chat']['id'] ?? 0) !== $gid || empty($mr['user']['id']) || empty($mr['new_reaction'])) return;
    $posted = (array) get_option('sp_tg_posted', []);
    if (empty($posted['greeting']) || (int) $mr['message_id'] !== (int) $posted['greeting']) return;
    $uid = (int) $mr['user']['id'];
    $pend = sp_tg_pending();
    if (!isset($pend[$uid])) return;
    $r = sp_tg_api('restrictChatMember', ['chat_id' => $gid, 'user_id' => $uid, 'permissions' => sp_tg_default_perms()]);
    if (empty($r['ok'])) { sp_tg_log(['ev' => 'release', 'uid' => $uid, 'r' => $r['description'] ?? '?']); return; }
    unset($pend[$uid]);
    update_option('sp_tg_pending', $pend, false);
    sp_tg_mark_joined($uid); // ab jetzt 24 h ohne Medien/Links
    $c = (array) get_option('sp_tg_confirmed', []);
    $c[$uid] = time();
    update_option('sp_tg_confirmed', array_slice($c, -2000, null, true), false);
    sp_tg_log(['ev' => 'release', 'uid' => $uid, 'r' => 'ok']);
    sp_tg_welcome_member($mr['user']);
}

/** Nach 24 h ohne Bestätigung: kurze Erinnerung im Thema "Start & Regeln" (verschwindet nach 10 min). */
add_action('sp_tg_remind', function ($uid) {
    $uid = (int) $uid;
    $pend = sp_tg_pending();
    if (!isset($pend[$uid])) return;
    $gid = sp_tg_group_id();
    $topics = (array) get_option('sp_tg_topics', []);
    $posted = (array) get_option('sp_tg_posted', []);
    if (!$gid || empty($topics['start']) || empty($posted['greeting'])) return;
    $m = sp_tg_api('getChatMember', ['chat_id' => $gid, 'user_id' => $uid]);
    $st = $m['result']['status'] ?? '';
    if (!in_array($st, ['restricted', 'member'], true)) { unset($pend[$uid]); update_option('sp_tg_pending', $pend, false); return; }
    $name = esc_html($m['result']['user']['first_name'] ?? 'Hey');
    $r = sp_tg_api('sendMessage', ['chat_id' => $gid, 'message_thread_id' => (int) $topics['start'], 'parse_mode' => 'HTML',
        'reply_parameters' => ['message_id' => (int) $posted['greeting'], 'allow_sending_without_reply' => true],
        'text' => '<a href="tg://user?id=' . $uid . '">' . $name . '</a>, du kannst noch nicht schreiben. Reagiere einfach mit einem Emoji (z. B. 👍) auf die Willkommensnachricht, dann bist du freigeschaltet.']);
    if (!empty($r['ok'])) wp_schedule_single_event(time() + 600, 'sp_tg_delete_later', [$gid, (int) $r['result']['message_id']]);
});

function sp_tg_welcome_html() {
    $l = function ($k, $label) { $u = sp_tg_topic_link($k); return $u ? '<a href="' . esc_url($u) . '">' . $label . '</a>' : $label; };
    $site = 'https://peptrium.com';
    $utm = '?utm_source=telegram&utm_medium=community&utm_campaign=gruppe';
    return "<b>Willkommen bei Peptrium 👋</b>\n\n"
        . "So ist die Gruppe aufgebaut:\n\n"
        . "💬 " . $l('allgemein', '<b>Allgemein</b>') . " – Austausch &amp; Vorstellen\n"
        . "📚 " . $l('wissen', '<b>Peptid-Wissen</b>') . " – Fragen zu Peptiden &amp; Forschung\n"
        . "🔬 " . $l('lagerung', '<b>Lagerung &amp; Handling</b>') . " – Lagerung, Rekonstitution im Labor\n"
        . "🧪 " . $l('wunsch', '<b>Wunschliste</b>') . " – welche Peptide sollen wir aufnehmen?\n"
        . "🛒 " . $l('bestell', '<b>Bestellung &amp; Versand</b>') . " – allgemeine Fragen\n"
        . "⭐️ " . $l('feedback', '<b>Erfahrungen &amp; Feedback</b>') . " – Lob, Kritik, Ideen\n"
        . "📣 " . $l('news', '<b>News</b>') . " – Neuheiten &amp; Aktionen\n\n"
        . "<b>Nützliche Links</b>\n"
        . "🛍 <a href=\"$site/alle-produkte/$utm\">Shop</a> · 📖 <a href=\"$site/peptid-lexikon/$utm\">Peptid-Lexikon</a> · 🧮 <a href=\"$site/peptid-rechner/$utm\">Peptid-Rechner</a>\n"
        . "❄️ <a href=\"$site/lagerungs-guide/$utm\">Lagerungs-Guide</a> · 📝 <a href=\"$site/ratgeber/$utm\">Ratgeber</a>\n\n"
        . "Fragen zu deiner Bestellung? Schreib direkt an @" . SP_TG_SUPPORT . ".";
}

function sp_tg_topic_intro($key) {
    $site = 'https://peptrium.com';
    $utm = '?utm_source=telegram&utm_medium=community&utm_campaign=gruppe';
    switch ($key) {
        case 'news':
            return "<b>📣 News</b>\n\nHier erscheinen Neuheiten, „wieder da“ und Aktionen. Nur das Team postet hier.\n\n🔔 Tipp: Tippe oben auf den Themen-Namen und stell die Benachrichtigungen an, dann verpasst du nichts.";
        case 'allgemein':
            return "<b>💬 Allgemeiner Chat</b>\n\nHier ist Platz für alles rund um Peptide, Forschung und Peptrium.\n\n"
                . "👋 <b>Neu hier?</b> Stell dich gern kurz vor: wie wir dich nennen dürfen, wofür du dich interessierst und wie du auf uns gekommen bist. So lernen wir uns kennen, und du findest schneller Leute, mit denen du Erfahrungen austauschen kannst. Ein Spitzname reicht.\n\n"
                . "💡 Erklärungen zu einzelnen Peptiden bekommst du im Thema ❓ FAQ: Namen schreiben, der Bot antwortet.\n\n"
                . "Fragen zu deiner Bestellung bitte privat an @" . SP_TG_SUPPORT . ".";
        case 'erfahrung':
            return "<b>📈 Erfahrungen &amp; Fortschritte</b>\n\nErzähl, wie es läuft: Lieferung, Verpackung, Qualität, Handling und Lagerung im Labor – und Fortschritte deiner Forschungsprojekte. Fotos sind willkommen.\n\n"
                . "<i>Unsere Produkte sind ausschließlich für Laborforschungszwecke bestimmt.</i>";
        case 'wunsch':
            return "<b>🧪 Wunschliste</b>\n\nWelches Peptid fehlt dir bei uns? Schreib es hier rein, gern mit kurzem Grund.\n\nWir schauen regelmäßig rein und machen ab und zu eine Abstimmung.";
        case 'feedback':
            return "<b>💡 Feedback ans Team</b>\n\nWas können wir besser machen? Was fehlt dir im Shop oder in der Gruppe? Schreib es einfach hier rein.\n\n"
                . "🔒 <b>Deine Nachricht sieht nur das Team.</b> Der Bot leitet sie direkt an uns weiter und entfernt sie sofort aus der Gruppe. Du bekommst kurz eine Bestätigung.";
    }
    return '';
}

/** Infotext eines Themas neu senden und anpinnen (alter Infotext wird gelöscht). */
function sp_tg_intro_post($key) {
    $gid = sp_tg_group_id();
    $topics = (array) get_option('sp_tg_topics', []);
    $posted = (array) get_option('sp_tg_posted', []);
    if (!$gid || empty($topics[$key])) return "$key: Thema fehlt";
    $txt = $key === 'start' ? sp_tg_guide_html() : sp_tg_topic_intro($key);
    $pk = $key === 'start' ? 'guide' : $key;
    if (!empty($posted[$pk])) sp_tg_api('deleteMessage', ['chat_id' => $gid, 'message_id' => (int) $posted[$pk]]);
    $p = ['chat_id' => $gid, 'text' => $txt, 'parse_mode' => 'HTML', 'link_preview_options' => ['is_disabled' => true], 'disable_notification' => true];
    if ((int) $topics[$key] !== 1) $p['message_thread_id'] = (int) $topics[$key];
    if ($key === 'start') $p['reply_markup'] = ['inline_keyboard' => sp_tg_guide_kb()];
    $r = sp_tg_api('sendMessage', $p);
    if (!empty($r['ok'])) {
        $posted[$pk] = (int) $r['result']['message_id'];
        sp_tg_api('pinChatMessage', ['chat_id' => $gid, 'message_id' => $posted[$pk], 'disable_notification' => true]);
    } else unset($posted[$pk]);
    update_option('sp_tg_posted', $posted, false);
    return "$key: " . (!empty($r['ok']) ? 'ok' : ($r['description'] ?? '?'));
}

/**
 * Themen-Neuaufbau (2026-10-17): Schritt 'themen' = umbenennen/anlegen/löschen/schließen,
 * Schritt 'posts' = Infotexte von unten nach oben neu senden (zuletzt aktive Themen stehen oben).
 * Lagerung/Material danach mit sp_tg_kb_post() neu posten.
 */
function sp_tg_restructure($step) {
    $gid = sp_tg_group_id();
    if (!$gid) return ['keine Gruppe'];
    $out = [];
    $topics = (array) get_option('sp_tg_topics', []);
    $posted = (array) get_option('sp_tg_posted', []);
    $defs = sp_tg_topic_defs();
    if ($step === 'themen') {
        $r = sp_tg_api('editGeneralForumTopic', ['chat_id' => $gid, 'name' => $defs['allgemein'][0]]);
        $out[] = 'Allgemeiner Chat: ' . (!empty($r['ok']) ? 'ok' : ($r['description'] ?? '?'));
        // altes "Erfahrungen & Feedback" wird "Erfahrungen & Fortschritte"
        if (empty($topics['erfahrung']) && !empty($topics['feedback'])) {
            $topics['erfahrung'] = $topics['feedback'];
            unset($topics['feedback']);
            if (!empty($posted['feedback'])) { $posted['erfahrung'] = $posted['feedback']; unset($posted['feedback']); }
        }
        if (!empty($topics['bestell'])) {
            $r = sp_tg_api('deleteForumTopic', ['chat_id' => $gid, 'message_thread_id' => (int) $topics['bestell']]);
            $out[] = 'Bestellung & Versand gelöscht: ' . (!empty($r['ok']) ? 'ok' : ($r['description'] ?? '?'));
            unset($topics['bestell'], $posted['bestell']);
        }
        foreach ($defs as $k => $d) {
            if ($k === 'allgemein') continue;
            if (empty($topics[$k])) {
                $r = sp_tg_api('createForumTopic', ['chat_id' => $gid, 'name' => $d[0], 'icon_custom_emoji_id' => $d[1]]);
                if (!empty($r['ok'])) $topics[$k] = (int) $r['result']['message_thread_id'];
                $out[] = $d[0] . ' angelegt: ' . (!empty($r['ok']) ? 'ok' : ($r['description'] ?? '?'));
            } else {
                $r = sp_tg_api('editForumTopic', ['chat_id' => $gid, 'message_thread_id' => (int) $topics[$k], 'name' => $d[0], 'icon_custom_emoji_id' => $d[1]]);
                $out[] = $d[0] . ': ' . (!empty($r['ok']) || stripos((string) ($r['description'] ?? ''), 'NOT_MODIFIED') !== false ? 'ok' : ($r['description'] ?? '?'));
            }
        }
        update_option('sp_tg_topics', $topics, false);
        update_option('sp_tg_posted', $posted, false);
        foreach (sp_tg_closed_keys() as $k) {
            if (empty($topics[$k])) continue;
            $r = sp_tg_api('closeForumTopic', ['chat_id' => $gid, 'message_thread_id' => (int) $topics[$k]]);
            $out[] = $defs[$k][0] . ' geschlossen: ' . (!empty($r['ok']) || stripos((string) ($r['description'] ?? ''), 'NOT_MODIFIED') !== false ? 'ok' : ($r['description'] ?? '?'));
        }
    }
    if ($step === 'posts') {
        foreach (['feedback', 'wunsch'] as $k) { $out[] = sp_tg_intro_post($k); sleep(2); }
    }
    if ($step === 'posts2') {
        $out[] = 'faq: ' . sp_tg_faq_repost();
        foreach (['erfahrung', 'allgemein', 'news'] as $k) { sleep(2); $out[] = sp_tg_intro_post($k); }
        sleep(2);
        $out[] = sp_tg_intro_post('start');   // Wegweiser
        sleep(2);
        $out[] = sp_tg_greeting_post();       // Willkommensnachricht zuletzt = oben angepinnt
    }
    return $out;
}

/* ---------- Einrichtung ---------- */

/**
 * Richtet Gruppe + Kanal ein. Idempotent: bereits angelegte Themen/Posts werden nicht doppelt erstellt.
 * Rückgabe: Protokoll-Zeilen.
 */
function sp_tg_setup() {
    $out = [];
    $gid = sp_tg_group_id();
    $cid = sp_tg_channel_id();
    if (!$gid) return ['Keine Gruppe gefunden'];
    $avatar = WP_CONTENT_DIR . '/uploads/sp-email/tg-avatar.jpg';

    $base = !get_option('sp_tg_base_done'); // Beschreibung/Bild/Rechte nur beim ersten Lauf (Flood-Limit)
    // Gruppe: Beschreibung, Bild, Rechte
    if ($base) {
    $r = sp_tg_api('setChatDescription', ['chat_id' => $gid, 'description' => "Die Community von Peptrium – Austausch & Wissen rund um Forschungspeptide.\nRegeln: Thema „Start & Regeln“ · Shop: peptrium.com\nNur für Laborforschungszwecke."]);
    $out[] = 'Gruppe Beschreibung: ' . (!empty($r['ok']) ? 'ok' : ($r['description'] ?? '?'));
    if (file_exists($avatar)) {
        $r = sp_tg_api_file('setChatPhoto', ['chat_id' => $gid], 'photo', $avatar);
        $out[] = 'Gruppe Bild: ' . (!empty($r['ok']) ? 'ok' : ($r['description'] ?? '?'));
    }
    $r = sp_tg_api('setChatPermissions', ['chat_id' => $gid, 'use_independent_chat_permissions' => true, 'permissions' => [
        'can_send_messages' => true, 'can_send_photos' => true, 'can_send_videos' => true, 'can_send_video_notes' => false,
        'can_send_audios' => false, 'can_send_voice_notes' => false, 'can_send_documents' => false, 'can_send_polls' => false,
        'can_send_other_messages' => true, 'can_add_web_page_previews' => false, 'can_change_info' => false,
        'can_invite_users' => false, 'can_pin_messages' => false, 'can_manage_topics' => false,
    ]]);
    $out[] = 'Gruppe Rechte: ' . (!empty($r['ok']) ? 'ok' : ($r['description'] ?? '?'));
    }

    // Themen
    $topics = (array) get_option('sp_tg_topics', []);
    $r = sp_tg_api('editGeneralForumTopic', ['chat_id' => $gid, 'name' => 'Allgemeiner Chat']);
    $topics['allgemein'] = 1; // General-Thema hat immer die ID 1
    $out[] = 'Thema Allgemein: ' . (!empty($r['ok']) ? 'ok' : ($r['description'] ?? '?'));
    // Reihenfolge: zuletzt aktive Themen stehen oben → "Start & Regeln" zuletzt befüllen
    $order = ['feedback', 'wunsch', 'erfahrung', 'news', 'start'];
    $defs = sp_tg_topic_defs();
    foreach ($order as $k) {
        if (!empty($topics[$k])) continue;
        $r = sp_tg_api('createForumTopic', ['chat_id' => $gid, 'name' => $defs[$k][0], 'icon_custom_emoji_id' => $defs[$k][1]]);
        if (!empty($r['ok'])) { $topics[$k] = (int) $r['result']['message_thread_id']; $out[] = 'Thema ' . $defs[$k][0] . ': angelegt'; }
        else $out[] = 'Thema ' . $defs[$k][0] . ': ' . ($r['description'] ?? '?');
    }
    update_option('sp_tg_topics', $topics, false);

    // Intro-Posts je Thema (einmalig), zuletzt Begrüßung + Regeln in "Start & Regeln" (angepinnt)
    $posted = (array) get_option('sp_tg_posted', []);
    foreach (['feedback', 'wunsch', 'erfahrung', 'allgemein', 'news'] as $k) {
        if (!empty($posted[$k]) || empty($topics[$k])) continue;
        $p = ['chat_id' => $gid, 'text' => sp_tg_topic_intro($k), 'parse_mode' => 'HTML', 'link_preview_options' => ['is_disabled' => true]];
        if ($k !== 'allgemein') $p['message_thread_id'] = $topics[$k];
        $r = sp_tg_api('sendMessage', $p);
        if (!empty($r['ok'])) {
            $posted[$k] = $r['result']['message_id'];
            sp_tg_api('pinChatMessage', ['chat_id' => $gid, 'message_id' => $posted[$k], 'disable_notification' => true]);
        }
        $out[] = 'Intro ' . $k . ': ' . (!empty($r['ok']) ? 'ok' : ($r['description'] ?? '?'));
    }
    update_option('sp_tg_posted', $posted, false);
    if (empty($posted['greeting']) && !empty($topics['start'])) $out[] = sp_tg_greeting_post();
    $posted = (array) get_option('sp_tg_posted', []);
    update_option('sp_tg_posted', $posted, false);

    // Kanal: Beschreibung, Bild
    if ($cid && $base) {
        $r = sp_tg_api('setChatDescription', ['chat_id' => $cid, 'description' => "Neuheiten, Wieder-da & Aktionen von Peptrium.\nShop: peptrium.com · Nur für Laborforschungszwecke."]);
        $out[] = 'Kanal Beschreibung: ' . (!empty($r['ok']) ? 'ok' : ($r['description'] ?? '?'));
        if (file_exists($avatar)) {
            $r = sp_tg_api_file('setChatPhoto', ['chat_id' => $cid], 'photo', $avatar);
            $out[] = 'Kanal Bild: ' . (!empty($r['ok']) ? 'ok' : ($r['description'] ?? '?'));
        }
    }

    // Einladungslinks: Gruppe nur per Beitrittsanfrage (Bot prüft), je Quelle ein Link zum Mitzählen
    $links = (array) get_option('sp_tg_links', []);
    foreach (['website' => 'Website', 'tiktok' => 'TikTok', 'mail' => 'E-Mails', 'paket' => 'Paketkarte', 'direkt' => 'Direkt'] as $k => $name) {
        if (!empty($links['g_' . $k])) continue;
        $r = sp_tg_api('createChatInviteLink', ['chat_id' => $gid, 'name' => $name, 'creates_join_request' => true]);
        if (!empty($r['ok'])) $links['g_' . $k] = $r['result']['invite_link'];
        $out[] = 'Link Gruppe ' . $name . ': ' . (!empty($r['ok']) ? 'ok' : ($r['description'] ?? '?'));
    }
    if ($cid && empty($links['c_main'])) {
        $r = sp_tg_api('createChatInviteLink', ['chat_id' => $cid, 'name' => 'Peptrium Kanal']);
        if (!empty($r['ok'])) $links['c_main'] = $r['result']['invite_link'];
        $out[] = 'Link Kanal: ' . (!empty($r['ok']) ? 'ok' : ($r['description'] ?? '?'));
    }
    update_option('sp_tg_links', $links, false);
    update_option('sp_tg_base_done', 1, false);

    // Bot-Befehle + Kurzbeschreibung im Bot-Profil
    sp_tg_api('setMyCommands', ['commands' => [
        ['command' => 'menu', 'description' => 'Menü öffnen'],
        ['command' => 'aktionen', 'description' => 'Was gerade läuft'],
        ['command' => 'neu', 'description' => 'Neu im Shop'],
        ['command' => 'bestellung', 'description' => 'Wo ist meine Bestellung?'],
        ['command' => 'anleitung', 'description' => "So funktioniert's"],
        ['command' => 'regeln', 'description' => 'Regeln der Community'],
        ['command' => 'support', 'description' => 'Hilfe zu deiner Bestellung'],
    ]]);
    sp_tg_api('setMyShortDescription', ['short_description' => 'Assistent der Peptrium Community – Infos, Links & Hilfe. Nur für Laborforschungszwecke.']);
    return $out;
}

/* ---------- Webhook ---------- */
add_action('rest_api_init', function () {
    register_rest_route('sp-tg/v1', '/hook', [
        'methods'             => 'POST',
        'permission_callback' => function (WP_REST_Request $req) {
            $s = (string) get_option('sp_tg_secret', '');
            return $s !== '' && hash_equals($s, (string) $req->get_header('x_telegram_bot_api_secret_token'));
        },
        'callback'            => function (WP_REST_Request $req) {
            $u = $req->get_json_params();
            if (is_array($u)) {
                try { sp_tg_handle_update($u); } catch (Throwable $e) { sp_tg_log(['ev' => 'error', 'msg' => $e->getMessage()]); }
            }
            return ['ok' => true];
        },
    ]);
});

function sp_tg_handle_update($u) {
    // Bot wurde in eine Gruppe/einen Kanal aufgenommen oder seine Rechte haben sich geändert
    if (!empty($u['my_chat_member'])) {
        $m = $u['my_chat_member'];
        $chat = $m['chat'];
        $st = $m['new_chat_member']['status'] ?? '';
        $chats = (array) get_option('sp_tg_chats', []);
        if (in_array($st, ['administrator', 'member'], true)) {
            $chats[(string) $chat['id']] = [
                'type'  => $chat['type'],
                'title' => $chat['title'] ?? '',
                'forum' => !empty($chat['is_forum']),
                'admin' => $st === 'administrator',
                'by'    => (int) ($m['from']['id'] ?? 0),
                't'     => time(),
            ];
        } else {
            unset($chats[(string) $chat['id']]);
        }
        update_option('sp_tg_chats', $chats, false);
        sp_tg_log(['ev' => 'chat', 'chat' => $chat['title'] ?? $chat['id'], 'status' => $st]);
        return;
    }
    if (!empty($u['chat_join_request'])) { sp_tg_on_join_request($u['chat_join_request']); return; }
    if (!empty($u['callback_query']))    { sp_tg_on_callback($u['callback_query']); return; }
    if (!empty($u['chat_member']))       { sp_tg_on_chat_member($u['chat_member']); return; }
    if (!empty($u['message_reaction']))  { sp_tg_on_reaction($u['message_reaction']); return; }

    $msg = $u['message'] ?? $u['edited_message'] ?? null;
    if ($msg) {
        $type = $msg['chat']['type'] ?? '';
        if ($type === 'private') { sp_tg_on_private($msg); return; }
        if ((int) $msg['chat']['id'] === sp_tg_group_id()) { sp_tg_moderate($msg); return; }
    }
    do_action('sp_tg_update', $u);
}

/* ---------- Beitritt ---------- */

function sp_tg_on_join_request($jr) {
    $gid = sp_tg_group_id();
    if ((int) $jr['chat']['id'] !== $gid) return;
    $uid = (int) $jr['from']['id'];
    $src = $jr['invite_link']['name'] ?? 'Link';
    if ($why = sp_tg_impostor($jr['from'])) {
        sp_tg_api('declineChatJoinRequest', ['chat_id' => $gid, 'user_id' => $uid]);
        sp_tg_ban_impostor($jr['from'], $why);
        return;
    }
    $req = (array) get_option('sp_tg_joinreq', []);
    $req[$uid] = ['t' => time(), 'src' => $src];
    update_option('sp_tg_joinreq', array_slice($req, -500, null, true), false);
    // Community nur für Kunden: erst Bestellung prüfen (sp-tg-kunden.php)
    if (function_exists('sp_tgk_on') && sp_tgk_on() && sp_tgk_join_request($jr)) { sp_tg_log(['ev' => 'joinreq', 'src' => $src, 'dm' => 'kundencheck']); return; }
    // Erst die Regeln privat zeigen – aufgenommen wird erst nach dem Button (Privatnachricht geht nur, solange die Anfrage offen ist)
    $r = sp_tg_api('sendMessage', [
        'chat_id' => (int) ($jr['user_chat_id'] ?? $uid), 'parse_mode' => 'HTML', 'link_preview_options' => ['is_disabled' => true],
        'text' => sp_tg_greeting_html('dm'),
        'reply_markup' => ['inline_keyboard' => [[['text' => '✅ Regeln gelesen – beitreten', 'callback_data' => 'join', 'style' => 'success']]]],
    ]);
    sp_tg_log(['ev' => 'joinreq', 'src' => $src, 'dm' => !empty($r['ok']) ? 'ok' : ($r['description'] ?? '?')]);
}

function sp_tg_on_callback($cq) {
    $uid = (int) $cq['from']['id'];
    if (($cq['data'] ?? '') === 'join') {
        if (function_exists('sp_tgk_may_join') && !sp_tgk_may_join($uid)) { sp_tg_api('answerCallbackQuery', ['callback_query_id' => $cq['id'], 'text' => 'Bitte bestätige zuerst deine Bestellung.', 'show_alert' => true]); return; }
        $gid = sp_tg_group_id();
        $r = sp_tg_api('approveChatJoinRequest', ['chat_id' => $gid, 'user_id' => $uid]);
        $ok = !empty($r['ok']) || stripos((string) ($r['description'] ?? ''), 'USER_ALREADY_PARTICIPANT') !== false;
        sp_tg_api('answerCallbackQuery', ['callback_query_id' => $cq['id'], 'text' => $ok ? 'Willkommen! 🎉' : 'Anfrage nicht mehr gültig – bitte über den Link neu beitreten.']);
        if ($ok) {
            sp_tg_mark_joined($uid); // 24 h ohne Medien/Links
            delete_transient('sp_tg_mem_' . $uid);
            $c = (array) get_option('sp_tg_confirmed', []);
            $c[$uid] = time();
            update_option('sp_tg_confirmed', array_slice($c, -2000, null, true), false);
            $start = sp_tg_topic_link('start');
            sp_tg_api('editMessageText', [
                'chat_id' => $cq['message']['chat']['id'], 'message_id' => $cq['message']['message_id'], 'parse_mode' => 'HTML',
                'text' => "Du bist drin 🎉 Willkommen in der Peptrium Community!\n\nIm Thema <b>Start &amp; Regeln</b>" . ($start ? " (<a href=\"" . esc_url($start) . "\">öffnen</a>)" : '') . " findest du den Wegweiser mit allen Themen. Stell dich gern kurz im Allgemeinen Chat vor 👋\n\nFragen zu deiner Bestellung? Schreib an @" . SP_TG_SUPPORT . ".",
                'link_preview_options' => ['is_disabled' => true],
                'reply_markup' => ['inline_keyboard' => [[['text' => '🧭 Assistent-Menü öffnen', 'callback_data' => 'm:home']]]],
            ]);
            $req = (array) get_option('sp_tg_joinreq', []);
            $src = $req[$uid]['src'] ?? 'Link';
            $stats = (array) get_option('sp_tg_joinstats', []);
            $stats[$src] = (int) ($stats[$src] ?? 0) + 1;
            update_option('sp_tg_joinstats', $stats, false);
            if (!empty($r['ok'])) sp_tg_welcome_member($cq['from']);
            if (function_exists('sp_tgs_apply_tag')) sp_tgs_apply_tag($uid); // Abzeichen Kunde/Stammkunde
            sp_tg_log(['ev' => 'join', 'src' => $src]);
        }
        return;
    }
    $d = (string) ($cq['data'] ?? '');
    if (strpos($d, 'rp:') === 0 && function_exists('sp_tgs_callback') && ($cq['message']['chat']['type'] ?? '') === 'private') { sp_tgs_callback($cq); return; }
    if (strpos($d, 'k:') === 0 && function_exists('sp_tgk_callback') && ($cq['message']['chat']['type'] ?? '') === 'private') { sp_tgk_callback($cq); return; }
    if (strpos($d, 'o:') === 0 && function_exists('sp_tgo_callback') && ($cq['message']['chat']['type'] ?? '') === 'private') { sp_tgo_callback($cq); return; }
    if (strpos($d, 'm:') === 0 && ($cq['message']['chat']['type'] ?? '') === 'private') {
        sp_tg_api('answerCallbackQuery', ['callback_query_id' => $cq['id']]);
        sp_tg_menu_show((int) $cq['message']['chat']['id'], $uid, substr($d, 2), (string) ($cq['from']['first_name'] ?? ''), (int) $cq['message']['message_id']);
        return;
    }
    sp_tg_api('answerCallbackQuery', ['callback_query_id' => $cq['id']]);
}

function sp_tg_mark_joined($uid) {
    $j = (array) get_option('sp_tg_joined', []);
    $j[(int) $uid] = time();
    // nur die letzten 7 Tage behalten (für die 24-h-Regel reicht das)
    $j = array_filter($j, function ($t) { return $t > time() - 7 * DAY_IN_SECONDS; });
    update_option('sp_tg_joined', $j, false);
}

/** Mitglied hat die Gruppe verlassen: Bestätigung/Verwarnungen/Wartestatus löschen (Sperren behalten wir). */
function sp_tg_forget($uid, $banned = false) {
    foreach (['sp_tg_pending', 'sp_tg_confirmed', 'sp_tg_joined', 'sp_tg_intro', 'sp_tg_joinreq'] as $o) {
        $a = (array) get_option($o, []);
        if (isset($a[$uid])) { unset($a[$uid]); update_option($o, $a, false); }
    }
    if (!$banned) { $w = (array) get_option('sp_tg_warns', []); if (isset($w[$uid])) { unset($w[$uid]); update_option('sp_tg_warns', $w, false); } }
}

function sp_tg_on_chat_member($cm) {
    if ((int) $cm['chat']['id'] !== sp_tg_group_id()) return;
    $old = $cm['old_chat_member']['status'] ?? '';
    $new = $cm['new_chat_member']['status'] ?? '';
    if (in_array($new, ['left', 'kicked'], true)) sp_tg_forget((int) $cm['new_chat_member']['user']['id'], $new === 'kicked');
    if (in_array($old, ['left', 'kicked'], true) && in_array($new, ['member', 'restricted'], true) && empty($cm['new_chat_member']['user']['is_bot'])) sp_tg_hold($cm['new_chat_member']['user']['id'], $cm['new_chat_member']['user']);
}

/* ---------- Private Nachrichten an den Bot ---------- */

function sp_tg_on_private($msg) {
    $chat = (int) $msg['chat']['id'];
    $t = trim((string) ($msg['text'] ?? ''));
    $links = (array) get_option('sp_tg_links', []);
    if (function_exists('sp_tgs_private') && sp_tgs_private($msg)) return; // Melden, Impressum, Datenschutz (sp-tg-schutz.php)
    if (function_exists('sp_tgk_private') && sp_tgk_private($msg)) return; // Kunden-Prüfung vor dem Beitritt (sp-tg-kunden.php)
    if (function_exists('sp_tgo_private') && sp_tgo_private($msg)) return; // Bestellstatus-Dialog (sp-tg-bestellung.php)
    if (stripos($t, '/regeln') === 0) {
        sp_tg_api('sendMessage', ['chat_id' => $chat, 'text' => sp_tg_greeting_html(), 'parse_mode' => 'HTML']);
        return;
    }
    $first = (string) ($msg['from']['first_name'] ?? '');
    $uidp = (int) ($msg['from']['id'] ?? 0);
    $cmds = ['/menu' => 'home', '/menü' => 'home', '/aktionen' => 'aktionen', '/neu' => 'neu', '/anleitung' => 'anleitung', '/hilfe' => 'hilfe', '/lexikon' => 'lex'];
    foreach ($cmds as $c => $pg) if (mb_stripos($t, $c) === 0) { sp_tg_menu_show($chat, $uidp, $pg, $first); return; }
    if (stripos($t, '/start') === 0) { sp_tg_menu_show($chat, $uidp, 'home', $first); return; }
    if (stripos($t, '/support') === 0) {
        sp_tg_api('sendMessage', ['chat_id' => $chat, 'parse_mode' => 'HTML', 'text' => "Wo deine Bestellung gerade ist, prüfe ich dir sofort: schreib /bestellung.\n\nFür alle anderen Fragen schreib bitte direkt an @" . SP_TG_SUPPORT . ", mit deiner Bestellnummer.", 'link_preview_options' => ['is_disabled' => true]]);
        return;
    }
    $member = sp_tg_is_member((int) ($msg['from']['id'] ?? 0));
    if ($t !== '' && stripos($t, '/start') !== 0) {
        $key = sp_tg_faq_find($t);
        if ($member) {
            if ($key) { sp_tg_faq_send($chat, $key); return; }
            sp_tg_api('sendMessage', ['chat_id' => $chat, 'parse_mode' => 'HTML', 'text' => sp_tg_faq_nomatch_html(), 'reply_markup' => ['inline_keyboard' => [[['text' => '🧭 Menü', 'callback_data' => 'm:home']]]]]);
            return;
        }
        sp_tg_guest_reply($chat, $key);
        return;
    }
    if ($member) {
        sp_tg_api('sendMessage', ['chat_id' => $chat, 'parse_mode' => 'HTML', 'link_preview_options' => ['is_disabled' => true],
            'reply_markup' => ['inline_keyboard' => [[['text' => '🛍 Zum Shop', 'url' => 'https://peptrium.com/?utm_source=telegram&utm_medium=bot&utm_campaign=start']], [['text' => '🙋 Support: @' . SP_TG_SUPPORT, 'url' => 'https://t.me/' . SP_TG_SUPPORT]]]],
            'text' => "Hi 👋 schön, dass du in der Community bist.\n\nSchreib mir einfach den <b>Namen eines Peptids</b> (z. B. <i>Reta</i> oder <i>GHK-Cu</i>), dann schicke ich dir die Infos aus unserem Lexikon. Das klappt auch im Thema ❓ FAQ der Gruppe.\n\n/regeln zeigt die Gruppenregeln, /support den Kontakt zum Team.\n\n<i>Alle Produkte ausschließlich für Laborforschungszwecke.</i>"]);
        return;
    }
    $kb = [[['text' => '🛍 Zum Shop', 'url' => 'https://peptrium.com/?utm_source=telegram&utm_medium=bot&utm_campaign=start']]];
    if (!empty($links['g_direkt'])) $kb[] = [['text' => '💬 Community beitreten', 'url' => $links['g_direkt']]];
    if (!empty($links['c_main']))   $kb[] = [['text' => '📣 Kanal: Neuheiten & Aktionen', 'url' => $links['c_main']]];
    $kb[] = [['text' => '🙋 Support: @' . SP_TG_SUPPORT, 'url' => 'https://t.me/' . SP_TG_SUPPORT]];
    sp_tg_api('sendMessage', ['chat_id' => $chat, 'parse_mode' => 'HTML', 'reply_markup' => ['inline_keyboard' => $kb],
        'text' => "Hi 👋 ich bin der <b>Peptrium Assistent</b>.\n\nHier findest du den Shop, unsere Community und den Kanal mit Neuheiten. Für Fragen zu deiner Bestellung schreib an @" . SP_TG_SUPPORT . ".\n\n<i>Alle Produkte ausschließlich für Laborforschungszwecke.</i>"]);
}

/* ---------- Bot-Menü (Privatchat): Mitglieder = alles, Gäste = Aktionen & Neuigkeiten ---------- */

function sp_tg_bot_username() {
    $u = get_transient('sp_tg_me');
    if (!$u) { $r = sp_tg_api('getMe'); $u = $r['result']['username'] ?? ''; if ($u) set_transient('sp_tg_me', $u, DAY_IN_SECONDS); }
    return $u ?: 'PeptriumAssistentBot';
}

function sp_tg_u($path, $camp) {
    return 'https://peptrium.com' . $path . '?utm_source=telegram&utm_medium=bot&utm_campaign=' . $camp;
}

/** Aktuelle Aktionen – für alle sichtbar. */
function sp_tg_aktionen_html() {
    $out = "<b>🎁 Aktuelle Aktionen</b>\n\n";
    $any = false;
    if (function_exists('sp_nj_state') && ($st = sp_nj_state())) {
        $o = sp_nj_opt();
        $nm = function ($t) { return implode(', ', array_map(function ($x) { return esc_html($x[2]); }, sp_nj_options($t))); };
        $out .= "<b>🎆 Neujahr: eine Flasche gratis</b>\n";
        if ($st === 'silvester') {
            $out .= "Nur heute an Silvester: die große Flasche schon ab <b>" . (int) $o['t1'] . " €</b> Warenwert. Zur Wahl: " . $nm(2) . ".\n";
        } else {
            $out .= "Ab <b>" . (int) $o['t1'] . " €</b> Warenwert: " . $nm(1) . ".\n"
                  . "Ab <b>" . (int) $o['t2'] . " €</b>: " . $nm(2) . ".\n";
        }
        $out .= "Die Flasche suchst du im Warenkorb aus. Pens gibt es " . (int) $o['pen_pct'] . " % günstiger.\n"
              . "Läuft bis " . rtrim(wp_date('D', (int) $o['end']), '.') . ' ' . wp_date('j.n.', (int) $o['end']) . " um 23:59 Uhr.\n\n";
        $any = true;
    }
    if (!$any) $out .= "Gerade läuft keine Aktion. Neue Aktionen erfährst du zuerst im Kanal.\n\n";
    $thr = function_exists('sp_fsh_threshold') ? (int) sp_fsh_threshold() : 150;
    $out .= "<b>Immer</b>\n"
          . "🚚 Gratisversand in Deutschland ab " . $thr . " €\n"
          . "📦 Ab 3 Stück desselben Peptids bis zu 20 % Mengenrabatt\n"
          . "✉️ 10 % für deine erste Bestellung mit dem Newsletter\n\n"
          . "<i>Alle Produkte ausschließlich für Laborforschungszwecke.</i>";
    return str_replace(['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'], ['Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa', 'So'], $out);
}

/** Neu im Shop: die zuletzt angelegten sichtbaren Produkte. */
function sp_tg_neu_items() {
    $out = [];
    foreach (wc_get_products(['status' => 'publish', 'limit' => 6, 'orderby' => 'date', 'order' => 'DESC', 'visibility' => 'visible']) as $p) {
        if (in_array($p->get_id(), [729, 745, 817], true) || !$p->is_in_stock()) continue;
        $price = $p->is_type('variable') ? 'ab ' . wc_format_localized_price(number_format((float) $p->get_variation_price('min'), 2, '.', '')) . ' €' : wc_format_localized_price(number_format((float) $p->get_price(), 2, '.', '')) . ' €';
        $out[] = [$p->get_name(), $price, $p->get_permalink()];
        if (count($out) >= 3) break;
    }
    return $out;
}

/** Seite des Menüs: [text, keyboard] */
function sp_tg_menu_page($page, $member, $first = '') {
    $back = [['text' => '‹ Zurück zum Menü', 'callback_data' => 'm:home']];
    $links = (array) get_option('sp_tg_links', []);
    $kanal = !empty($links['c_main']) ? [['text' => '📣 Kanal abonnieren', 'url' => $links['c_main']]] : [];
    $join  = !empty($links['g_direkt']) ? $links['g_direkt'] : '';
    if (!$member && in_array($page, ['lex', 'kb', 'themen'], true)) $page = 'community';

    switch ($page) {
    case 'aktionen':
        $kb = [];
        $kb[] = [['text' => '🛍 Zum Shop', 'url' => sp_tg_u('/alle-produkte/', 'aktionen')]];
        if ($kanal) $kb[] = $kanal;
        $kb[] = $back;
        return [sp_tg_aktionen_html(), $kb];

    case 'neu':
        $items = sp_tg_neu_items();
        $t = "<b>✨ Neu im Shop</b>\n\n";
        $kb = [];
        foreach ($items as $i) {
            $t .= "• <b>" . esc_html($i[0]) . "</b> · " . esc_html($i[1]) . "\n";
            $kb[] = [['text' => $i[0], 'url' => add_query_arg(['utm_source' => 'telegram', 'utm_medium' => 'bot', 'utm_campaign' => 'neu'], $i[2])]];
        }
        $t .= "\nWas gerade wieder da ist oder neu kommt, steht zuerst im Kanal.";
        if ($kanal) $kb[] = $kanal;
        $kb[] = $back;
        return [$t, $kb];

    case 'lex':
        $n = 0; foreach (sp_tg_faq_entries() as $e) if (($e['cat'] ?? 'peptide') === 'peptide' && trim((string) $e['text']) !== '') $n++;
        $t = "<b>📖 Peptid-Lexikon</b>\n\n"
           . "Zu <b>$n Peptiden</b> gibt es einen ausführlichen Eintrag: was es ist, wie es aufgebaut ist und woran geforscht wird.\n\n"
           . "<b>So geht's</b>\n"
           . "1. Schreib mir hier einfach den Namen, z. B. <i>Reta</i>, <i>GHK-Cu</i> oder <i>Was ist BPC?</i>\n"
           . "2. Ich schicke dir den Eintrag mit einem Knopf zum Produkt.\n\n"
           . "Das klappt auch im Thema ❓ FAQ der Gruppe, dann sehen es alle.";
        $kb = [];
        if ($u = sp_tg_topic_link('faq')) $kb[] = [['text' => '❓ Thema FAQ öffnen', 'url' => $u]];
        $kb[] = $back;
        return [$t, $kb];

    case 'kb':
        $t = "<b>🔬 Lagerung &amp; 📝 Material</b>\n\n"
           . "Beides liegt komplett zum Nachlesen in der Gruppe, oben in jedem Thema ist eine Übersicht angepinnt. Ein Tipp darauf springt direkt zur Antwort.\n\n"
           . "🔬 <b>Lagerung &amp; Haltbarkeit</b>: Pulver und gelöst, Kühlschrank, Reisen, Haltbarkeit\n"
           . "📝 <b>Material &amp; Zubehör</b>: Bac Water, Spritzen, Pen Nadeln, Pens\n\n"
           . "Du kannst mir auch direkt ein Stichwort schreiben, z. B. <i>Bac Water</i>.";
        $kb = [];
        $r = [];
        if ($u = sp_tg_topic_link('lagerung')) $r[] = ['text' => '🔬 Lagerung', 'url' => $u];
        if ($u = sp_tg_topic_link('material')) $r[] = ['text' => '📝 Material', 'url' => $u];
        if ($r) $kb[] = $r;
        $kb[] = $back;
        return [$t, $kb];

    case 'themen':
        $kb = [];
        if ($u = sp_tg_topic_link('start')) $kb[] = [['text' => '📌 Start & Regeln öffnen', 'url' => $u]];
        $kb[] = $back;
        return [sp_tg_guide_html(), $kb];

    case 'community':
        $t = "<b>💬 Die Peptrium Community</b>\n\n"
           . "In der Gruppe findest du alles, was über Aktionen und Neuigkeiten hinausgeht:\n\n"
           . "📖 Peptid-Lexikon mit ausführlichen Einträgen\n"
           . "🔬 Lagerung &amp; Haltbarkeit zum Nachlesen\n"
           . "📝 Material &amp; Zubehör erklärt\n"
           . "📈 Erfahrungen und Austausch mit anderen\n"
           . "🧪 Wunschliste: welche Peptide sollen dazukommen?\n\n"
           . "<b>So kommst du rein</b>\n"
           . "1. Tippe unten auf <b>Beitreten</b> und sende die Beitrittsanfrage.\n"
           . "2. Ich schicke dir hier die Regeln.\n"
           . "3. Ein Tipp auf <b>Regeln gelesen</b> und du bist drin.";
        $kb = [];
        if ($join) $kb[] = [['text' => '💬 Community beitreten', 'url' => $join]];
        $kb[] = $back;
        return [$t, $kb];

    case 'anleitung':
        if ($member) {
            $t = "<b>❓ So funktioniert's</b>\n\n"
               . "<b>📣 Kanal</b>: Neuheiten und Aktionen, nur lesen.\n"
               . "<b>💬 Gruppe</b>: Austausch in Themen. Oben in jedem Thema steht angepinnt, wofür es da ist.\n"
               . "<b>🤖 Ich, der Assistent</b>: Lexikon, Aktionen und Hilfe, privat und jederzeit.\n\n"
               . "<b>Kurz erklärt</b>\n"
               . "• Peptid-Name schreiben → Lexikon-Eintrag\n"
               . "• /menu → dieses Menü\n"
               . "• /aktionen → was gerade läuft\n"
               . "• /bestellung → wo deine Bestellung gerade ist\n"
               . "• /regeln → die Regeln der Gruppe\n"
               . "• /support → Hilfe zu deiner Bestellung\n\n"
               . "In der Gruppe findest du ältere Beiträge mit der Lupe 🔍 oben. Fragen zu deiner Bestellung bitte nur privat an @" . SP_TG_SUPPORT . ", nie öffentlich.";
        } else {
            $t = "<b>❓ So funktioniert's</b>\n\n"
               . "<b>📣 Kanal</b>: für alle. Neuheiten und Aktionen zuerst.\n"
               . "<b>💬 Community</b>: die Gruppe mit Lexikon, Lagerung, Material und Austausch.\n"
               . "<b>🤖 Ich, der Assistent</b>: Aktionen, Neuheiten und der Weg in die Community.\n\n"
               . "<b>Kurz erklärt</b>\n"
               . "• /menu → dieses Menü\n"
               . "• /aktionen → was gerade läuft\n"
               . "• /bestellung → wo deine Bestellung gerade ist\n"
               . "• /support → Hilfe zu deiner Bestellung";
        }
        return [$t, [$back]];

    case 'hilfe':
        $t = "<b>🙋 Hilfe</b>\n\n"
           . "Wo deine Bestellung gerade ist, prüfe ich dir sofort: Tipp auf <b>📦 Wo ist meine Bestellung?</b> oder schreib /bestellung.\n\n"
           . "Alle anderen Fragen beantwortet dir unser Team unter @" . SP_TG_SUPPORT . ". Schick gleich deine Bestellnummer mit.\n\n"
           . "🛡 Wir schreiben dich nie zuerst privat an und fragen nie per Telegram nach Zahlungen.";
        return [$t, [
            [['text' => '🙋 @' . SP_TG_SUPPORT . ' schreiben', 'url' => 'https://t.me/' . SP_TG_SUPPORT]],
            [['text' => '📦 Wo ist meine Bestellung?', 'callback_data' => 'o:start']],
            [['text' => '🚩 Verdächtige Nachricht melden', 'callback_data' => 'rp:s']],
            [['text' => 'Impressum', 'url' => 'https://peptrium.com/impressum/'], ['text' => 'Datenschutz', 'url' => 'https://peptrium.com/datenschutz/']],
            $back,
        ]];
    }

    // home
    $hi = $first !== '' ? 'Hi ' . esc_html($first) . ' 👋' : 'Hi 👋';
    if ($member) {
        $t = "$hi\n\nIch bin der <b>Peptrium Assistent</b>. Was möchtest du tun?\n\n<i>Tipp: Schreib mir einfach einen Peptid-Namen.</i>";
        $kb = [
            [['text' => '🎁 Aktionen', 'callback_data' => 'm:aktionen'], ['text' => '✨ Neu im Shop', 'callback_data' => 'm:neu']],
            [['text' => '📖 Peptid-Lexikon', 'callback_data' => 'm:lex'], ['text' => '🔬 Lagerung & Material', 'callback_data' => 'm:kb']],
            [['text' => '🧭 Themen der Gruppe', 'callback_data' => 'm:themen'], ['text' => '❓ So funktioniert\'s', 'callback_data' => 'm:anleitung']],
            [['text' => '📦 Wo ist meine Bestellung?', 'callback_data' => 'o:start']],
            [['text' => '🛍 Shop', 'url' => sp_tg_u('/', 'menu')], ['text' => '🙋 Hilfe', 'callback_data' => 'm:hilfe']],
        ];
    } else {
        $t = "$hi\n\nIch bin der <b>Peptrium Assistent</b>. Bei mir erfährst du, welche Aktionen laufen und was neu im Shop ist.\n\nAusführliches Wissen wie das Peptid-Lexikon gibt es in unserer <b>Community</b>.";
        $kb = [
            [['text' => '🎁 Aktionen', 'callback_data' => 'm:aktionen'], ['text' => '✨ Neu im Shop', 'callback_data' => 'm:neu']],
            [['text' => '💬 Community: was ist drin?', 'callback_data' => 'm:community']],
        ];
        $r = [];
        if ($kanal) $r[] = ['text' => '📣 Kanal', 'url' => $links['c_main']];
        $r[] = ['text' => '🛍 Shop', 'url' => sp_tg_u('/', 'menu')];
        $kb[] = $r;
        $kb[] = [['text' => '📦 Wo ist meine Bestellung?', 'callback_data' => 'o:start']];
        $kb[] = [['text' => '❓ So funktioniert\'s', 'callback_data' => 'm:anleitung'], ['text' => '🙋 Hilfe', 'callback_data' => 'm:hilfe']];
    }
    return [$t, $kb];
}

/** Menü senden oder (bei Klick) die bestehende Nachricht ersetzen. */
function sp_tg_menu_show($chat, $uid, $page, $first = '', $edit_id = 0) {
    list($t, $kb) = sp_tg_menu_page($page, sp_tg_is_member($uid), $first);
    $m = ['chat_id' => $chat, 'text' => $t, 'parse_mode' => 'HTML', 'link_preview_options' => ['is_disabled' => true], 'reply_markup' => ['inline_keyboard' => $kb]];
    if ($edit_id) {
        $m['message_id'] = $edit_id;
        $r = sp_tg_api('editMessageText', $m);
        if (!empty($r['ok']) || stripos((string) ($r['description'] ?? ''), 'not modified') !== false) return;
        unset($m['message_id']);
    }
    sp_tg_api('sendMessage', $m);
    $st = (array) get_option('sp_tg_menu_stats', []);
    $st[$page] = (int) ($st[$page] ?? 0) + 1;
    update_option('sp_tg_menu_stats', $st, false);
}

/** Ist der Nutzer Mitglied der Community-Gruppe? (10 min gecacht, Admins zählen mit) */
function sp_tg_is_member($uid) {
    if (!$uid) return false;
    $key = 'sp_tg_mem_' . $uid;
    $c = get_transient($key);
    if ($c !== false) return $c === 'y';
    $gid = sp_tg_group_id();
    if (!$gid) return false;
    $r = sp_tg_api('getChatMember', ['chat_id' => $gid, 'user_id' => (int) $uid]);
    if (empty($r['ok'])) return false; // Fehler nicht cachen
    $st = $r['result']['status'] ?? '';
    $yes = in_array($st, ['creator', 'administrator', 'member'], true) || ($st === 'restricted' && !empty($r['result']['is_member']));
    set_transient($key, $yes ? 'y' : 'n', 10 * MINUTE_IN_SECONDS);
    return $yes;
}

/** Antwort für Nicht-Mitglieder: nur Allgemeines, kein Lexikon-Text. */
function sp_tg_guest_reply($chat, $key = '') {
    $links = (array) get_option('sp_tg_links', []);
    $e = $key ? (sp_tg_faq_entries()[$key] ?? null) : null;
    $kb = [];
    if ($e && !empty($e['url']) && ($e['cat'] ?? 'peptide') === 'peptide') {
        $kb[] = [['text' => '🛍 ' . (!empty($e['btn']) ? $e['btn'] : $e['title']) . ' im Shop', 'url' => add_query_arg(['utm_source' => 'telegram', 'utm_medium' => 'bot', 'utm_campaign' => 'gast'], $e['url'])]];
    }
    if (!empty($links['g_direkt'])) $kb[] = [['text' => '💬 Community beitreten', 'url' => $links['g_direkt']]];
    if (!empty($links['c_main']))   $kb[] = [['text' => '📣 Kanal: Neuheiten & Aktionen', 'url' => $links['c_main']]];
    $kb[] = [['text' => '🧭 Menü', 'callback_data' => 'm:home']];
    $head = $e ? "Zu <b>" . esc_html($e['title']) . "</b> haben wir einen ausführlichen Eintrag in unserem Lexikon." : "Dazu kann ich dir hier leider nichts schicken.";
    sp_tg_api('sendMessage', ['chat_id' => $chat, 'parse_mode' => 'HTML', 'link_preview_options' => ['is_disabled' => true], 'reply_markup' => ['inline_keyboard' => $kb],
        'text' => $head . "\n\nDas Lexikon, die Themen zu Lagerung und Material und der Austausch sind nur in der <b>Peptrium Community</b>. Tritt bei, dann beantworte ich dir solche Fragen direkt.\n\nAllgemeines findest du im Shop und im Ratgeber: https://peptrium.com/ratgeber/\n\n<i>Alle Produkte ausschließlich für Laborforschungszwecke.</i>"]);
}

/* ---------- Moderation ---------- */

function sp_tg_is_admin($gid, $uid) {
    $key = 'sp_tg_admins_' . md5((string) $gid);
    $ids = get_transient($key);
    if (!is_array($ids)) {
        $r = sp_tg_api('getChatAdministrators', ['chat_id' => $gid]);
        $ids = [];
        foreach (($r['result'] ?? []) as $a) $ids[] = (int) $a['user']['id'];
        set_transient($key, $ids, 10 * MINUTE_IN_SECONDS);
    }
    return in_array((int) $uid, $ids, true);
}

/** Domains, die in der Gruppe erlaubt sind (eigene + Fachquellen). */
function sp_tg_allowed_domains() {
    return ['peptrium.com', 'pubmed.ncbi.nlm.nih.gov', 'ncbi.nlm.nih.gov', 'wikipedia.org', 'doi.org', 'sciencedirect.com', 'nature.com', 'nih.gov', 'clinicaltrials.gov'];
}

/** Zusätzliche Bann-Wörter (Namen anderer Shops), im Dashboard pflegbar. */
function sp_tg_ban_words() {
    $w = (string) get_option('sp_tg_ban_words', '');
    return array_values(array_filter(array_map('trim', preg_split('/[\r\n,]+/', mb_strtolower($w)))));
}

function sp_tg_extract_urls($msg) {
    $text = (string) ($msg['text'] ?? $msg['caption'] ?? '');
    $ents = $msg['entities'] ?? $msg['caption_entities'] ?? [];
    $urls = [];
    foreach ($ents as $e) {
        if ($e['type'] === 'text_link' && !empty($e['url'])) $urls[] = $e['url'];
        if ($e['type'] === 'url') $urls[] = mb_substr($text, $e['offset'], $e['length']); // UTF-16-Offsets: für ASCII-URLs ausreichend
    }
    if (preg_match_all('~(?:https?://|www\.|t\.me/|telegram\.me/)\S+~i', $text, $m)) $urls = array_merge($urls, $m[0]);
    return array_unique($urls);
}

function sp_tg_host($url) {
    if (!preg_match('~^[a-z]+://~i', $url)) $url = 'http://' . $url;
    return strtolower((string) parse_url($url, PHP_URL_HOST));
}

/** Prüft eine Nachricht. Rückgabe: ['ban'|'warn'|'delete'|'', Grund]. */
function sp_tg_check($msg, $is_new) {
    $text = (string) ($msg['text'] ?? $msg['caption'] ?? '');
    $lt = mb_strtolower($text);
    $urls = sp_tg_extract_urls($msg);

    // Fremde Telegram-/Messenger-Links, Shop-Namen → sofort Bann
    foreach ($urls as $u) {
        $h = sp_tg_host($u);
        if (preg_match('~(^|\.)(t\.me|telegram\.me|telegram\.dog|wa\.me|chat\.whatsapp\.com|signal\.me|discord\.gg|discord\.com)$~', $h)) {
            if (!preg_match('~t\.me/(' . preg_quote(SP_TG_SUPPORT, '~') . '|peptriumhilfebot|peptriumassistentbot)\b~i', $u) && !preg_match('~t\.me/c/~i', $u)) return ['ban', 'Fremder Telegram-/Messenger-Link'];
        }
        if (strpos($h, 'pept') !== false && !preg_match('~(^|\.)peptrium\.com$~', $h)) return ['ban', 'Link zu anderem Peptid-Shop'];
    }
    foreach (sp_tg_ban_words() as $w) {
        if ($w !== '' && mb_strpos($lt, $w) !== false) return ['ban', 'Anderer Shop genannt (' . $w . ')'];
    }
    if (preg_match('~(schreib|schreibt|meld|melde)\w*\s+(mir|mich)\s+(privat|per\s*dm|pn)|\bdm\s+(me|mir)\b|\bpn\s+an\s+mich\b|bei\s+mir\s+(günstiger|billiger)|ich\s+(verkaufe|verkauf)\b~u', $lt)) {
        return ['ban', 'Privater Verkauf / Abwerben'];
    }
    if (preg_match('~@\w*(shop|store|pept(?!rium))\w*~i', $text)) return ['ban', 'Fremder Shop-Account erwähnt'];
    if (function_exists('sp_tgs_check') && ($x = sp_tgs_check($msg))) return $x; // Tarn-Schreibweisen, Abwerbe-Muster, Telefonnummern (sp-tg-schutz.php)

    // Weiterleitungen aus fremden Kanälen
    if (!empty($msg['forward_origin']) && in_array($msg['forward_origin']['type'] ?? '', ['channel', 'chat'], true)) return ['warn', 'Weitergeleiteter Beitrag'];

    // Fremde Links
    foreach ($urls as $u) {
        $h = sp_tg_host($u);
        $ok = (bool) preg_match('~t\.me/(' . preg_quote(SP_TG_SUPPORT, '~') . '|peptriumhilfebot|peptriumassistentbot|c/)~i', $u); // eigene Telegram-Links

        foreach (sp_tg_allowed_domains() as $d) if ($h === $d || substr($h, -strlen('.' . $d)) === '.' . $d) $ok = true;
        if (!$ok) return ['warn', 'Fremder Link'];
    }

    // Dosierung/Anwendung: keine automatische Moderation (Entscheidung Shopbetreiber 2026-10-17)

    // Neue Mitglieder: 24 h ohne Medien
    if ($is_new && (isset($msg['photo']) || isset($msg['video']) || isset($msg['document']) || isset($msg['animation']) || isset($msg['sticker']))) return ['delete', 'Neues Mitglied: noch keine Medien'];
    return ['', ''];
}

function sp_tg_moderate($msg) {
    $gid = (int) $msg['chat']['id'];
    // Service-Nachrichten (beigetreten/verlassen) aufräumen
    if (!empty($msg['new_chat_members']) || !empty($msg['left_chat_member'])) {
        foreach ((array) ($msg['new_chat_members'] ?? []) as $nm) if (empty($nm['is_bot'])) sp_tg_hold($nm['id'], $nm);
        sp_tg_api('deleteMessage', ['chat_id' => $gid, 'message_id' => $msg['message_id']]);
        return;
    }
    // Admins, anonyme Admins (sender_chat = Gruppe), automatische Weiterleitungen aus dem Kanal
    if (!empty($msg['is_automatic_forward'])) return;
    if (!empty($msg['sender_chat']) && (int) $msg['sender_chat']['id'] === $gid) { sp_tg_maybe_faq($msg); return; } // anonymer Admin
    if (!empty($msg['sender_chat']) && (int) $msg['sender_chat']['id'] === sp_tg_channel_id()) return;
    $uid = (int) ($msg['from']['id'] ?? 0);
    if (!$uid || !empty($msg['from']['is_bot']) && $uid === (int) (get_option('sp_tg_bot')['id'] ?? 0)) return;
    $fbt = (int) (((array) get_option('sp_tg_topics', []))['feedback'] ?? 0);
    if ($fbt && (int) ($msg['message_thread_id'] ?? 0) === $fbt && empty($msg['sender_chat'])) {
        sp_tg_on_feedback($msg, trim(($msg['from']['first_name'] ?? '') . ' ' . ($msg['from']['last_name'] ?? '')) . (!empty($msg['from']['username']) ? ' @' . $msg['from']['username'] : ''));
        return;
    }
    $is_adm = sp_tg_is_admin($gid, $uid);
    if (function_exists('sp_tgo_group') && sp_tgo_group($msg, $is_adm)) return; // Bestellfragen → privat (sp-tg-bestellung.php)
    if ($is_adm) { sp_tg_maybe_faq($msg); return; }
    if ($why = sp_tg_impostor($msg['from'])) { sp_tg_api('deleteMessage', ['chat_id' => $gid, 'message_id' => $msg['message_id']]); sp_tg_ban_impostor($msg['from'], $why); return; }
    if (empty($msg['message_thread_id']) && empty($msg['edit_date'])) {
        $intro = (array) get_option('sp_tg_intro', []);
        if (isset($intro[$uid])) {
            unset($intro[$uid]);
            update_option('sp_tg_intro', $intro, false);
            sp_tg_api('setMessageReaction', ['chat_id' => $gid, 'message_id' => $msg['message_id'], 'reaction' => [['type' => 'emoji', 'emoji' => '❤']]]);
        }
    }
    if (!empty($msg['sender_chat'])) { // als fremder Kanal geschrieben
        sp_tg_api('deleteMessage', ['chat_id' => $gid, 'message_id' => $msg['message_id']]);
        sp_tg_api('banChatSenderChat', ['chat_id' => $gid, 'sender_chat_id' => $msg['sender_chat']['id']]);
        sp_tg_modlog('ban', $msg['sender_chat']['title'] ?? 'Kanal', 'Als Kanal geschrieben');
        return;
    }

    $name = trim(($msg['from']['first_name'] ?? '') . ' ' . ($msg['from']['last_name'] ?? '')) . (!empty($msg['from']['username']) ? ' @' . $msg['from']['username'] : '');
    $text = (string) ($msg['text'] ?? $msg['caption'] ?? '');
    $thread = (int) ($msg['message_thread_id'] ?? 0);
    $topics = (array) get_option('sp_tg_topics', []);

    // "Feedback ans Team": nur das Team sieht es
    if ($thread && !empty($topics['feedback']) && $thread === (int) $topics['feedback']) { sp_tg_on_feedback($msg, $name); return; }

    // In "Start & Regeln" und "News" schreiben nur Admins
    if ($thread && in_array($thread, sp_tg_readonly_threads(), true)) {
        sp_tg_api('deleteMessage', ['chat_id' => $gid, 'message_id' => $msg['message_id']]);
        if (function_exists('sp_tgs_hint')) sp_tgs_hint($gid, $uid, $thread, 'readonly');
        return;
    }

    // Noch nicht per Emoji bestätigt → Nachricht still entfernen (falls die Stummschaltung nicht griff)
    if (isset(sp_tg_pending()[$uid])) {
        sp_tg_api('deleteMessage', ['chat_id' => $gid, 'message_id' => $msg['message_id']]);
        return;
    }

    $joined = (array) get_option('sp_tg_joined', []);
    $is_new = isset($joined[$uid]) && $joined[$uid] > time() - DAY_IN_SECONDS;
    list($act, $why) = sp_tg_check($msg, $is_new);
    if ($act === '') { sp_tg_maybe_faq($msg); return; }

    sp_tg_api('deleteMessage', ['chat_id' => $gid, 'message_id' => $msg['message_id']]);
    if (function_exists('sp_tgs_enforce')) { sp_tgs_enforce($msg, $act, $why, $name, $text, $thread); return; } // Stufen + unsichtbare Hinweise (sp-tg-schutz.php)
    $mention = '<a href="tg://user?id=' . $uid . '">' . esc_html($msg['from']['first_name'] ?? 'Mitglied') . '</a>';
    $reply = ['chat_id' => $gid, 'parse_mode' => 'HTML'];
    if ($thread) $reply['message_thread_id'] = $thread;

    if ($act === 'delete') {
        // Link von neuem Mitglied ohne Verstoß zählt nicht als Verwarnung
        sp_tg_modlog('delete', $name, $why, $text);
        return;
    }
    if ($act === 'warn') {
        $warns = (array) get_option('sp_tg_warns', []);
        $n = (int) ($warns[$uid] ?? 0) + 1;
        $warns[$uid] = $n;
        update_option('sp_tg_warns', $warns, false);
        if ($n >= 3) { $act = 'ban'; $why .= ' (3. Verwarnung)'; }
        else {
            $hint = (function_exists('sp_tgs_warn_hint') && sp_tgs_warn_hint($why) !== '') ? sp_tgs_warn_hint($why) : ($why === 'Dosierung/Anwendung'
                ? 'Zu Dosierung oder Anwendung am Menschen geben wir keine Auskunft – unsere Produkte sind ausschließlich für Laborforschungszwecke.'
                : ($why === 'Fremder Link' ? 'Fremde Links sind hier nicht erlaubt.' : 'Weitergeleitete Beiträge anderer Kanäle sind hier nicht erlaubt.'));
            $r = sp_tg_api('sendMessage', $reply + ['text' => "⚠️ $mention, deine Nachricht wurde entfernt. $hint\nVerwarnung $n/3."]);
            if (!empty($r['ok'])) wp_schedule_single_event(time() + 90, 'sp_tg_delete_later', [$gid, (int) $r['result']['message_id']]);
            sp_tg_modlog('warn', $name, $why . " ($n/3)", $text);
            return;
        }
    }
    // Bann (inkl. aller Nachrichten dieses Mitglieds)
    sp_tg_api('banChatMember', ['chat_id' => $gid, 'user_id' => $uid, 'revoke_messages' => true]);
    $r = sp_tg_api('sendMessage', $reply + ['text' => "🚫 Ein Mitglied wurde gesperrt: $why. Werbung für andere Shops ist hier nicht erlaubt."]);
    if (!empty($r['ok'])) wp_schedule_single_event(time() + 90, 'sp_tg_delete_later', [$gid, (int) $r['result']['message_id']]);
    sp_tg_modlog('ban', $name, $why, $text);
}

/** Feedback: speichern (Dashboard), an alle Admins privat kopieren, in der Gruppe löschen, kurz bestätigen. */
function sp_tg_on_feedback($msg, $name) {
    $gid = (int) $msg['chat']['id'];
    $uid = (int) ($msg['from']['id'] ?? 0);
    $text = (string) ($msg['text'] ?? $msg['caption'] ?? '');
    $fb = (array) get_option('sp_tg_feedback', []);
    array_unshift($fb, ['t' => time(), 'u' => $name, 'uid' => $uid, 'txt' => mb_substr($text, 0, 2000), 'media' => empty($msg['text'])]);
    $fb = array_filter($fb, function ($f) { return $f['t'] > time() - 90 * DAY_IN_SECONDS; });
    update_option('sp_tg_feedback', array_slice(array_values($fb), 0, 300), false);
    $sent = 0;
    $admins = sp_tg_api('getChatAdministrators', ['chat_id' => $gid]);
    foreach ((array) ($admins['result'] ?? []) as $a) {
        if (!empty($a['user']['is_bot'])) continue;
        $aid = (int) $a['user']['id'];
        $h = sp_tg_api('sendMessage', ['chat_id' => $aid, 'parse_mode' => 'HTML', 'text' => '💡 <b>Feedback aus der Community</b> von <a href="tg://user?id=' . $uid . '">' . esc_html($name) . '</a>:']);
        if (!empty($h['ok'])) { sp_tg_api('copyMessage', ['chat_id' => $aid, 'from_chat_id' => $gid, 'message_id' => $msg['message_id']]); $sent++; }
    }
    sp_tg_api('deleteMessage', ['chat_id' => $gid, 'message_id' => $msg['message_id']]);
    $thx = '✅ Danke, ' . esc_html($msg['from']['first_name'] ?? '') . '! Dein Feedback ist beim Team angekommen. Nur du siehst diese Nachricht.';
    if (function_exists('sp_tgs_eph')) sp_tgs_eph($gid, $uid, $thx, (int) $msg['message_thread_id'], null, 20);
    else {
        $r = sp_tg_api('sendMessage', ['chat_id' => $gid, 'message_thread_id' => (int) $msg['message_thread_id'], 'parse_mode' => 'HTML', 'text' => $thx]);
        if (!empty($r['ok'])) wp_schedule_single_event(time() + 20, 'sp_tg_delete_later', [$gid, (int) $r['result']['message_id']]);
    }
    sp_tg_log(['ev' => 'feedback', 'dm' => $sent]);
}

add_action('sp_tg_delete_later', function ($chat, $mid) {
    sp_tg_api('deleteMessage', ['chat_id' => (int) $chat, 'message_id' => (int) $mid]);
}, 10, 2);

/* ---------- FAQ: Peptid-Name eingeben → Bot antwortet mit der Erklärung ---------- */

/** Einträge: key => [title, aliases[], text (Telegram-HTML), url] */
function sp_tg_faq_entries() { return (array) get_option('sp_tg_faq', []); }

function sp_tg_norm($s) {
    $s = mb_strtolower((string) $s);
    $s = strtr($s, ['ä' => 'ae', 'ö' => 'oe', 'ü' => 'ue', 'ß' => 'ss']);
    return preg_replace('/[^a-z0-9]+/', '', $s);
}

/** Findet den passenden Eintrag (exakter Name/Stichwort zuerst, sonst das längste enthaltene). */
function sp_tg_faq_find($text, $exact = false) {
    $text = preg_replace('~^/(peptid|faq|info)(@\w+)?\s*~i', '', trim((string) $text));
    if ($exact) { // nur wenn die Nachricht praktisch NUR der Name ist ("GHK-Cu", "Was ist Reta?")
        $text = preg_replace('~^(was\s+(ist|sind)(\s+(das|der|die|eigentlich))?|info(s)?\s+(zu|über)|erklär(e|ung)?\s+(mir\s+)?)\s*~iu', '', $text);
        $text = trim($text, " \t\n?!.:");
        if (mb_strlen($text) > 40) return '';
    }
    $n = sp_tg_norm($text);
    if ($n === '' || mb_strlen($text) > 120) return '';
    $best = ''; $bestLen = 0;
    foreach (sp_tg_faq_entries() as $key => $e) {
        if (trim((string) ($e['text'] ?? '')) === '') continue;
        foreach (array_merge([$e['title']], (array) ($e['aliases'] ?? [])) as $a) {
            $an = sp_tg_norm($a);
            if ($an === '') continue;
            if ($an === $n) return $key;
            if ($exact) continue;
            if (strlen($an) >= 3 && strpos($n, $an) !== false && strlen($an) > $bestLen) { $best = $key; $bestLen = strlen($an); }
        }
    }
    return $best;
}

function sp_tg_faq_titles() {
    $t = [];
    foreach (sp_tg_faq_entries() as $e) if (trim((string) ($e['text'] ?? '')) !== '' && ($e['cat'] ?? 'peptide') === 'peptide') $t[] = $e['title'];
    natcasesort($t);
    return array_values($t);
}

function sp_tg_faq_nomatch_html() {
    $t = sp_tg_faq_titles();
    return "🔎 Dazu habe ich leider keinen Eintrag.\n\n" . ($t ? "Schreib einfach einen Peptid-Namen, z. B. <b>" . esc_html(implode('</b>, <b>', array_slice($t, 0, 6))) . "</b>.\n\nLagerung und Material findest du komplett in den Themen 🔬 Lagerung &amp; Haltbarkeit und 📝 Material &amp; Zubehör." : 'Die Einträge folgen in Kürze.');
}

/** Sendet einen Eintrag (Texte > 4000 Zeichen werden an Absätzen geteilt). */
function sp_tg_faq_send($chat, $key, $thread = 0, $reply_to = 0) {
    $e = sp_tg_faq_entries()[$key] ?? null;
    if (!$e) return;
    $parts = []; $cur = '';
    foreach (preg_split("/\n{2,}/", trim($e['text'])) as $p) {
        if ($cur !== '' && mb_strlen($cur . "\n\n" . $p) > 3900) { $parts[] = $cur; $cur = $p; }
        else $cur = $cur === '' ? $p : $cur . "\n\n" . $p;
    }
    if ($cur !== '') $parts[] = $cur;
    foreach ($parts as $i => $p) {
        $m = ['chat_id' => $chat, 'text' => $p, 'parse_mode' => 'HTML', 'link_preview_options' => ['is_disabled' => true]];
        if ($thread) $m['message_thread_id'] = $thread;
        if ($reply_to && $i === 0) $m['reply_parameters'] = ['message_id' => $reply_to, 'allow_sending_without_reply' => true];
        if ($i === count($parts) - 1 && !empty($e['url'])) {
            $m['reply_markup'] = ['inline_keyboard' => [[['text' => '🛍 ' . (!empty($e['btn']) ? $e['btn'] : $e['title']) . ' im Shop', 'url' => add_query_arg(['utm_source' => 'telegram', 'utm_medium' => 'faq', 'utm_campaign' => sanitize_title($e['title'])], $e['url'])]]]];
        }
        $r = sp_tg_api('sendMessage', $m);
        if (empty($r['ok']) && stripos((string) ($r['description'] ?? ''), 'parse') !== false) { // HTML-Fehler → als reiner Text
            $m['text'] = wp_strip_all_tags($p);
            unset($m['parse_mode']);
            sp_tg_api('sendMessage', $m);
        }
    }
    $st = (array) get_option('sp_tg_faq_stats', []);
    $st[$key] = (int) ($st[$key] ?? 0) + 1;
    update_option('sp_tg_faq_stats', $st, false);
}

/** In der Gruppe: im Thema FAQ auf jeden Namen/jedes Stichwort antworten, in allen anderen Themen nur,
    wenn die Nachricht praktisch nur aus dem Namen besteht ("GHK-Cu", "Was ist Reta?"). */
function sp_tg_maybe_faq($msg) {
    $topics = (array) get_option('sp_tg_topics', []);
    $thread = (int) ($msg['message_thread_id'] ?? 0);
    if (empty($msg['text']) || !empty($msg['edit_date']) || strpos($msg['text'], '/') === 0 && stripos($msg['text'], '/peptid') !== 0) return;
    $in_faq = !empty($topics['faq']) && $thread === (int) $topics['faq'];
    if (!$in_faq) return; // automatische Erklärungen nur im Thema FAQ
    $key = sp_tg_faq_find($msg['text']);
    if ($key) { sp_tg_faq_send((int) $msg['chat']['id'], $key, $thread, (int) $msg['message_id']); return; }
    if (function_exists('sp_tgs_eph') && !empty($msg['from']['id']) && empty($msg['sender_chat'])) { sp_tgs_eph((int) $msg['chat']['id'], (int) $msg['from']['id'], sp_tg_faq_nomatch_html(), $thread, null, 120); return; }
    sp_tg_api('sendMessage', ['chat_id' => (int) $msg['chat']['id'], 'message_thread_id' => $thread, 'parse_mode' => 'HTML', 'text' => sp_tg_faq_nomatch_html(),
        'reply_parameters' => ['message_id' => (int) $msg['message_id'], 'allow_sending_without_reply' => true]]);
}

function sp_tg_faq_intro_html() {
    return "<b>❓ So funktioniert das FAQ</b>\n\n"
        . "Schreib einfach den <b>Namen eines Peptids</b> als Nachricht – z. B. <i>GHK-Cu</i>, <i>Reta</i> oder <i>Was ist Semax?</i>. Der Bot antwortet automatisch mit der Erklärung.\n\n"
        . "Das klappt nur hier im Thema FAQ – in den anderen Themen bleibt der Bot still.\n\n"
        . "Alles zu <b>Lagerung &amp; Haltbarkeit</b> und <b>Material &amp; Zubehör</b> findest du komplett zum Nachlesen in den gleichnamigen Themen – oben angepinnt ist jeweils eine Übersicht.\n\n"
        . "Kennt der Bot einen Namen nicht, sagt er Bescheid – schreib dann gern ins Thema 🧪 Wunschliste.\n\n"
        . "<i>Der Bot ist keine KI – die Antworten sind feste, von uns geprüfte Texte. Alle Produkte ausschließlich für Laborforschungszwecke.</i>";
}

/** Thema FAQ anlegen (oder das alte "Peptid-Wissen" umbenennen) und den angepinnten Hinweis aktualisieren. */
function sp_tg_faq_repost() {
    $posted = (array) get_option('sp_tg_posted', []);
    if (!empty($posted['faq'])) {
        sp_tg_api('deleteMessage', ['chat_id' => sp_tg_group_id(), 'message_id' => (int) $posted['faq']]);
        unset($posted['faq']);
        update_option('sp_tg_posted', $posted, false);
    }
    return sp_tg_faq_setup();
}

function sp_tg_faq_setup() {
    $gid = sp_tg_group_id();
    if (!$gid) return 'keine Gruppe';
    $topics = (array) get_option('sp_tg_topics', []);
    $posted = (array) get_option('sp_tg_posted', []);
    $icon = '5377316857231450742'; // ❓
    if (empty($topics['faq'])) {
        if (!empty($topics['wissen'])) {
            $r = sp_tg_api('editForumTopic', ['chat_id' => $gid, 'message_thread_id' => $topics['wissen'], 'name' => 'FAQ', 'icon_custom_emoji_id' => $icon]);
            $topics['faq'] = $topics['wissen'];
            unset($topics['wissen']);
            if (!empty($posted['wissen'])) { $posted['faq'] = $posted['wissen']; unset($posted['wissen']); }
        } else {
            $r = sp_tg_api('createForumTopic', ['chat_id' => $gid, 'name' => 'FAQ', 'icon_custom_emoji_id' => $icon]);
            if (!empty($r['ok'])) $topics['faq'] = (int) $r['result']['message_thread_id'];
        }
        update_option('sp_tg_topics', $topics, false);
    }
    if (empty($topics['faq'])) return 'Thema fehlt';
    if (!empty($posted['faq'])) {
        $r = sp_tg_api('editMessageText', ['chat_id' => $gid, 'message_id' => $posted['faq'], 'text' => sp_tg_faq_intro_html(), 'parse_mode' => 'HTML', 'link_preview_options' => ['is_disabled' => true]]);
        if (empty($r['ok']) && stripos((string) ($r['description'] ?? ''), 'not modified') === false) unset($posted['faq']);
    }
    if (empty($posted['faq'])) {
        $r = sp_tg_api('sendMessage', ['chat_id' => $gid, 'message_thread_id' => $topics['faq'], 'text' => sp_tg_faq_intro_html(), 'parse_mode' => 'HTML', 'link_preview_options' => ['is_disabled' => true]]);
        if (!empty($r['ok'])) {
            $posted['faq'] = $r['result']['message_id'];
            sp_tg_api('pinChatMessage', ['chat_id' => $gid, 'message_id' => $posted['faq'], 'disable_notification' => true]);
        }
    }
    update_option('sp_tg_posted', $posted, false);
    return 'ok';
}

function sp_tg_faq_kses($html) {
    $html = str_replace(["\r\n", "\r"], "\n", (string) $html);
    return wp_kses($html, ['b' => [], 'strong' => [], 'i' => [], 'em' => [], 'u' => [], 's' => [], 'code' => [], 'pre' => [], 'blockquote' => [], 'tg-spoiler' => [], 'a' => ['href' => true]]);
}

/* ---------- Wissens-Themen: Lagerung & Material komplett zum Nachlesen ---------- */

/** Themen, in denen nur Admins/der Bot schreiben (Mitglieder-Nachrichten werden gelöscht). */
function sp_tg_readonly_threads() {
    $t = (array) get_option('sp_tg_topics', []);
    $ids = [];
    foreach (['start', 'news', 'lagerung', 'material'] as $k) if (!empty($t[$k])) $ids[] = (int) $t[$k];
    return $ids;
}

function sp_tg_kb_defs() {
    return [
        'lagerung' => ['name' => 'Lagerung & Haltbarkeit', 'icon' => '5377580546748588396', 'emoji' => '🔬'],
        'material' => ['name' => 'Material & Zubehör', 'icon' => '5373251851074415873', 'emoji' => '📝'],
    ];
}

/**
 * Postet alle FAQ-Einträge einer Kategorie (lagerung/material) als Nachrichten in ihr eigenes Thema,
 * darunter ein angepinntes Inhaltsverzeichnis mit Links auf jede Antwort. Erneuter Aufruf löscht die alten
 * Nachrichten und postet neu (für Textänderungen). Telegram-Limit ~20 Nachrichten/Minute pro Gruppe → Pausen.
 */
function sp_tg_kb_post($cat) {
    $defs = sp_tg_kb_defs();
    if (empty($defs[$cat])) return ['unbekannte Kategorie'];
    $gid = sp_tg_group_id();
    if (!$gid) return ['keine Gruppe'];
    $out = [];
    $topics = (array) get_option('sp_tg_topics', []);
    $posted = (array) get_option('sp_tg_posted', []);
    $d = $defs[$cat];
    if (empty($topics[$cat])) {
        $r = sp_tg_api('createForumTopic', ['chat_id' => $gid, 'name' => $d['name'], 'icon_custom_emoji_id' => $d['icon']]);
        if (empty($r['ok'])) return ['Thema: ' . ($r['description'] ?? '?')];
        $topics[$cat] = (int) $r['result']['message_thread_id'];
        update_option('sp_tg_topics', $topics, false);
        $out[] = 'Thema angelegt';
    } else {
        $r = sp_tg_api('editForumTopic', ['chat_id' => $gid, 'message_thread_id' => $topics[$cat], 'name' => $d['name'], 'icon_custom_emoji_id' => $d['icon']]);
        $out[] = 'Thema: ' . (!empty($r['ok']) ? 'umbenannt' : ($r['description'] ?? '?'));
    }
    $thread = (int) $topics[$cat];
    // alte Nachrichten (früherer Einführungs-Post + frühere Einträge) entfernen
    $kb = (array) get_option('sp_tg_kb', []);
    $old = array_values((array) ($kb[$cat] ?? []));
    if (!empty($posted[$cat])) { $old[] = (int) $posted[$cat]; unset($posted[$cat]); update_option('sp_tg_posted', $posted, false); }
    foreach ($old as $mid) sp_tg_api('deleteMessage', ['chat_id' => $gid, 'message_id' => (int) $mid]);
    $kb[$cat] = [];
    $entries = array_filter(sp_tg_faq_entries(), function ($e) use ($cat) { return ($e['cat'] ?? '') === $cat && trim((string) $e['text']) !== ''; });
    $toc = [];
    foreach ($entries as $key => $e) {
        sleep(3);
        $m = ['chat_id' => $gid, 'message_thread_id' => $thread, 'text' => $e['text'], 'parse_mode' => 'HTML', 'link_preview_options' => ['is_disabled' => true], 'disable_notification' => true];
        if (!empty($e['url'])) $m['reply_markup'] = ['inline_keyboard' => [[['text' => '🛍 ' . (!empty($e['btn']) ? $e['btn'] : $e['title']) . ' im Shop', 'url' => add_query_arg(['utm_source' => 'telegram', 'utm_medium' => 'faq', 'utm_campaign' => sanitize_title($e['title'])], $e['url'])]]]];
        $r = sp_tg_api('sendMessage', $m);
        if (empty($r['ok']) && stripos((string) ($r['description'] ?? ''), 'retry after') !== false) { sleep(45); $r = sp_tg_api('sendMessage', $m); }
        if (!empty($r['ok'])) { $kb[$cat][$key] = (int) $r['result']['message_id']; $toc[] = [$e['title'], (int) $r['result']['message_id']]; }
        else $out[] = $key . ': ' . ($r['description'] ?? '?');
    }
    // Inhaltsverzeichnis (unten, angepinnt)
    $base = 'https://t.me/c/' . substr((string) $gid, 4) . '/';
    $txt = "<b>{$d['emoji']} " . esc_html($d['name']) . " – Übersicht</b>\n\nTippe auf eine Frage, um direkt zur Antwort zu springen:\n\n";
    foreach ($toc as $t) $txt .= '• <a href="' . esc_url($base . $t[1]) . '">' . esc_html($t[0]) . "</a>\n";
    $txt .= "\nFragen dazu? Schreib gern in den 💬 Allgemeinen Chat.\n\n<i>Alle Angaben zu Forschungszwecken.</i>";
    sleep(3);
    $r = sp_tg_api('sendMessage', ['chat_id' => $gid, 'message_thread_id' => $thread, 'text' => $txt, 'parse_mode' => 'HTML', 'link_preview_options' => ['is_disabled' => true], 'disable_notification' => true]);
    if (!empty($r['ok'])) {
        $kb[$cat]['_index'] = (int) $r['result']['message_id'];
        sp_tg_api('pinChatMessage', ['chat_id' => $gid, 'message_id' => $kb[$cat]['_index'], 'disable_notification' => true]);
    }
    update_option('sp_tg_kb', $kb, false);
    $out[] = count($toc) . ' Einträge gepostet, Übersicht ' . (!empty($r['ok']) ? 'angepinnt' : ($r['description'] ?? '?'));
    return $out;
}

/* ---------- Admin ---------- */
add_action('admin_menu', function () {
    add_submenu_page('peptrium-dashboard', 'Telegram', 'Telegram', 'manage_options', 'sp-telegram', 'sp_tg_render_admin');
}, 30);

function sp_tg_set_webhook() {
    $secret = wp_generate_password(40, false);
    update_option('sp_tg_secret', $secret, false);
    return sp_tg_api('setWebhook', [
        'url'             => rest_url('sp-tg/v1/hook'),
        'secret_token'    => $secret,
        'allowed_updates' => ['message', 'edited_message', 'channel_post', 'my_chat_member', 'chat_member', 'chat_join_request', 'callback_query', 'message_reaction'],
        'drop_pending_updates' => true,
    ]);
}

function sp_tg_render_admin() {
    if (!current_user_can('manage_options')) return;
    $note = '';
    if (!empty($_POST['sp_tg_save']) && check_admin_referer('sp_tg')) {
        $tok = trim(wp_unslash($_POST['sp_tg_token'] ?? ''));
        if ($tok !== '' && !preg_match('/^\d{6,12}:[A-Za-z0-9_-]{30,}$/', $tok)) {
            $note = '<div class="notice notice-error"><p>Das sieht nicht wie ein Bot-Token aus (Format 123456789:ABC…).</p></div>';
        } elseif ($tok !== '') {
            update_option('sp_tg_token', $tok, false);
            $me = sp_tg_api('getMe');
            if (!empty($me['ok'])) {
                update_option('sp_tg_bot', ['id' => $me['result']['id'], 'username' => $me['result']['username'], 'name' => $me['result']['first_name']], false);
                $wh = sp_tg_set_webhook();
                $note = !empty($wh['ok'])
                    ? '<div class="notice notice-success"><p>Bot @' . esc_html($me['result']['username']) . ' verbunden ✓</p></div>'
                    : '<div class="notice notice-error"><p>Webhook-Fehler: ' . esc_html($wh['description'] ?? '?') . '</p></div>';
            } else {
                delete_option('sp_tg_token');
                $note = '<div class="notice notice-error"><p>Token ungültig: ' . esc_html($me['description'] ?? '?') . '</p></div>';
            }
        }
        if (isset($_POST['sp_tg_ban_words'])) update_option('sp_tg_ban_words', sanitize_textarea_field(wp_unslash($_POST['sp_tg_ban_words'])), false);
    }
    if (!empty($_POST['sp_tg_unwarn']) && check_admin_referer('sp_tg')) {
        delete_option('sp_tg_warns');
        $note = '<div class="notice notice-success"><p>Alle Verwarnungen zurückgesetzt.</p></div>';
    }
    if (!empty($_POST['sp_tg_faq_save']) && check_admin_referer('sp_tg_faq')) {
        $faq = sp_tg_faq_entries();
        $title = sanitize_text_field(wp_unslash($_POST['faq_title'] ?? ''));
        $key = sanitize_key(wp_unslash($_POST['faq_key'] ?? '')) ?: sanitize_title($title);
        if (!empty($_POST['faq_delete'])) { unset($faq[$key]); }
        elseif ($title !== '') {
            $faq[$key] = [
                'title'   => $title,
                'aliases' => array_values(array_filter(array_map('trim', explode(',', sanitize_text_field(wp_unslash($_POST['faq_aliases'] ?? '')))))),
                'url'     => esc_url_raw(wp_unslash($_POST['faq_url'] ?? '')),
                'text'    => sp_tg_faq_kses(wp_unslash($_POST['faq_text'] ?? '')),
            ];
        }
        update_option('sp_tg_faq', $faq, false);
        $res = sp_tg_faq_setup();
        $note = '<div class="notice notice-success"><p>FAQ gespeichert ✓' . ($res !== 'ok' ? ' (Telegram: ' . esc_html($res) . ')' : '') . '</p></div>';
    }
    $bot = get_option('sp_tg_bot');
    $chats = (array) get_option('sp_tg_chats', []);
    $links = (array) get_option('sp_tg_links', []);
    $stats = (array) get_option('sp_tg_joinstats', []);
    echo '<div class="wrap"><h1>Telegram</h1>' . $note;
    echo '<form method="post">';
    wp_nonce_field('sp_tg');
    echo '<table class="form-table"><tr><th>Bot-Token</th><td><input type="password" name="sp_tg_token" class="regular-text" autocomplete="off" placeholder="' . (sp_tg_token() ? 'gespeichert – nur zum Ändern neu eingeben' : '123456789:ABC…') . '">'
        . '<p class="description">Von @BotFather. Wird nur hier gespeichert und nie angezeigt.</p></td></tr>'
        . '<tr><th>Andere Shops (Bann-Wörter)</th><td><textarea name="sp_tg_ban_words" rows="4" class="large-text" placeholder="ein Name oder eine Domain pro Zeile">' . esc_textarea((string) get_option('sp_tg_ban_words', '')) . '</textarea>'
        . '<p class="description">Wer einen dieser Begriffe in der Gruppe schreibt, wird sofort gesperrt. Fremde Telegram-Links und Domains mit „pept“ (außer peptrium.com) werden immer gesperrt.</p></td></tr></table>';
    echo '<p><button class="button button-primary" name="sp_tg_save" value="1">Speichern</button> <button class="button" name="sp_tg_unwarn" value="1" onclick="return confirm(\'Alle Verwarnungen zurücksetzen?\')">Verwarnungen zurücksetzen</button></p></form>';

    echo '<h2>Status</h2><ul>';
    echo '<li>Bot: ' . ($bot ? '@' . esc_html($bot['username']) . ' ✓' : '— noch nicht verbunden') . '</li>';
    if (sp_tg_token()) {
        $wi = sp_tg_api('getWebhookInfo');
        $r = $wi['result'] ?? [];
        echo '<li>Webhook: ' . (!empty($r['url']) ? 'aktiv' : 'fehlt') . (!empty($r['last_error_message']) ? ' – letzter Fehler: ' . esc_html($r['last_error_message']) : '') . '</li>';
    }
    foreach ($chats as $id => $c) {
        echo '<li>' . esc_html($c['type'] === 'channel' ? 'Kanal' : 'Gruppe') . ': <b>' . esc_html($c['title']) . '</b>' . ($c['admin'] ? ' · Bot ist Admin ✓' : ' · Bot ist KEIN Admin') . '</li>';
    }
    echo '</ul>';
    if ($links) {
        $names = ['g_website' => 'Website', 'g_tiktok' => 'TikTok', 'g_mail' => 'E-Mails', 'g_paket' => 'Paketkarte', 'g_direkt' => 'Direkt', 'c_main' => 'Kanal'];
        echo '<h2>Einladungslinks</h2><table class="widefat striped" style="max-width:760px"><thead><tr><th>Quelle</th><th>Link</th><th>Beigetreten</th></tr></thead><tbody>';
        foreach ($names as $k => $n) {
            if (empty($links[$k])) continue;
            echo '<tr><td>' . esc_html($n) . '</td><td><code>' . esc_html($links[$k]) . '</code></td><td>' . ($k === 'c_main' ? '–' : (int) ($stats[$n] ?? 0)) . '</td></tr>';
        }
        echo '</tbody></table><p class="description">Gruppen-Links funktionieren nur per Beitrittsanfrage: der Bot schickt die Regeln privat, nach „Regeln gelesen“ ist man drin.</p>';
    }
    // FAQ-Einträge
    $faq = sp_tg_faq_entries();
    $fst = (array) get_option('sp_tg_faq_stats', []);
    $edit = isset($_GET['faq']) ? sanitize_key($_GET['faq']) : '';
    $e = $faq[$edit] ?? ['title' => '', 'aliases' => [], 'url' => '', 'text' => ''];
    echo '<h2 id="faq">FAQ-Einträge (Thema „FAQ“ + Privatchat)</h2>';
    if ($faq) {
        uasort($faq, function ($a, $b) { return strnatcasecmp($a['title'], $b['title']); });
        echo '<table class="widefat striped" style="max-width:960px"><thead><tr><th>Peptid</th><th>Stichwörter</th><th>Text</th><th>Abrufe</th><th></th></tr></thead><tbody>';
        foreach ($faq as $k => $x) echo '<tr><td><b>' . esc_html($x['title']) . '</b></td><td>' . esc_html(implode(', ', $x['aliases'])) . '</td><td>' . (trim($x['text']) !== '' ? mb_strlen(wp_strip_all_tags($x['text'])) . ' Zeichen' : '<em>leer – wird nicht angezeigt</em>') . '</td><td>' . (int) ($fst[$k] ?? 0) . '</td><td><a href="' . esc_url(admin_url('admin.php?page=sp-telegram&faq=' . $k . '#faq')) . '">Bearbeiten</a></td></tr>';
        echo '</tbody></table>';
    }
    echo '<form method="post" style="max-width:960px;margin-top:14px">';
    wp_nonce_field('sp_tg_faq');
    echo '<input type="hidden" name="faq_key" value="' . esc_attr($edit) . '">';
    echo '<h3>' . ($edit ? 'Eintrag bearbeiten: ' . esc_html($e['title']) : 'Neuer Eintrag') . '</h3><table class="form-table">'
        . '<tr><th>Peptid-Name</th><td><input name="faq_title" class="regular-text" value="' . esc_attr($e['title']) . '" placeholder="GHK-Cu"></td></tr>'
        . '<tr><th>Weitere Stichwörter</th><td><input name="faq_aliases" class="large-text" value="' . esc_attr(implode(', ', $e['aliases'])) . '" placeholder="ghk, kupferpeptid"><p class="description">Komma-getrennt. Groß/Klein, Leerzeichen und Bindestriche egal.</p></td></tr>'
        . '<tr><th>Shop-Link (optional)</th><td><input name="faq_url" class="large-text" value="' . esc_attr($e['url']) . '" placeholder="https://peptrium.com/produkt/ghk-cu/"></td></tr>'
        . '<tr><th>Erklärung</th><td><textarea name="faq_text" rows="14" class="large-text code">' . esc_textarea($e['text']) . '</textarea><p class="description">Erlaubt: &lt;b&gt;fett&lt;/b&gt;, &lt;i&gt;kursiv&lt;/i&gt;, &lt;u&gt;, &lt;a href="…"&gt;Link&lt;/a&gt;, Emojis. Leerzeile = neuer Absatz. Keine Dosierungsangaben.</p></td></tr></table>'
        . '<p><button class="button button-primary" name="sp_tg_faq_save" value="1">Speichern</button>'
        . ($edit ? ' <button class="button" name="faq_delete" value="1" onclick="return confirm(\'Eintrag löschen?\')">Löschen</button> <a class="button-link" href="' . esc_url(admin_url('admin.php?page=sp-telegram#faq')) . '">Neu anlegen</a>' : '') . '</p></form>';

    $mod = (array) get_option('sp_tg_modlog', []);
    $fb = (array) get_option('sp_tg_feedback', []);
    echo '<h2>Feedback aus der Community</h2>';
    if (!$fb) echo '<p>Noch kein Feedback.</p>';
    else {
        echo '<table class="widefat striped" style="max-width:900px"><thead><tr><th>Zeit</th><th>Von</th><th>Nachricht</th></tr></thead><tbody>';
        foreach (array_slice($fb, 0, 100) as $f) echo '<tr><td>' . esc_html(wp_date('d.m.Y H:i', $f['t'])) . '</td><td>' . esc_html($f['u']) . '</td><td>' . nl2br(esc_html($f['txt'] !== '' ? $f['txt'] : '(Bild/Datei – siehe Telegram)')) . '</td></tr>';
        echo '</tbody></table>';
    }
    echo '<h2>Moderation (letzte 100)</h2>';
    if (!$mod) echo '<p>Noch nichts.</p>';
    else {
        echo '<table class="widefat striped" style="max-width:960px"><thead><tr><th>Zeit</th><th>Aktion</th><th>Mitglied</th><th>Grund</th><th>Text</th></tr></thead><tbody>';
        foreach ($mod as $m) echo '<tr><td>' . esc_html(wp_date('d.m. H:i', $m['t'])) . '</td><td>' . esc_html(['ban' => '🚫 Bann', 'warn' => '⚠️ Verwarnung', 'delete' => '🗑 gelöscht'][$m['a']] ?? $m['a']) . '</td><td>' . esc_html($m['u']) . '</td><td>' . esc_html($m['why']) . '</td><td>' . esc_html($m['txt']) . '</td></tr>';
        echo '</tbody></table><p class="description">Zu Unrecht gesperrt? In Telegram: Gruppe → Mitglieder → Entfernte Nutzer → entsperren.</p>';
    }
    echo '</div>';
}

/* ---------- Datenschutzerklärung (Seite 410): Abschnitt Telegram ---------- */
function sp_tg_privacy_filter($html) {
    if (!is_page(410) || strpos($html, 'Daten von Kindern') === false || strpos($html, 'sp-tg-privacy') !== false) return $html;
    $section = '<h2 class="sp-tg-privacy">Telegram-Community, Kanal und Bot</h2>'
        . '<p>Wir betreiben auf Telegram eine Gruppe („Peptrium Community“), einen Kanal („Peptrium“) und einen Bot (@PeptriumAssistentBot). Anbieter des Dienstes ist Telegram (Telegram FZ-LLC, Dubai, Vereinigte Arabische Emirate). Telegram verarbeitet deine Daten in eigener Verantwortung und auch außerhalb der EU; für die Vereinigten Arabischen Emirate gibt es keinen Angemessenheitsbeschluss der EU-Kommission. Näheres findest du in der Datenschutzerklärung von Telegram (telegram.org/privacy). Die Nutzung ist freiwillig.</p>'
        . '<p>Wenn du der Gruppe beitrittst oder unserem Bot schreibst, verarbeitet der Bot auf unserem Server: deine Telegram-Nutzer-ID, deinen Vor- und Benutzernamen, den Zeitpunkt des Beitritts und über welchen unserer Einladungslinks du gekommen bist, ob du die Gruppenregeln bestätigt hast, bei Regelverstößen Verwarnungen und Sperren mit Grund und einem kurzen Auszug der Nachricht (höchstens 140 Zeichen) sowie Nachrichten, die du im Thema „Feedback ans Team“ schreibst. Bei einer Schreibpause oder Sperre speichern wir Grund, Zeitpunkt, den Nachrichtenauszug und gegebenenfalls deinen Einspruch höchstens 90 Tage. Nach der Kundenprüfung zeigt die Gruppe bei deinem Namen das Abzeichen „Kunde“, ab drei bezahlten Bestellungen „Stammkunde“; dafür zählen wir die Bestellungen zur E-Mail-Adresse der bestätigten Bestellung. Meldest du uns eine verdächtige Privatnachricht, speichern wir die Meldung (deine Telegram-ID, den Absender, soweit Telegram ihn anzeigt, und bis zu 500 Zeichen Text) und leiten sie an unsere Admins weiter. Nachrichten, die du privat an den Bot schickst, werden nur zur Beantwortung verarbeitet und nicht gespeichert. Fragst du über den Bot den Stand deiner Bestellung ab, gleichen wir Bestellnummer, E-Mail-Adresse und Vorname mit der Bestellung ab und speichern die Angaben nicht. Nur wenn du „Updates per Telegram“ aktivierst, speichern wir deine Telegram-ID zusammen mit der Bestellung, bis sie verschickt ist, höchstens 30 Tage. Die Community ist nur für Kunden: Vor dem Beitritt gleichen wir Bestellnummer und Postleitzahl mit der Bestellung ab und speichern danach nur, mit welcher Bestellung dein Telegram-Konto bestätigt wurde. Zweck ist der Betrieb und die Moderation der Gruppe, insbesondere der Schutz vor Spam, Betrug und Werbung; Rechtsgrundlage ist unser berechtigtes Interesse (Art. 6 Abs. 1 lit. f DSGVO).</p>'
        . '<p>Verlässt du die Gruppe, löschen wir deinen Bestätigungs- und Verwarnungsstatus; Sperren wegen schwerer Verstöße speichern wir weiter, damit gesperrte Konten nicht erneut beitreten. Das Moderationsprotokoll umfasst nur die letzten 100 Einträge; die Nachrichtenauszüge darin löschen wir nach 30 Tagen. Feedback-Nachrichten und Meldungen löschen wir nach 90 Tagen. Teile in der Gruppe bitte keine Daten, die du nicht öffentlich machen möchtest – Beiträge sind für alle Mitglieder sichtbar. Für Auskunft, Löschung oder Widerspruch schreib an info@peptrium.com.</p>';
    return str_replace('<h2>Daten von Kindern</h2>', $section . '<h2>Daten von Kindern</h2>', $html);
}
add_filter('elementor/frontend/the_content', 'sp_tg_privacy_filter', 99);
add_filter('the_content', 'sp_tg_privacy_filter', 99);
