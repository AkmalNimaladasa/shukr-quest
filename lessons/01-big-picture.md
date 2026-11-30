# Module 1: The big picture

## 1.1 What Shukr is
Shukr is a Muslim companion app. It covers prayer times and a prayer tracker, the adhan, Qur'an reading and hifz, dhikr, a gratitude journal, an AI guide called **Alim**, a short-video feed (FYP), social features (DMs, calls, communities), and an "earn" side (marketplace, freelance, jobs, courses, creator payouts, Premium subscriptions).

That's a lot of product. The architecture below is what lets one person and some AI agents keep it running.

## 1.2 The whole system in one diagram

```
                     THE USER'S PHONE (browser or installed PWA)
 ┌──────────────────────────────────────────────────────────────────────┐
 │  index.html ──loads──► app.bundle.js  (all screens, ~1.3 MB minified) │
 │                       app.bundle.css (all styles)                     │
 │                                                                       │
 │  Hash router:  #/prayer  #/quran  #/chat/new  #/fyp  #/premium ...    │
 │  On-device:    prayer-time maths (adhan.js), qibla, Hijri date        │
 │                                                                       │
 │  sw.js  = SERVICE WORKER (runs in the background, even when closed)   │
 │     • caches the app so it opens offline                              │
 │     • receives PUSH messages → shows notifications                    │
 │     • "✓ I prayed" button on the notification logs the prayer         │
 └───────────────────────────────┬──────────────────────────────────────┘
                                 │ HTTPS  (JSON to /api/..., files)
                                 ▼
               ROAR AI HOSTING (one container, node:24)
 ┌──────────────────────────────────────────────────────────────────────┐
 │  server.js  (Express web server)                                      │
 │   ├─ lib/security.js   headers, CSP, CSRF, rate limits, lockouts      │
 │   ├─ auth()            cookie "sid" → session → user                  │
 │   ├─ core routes       /api/register /api/login /api/me /api/prayer.. │
 │   ├─ lib/*.js          big subsystems (alim, fyp, social, monetize..) │
 │   └─ lib/features/*.js 32 plug-ins (tahajjud, courses, budget ...)    │
 │                                                                       │
 │  Background loops (setInterval):                                      │
 │   • every 60 s: reminders tick → who needs a push right now?          │
 │   • every 20 s: save the database snapshot to S3                      │
 │   • every 3 h:  daily dated snapshot (30 kept)                        │
 │                                                                       │
 │  PGlite = Postgres running INSIDE this process (WASM)                 │
 └──────┬──────────────────┬──────────────────┬──────────────┬──────────┘
        │                  │                  │              │
        ▼                  ▼                  ▼              ▼
   S3 BUCKET          ROAR AI GATEWAY     WEB PUSH        PAYHERE / IPG
   db snapshots       (OpenAI-style API)  services        hosted checkout
   user uploads       chat, embeddings,   (Google FCM,    + "notify" webhook
   (videos, audio)    speech-to-text,     Apple, Mozilla)  back to server
                      text-to-speech
```

## 1.3 The three ideas that explain almost everything

### Idea 1: "Thin server, smart phone" for the core, "smart server" for the rest
- **Prayer times are computed on the phone** (`public/vendor/adhan.js` + `public/js/core.js → computeTimes()`). It costs nothing, works offline, and works anywhere in the world.
- Qur'an text, hadith, adhkar and duas ship as **static JSON files** (`public/data/*.json`, about 5 MB). They are downloaded once and cached.
- Anything that needs other people or secrets runs on the **server**: accounts, social, AI (the API key must never be on the phone), payments, push.

### Idea 2: One codebase, everything is a web page
There is no separate iOS or Android code. The same HTML/JS/CSS runs in Chrome, Safari, a desktop browser, and the installed PWA. That's why one person can ship ~555 routes and dozens of screens.

### Idea 3: Plug-ins on both sides
Each feature is a pair of files:
```
lib/features/tahajjud.js          ← server: tables + /api/tahajjud/* routes + push loop
public/js/features/tahajjud.js    ← client: screens for #/tahajjud...
CSS prefix thj-                   ← so its styles never clash with others
```
`server.js` loads every file in `lib/features/` automatically (lines ~787–789):
```js
for (const f of fs.readdirSync('lib/features').filter(f => f.endsWith('.js')).sort())
  require('./lib/features/' + f)(ctx);
```
*Plain English:* "for every file in that folder, run it and hand it the toolbox (`ctx`)." Module 3 explains what `ctx` is.

## 1.4 Size of the codebase (measured)
| Part | Lines |
|------|------:|
| Server (`server.js` + `lib/`) | ~10,200 |
| Client (`public/js/`) | ~11,900 |
| CSS | ~4,300 |
| API routes | ~555 |
| Database tables created | ~220 |
| Feature plug-ins | 32 server + 29 client |
| Static content data | 24 JSON files, ~5 MB |
| Whole `public/` folder (incl. media) | ~102 MB |

## 1.5 Check yourself
1. Why are prayer times calculated on the phone instead of the server? (cost, offline, privacy)
2. Name the four outside services the server talks to.
3. What does the service worker do when the app is closed?
