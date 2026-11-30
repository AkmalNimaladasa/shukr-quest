# Module 2: The tech stack, piece by piece

For each technology: **what it is**, **what Shukr uses it for**, **why it was chosen**, and **what it would be swapped for** at bigger scale.

## 2.1 Server side

| Tech | What it is | Used for in Shukr | Why | Swap at scale |
|------|-----------|-------------------|-----|---------------|
| **Node.js** (≥18, Roar runs node 24) | Runs JavaScript on a server | The whole backend | Same language as the front end, so one person can write both | Stays |
| **Express 4** | Minimal web framework: "when a request hits URL X, run function Y" | All ~555 routes (`/api/...` and pages) and static file serving | Simplest, most documented option | Stays (or Fastify for speed) |
| **PGlite** (`@electric-sql/pglite`) | Real PostgreSQL compiled to WebAssembly, running *inside* Node | The database when `DATABASE_URL` is not set (that's live today) | Zero cost, zero setup, real SQL | **Managed Postgres** (Neon, Supabase, RDS). The code already supports it: set `DATABASE_URL` and `pg` is used instead |
| **pg** | The standard Postgres driver | The managed-database path | Standard | Stays |
| **@aws-sdk/client-s3** | Talks to S3-compatible storage | DB snapshots (`db/`), user uploads, course media (`crs/`) | Roar gives each app a bucket | Stays; add a CDN in front |
| **web-push** | Sends Web Push messages (VAPID-signed) | Prayer/adhan reminders, nudges, social notifications | Free, no Firebase account needed | Add **FCM/APNs** for native apps (Module 8) |
| **adhan** | Prayer-time astronomy library | Server-side times for push scheduling (and `public/vendor/adhan.js` on the phone) | Accurate, MIT-licensed, every calculation method | Stays |
| **tz-lookup** | GPS → time zone | Correct prayer times for a searched city | Offline, free | Stays |
| **geomagnetism** | Magnetic declination | Accurate Qibla compass | Free | Stays |
| **ffmpeg-static** | Video/audio processing tool | Cleaning tajweed recordings, video editor renders, audio studio | Industry standard | Move heavy renders to a job queue/worker |
| **nodemailer** | Sends email over SMTP | Password reset codes | Standard | A transactional email service (Postmark, SES) |
| **Roar AI gateway** | OpenAI-compatible API (`ROAR_BASE_URL`) | Alim chat, embeddings (memory), speech-to-text (`whisper-large-v3-turbo`), TTS (`tts-1`), UI translation | One key, many models, billed to Roar credit | Stays; the `aiGuard()` caps protect cost |
| **PayHere / IPG adapter** | Hosted payment page + webhook | Premium, courses, marketplace, freelance | Sri Lankan merchant availability | Any IPG: add an adapter in `lib/pay-providers.js` |

## 2.2 Client side (in the phone's browser)

| Tech | What it is | Used for | Why |
|------|-----------|----------|-----|
| **Vanilla JavaScript (ES modules)** | Plain JS, **no React/Vue** | Every screen is a function that writes HTML into `#app` | No framework to learn or update; small; fast boot on cheap Android phones |
| **esbuild** | A very fast bundler | `build.sh` merges ~60 JS modules into one `app.bundle.js` (IIFE, targets Safari 12 / Chrome 64) | Older iPhones and in-app browsers showed a **blank screen** with raw modern modules. One old-syntax bundle fixed it |
| **Hand-written CSS** | One `styles.css` + feature CSS with prefixes (`thj-`, `crs-`, `mkp-` …) | Look and feel, light/dark theme via CSS variables (`--surface`, `--text`, `--accent` …) | No Tailwind build step, full control |
| **Service Worker** (`public/sw.js`) | A background script the browser keeps for the site | Offline cache, push notifications, notification buttons, share target | It's what makes a website into an "app" |
| **Web App Manifest** (`manifest.webmanifest`) | JSON that describes the app | Name, icons, colours, standalone mode, home-screen shortcuts, "Share to Shukr" | Required for "Install app" |
| **Web APIs** | Built into the browser | Geolocation (prayer location), DeviceOrientation (qibla), getUserMedia (mic/camera for tajweed, video, calls), WebRTC (calls), Wake Lock, Web Share, Notifications | Free native-like abilities, though **weaker on iOS** (Module 7) |
| **Intl API** | Built-in dates/numbers | Hijri calendar (`islamic-umalqura`), time zones | Free, no library |

## 2.3 Hosting and tools

| Tech | Role |
|------|------|
| **Roar AI** | Hosts the container (`node:24-alpine`), gives an S3 bucket, env vars, AI gateway, logs, deploy API. App id `e7e0ccd1-…`, URL `shukr-1467.roarai.app` |
| **GitHub** `AkmalNimaladasa/shukr-app` (private) | Source of truth. Every deploy is a commit |
| **GitHub Actions** (`.github/workflows/ci.yml`) | On every push/PR: syntax check, build bundle, run tests, scan for secrets |
| **node:test** | Built-in Node test runner; tests in `tests/*.cjs` plus API scripts |
| **Bubblewrap** (prepared) | Builds the Android TWA from `store/android/twa-manifest.json` |

## 2.4 What Shukr deliberately does NOT use, and why
- **No React/Next.js.** Less to break, smaller bundle. The cost: big view files (e.g. `views-fyp.js`) and manual DOM handling.
- **No native code.** One codebase. The cost: iOS limits (Module 7).
- **No paid map, SMS or prayer-time APIs.** OpenStreetMap, Google Maps *links* (free) and on-device maths. That matters at 500M users, where every metered call multiplies.
- **No Firebase.** Web Push with VAPID is free and vendor-neutral.

## 2.5 The big trade-off to understand: PGlite + snapshots
```
  Node process ──► PGlite (database in memory/WASM)
                       │ every 20 s: tar.gz whole data dir
                       ▼
                 S3: db/shukr-pgdata.tar.gz   (+ db/daily/…, 30 days)
  On restart: download snapshot → PGlite.create({ loadDataDir })
```
**Good:** costs nothing, no database server, real Postgres SQL, easy backups.

**Limits:**
1. **One server only.** Two copies of the app would each have their own database. You can't scale horizontally.
2. **Up to ~20 s of writes can be lost** if the container crashes between snapshots.
3. **Memory.** The whole DB lives in the container's RAM (the dev container has a 2 GB cap; the skill notes show OOM issues).
4. **Snapshot size grows** with users, so saves get slower.

**The exit is already built:** set `DATABASE_URL` to a managed Postgres and `server.js` switches to `pg.Pool` (lines ~37–40). Do this **before** a big store launch. It's the single most important scaling step, more important than native vs PWA.
