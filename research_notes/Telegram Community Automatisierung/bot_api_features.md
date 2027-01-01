# Modern Telegram Bot API features (Bot API 9.0 – 10.5, April 2025 – November 2026) for a shop community bot

Scope: channel + forum supergroup + private bot chat. Primary sources were downloaded and searched on 2027-01-01: the Bot API reference (https://core.telegram.org/bots/api), the changelog (https://core.telegram.org/bots/api-changelog), the Mini Apps docs (https://core.telegram.org/bots/webapps) and the Bot FAQ (https://core.telegram.org/bots/faq). Anything that comes only from third parties is marked as such.

Version timeline (from the changelog): 9.0 on 11 Apr 2025 · 9.1 on 3 Jul 2025 · 9.2 on 15 Aug 2025 · 9.3 on 31 Dec 2025 · 9.4 on 9 Feb 2026 · 9.5 on 1 Mar 2026 · 9.6 on 3 Apr 2026 · 10.0 on 8 May 2026 · 10.1 on 11 Jun 2026 · 10.2 on 14 Jul 2026 · 10.3 on 24 Aug 2026 · 10.4 on 9 Nov 2026 · 10.5 on 22 Nov 2026 — [Changelog](https://core.telegram.org/bots/api-changelog)

## 1. Ephemeral messages (visible to one user in a group)

### Takeaway
Since 10.2 (extended in 10.3/10.4), a bot can send a message into a group timeline that only one member and the bot can see. Almost every send method takes an `ephemeral_message_parameters` object. Non-admin bots may reply only within 15 seconds of the user's action. A bot that is a chat administrator can send an ephemeral message to any non-bot member at any time, but delivery is never guaranteed.

### Cited Findings
- **`EphemeralMessageParameters`** fields:
  - `receiver_user_id` (Integer, optional): required unless the message is an ephemeral reply to a callback query. If it is omitted, the method's `chat_id` is ignored. Together with `callback_query_id` it must be the user who pressed the button. It must be omitted in chats where the bot isn't a member (unless replying to an ephemeral message). Delivery is "not guaranteed … especially if they are offline".
  - `callback_query_id` (String, optional): without `receiver_user_id`, the message becomes an ephemeral reply shown only to the user who pressed the button. This is not allowed for callbacks from channel direct-messages chats. The bot must still call `answerCallbackQuery`.
  - `replace_callback_query_message` (Boolean, optional): shows the ephemeral message in place of the original message. It must be False for callbacks that come from ephemeral messages; edit those with the `editEphemeralMessage…` methods.
  - Source: [Bot API – EphemeralMessageParameters](https://core.telegram.org/bots/api#ephemeralmessageparameters)
- **Methods that accept `ephemeral_message_parameters`:** sendMessage, sendRichMessage, sendAnimation, sendAudio, sendContact, sendDocument, sendLivePhoto, sendLocation, sendPhoto, sendSticker, sendVenue, sendVideo, sendVideoNote, sendVoice. Since 10.4, `chat_id` is optional on these methods — [Changelog 10.4](https://core.telegram.org/bots/api-changelog)
- **Reply rules** (section "Ephemeral Messages and Commands"):
  - "Any bot can send an ephemeral message to a user within 15 seconds of the incoming eligible action", delivered to the exact client app that triggered the action. The bot must pass either `ephemeral_message_parameters.callback_query_id` or `reply_parameters.ephemeral_message_id`.
  - "If the bot is a chat administrator, it can send an ephemeral message to any non-bot member of the chat at any time" without those ids. In that case it may reach several of the user's clients, but delivery is still not guaranteed.
  - Ephemeral messages "may disappear automatically after some time, or if the app is restarted."
  - Source: [Bot API – Ephemeral Messages and Commands](https://core.telegram.org/bots/api)
- **Ephemeral commands (user → bot):** a `BotCommand` with `is_ephemeral` = True lets a user send a command that the bot receives but that stays invisible to every other member, including other bots — [Bot API – BotCommand / Ephemeral Commands](https://core.telegram.org/bots/api#botcommand)
- **Message fields:** `receiver_user` (User) and `ephemeral_message_id` (Integer) identify the message within the chat. The id "may be reused … after the message is deleted or expires". Ephemeral messages have `message_id` 0 — [Bot API – Message](https://core.telegram.org/bots/api#message)
- **Replying to an ephemeral message:** `ReplyParameters.ephemeral_message_id`. The reply must itself be ephemeral and sent within 15 s. `quote` is ignored and `allow_sending_without_reply` is always False — [Bot API – ReplyParameters](https://core.telegram.org/bots/api#replyparameters)
- **Editing:**
  - `editEphemeralMessageText` takes `chat_id`, `receiver_user_id`, `ephemeral_message_id`, `text` (1-4096 chars) or `rich_message`, `parse_mode`, `entities`, `link_preview_options` and `reply_markup`.
  - The other edit methods are `editEphemeralMessageMedia`, `editEphemeralMessageCaption` and `editEphemeralMessageReplyMarkup`.
  - `deleteEphemeralMessage` takes `chat_id`, `receiver_user_id` and `ephemeral_message_id`.
  - Edit and delete events are also "not guaranteed" to reach the user.
  - Source: [Bot API – editEphemeralMessageText / deleteEphemeralMessage](https://core.telegram.org/bots/api#editephemeralmessagetext)
- **Button limits in ephemeral messages:** `web_app` and `login_url` buttons are "not supported for ephemeral messages" — [Bot API – InlineKeyboardButton](https://core.telegram.org/bots/api#inlinekeyboardbutton)
- **New admin right (10.3):** `can_send_welcome_messages` in ChatAdministratorRights, ChatMemberAdministrator and promoteChatMember: "True, if the administrator can manage chat welcome messages or directly send them in the case of bots" — [Bot API – ChatMemberAdministrator](https://core.telegram.org/bots/api#chatmemberadministrator)

### Inferences
- For the Peptrium community this is a much better tool than the current "delete the message and post a reply that deletes itself after 90 s/3 min" pattern. Examples:
  - Moderation warnings ("Dein Beitrag wurde entfernt, weil…")
  - "📦 Privat prüfen" order prompts
  - FAQ answers in the wrong topic
  - Welcome messages
  The bot is an admin, so it can message anyone at any time. The messages don't clutter the chat, and personal data stays out of public view.
- Ephemeral callback replies make "Wo ist meine Bestellung?" style menus possible directly inside the group, without a DM.
- Delivery is not guaranteed, so anything important (e.g. consequences of a warning) should still be logged or sent by DM.

### Gaps
- No exact lifetime or TTL is documented for ephemeral messages.
- `can_send_welcome_messages` is documented only as a right. I found no separate "welcome message" API method.

## 2. Join request queries / guard bot / Mini App before approval

### Takeaway
Since 10.1, a chat can assign a "guard bot" that must handle each join request within 10 seconds. It can approve, decline, or queue the request for human admins, or open a Mini App form for the applicant and decide afterwards. This is the official version of what sp-tg-kunden.php currently does via DM (order number + PLZ check).

### Cited Findings
- **`ChatJoinRequest.query_id`:** "for bots assigned to process join requests only. If present, then the bot must call sendChatJoinRequestWebApp or directly call answerChatJoinRequestQuery within 10 seconds." The existing `user_chat_id` lets the bot message the user for 5 minutes until the request is processed — [Bot API – ChatJoinRequest](https://core.telegram.org/bots/api#chatjoinrequest)
- **`answerChatJoinRequestQuery`** takes `chat_join_request_query_id` and `result` = "approve" | "decline" | "queue" ("leave the decision to other administrators") — [Bot API](https://core.telegram.org/bots/api#answerchatjoinrequestquery)
- **`sendChatJoinRequestWebApp`** takes `chat_join_request_query_id` and `web_app_url` (HTTPS). It shows a Mini App before the outcome is decided; the bot then calls `answerChatJoinRequestQuery` — [Bot API](https://core.telegram.org/bots/api#sendchatjoinrequestwebapp)
- **Data the Mini App receives:** "basic user information (ID, name, username, language_code, photo), the chat info (ID, type, title, username, photo)" plus `chat_join_request_query_id` (a WebAppInitData field added in 10.1) — [Mini Apps – Launching Mini Apps on chat join requests](https://core.telegram.org/bots/webapps)
- **Related fields:**
  - `ChatFullInfo.guard_bot` is the bot that processes join request queries; only admins can see this field.
  - `BotFullInfo.supports_join_request_queries` says whether the bot can be assigned. It can be toggled via `setMySettings(supports_join_request_queries)`.
  - Source: [Bot API](https://core.telegram.org/bots/api#chatfullinfo)
- **Prerequisite:** receiving `chat_join_request` updates requires the `can_invite_users` admin right — [Bot API – Update](https://core.telegram.org/bots/api#update)
- **Third-party reports only:**
  - Telegram's 11 June product update let group admins add (AI) bots as administrators to process join requests.
  - Only links with "request admin approval" trigger the flow.
  - The exact client menu path for assigning the guard bot varies.
  - Sources: [Crescitaly blog](https://blog.crescitaly.com/telegram-guardian-bots-join-request-moderation-checklist-2026/), [HyperAuthBot README](https://github.com/HyperTechFoundation/HyperAuthBot)

### Inferences
- A Mini App form could replace the 3-step DM dialog: order number + PLZ, a rules checkbox, and optional account linking. The server validates initData, checks the order in WooCommerce, then calls approve or decline. "queue" covers edge cases such as an unpaid order or a manual check.
- The 10-second deadline means the webhook must answer immediately (call sendChatJoinRequestWebApp first, do slow work later). The current PHP webhook on a slow WP stack (TTFB 1–2 s) should be fine, but it must not do heavy work before responding.

### Gaps
- The official docs don't say how long the Mini App flow may stay open before the query expires (after sendChatJoinRequestWebApp).
- The exact UI steps for assigning a guard bot are not in the official docs.

## 3. Member tags (setChatMemberTag)

### Takeaway
Since 9.5, regular (non-admin) members of groups and supergroups can carry a short text tag, like an admin custom title. Bots with `can_manage_tags` can set it.

### Cited Findings
- **`setChatMemberTag`** takes `chat_id`, `user_id` and `tag` (optional; "0-16 characters, emoji are not allowed"). It works for "a regular member in a group or a supergroup"; the bot must be an admin with the `can_manage_tags` right — [Bot API](https://core.telegram.org/bots/api#setchatmembertag)
- `tag` field on ChatMemberMember and ChatMemberRestricted — [Bot API – ChatMemberMember](https://core.telegram.org/bots/api#chatmembermember)
- `can_edit_tag` (ChatPermissions and ChatMemberRestricted): whether a user may edit their own tag; "If omitted, defaults to the value of can_pin_messages" — [Bot API – ChatPermissions](https://core.telegram.org/bots/api#chatpermissions)
- `can_manage_tags` (ChatMemberAdministrator, ChatAdministratorRights, promoteChatMember): "can edit the tags of regular members; for groups and supergroups only" — [Bot API](https://core.telegram.org/bots/api#chatmemberadministrator)
- `Message.sender_tag`: "Tag or custom title of the sender of the message; for supergroups only" — [Bot API – Message](https://core.telegram.org/bots/api#message)

### Inferences
- Use cases: "Kunde" / "Stammkunde" / "Partner" / "Verifiziert" tags after the order check (no emoji, max 16 chars). Set `can_edit_tag` = false in the default permissions so members can't fake tags like "Support".
- `sender_tag` can help the impostor check, because the bot can see a member's tag on every message.

### Gaps
- The official docs don't describe exactly where or how clients render the tag.

## 4. Rich messages, HTML widgets, button styles, date_time entity

### Takeaway
Rich messages (10.1–10.5) are block-structured messages with headings, lists, tables, details/accordions, expandable quotes, media, maps and button blocks. They work in any chat the bot can post to. HTML widgets (10.4) are sandboxed mini-HTML cards, currently limited to private chats in production.

### Cited Findings
- **`sendRichMessage`** takes `chat_id`, `message_thread_id` (forum supergroups and private chats with topic mode), `direct_messages_topic_id`, `ephemeral_message_parameters`, `rich_message` (InputRichMessage, required), `disable_notification`, `protect_content`, `allow_paid_broadcast`, `message_effect_id` (private only), `reply_parameters` and `reply_markup`. If the message contains media, the bot needs the right to send that media — [Bot API](https://core.telegram.org/bots/api#sendrichmessage)
- **`InputRichMessage`:** exactly one of `blocks`, `html` or `markdown`, plus `media` (referenced via `tg://photo?id=` / `video` / `document` / `audio` ids, 1-64 chars), `is_rtl` and `skip_entity_detection` — [Bot API](https://core.telegram.org/bots/api#inputrichmessage)
- **Input block types:**
  - Paragraph, SectionHeading (size 1-6), Preformatted, Footer, Divider, MathematicalExpression, Anchor, List, BlockQuotation, ExpandableBlockQuotation (can hold arbitrary blocks since 10.5), PullQuotation
  - Collage, Slideshow, Table (`is_compact` since 10.3), Details, Map, Buttons (10.3), Animation, Audio, Document, Photo, Video, VoiceNote, Thinking
  - Sources: [Bot API – InputRichBlock](https://core.telegram.org/bots/api), [Changelog 10.2/10.3/10.5](https://core.telegram.org/bots/api-changelog)
- **`RichMessageButton`:** `text`, `style` ("danger", "success", "primary" or "link"; link only for callback buttons), and exactly one of url / callback_data (1-64 bytes) / web_app (private chats only) / login_url (not in ephemeral messages) / switch_inline_query… — [Bot API](https://core.telegram.org/bots/api#richmessagebutton)
- **Editing and quoting:** `editMessageText` accepts `rich_message`. Since 10.4, quotes can contain rich text (`ReplyParameters.quote_rich_texts`: up to 32 texts, up to 1024 chars total) — [Changelog](https://core.telegram.org/bots/api-changelog); [Bot API](https://core.telegram.org/bots/api#replyparameters)
- **Normal (non-rich) messages** still support `<blockquote expandable>` in HTML, and the `<tg-time unix="…" format="wDT|t|r">` tag for the `date_time` entity (9.5). Clients render that entity as a formatted local date/time — [Bot API – HTML style](https://core.telegram.org/bots/api#html-style); [Changelog 9.5](https://core.telegram.org/bots/api-changelog)
- **Inline keyboard button styles (9.4):** `style` = "danger" (red), "success" (green) or "primary" (blue); omitted means the app default. `icon_custom_emoji_id` works only for bots with purchased Fragment usernames, or in direct messages if the bot owner has Premium — [Bot API – InlineKeyboardButton](https://core.telegram.org/bots/api#inlinekeyboardbutton)
- **Disabled buttons (10.3):** `DisabledButton` / `disabled` field (a button that does nothing). `force_reply` in InlineKeyboardMarkup and ReplyKeyboardMarkup — [Changelog 10.3](https://core.telegram.org/bots/api-changelog)
- **HTML widgets (10.4):**
  - `sendWidget` parameters: `html` (1-32768 bytes, and at most 4096 bytes after maximum zlib compression), `width` (clamped from 200 to bubble width), `height` (clamped 50-600), `public_data` (0-1024 B, shared across all copies), `chat_data` (0-1024 B, per message), `caption`, `allow_queries`, `is_shared`.
  - "Currently, in the production environment, widgets can be sent only to private chats, and sent widgets automatically have protected content and therefore can't be forwarded." They can't be copied with copyMessage, and can't be sent via inline queries in production.
  - Source: [Bot API – sendWidget](https://core.telegram.org/bots/api#sendwidget)
- **Widget queries:**
  - `WidgetQuery` carries `data` of 1-64 bytes; each user can send at most 5 queries per 5 s across all of a bot's widgets.
  - `answerWidgetQuery` (`widget_query_id`, `data` 0-1024 B) must be called within 15 s.
  - `editMessageWidgetData` / `editSharedWidgetData` change the data; shared public data can change at most once per second.
  - `sendSharedWidget` re-sends a shared widget.
  - Sources: [Bot API – WidgetQuery](https://core.telegram.org/bots/api#widgetquery), [answerWidgetQuery](https://core.telegram.org/bots/api#answerwidgetquery), [editMessageWidgetData](https://core.telegram.org/bots/api#editmessagewidgetdata)
- **Permissions:** `can_send_other_messages` now also covers widgets — [Bot API – ChatPermissions](https://core.telegram.org/bots/api#chatpermissions)

### Inferences
- Rich messages could replace the long pinned HTML posts in the read-only knowledge topics (Lagerung, Material, Wegweiser). They offer real headings, tables (e.g. storage temperatures), Details accordions per question, and button blocks inside the message.
- Widgets suit the private bot chat only for now, e.g. a live order-status card or a points balance card whose data updates via editMessageWidgetData. They don't work in the group or channel.
- `date_time` entities show deadlines ("Aktion endet …") in each user's local time.
- Colored buttons: green "✅ Regeln gelesen – beitreten", red "Melden", blue "Shop".

### Gaps
- I found no documented maximum number of blocks or total length for rich messages.
- No date has been announced for widgets in groups or inline.

## 5. Mini Apps: storage, July-2026 domain hardening, auth, full-screen

### Takeaway
Mini Apps (the WebApp JS API) can serve as a knowledge base, account linking page or join form. They offer three storage tiers (cloud, device, secure), signed initData for login, and full-screen mode. Since 20 July 2026, Mini App methods only work from the original Mini App domain unless the owner opts out in @BotFather.

### Cited Findings
- **CloudStorage:** up to 1024 items per user per bot; key 1-128 chars `[A-Za-z0-9_-]`; value 0-4096 chars — [Mini Apps – CloudStorage](https://core.telegram.org/bots/webapps#cloudstorage)
- **DeviceStorage (9.0):** localStorage-like storage kept on the device, up to 5 MB per user per bot — [Mini Apps – DeviceStorage](https://core.telegram.org/bots/webapps#devicestorage)
- **SecureStorage (9.0):** iOS Keychain / Android Keystore, up to 10 items per user per bot, meant for tokens and auth state — [Mini Apps – SecureStorage](https://core.telegram.org/bots/webapps#securestorage)
- **Domain hardening (10.2):** "Hardened the security of Mini Apps by disallowing the usage of Mini App methods from origins different from the original Mini App domain. The protection will be automatically enabled for all Mini Apps on July 20, 2026. You can opt-out … through the @BotFather Mini App" (after opting out, the bot is responsible for not linking to untrusted sites) — [Changelog 10.2](https://core.telegram.org/bots/api-changelog)
- **initData validation (bot server):**
  - Compute `secret_key = HMAC_SHA256(bot_token, "WebAppData")`.
  - Build the data-check-string: all fields sorted alphabetically as `key=value`, joined with `\n`.
  - Compare hex HMAC-SHA-256 with the `hash` field. Check `auth_date` for freshness.
  - Third parties can instead verify the Ed25519 `signature` over `"<bot_id>:WebAppData\n…"` with Telegram's public key (production key `e7bf03a2…242d`).
  - Source: [Mini Apps – Validating data](https://core.telegram.org/bots/webapps#validating-data-received-via-the-mini-app)
- **Full-screen (8.0, still current):** `requestFullscreen()` / `exitFullscreen()`, `safeAreaInset`, `contentSafeAreaInset`, `lockOrientation()`, `addToHomeScreen()` — [Mini Apps](https://core.telegram.org/bots/webapps)
- **Other newer WebApp additions:** `hideKeyboard` (9.1), `BottomButton.iconCustomEmojiId` (9.5), `requestChat` (9.6), `chat_join_request_query_id` in WebAppInitData (10.1) — [Mini Apps – Recent changes](https://core.telegram.org/bots/webapps)
- **Button scope:** `web_app` buttons in inline keyboards are "available only in private chats between a user and the bot" and not in ephemeral messages — [Bot API – InlineKeyboardButton](https://core.telegram.org/bots/api#inlinekeyboardbutton)

### Inferences
- The Mini App should be served from a single domain, e.g. peptrium.com/tg-app/. The July 2026 hardening means no cross-origin iframes or redirects to other domains may call WebApp methods.
- Account linking: validate initData (Telegram user id) server-side, then the user logs into their WooCommerce account or enters order number + e-mail, and the server stores the tg_id ↔ customer mapping. This unlocks points (+200 Telegram), order status and tags.
- The knowledge base (Lexikon, storage guide, calculator) could become a full-screen Mini App opened from the menu button or topic posts. Use CloudStorage for favourites and "zuletzt gelesen".
- The current PHP/WordPress stack can do the HMAC check easily (`hash_hmac('sha256', …)`).

### Gaps
- I found no official statement on exactly which Mini App methods count as blocked for "different origins" (e.g. whether nested iframes on the same site are affected).

## 6. Inline mode, setMySettings (10.5), guest mode

### Takeaway
Inline mode lets any user type `@bot query` in any chat to search the bot's content (up to 50 results per answer). Since 10.5, the bot configures inline mode, privacy mode, topic mode and similar settings itself via `setMySettings` instead of @BotFather. Guest mode (10.0) lets a bot answer in chats it isn't a member of.

### Cited Findings
- **`setMySettings`** parameters:
  - Inline: `supports_inline_queries`, `inline_query_placeholder` (empty string = default), `needs_inline_query_location`, `inline_feedback_share_denominator` (1, 10, 100 or 1000; 0 = off)
  - Groups and privacy: `can_join_groups`, `can_read_all_group_messages` (privacy mode off)
  - Other capabilities: `can_connect_to_business`, `can_manage_bots`, `supports_guest_queries`, `supports_join_request_queries`, `can_communicate_with_bots`
  - Private-chat topics: `has_topics_enabled`, `allows_users_to_create_topics`, `has_topic_sidebar`
  - `callback_query_mode` = "default" | "auto" | "inline"
  - Source: [Bot API – setMySettings](https://core.telegram.org/bots/api#setmysettings)
- **`getMe` returns `BotFullInfo` (10.5)** with fields such as `inline_query_placeholder`, `has_topic_sidebar`, `supports_join_request_queries` and `supports_guest_queries` — [Bot API – BotFullInfo](https://core.telegram.org/bots/api#botfullinfo); [Changelog 10.5](https://core.telegram.org/bots/api-changelog)
- **`answerInlineQuery`:** "No more than 50 results per query", `cache_time` (default 300 s), `is_personal`, `next_offset` (≤64 bytes), `button` — [Bot API](https://core.telegram.org/bots/api#answerinlinequery)
- **`switch_inline_query_current_chat` button:** puts `@bot <query>` into the current chat's input field. Not supported in channels — [Bot API – InlineKeyboardButton](https://core.telegram.org/bots/api#inlinekeyboardbutton)
- **Guest mode (10.0):** "allowing bots to receive certain messages and issue replies within chats they are not a member of". Update `guest_message`, `Message.guest_query_id`, `answerGuestQuery(guest_query_id, result: InlineQueryResult)` returning `SentGuestMessage` — [Changelog 10.0](https://core.telegram.org/bots/api-changelog); [Bot API](https://core.telegram.org/bots/api#answerguestquery)
- **10.5 extras:**
  - Bot owners can invite up to 10 users at once to the bot's private chat via `https://t.me/botinvite/<bot_username>` (`WriteAccessAllowed.inviter`).
  - Links to private-chat topics: `https://t.me/<bot_username>/<message_thread_id>`.
  - Source: [Changelog 10.5](https://core.telegram.org/bots/api-changelog)

### Inferences
- Inline knowledge-base search: members type `@PeptriumAssistentBot reta` in the group (or any chat) and pick an article card. This fits the "type the peptide name" habit without spamming the group; the chosen result is posted visibly.
- `inline_query_placeholder` could be set to e.g. "Peptid oder Thema suchen…".
- The membership gate (Lexikon only for members) still applies: inline results can be personalised with `is_personal` plus a membership check.
- `setMySettings` lets the PHP plugin set privacy mode, topic mode and similar idempotently, like the existing `sp_tg_setup()`.

### Gaps
- The official reference doesn't fully describe which guest messages a bot receives (e.g. @mention of the bot in a foreign chat).

## 7. Polls/quizzes, reactions, private-chat topics, Communities, streaming drafts

### Takeaway
Polls have become much richer (9.6/10.0): multiple correct quiz answers, revoting, hidden results, media, members-only voting and country limits. Admin bots can now delete reactions and restrict reacting per member. Private bot chats can have topics with a sidebar. "Communities" link several chats together. `sendMessageDraft` / `sendRichMessageDraft` stream AI answers live in private chats.

### Cited Findings
- **`sendPoll`:** question 1-300 chars, 1-12 options (minimum 1 since 10.0, maximum 12 since 9.1) — [Bot API – sendPoll](https://core.telegram.org/bots/api#sendpoll)
- **9.6 poll additions:** `correct_option_ids` (multiple correct answers), `allows_revoting`, `shuffle_options`, `allow_adding_options`, `hide_results_until_closes`, `description` — [Changelog 9.6](https://core.telegram.org/bots/api-changelog)
- **10.0 poll additions:**
  - Media in question, options and explanation (`media`, `explanation_media`).
  - `members_only`: voting limited to users who have been members for more than 24 hours. For `sendPoll`, this and `country_codes` (0-12 ISO codes, "FT" = anonymous numbers) are "for channel chats only".
  - Sources: [Bot API – sendPoll](https://core.telegram.org/bots/api#sendpoll); [Changelog 10.0](https://core.telegram.org/bots/api-changelog)
- **Reactions (10.0):**
  - `can_react_to_messages` in ChatPermissions and ChatMemberRestricted (defaults to `can_send_messages`).
  - `deleteMessageReaction(chat_id, message_id, user_id | actor_chat_id)`.
  - `deleteAllMessageReactions(chat_id, user_id | actor_chat_id)` removes up to 10,000 recent reactions by one user or chat.
  - Both need `can_delete_messages`.
  - The `message_reaction` update requires admin rights plus explicit `allowed_updates`.
  - Source: [Bot API](https://core.telegram.org/bots/api#deletemessagereaction)
- **Private-chat topics (9.3/9.4/10.5):**
  - `createForumTopic` works "in a forum supergroup chat or a private chat with a user" (name 1-128 chars, 6 icon colours).
  - `message_thread_id` is supported in private chats with topic mode; `allows_users_to_create_topics`; `has_topic_sidebar`.
  - Sources: [Bot API – createForumTopic](https://core.telegram.org/bots/api#createforumtopic); [Changelog 9.3/9.4/10.5](https://core.telegram.org/bots/api-changelog)
- **Communities (10.2/10.3):** "several supergroups, channels, and bots linked together around a shared topic or audience". `Community` (id, name), `ChatFullInfo.community`, service messages `community_chat_added`, `community_chat_removed` and `community_chat_joined` (`CommunityChatJoined.community`) — [Changelog 10.2/10.3](https://core.telegram.org/bots/api-changelog); [Bot API – Community](https://core.telegram.org/bots/api#community)
- **`sendMessageDraft`** (open to all bots since 9.5):
  - Parameters: `chat_id` is the target PRIVATE chat, `message_thread_id`, `draft_id` (non-zero; same id = animated update), `text` 0-4096 (empty shows a "Thinking…" placeholder), `can_stop`, `keep_on_stop` (10.3).
  - The draft is "a temporary 30-second preview"; the final answer must be sent with sendMessage.
  - Pressing stop triggers the update `stopped_message_generation`.
  - `sendRichMessageDraft` is the same for rich messages (no new file uploads).
  - Sources: [Bot API – sendMessageDraft](https://core.telegram.org/bots/api#sendmessagedraft), [sendRichMessageDraft](https://core.telegram.org/bots/api#sendrichmessagedraft)
- **Reading other bots' admin status (10.0):** `getChatAdministrators(return_bots)` — [Bot API](https://core.telegram.org/bots/api#getchatadministrators)

### Inferences
- Community ideas:
  - A quiz poll per week in the FAQ topic ("Bei welcher Temperatur lagert man lyophilisierte Peptide?").
  - Wishlist polls with `allow_adding_options`, so members add products.
  - `hide_results_until_closes` for unbiased product votes.
  - In the channel, `members_only` polls block drive-by voting.
- Private-chat topics per user, e.g. "Bestellungen", "Punkte", "Lexikon", "Support". Each order-status dialog could get its own thread, linked via `t.me/<bot>/<thread_id>`.
- If Peptrium later links channel + group + bot as a Community, the join/leave service messages can drive welcome flows.
- Streaming drafts are only relevant if an AI answer feature is built (private chat only).

### Gaps
- I found no bot method to create or manage Communities; they appear to be set up in the client only.

## 8. Rate limits and broadcast limits

### Takeaway
The free limits are about 1 message/second per chat, 20 messages/minute per group, and about 30 messages/second for bulk sends. Paid broadcasts allow up to 1000 messages/second at 0.1 Stars per extra message. The official sources disagree on the eligibility threshold.

### Cited Findings
- "In a single chat, avoid sending more than one message per second … In a group, bots are not be able to send more than 20 messages per minute. For bulk notifications, bots are not able to broadcast more than about 30 messages per second" (otherwise 429 errors) — [Bot FAQ](https://core.telegram.org/bots/faq#my-bot-is-hitting-limits-how-do-i-avoid-this)
- **Paid broadcasts:** up to 1000 msg/s, 0.1 Stars per message above the free 30/s, charged only for successful sends. Enabled per message via `allow_paid_broadcast` or in @BotFather — [Bot API – Paid Broadcasts](https://core.telegram.org/bots/api#paid-broadcasts)
- **Eligibility conflict:**
  - The Bot API reference says the bot "must have at least 10,000 Stars on its balance" — [Bot API](https://core.telegram.org/bots/api#paid-broadcasts)
  - The FAQ says "at least 100,000 Stars on its balance and at least 100,000 monthly active users" — [Bot FAQ](https://core.telegram.org/bots/faq)
- **Feature-specific limits:**
  - Widget queries: 5 per 5 s per user; answer within 15 s.
  - Shared widget public data: at most one edit per second.
  - Join request query: answer within 10 s.
  - Ephemeral reply window: 15 s (non-admin path).
  - Draft preview: 30 s.
  - `setMyCommands`: at most 100 commands.
  - Sources: [Bot API](https://core.telegram.org/bots/api)

### Inferences
- The observed flood limit (about 15 calls then "retry after ~40 s" during sp_tg_setup) matches the 20 messages/minute group limit. Posting knowledge-base entries 3 s apart stays under 20 per minute.
- A shop community with a few hundred members never needs paid broadcasts; announcements to subscribers should be throttled to at most 30 per second.

### Gaps
- The official sources contradict each other on the paid-broadcast eligibility threshold (10,000 Stars vs. 100,000 Stars + 100,000 MAU). The FAQ may be outdated; this needs checking in @BotFather.
