# Module 3: The server, in depth

File map:
```
server.js                 entry point: DB, auth, core routes, loads everything else
lib/security.js           headers, CSP, CSRF, rate limits, login lockout
lib/reminders.js          Web Push + the 60-second reminder loop
lib/alim.js               AI chat (streaming, tools, memory, voice)
lib/monetize.js           payments, subscriptions, ads, creator payouts
lib/pay-providers.js      IPG adapters (PayHere today)          [on origin/main]
lib/features/legal.js     /privacy /terms /delete-account /assetlinks  [on origin/main]
lib/fyp.js, social-hub.js, social-graph.js, calls.js …   big subsystems
lib/features/*.js         32 plug-ins
lib/schema*.js            CREATE TABLE statements
tests/                    automated tests
```

## 3.1 Boot sequence (what happens when the server starts)
1. `express()` app created. `lib/security.js` adds security headers.
2. The JSON body parser is attached, with size limits per route (256 KB normally, 12 MB for chat/tajweed, 40 MB for video render). Upload routes skip it because they receive raw bytes.
3. `app.listen(PORT)` → then `initDb()`:
   - if `DATABASE_URL` is set → connect to managed Postgres
   - else → download `db/shukr-pgdata.tar.gz` from S3 → start PGlite from it
   - run every `CREATE TABLE IF NOT EXISTS …` schema (safe to repeat)
   - `dbReady = true`, then start push (`initPush`).
4. All modules are `require`d and handed `ctx`. Each registers its routes and timers.
5. `express.static('public')` serves the app files. Unknown `/api` paths → 404 JSON.

> While the DB loads, `auth()` returns **503 "Database is starting"**. That's why the first seconds after a deploy can fail.

