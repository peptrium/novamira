# Making a Knowledge Base Easy to Access in Telegram (channels, forum groups, bot chats), 2024–2026

Context for the report writer: Peptrium already runs a bot (@PeptriumAssistentBot) with an inline-keyboard menu (`sp_tg_menu_page`), a keyword FAQ lookup (`sp_tg_faq_find`, about 87 entries: 69 peptide profiles, 8 on storage, 12 on materials), read-only knowledge topics with pinned tables of contents (`sp_tg_kb_post`), an order-status dialog, and a WordPress shop as the back end. The inferences below are written with that setup in mind.

## 1. Navigation patterns (pinned TOCs, topics, read-only topics, hashtags, inline keyboards, menu bots, deep links)

### Takeaway
Telegram now has first-class building blocks for every navigation layer. Forum topics handle coarse structure, pinned TOC posts with message links handle in-topic indexes, and a bot handles interactive browsing: a menu button, commands, inline keyboards that edit one message in place, and deep links. Since 2025–2026, topics also work inside private bot chats and have their own links. The main weak point is pinned messages in topics, which bug reports describe as unreliable on some clients.

### Cited Findings
- Deep links: `https://t.me/<bot>?start=<param>` delivers `/start <param>` to the bot. The parameter allows only `A-Z a-z 0-9 _ -` and is at most **64 characters**; base64url is recommended for other content. `?startgroup=<param>` adds the bot to a group. — [Telegram Bot Features](https://core.telegram.org/bots/features)
- Pressing an inline keyboard button sends no message to the chat. Telegram recommends editing the existing keyboard or message (`editMessageReplyMarkup`) when a user changes page or a setting, rather than sending new messages. Button types include callback, URL, switch-to-inline, copyable text and disabled states. — [Bot Features](https://core.telegram.org/bots/features)
- `callback_data` is limited to **1–64 bytes** (UTF-8 bytes, not characters, so umlauts and emoji use more). — [InlineKeyboardButton, official docs](https://core.telegram.org/bots/api/types/inlinekeyboardbutton.md); [python-telegram-bot docs](https://docs.python-telegram-bot.org/en/v20.2/telegram.inlinekeyboardbutton.html)
- The menu button appears in every bot chat next to the input field. By default it opens the command list with descriptions, and it can instead launch a Mini App. Commands: up to 32 characters, Latin letters, digits and underscores; set via BotFather or `setMyCommands`; can differ by scope (user or group) and by language (`language_code`, which may be empty, so fall back). Every bot should support `/start` and `/help`. — [Bot Features](https://core.telegram.org/bots/features)
- `CopyTextButton` / `copy_text` on inline buttons (Bot API 7.11, 31 Oct 2024) copies arbitrary text to the clipboard. Useful for codes and snippets. — [Bot API changelog](https://core.telegram.org/bots/api-changelog)
- Topics in private chats with bots: Bot API 9.3 (31 Dec 2025) allowed `message_thread_id` in private chats. 9.4 (9 Feb 2026) lets bots create topics there with `createForumTopic`, and BotFather can stop users from creating or deleting topics. 10.4 (9 Nov 2026) added topic links `t.me/<bot_username>/<message_thread_id>`. 10.5 (22 Nov 2026) added a topic sidebar setting (`setMySettings`, `has_topic_sidebar`). — [Bot API changelog](https://core.telegram.org/bots/api-changelog); [Bot API](https://core.telegram.org/bots/api)
- Group forums: created with the megagroup and forum flags, or by converting a supergroup (owner only). Only admins with the `manage_topics` right can create, edit or delete topics. — [Telegram API: Forum topics](https://core.telegram.org/api/forum)
- Community guide: topics are "essentially required" for communities over 10,000 members. Pin rules, the latest important announcement and "evergreen resources like FAQs". A pinned welcome message should state the purpose, list the rules and point to the right topics. — [Mava, Telegram Community Building Guide 2026](https://www.mava.app/blog/telegram-community-building-complete-guide) (vendor blog)
- A forum user suggests a pinned text message in a topic as a simple index (informal advice). — [jeffbullas.com forum thread](https://www.jeffbullas.com/thread/what-is-the-best-way-to-use-the-topics-feature-to-organize-a-large-group/)
- Bug reports: in a group with more than 50 topics, each with a pinned first message, pins stopped showing. Another report says a pin works in new topics but not in General. Behaviour varies by client and version. — [Telegram bug tracker 26184](https://bugs.telegram.org/c/26184/10); [bugs.telegram.org/c/22010](https://bugs.telegram.org/c/22010/4)
- In groups, bot privacy mode is on by default. The bot then only receives commands addressed to it, replies to its own messages and service messages, unless it is an admin (admins receive everything). Changing the mode requires re-adding the bot. — [Bot Features](https://core.telegram.org/bots/features)

### Inferences
- A layered model fits best. (1) Topics give coarse categories and are read-only for knowledge content (Peptrium already does this with Lagerung/Material). (2) A pinned TOC message in each topic links to each entry with t.me/c/… message links. (3) A Wegweiser post links to every topic. (4) A bot menu adds interactive browsing with categories, A–Z and pagination, all in one message edited in place.
- Callback data must be compact. Use short IDs such as `kb:p:12` (category p, page 12) or an entry slug, never entry titles. 64 bytes is tight with German umlauts.
- Deep links let website, mail and Telegram posts open a specific entry, e.g. `t.me/PeptriumAssistentBot?start=lex_retatrutide` (only ASCII, under 64 characters). This is the bridge from "Mehr dazu" boxes on the shop and the Ratgeber to the bot.
- Because pins in topics can be unreliable, the TOC should also be reachable through a bot command (`/lexikon`) and from the Wegweiser, not only as a pin.
- Hashtags (e.g. #lagerung, #reta) give cheap cross-cutting search inside a channel or group, because tapping a hashtag searches the chat. I found no 2024–2026 source on this, so treat it as a suggestion to verify.
- The new private-chat topics (9.4 and later) could turn the bot chat itself into a browsable knowledge base (e.g. one topic each for "Lexikon", "Lagerung", "Material", "Meine Bestellung"). This is very new (Nov 2026); check client support first.

### Gaps
- No official limit found on the number of pinned messages per topic, or on how many message links one TOC message can hold beyond the 4096-character text limit.
- No authoritative source found on hashtag search behaviour inside forum topics.
- Whether `t.me/c/<id>/<topic>/<msg>` links open correctly for non-members (private groups) was not verified. Expected: they do not.

## 2. Search (inline mode, fuzzy search and typo tolerance, synonyms/aliases, bot-chat search, A–Z buttons)

### Takeaway
Inline mode (`@bot query` in any chat) is the best fit for an encyclopedia: results show while typing, tapping one sends a formatted card into the current chat, and a button above the results can open the bot chat or a Mini App. Pair it with alias tables plus typo-tolerant matching (Damerau-Levenshtein with length-based budgets, as in Meilisearch) and a "did you mean" fallback. A–Z and category buttons cover users who don't know the right term.

### Cited Findings
- Inline mode: users type `@botusername query` in any chat, without messaging the bot first. It is enabled with BotFather `/setinline` (which also sets the placeholder text). Results can be any of 20 content types, shown in a vertical or horizontal list; tapping one sends it immediately. A "Switch to PM" button above or instead of the results opens the bot chat with a parameter, and a `switch_inline_query` button can send the user back. `/setinlinefeedback` reports which results were chosen; sample at 1/10, 1/100 or 1/1000 to reduce load. — [Telegram Inline Bots](https://core.telegram.org/bots/inline)
- At most **50 results** per `answerInlineQuery`. The text of inline message content is 1–4096 characters, and the inline query offset is at most 64 bytes. — [Bot API mirror (bump.sh)](https://bump.sh/joscha-goetzer/doc/botapi/operation/operation-post-answerinlinequery); [python-telegram-bot constants](https://docs.python-telegram-bot.org/en/v20.4/telegram.constants.html); [GramIO types](https://jsr.io/@gramio/types/doc/all_symbols)
- The `answerInlineQuery` button can open a Mini App from inline mode (such apps have no chat access). — [Telegram Mini Apps docs](https://core.telegram.org/bots/webapps)
- Recent inline changes: `hide_url` was removed from `InlineQueryResultArticle` (8.2, 1 Jan 2025; pass an empty url instead). Guest mode (`answerGuestQuery`, 10.0, 8 May 2026) lets bots answer in chats they are not members of. `InputRichMessageContent` is usable in inline, guest and Web App results (10.1, Jun 2026). `inline_query_placeholder` was added to `BotFullInfo` (10.5). — [Bot API changelog](https://core.telegram.org/bots/api-changelog)
- Meilisearch typo rules: words of **5–8 characters allow 1 typo, 9+ allow 2 (hard cap 2)**; a typo on the first letter counts as two. — [Meilisearch typo tolerance](https://www.meilisearch.com/docs/resources/internals/typo_tolerance)
- Damerau-Levenshtein counts a swap of adjacent letters ("teh" → "the") as one edit. Good typo handling weighs word length, exact matches and how many good results already exist, and should not silently replace the query every time. — [Meilisearch, typo tolerance vs fuzzy search](https://www.meilisearch.com/docs/resources/comparisons/typo_tolerance_vs_fuzzy_search); [Algolia, Fuzzy search 101](https://www.algolia.com/blog/engineering/fuzzy-search-101)
- Partial-ratio and token-sort-ratio matching (rapidfuzz-style) suit multi-word aliases. — [pypaginate fuzzy docs](https://pypaginate.readthedocs.io/en/latest/search/fuzzy.html)

### Inferences
- For around 90 entries no search engine is needed. Keep a normalised alias index (lowercase, umlauts folded, hyphens and spaces removed: "ghk cu" = "ghk-cu" = "ghkcu"; "reta" = "retatrutide" = "glp-3"). Match in this order: exact alias → prefix → substring → fuzzy (Damerau-Levenshtein within the Meilisearch-style budget, no first-letter typos) → "Meintest du …?" buttons with the top 3. This extends the existing `sp_tg_faq_find()`. PHP has `levenshtein()` built in; Damerau has to be written by hand or approximated.
- Inline mode lets members cite entries in the group ("@PeptriumAssistentBot bpc" → a card with a short summary and a button "Ganzen Eintrag öffnen", which deep-links into the bot). This promotes the knowledge base without bot spam. With an empty query, show popular entries or categories. Use `is_personal` / `cache_time` to control caching. Caution: inline results are visible to non-members, so a "members only" rule would need to gate the full text behind the bot.
- Log queries that find nothing (and inline feedback) to see which aliases or entries are missing.
- A–Z: a keyboard of letters that actually have entries (about 20 buttons in 4–5 rows), then a paged list of 8–10 entries with ◀ ▶.

### Gaps
- Official default and maximum for `cache_time` and the exact `is_personal` semantics were not confirmed from the primary page in this session (the docs page was truncated).
- No benchmark found for search UX inside Telegram bots specifically.

## 3. Mini App / Web App wiki, Telegra.ph / Instant View, linking to website articles

### Takeaway
There are three options. A Mini App gives a full searchable wiki UI inside Telegram: theme-aware, fullscreen, home-screen shortcut, several launch points, but you must build and host it. Telegra.ph pages get Instant View automatically and are simple to create via API, but they live on a third-party domain and offer little control or search. Links to your own website get Instant View only with an approved template, and templates are meant for article pages only. Plain messages or rich messages remain the lowest-friction format for short entries.

### Cited Findings
- Mini App launch points: keyboard button, inline button, menu button (`setChatMenuButton`), the inline-mode button, direct link `t.me/<bot>/<app>?startapp=…`, Main Mini App `t.me/<bot>?startapp` (`mode=compact` = half height), attachment menu (production use only for major advertisers). — [Telegram Mini Apps](https://core.telegram.org/bots/webapps)
- Theme: `colorScheme` is light or dark (CSS variable `--tg-color-scheme`); `themeParams` colours; `themeChanged` event when night mode toggles. CloudStorage: 1024 items per user, keys 1–128 characters, values 0–4096 characters. DeviceStorage (9.0): 5 MB per user. BackButton, fullscreen (8.0), `addToHomeScreen` (8.0). — [Telegram Mini Apps](https://core.telegram.org/bots/webapps); [Bot API changelog](https://core.telegram.org/bots/api-changelog)
- Main Mini App (7.8, Jul 2024); fullscreen and home-screen shortcuts (8.0, Nov 2024); security hardening in 10.2 (Jul 2026) blocks Mini App methods from foreign origins (on by default from 20 Jul 2026, opt-out in BotFather). — [Bot API changelog](https://core.telegram.org/bots/api-changelog)
- Instant View: when a link preview is generated, Telegram checks for a template for that domain. The template uses XPath 1.0 rules, and once approved, all users get the IV button. Templates should generate IV only for article-style pages, not lists or forum threads. A `t.me/iv?url=…&rhash=…` link shows IV with your own (even unapproved) template. — [Instant Views Explained](https://instantview.telegram.org/); [IV docs](https://instantview.telegram.org/docs); [IV checklist](https://instantview.telegram.org/checklist)
- Telegraph posts get Instant View pages by default, with rich formatting and embedded media (blog post from 2016, feature still active). — [Telegram blog: Instant View, Telegraph](https://telegram.org/blog/instant-view); [IV docs](https://instantview.telegram.org/docs)
- Telegraph API: `https://api.telegra.ph/createPage` needs an account access token, a title and content, and returns a Page object. — [telegraph Python docs](https://telegraph.readthedocs.io/); [Go client docs](https://pkg.go.dev/github.com/toby3d/telegraph)

### Inferences
- **Pros and cons for Peptrium:**
  - *Mini App*: best search and design (could reuse the shop's style and the existing Lexikon/Ratgeber content via REST), can be opened from the menu button and deep links, supports dark mode. Downsides: development and maintenance effort; the menu button then no longer shows the commands list; members-only gating has to be done through Telegram `initData` validation.
  - *Telegra.ph*: almost free, nice IV reading. Downsides: third-party host, no analytics, anyone with the link can read it, and content is outside your domain (no SEO benefit for the shop).
  - *Own website plus an IV template*: SEO stays with peptrium.com and it is a single source. Downsides: the template needs approval (or use the rhash link), and it must only match article pages (Ratgeber/Lexikon fit, product pages do not). Peptrium's Ratgeber/Lexikon pages already exist and would be natural IV targets.
  - *In-chat messages*: fastest and work offline. Downsides: the 4096-character limit and no search beyond Telegram's own chat search.
- A pragmatic mix: a short entry in the bot (summary up to ~800 characters plus key facts), then a button "Ausführlich lesen" linking to the website article (IV if a template exists), plus a "Verwandte Einträge" button row.

### Gaps
- Current (2025–2026) status of the IV template approval queue or contests was not found. Approval may be slow or inactive.
- No data found on Mini App engagement versus in-chat browsing for knowledge bases.

## 4. AI-assisted Q&A over a knowledge base (retrieval + LLM with citations, guardrails, costs)

### Takeaway
A standard pattern has emerged: embed the FAQ entries, retrieve the top-k, have an LLM answer only from the retrieved context, and show the source entries. Open-source and n8n templates exist, but the public examples are weak on similarity thresholds, citations and refusal behaviour, so those must be designed in. Telegram now supports streaming answers (`sendMessageDraft`, available to all bots since 9.5 in March 2026). Vendors claim 50–60 % of common queries can be deflected, but that is a vendor claim.

### Cited Findings
- Endpoint Dev tutorial (Dec 2025): python-telegram-bot, `faqs.json` (category, question, answer), all-MiniLM-L6-v2 embeddings, FAISS, local LLM through an OpenAI-compatible API; the chain is built once at startup; the prompt says to answer only from the context and to say it cannot help otherwise. No similarity threshold, no citations, no chunking strategy (one Q&A = one unit). Notes that bot chats are not end-to-end encrypted, so never ask for sensitive data. Updates = edit the JSON and re-index, no retraining. — [Endpoint Dev, Telegram bot RAG pipeline](https://www.endpointdev.com/blog/2025/12/telegram-bot-rag-pipeline/)
- telegram-rag-bot (PyPI): FAQ bot with LangChain and FAISS, multiple LLM providers (GigaChat, YandexGPT), `/reload_faq` to update the knowledge base instantly. — [PyPI telegram-rag-bot](https://pypi.org/project/telegram-rag-bot/)
- n8n template: local keyword matching over a GitHub knowledge base, then Qwen 3 through OpenRouter; suggested upgrade is embeddings with Qdrant or Pinecone. — [n8n workflow 15570](https://n8n.io/workflows/15570-turn-a-github-knowledge-base-into-a-telegram-rag-bot-with-qwen-via-openrouter/)
- Another repo reranks retrieved documents with GPT before answering. — [gitverse rag-telegram-bot](https://gitverse.ru/gnv/rag-telegram-bot)
- Streaming: `sendMessageDraft` (9.3, Dec 2025; all bots since 9.5, 1 Mar 2026); `sendRichMessageDraft` (10.1); `can_stop`/`keep_on_stop` and a `MessageGenerationStopped` update (10.3). — [Bot API changelog](https://core.telegram.org/bots/api-changelog)
- A vendor claims its AI handles "up to 50 to 60% of common queries" with human handover. — [Mava guide](https://www.mava.app/blog/telegram-community-building-complete-guide) (vendor claim, not independent)

### Inferences
- Recommended guardrails for Peptrium, given the research-only legal framing and the user's rule of no human dosing in the bot's own texts:
  - retrieval-only answers with a minimum similarity score; below it, show "Keinen passenden Eintrag gefunden" plus the top 3 entry buttons instead of generating text;
  - always cite, with buttons to the source entries;
  - system prompt forbids dosing, effect promises and medical advice, and rejects out-of-scope questions;
  - an output filter (regex on dosing patterns such as "mg pro Woche" or "injizier") before sending;
  - log answers for review.
- A cheaper and safer alternative to free generation: "extractive" answers. Pick the best entry via embeddings or aliases and send the stored text. This gives most of the benefit with no hallucination risk and fits a roughly 90-entry knowledge base.
- Costs: with about 90 short entries, embedding everything costs little and the index fits in memory or in a WordPress option. LLM cost per answer depends on the provider. No figures were verified here.
- Privacy: the LLM provider becomes a processor and the privacy notice must mention it (Peptrium's privacy page already has a Telegram section).

### Gaps
- No reliable 2025–2026 cost figures per answer were gathered in this session.
- No source found with measured hallucination or deflection rates for FAQ RAG bots in Telegram specifically.
- Provider acceptable-use policies for peptide or research-chemical content (cf. Peptrium's experience with Omnisend, Mailgun and beehiiv) were not checked. This needs verification before choosing an LLM API.

## 5. Accessibility and readability (length limits, formatting, expandable blockquotes, spoilers, images, voice, language, dark mode)

### Takeaway
The hard limit is 4096 characters per text message (captions are shorter). Since 2024, expandable blockquotes let one message show a summary with collapsible details. Since mid-2026, "rich messages" (10.1–10.5) add structured blocks, compact tables, buttons inside the message and collapsible sections that can hold any block. Together these make "summary first, details on tap" possible inside a single message.

### Cited Findings
- Message text maximum 4096 characters. — [python-telegram-bot constants](https://docs.python-telegram-bot.org/en/v20.4/telegram.constants.html)
- Expandable blockquote entity, collapsed by default: Bot API 7.4 (28 May 2024), supported in MarkdownV2 and HTML. Spoiler entity and media spoilers exist. — [Bot API changelog](https://core.telegram.org/bots/api-changelog); [Bot API](https://core.telegram.org/bots/api)
- Rich messages: `sendRichMessage` with `RichBlock`/`RichText` (10.1, 11 Jun 2026); outgoing `InputRichBlock*` types (10.2); buttons, compact tables, document blocks and ephemeral messages (10.3, 24 Aug 2026); collapsible blocks can contain any blocks (10.5, 22 Nov 2026); `editMessageText` accepts rich messages. — [Bot API changelog](https://core.telegram.org/bots/api-changelog)
- `LinkPreviewOptions` controls link previews on text messages. — [Bot API](https://core.telegram.org/bots/api)
- Mini Apps get the light/dark scheme and theme colours from the client. — [Telegram Mini Apps](https://core.telegram.org/bots/webapps)

### Inferences
- Entry template: bold title + one-sentence summary → 3–5 key facts (bullets) → an expandable blockquote with details (storage, background) → buttons (Shop, related entries, "Ausführlich"). This keeps the first screen short on mobile and stays under 4096 characters. It replaces splitting long texts into several messages.
- Rich messages (compact tables) suit storage data such as "Temperatur | Haltbarkeit". They are very new; check client rendering and library support first and keep an HTML fallback.
- Disable link previews in knowledge-base messages unless the preview adds value, because it doubles the height.
- Infographics (e.g. a storage chart) as images with short captions help scanning. Keep the text in the message too for search and accessibility.
- Language: short sentences, consistent terms, a glossary entry for jargon (mg/ml, Rekonstitution). Emojis only as consistent section markers, since screen readers read them aloud.
- Voice: I found no 2024–2026 source on voice answers for knowledge bases. Optional at best.

### Gaps
- Exact caption limit (commonly cited as 1024, or 4096 for premium) was not verified from a primary source in this session.
- No data on rendering of rich messages or expandable blockquotes on older clients.

## 6. Keeping it up to date (single source of truth, e.g. WordPress to Telegram sync, versioning, "last updated")

### Takeaway
Use one CMS as the source and generate every Telegram surface from it (bot answers, topic posts, TOCs, inline results). Telegram supports editing messages in place (`editMessageText`, now also for rich messages), so posts can be updated without reposting, which keeps message links and TOCs valid. The open-source RAG bots use a reload command or re-indexing rather than retraining.

### Cited Findings
- `editMessageText` exists and supports rich messages (10.1). — [Bot API changelog](https://core.telegram.org/bots/api-changelog)
- Knowledge base updates: edit the source file and re-index, with no model retraining — [Endpoint Dev](https://www.endpointdev.com/blog/2025/12/telegram-bot-rag-pipeline/); `/reload_faq` updates instantly — [PyPI telegram-rag-bot](https://pypi.org/project/telegram-rag-bot/)
- Telegram recommends editing messages and keyboards rather than sending new ones during navigation. — [Bot Features](https://core.telegram.org/bots/features)

### Inferences
- For Peptrium: WordPress stays the single source of truth. Entries could live as a custom post type or as the existing option `sp_tg_faq` and Lexikon pages, with fields: slug, title, aliases, category, summary, body, shop_url, related, updated_at, and version (hash of the content). A sync job compares hashes and calls `editMessageText` on changed messages (ids are already stored in `sp_tg_kb`) instead of deleting and reposting. The current `sp_tg_kb_post()` deletes and reposts, which breaks existing message links and TOC deep links and moves topic activity.
- Add "Stand: <date>" as a footnote to each entry (and inline results), taken from `updated_at`. Post a short "Aktualisiert: X" note in a News topic only for significant changes.
- One source means bot texts, website Lexikon, the Ratgeber and IV pages can't drift, which matters for compliance (no dosing, no COA claims).
- Keep a changelog option (entry, old hash, new hash, date, editor) for auditing.

### Gaps
- No published reference implementation found of a WordPress-to-Telegram knowledge base sync with message editing (only generic RSS-to-channel plugins are known; not researched here).
- Rate limits for bulk `editMessageText` were not verified. Peptrium previously hit "retry after ~40 s" flood limits after about 15 calls.

## 7. Examples of communities or bots that do this well

### Takeaway
I found no well-documented, citable 2024–2026 case studies of Telegram communities with exemplary knowledge-base UX. Available material consists of official feature docs, vendor blogs and tutorial repos.

### Cited Findings
- Example builds: Endpoint Dev FAQ RAG bot ([link](https://www.endpointdev.com/blog/2025/12/telegram-bot-rag-pipeline/)), telegram-rag-bot ([PyPI](https://pypi.org/project/telegram-rag-bot/)), n8n GitHub-knowledge-base bot ([n8n](https://n8n.io/workflows/15570-turn-a-github-knowledge-base-into-a-telegram-rag-bot-with-qwen-via-openrouter/)).
- Telegram's own demo @durgerkingbot shows a Mini App usable inline and from the attachment menu. — [Bot Features](https://core.telegram.org/bots/features)
- Telegram's Instant View and Telegraph are Telegram's own reading-layer solution for articles. — [instantview.telegram.org](https://instantview.telegram.org/)

### Inferences
- The best concrete pattern to copy is the combination already used in docs-style bots: menu button → categories → paged entries → entry card with "related" and "open full article" buttons, plus inline mode for sharing in groups.

### Gaps
- Named crypto-project wikis, study groups or documentation bots with verifiable KB UX could not be sourced in this session. The report should not cite specific examples without further research.
