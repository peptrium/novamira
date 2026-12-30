<?php
/**
 * Einmalige, geheime Eingabeseite für einen neuen Telegram-Bot-Token
 * (User hat aktuell keinen wp-admin-Zugang). Aufruf: /?sp_tg_neu=<Schlüssel aus Option sp_tg_neu_key>.
 * Nach erfolgreichem Speichern wird der Schlüssel gelöscht → Link ist danach tot.
 * Der Token wird nie ausgegeben.
 */
if (!defined('ABSPATH')) exit;

add_action('init', function () {
    if (!isset($_GET['sp_tg_neu'])) return;
    $key = (string) get_option('sp_tg_neu_key', '');
    $ok_key = $key !== '' && hash_equals($key, (string) $_GET['sp_tg_neu']);
    if (!defined('DONOTCACHEPAGE')) define('DONOTCACHEPAGE', true);
    nocache_headers();
    header('X-Robots-Tag: noindex, nofollow');
    $msg = ''; $done = false;
    if (!$ok_key) {
        $msg = 'Dieser Link ist nicht mehr gültig.';
    } elseif ($_SERVER['REQUEST_METHOD'] === 'POST') {
        $t = trim((string) wp_unslash($_POST['t'] ?? ''));
        if (!preg_match('/^\d{6,12}:[A-Za-z0-9_-]{30,50}$/', $t)) {
            $msg = 'Das sieht nicht wie ein Bot-Token aus. Bitte den ganzen Token von BotFather einfügen (Zahlen, Doppelpunkt, Buchstaben).';
        } else {
            $r = wp_remote_get('https://api.telegram.org/bot' . $t . '/getMe', ['timeout' => 15]);
            $j = is_wp_error($r) ? null : json_decode(wp_remote_retrieve_body($r), true);
            if (empty($j['ok'])) {
                $msg = 'Telegram hat den Token nicht angenommen. Bitte noch einmal kopieren und einfügen.';
            } else {
                $old = get_option('sp_tg_token');
                update_option('sp_tg_token', $t, false);
                $wh = function_exists('sp_tg_set_webhook') ? sp_tg_set_webhook() : null;
                $wok = is_array($wh) ? !empty($wh['ok']) : (bool) $wh;
                $uname = sanitize_text_field($j['result']['username'] ?? '');
                update_option('sp_tg_neu_result', ['t' => time(), 'bot' => $uname, 'webhook' => $wok, 'same' => $old === $t], false);
                delete_option('sp_tg_neu_key');
                $done = true;
                $msg = '✓ Bot @' . esc_html($uname) . ' ist verbunden' . ($wok ? ' und empfängt wieder Nachrichten.' : '. Webhook bitte von Claude prüfen lassen.') . ' Du kannst diese Seite schließen.';
            }
        }
    }
    header('Content-Type: text/html; charset=utf-8');
    $form = ($ok_key && !$done) ? '<form method="post" autocomplete="off"><label for="t">Neuer Bot-Token</label><input id="t" name="t" type="password" required autocomplete="off" spellcheck="false" placeholder="1234567890:ABC…"><button type="submit">Speichern</button><p class="h">Der Token wird sicher gespeichert und nirgends angezeigt. Bitte nicht in den Chat kopieren.</p></form>' : '';
    echo '<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>Telegram-Bot verbinden</title><style>body{margin:0;min-height:100vh;display:grid;place-items:center;background:#0D0F12;color:#fff;font:16px/1.5 -apple-system,Inter,Segoe UI,sans-serif;padding:20px;box-sizing:border-box}.c{width:100%;max-width:420px;background:#171A1F;border-radius:20px;padding:26px}h1{font-size:22px;margin:0 0 6px}p{color:#AEB4BB;margin:0 0 16px;font-size:14.5px}label{display:block;font-size:13px;font-weight:600;margin-bottom:6px}input{width:100%;box-sizing:border-box;height:50px;border-radius:12px;border:1.5px solid #2C3139;background:#0D0F12;color:#fff;padding:0 14px;font-size:16px}button{margin-top:12px;width:100%;height:52px;border:0;border-radius:12px;background:#fff;color:#0D0F12;font-weight:700;font-size:16px}.m{background:#22262D;border-radius:12px;padding:12px 14px;color:#fff;font-size:14.5px;margin-bottom:14px}.h{font-size:12.5px;margin:10px 0 0}</style></head><body><div class="c"><h1>Telegram-Bot verbinden</h1><p>@Peptriumhilfebot, nur für den Shop-Inhaber.</p>' . ($msg ? '<div class="m">' . $msg . '</div>' : '') . $form . '</div></body></html>';
    exit;
}, 1);