## 3.2 The `ctx` pattern (the most important design idea in the server)
`ctx` is one shared object, a **toolbox**, passed to every module:
```js
ctx = { app, q, auth, wrap, aiChat, embed, pushUser, todayFor, addDays,
        isAdmin, isPremium, createCheckout, onPaid, walletCredit, s3, ... }
```
- `app`: register routes (`app.get('/api/x', auth, wrap(handler))`)
- `q(sql, params)`: run a SQL query (works on PGlite *or* Postgres)
- `auth`: middleware; puts the logged-in user on `req.user` or answers 401
- `wrap(fn)`: catches errors in async handlers so one bug never crashes the server
- `pushUser(userId, payload)`: send a push notification
- `todayFor(user)`: "what date is it *for this user*", using their time zone (never the server's UTC)

Modules can also **add** tools to `ctx` for others. premium-pro wraps `ctx.isPremium`, and monetize provides `ctx.createCheckout`. That's how plug-ins cooperate without editing each other's files.

**Why it matters:** a new feature = one new file that receives `ctx`. Nothing else changes. Remember the cost: modules share one process, so a memory leak or slow loop in one hurts all.

## 3.3 A plug-in, dissected (`lib/features/tahajjud.js`)
```js
module.exports = function (ctx) {
  const { app, q, auth, wrap } = ctx;
  let ready;
  const ensure = () => ready ||= (async () => {          // create tables once, lazily
    await q(`CREATE TABLE IF NOT EXISTS thj_buddies (...)`);
    await q(`CREATE TABLE IF NOT EXISTS thj_nights  (...)`);
  })();
  app.post('/api/tahajjud/checkin', auth, wrap(async (req, res) => { await ensure(); ... }));
  setInterval(lastThirdPush, 60_000);                    // its own background job
};
```
Pattern: **tables (prefixed) → routes (prefixed) → optional timer**. Every plug-in follows it.

## 3.4 Accounts, sessions, login
- **Register/login**: `POST /api/register`, `POST /api/login`. Passwords are hashed (never stored as-is).
- On success the server creates a random 32-byte **session token**, stores only its **hash** in `sessions`, and sends the token as a cookie:
  `sid=…; HttpOnly; Secure; SameSite=Lax; Max-Age=90 days`
  - `HttpOnly`: JavaScript can't read it, so a malicious script can't steal it
  - `Secure`: only sent over HTTPS
  - `SameSite=Lax`: other sites can't make the browser send it on their forms
- Max 20 live sessions per account; all are revoked when the password changes.
- `auth()` also accepts `Authorization: Bearer <token>`. That matters for native apps and the personal API keys (`shk_…`).

## 3.5 Security layer (`lib/security.js`)
| Protection | What it stops |
|---|---|
| Content-Security-Policy (CSP) | Injected scripts. Only scripts from Shukr itself (plus YouTube) can run; the one inline boot script is allowed by its SHA-256 hash |
| X-Frame-Options DENY / frame-ancestors none | Other sites embedding Shukr to trick clicks |
| CSRF origin check | Another website making your browser POST to Shukr. Writes must come from Shukr's own origin or carry a Bearer token |
| Rate limits | Spam sign-ups, brute-force, upload floods |
| Login lockout with backoff | Password guessing |
| Path traversal / method blocking | Probing attacks |

> **For the native app:** a wrapped app loads from a different origin (Capacitor uses `capacitor://localhost` or `https://localhost`), so CSP, CORS and the CSRF origin check must be taught about it. Module 8 covers this.

## 3.6 The database layer
- `q(sql, params)` hides the PGlite-vs-Postgres difference.
- ~220 tables. Core: `users`, `sessions`, `profiles`, `prayers`/`day_logs`, `quran_read`, `hifz_items`, `push_subs`, `reminders_sent`, `payments`, `subscriptions`, plus each plug-in's prefixed tables.
- Rules learned the hard way (from the maintenance skill):
  - PGlite can't run several statements in one `q()` call.
  - A user's "day" must come from `todayFor(user)`, never `timestamp::date`, because the server is UTC and near midnight it lands on the wrong day.
  - New user tables without `ON DELETE CASCADE` must be added to the account-deletion list (`NOFK_USER_TABLES`), or "delete my account" leaves data behind (store reviewers check this).

## 3.7 Push notifications (`lib/reminders.js`)
```
Phone: Notification.requestPermission() → reg.pushManager.subscribe(VAPID public key)
       → POST /api/push/subscribe {endpoint, keys}      → stored in push_subs
Server every 60 s: tick()
   for each user with reminders on:
      compute their prayer times (adhan lib, their lat/lng/tz/method)
      is it time for Fajr/Dhuhr/... ? adhkar? Quran goal? hifz due?
      once(user, key, day, send)   ← reminders_sent table = never twice a day
   webpush.sendNotification(sub, JSON payload)  → Google/Apple/Mozilla push service → phone
Phone: sw.js 'push' event → showNotification(title, body, actions: ▶ Play adhan / ✓ I prayed)
```
Key facts:
- VAPID keys come from env, or are generated once and stored in `app_kv`.
- Dead subscriptions (404/410) are deleted automatically.
- **The adhan sound is NOT in the notification.** Web Push can't play a custom sound. The notification shows, and the adhan plays only when the app is open or the user taps "Play". This is the #1 reason for a native app (Module 7).
- The loop runs in the one server process. At millions of users, a 60-second loop over every user won't keep up. You'd move to a queue, or better, to **local notifications scheduled on the device** (native apps can do this; prayer times are already computed on-device).

## 3.8 AI: Alim (`lib/alim.js`, `aiChat()` in server.js)
- Calls `ROAR_BASE_URL/chat/completions` with `ROAR_API_KEY` (OpenAI-compatible). The key lives **only on the server**.
- Default model `CHAT_MODEL` = a cheap Haiku-class model; Sonnet only by env.
- **Memory (RAG)**: past facts are turned into **embeddings** (number vectors). For each question, the closest memories (cosine similarity) are recalled and added to the prompt.
- **Tools**: web search, Qur'an/hadith lookup from the bundled data (so quotes are real text, not AI guesses).
- **Safety** (`lib/safety.js`, `lib/chat-policy.js`): crisis/suicide handling server-side, never removable; AI consent sheet + report button (store requirement for generative AI).
- **Cost guards**: `aiGuard()` caps calls; per-app AI budget on Roar ($20/mo).
- Voice: speech-to-text `whisper-large-v3-turbo`, text-to-speech `tts-1`.

## 3.9 Payments (`lib/monetize.js` + `lib/pay-providers.js`)
```
Client: "Buy Premium" → POST /api/premium/subscribe {plan}   (premium-pro.js)
Server: ctx.createCheckout({kind:'prp-sub'}) → row in payments (status pending)
        adapter.checkout() → {action URL, signed fields}  (PayHere hosted page)
Phone:  auto-submits a form → user pays on PayHere's page (card never touches Shukr)
PayHere → POST /api/pay/payhere/notify (signed webhook; CSRF-exempt)
Server: adapter.parseNotify() verifies the md5 signature → status 'paid'
        → ctx.onPaid[kind](order) → e.g. insert into subscriptions
```
- Swapping gateways = write one adapter, set `PAY_PROVIDER`. Feature code never changes.
- Until `PAYMENTS_OPEN=1` + keys are set, checkout is a **labelled demo** that only admins can complete.
- **Store rule built in:** store builds send `X-Shukr-Client: play|ios`; the server refuses *digital* purchases from them (403) and the UI hides buy buttons. Physical/person-to-person services (freelance orders, scholar consults) stay allowed. Module 7 explains why.

## 3.10 Other subsystems worth knowing
| Subsystem | File | Idea |
|---|---|---|
| Calls | `lib/calls.js` | WebRTC. Server only relays setup messages (offer/answer/ICE) by polling; audio/video go phone-to-phone. TURN server via env for strict networks |
| Uploads | `lib/social-uploads.js` | Raw-body upload → S3; served via `/ugc/…`, course media only via auth-gated route |
| i18n | `lib/i18n.js` | UI strings translated once by AI, cached in DB, shared by all users of that language. Scripture is never sent to AI |
| Breach watch | `lib/breach-watch.js` | Watches security events, alerts admins |
| Backups | `server.js` | 20 s live snapshot + daily snapshots (30 days) in the same bucket; admin download. **Not off-site yet** |
| Client log | `/api/client-log` | Phones send error beacons, so mobile bugs can be read without the user's device |
