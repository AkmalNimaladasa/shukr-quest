# Module 4: The client (what runs on the phone)

File map:
```
public/index.html          the only HTML page: boot guard + <div id="app"> + scripts
public/js/app.js           entry: login screen, boot(), router table
public/js/core.js          shared toolbox: api(), state, shell(), icons I.*, toast, computeTimes …
public/js/views-*.js       big screen groups (daily, worship, knowledge, alim, fyp, money …)
public/js/features/*.js    29 plug-in screen modules; features/index.js lists them
public/app.bundle.js/.css  BUILT output that phones actually load (never edit by hand)
public/sw.js               service worker
public/manifest.webmanifest
public/data/*.json         Qur'an, hadith, adhkar, duas, names … (static content)
public/vendor/adhan.js     prayer-time library for the browser
```

## 4.1 It's a Single-Page App (SPA)
There is **one** HTML page. Moving between "pages" never reloads. JavaScript swaps the contents of `<div id="app">`.

### The hash router
URLs look like `https://…/#/prayer`, `#/quran/2`, `#/tahajjud/guide?tab=how`. The part after `#` is the **hash**; changing it doesn't contact the server.
```
location.hash changes ─► 'hashchange' event ─► router() in app.js
   ─► walk the route table: [ /^\/prayer$/, viewPrayer ], [ /^\/quran\/(\d+)$/, viewSurah ], …
   ─► FEATURE_ROUTES() from features/index.js adds every plug-in's routes
   ─► call the matching view function (match, URLSearchParams)
```
A **view** is just a function:
```js
export async function viewTahajjud(m, q) {
  const app = shell('Tahajjud', { back: '#/' });  // header + empty main area
  app.innerHTML = `<div class="thj-hero">…</div>`; // draw
  const data = await api('/tahajjud/me');           // fetch from server
  // fill in, attach click handlers
}
```
Why the hash and not `/prayer`? Because the server then only ever serves `index.html`, a deep link can't 404, and the service worker caches a single page.

## 4.2 Talking to the server: `api()` in core.js
```js
api('/prayer', { body: { prayer: 'asr', status: 'ontime' } })
  → fetch('/api/prayer', POST, JSON, cookie sent automatically)
  → 401? → log out and show login
  → error JSON? → throw Error(message) → shown as a toast
```
On origin/main, `api()` also adds `X-Shukr-Client: play|ios` when running inside a store build (`storeClient`), so the server can apply store payment rules.

## 4.3 State
`state` in core.js holds `user` (incl. settings), `ai`, `vapid`, `flags`. It's loaded once at `boot()` from `GET /api/me`. Gotcha: after changing settings via the API, a screen opened immediately may show old data, so reload.

Small client preferences use `localStorage` (`LS.get/LS.set`).

## 4.4 Why a bundle? (`build.sh`)
```
node scripts/data-hashes.js          → fingerprints data files (cache busting)
esbuild js/app.js --bundle --format=iife --target=es2017,safari12,chrome64 --minify
esbuild styles.css --minify
stamp ?v=<timestamp> into index.html and sw.js
```
- **Bundle**: ~60 files → 1 file, so one download.
- **Target safari12**: rewrites modern syntax so older iPhones and in-app browsers (Instagram, TikTok webviews) don't white-screen.
- **Minify**: shorter names → smaller file. Downside: bugs in shared variables only show at runtime.
- **`?v=` stamp**: forces phones to fetch the new bundle after each deploy.

## 4.5 The boot guard (index.html)
A tiny inline **ES5** script shows a spinner and, if the app hasn't started in 6 s, a **"Repair & reload"** button (clears caches). It has to be ES5 so it runs even where the bundle fails, and it's the only inline script, allowed by its hash in the CSP.

## 4.6 The service worker (`public/sw.js`), line by line in plain English
| Event | What Shukr does |
|---|---|
| `install` | Pre-cache the shell: `/`, the bundle, adhan.js, manifest, icon, key data files (with `?h=` hashes) |
| `activate` | Delete old caches, take control immediately |
| `fetch` (POST `/share-target`) | "Share to Shukr" from another app: stash shared files in a cache, open `#/create` |
| `fetch` (GET) | `/api`, `/ugc`, range requests → straight to network. `/data/`, `/audio/`, `/icons/`, fonts → **cache-first**. HTML/JS/CSS → **network-first**, cached copy if offline |
| `push` | Show notification; for adhan, add "▶ Play adhan / Dismiss", and tell open windows to play it |
| `notificationclick` | "✓ I prayed" → `POST /api/prayer` straight from the notification; otherwise focus/open the app at the right URL |

**Caching strategies:**
- *Network-first* = always try fresh, fall back to cache. Used for code, so users get updates.
- *Cache-first* = use the saved copy and only download if missing. Used for big data that rarely changes. To push a change, the file's URL must change, which is what `data-versions.js` / `?h=hash` does. Always load data through `loadJSON()`/`dataUrl()`.

## 4.7 The manifest
`display: standalone` (no browser bar), `orientation: portrait`, icons incl. **maskable** (safe for Android's round/squircle masks), **shortcuts** (long-press icon → Dhikr, Ask Alim, Journal, Quran), **share_target**. The Android TWA reuses this file.

## 4.8 Install flow (`public/js/install.js`)
- Android/Chrome: catch `beforeinstallprompt` → custom "Get the Shukr app" button → native install dialog.
- iOS Safari: no prompt API. Shukr has to *teach* "Share → Add to Home Screen". That friction is part of the native-app argument.

## 4.9 Styling system
- CSS variables for theme: `--surface`, `--surface-2`, `--text`, `--text-2`, `--text-3`, `--border`, `--accent`. Dark mode swaps the values.
- One prefix per feature (`thj-`, `crs-`, `sdq-`) so features never restyle each other.
- No emoji in UI chrome (missing-font tofu boxes); inline SVG icons `I.*` instead.

## 4.10 Device features used from the browser
| Need | Web API | iOS PWA? | Android PWA? |
|---|---|---|---|
| Location for prayer times | Geolocation | ✅ | ✅ |
| Qibla compass | DeviceOrientation | ✅ (needs permission tap) | ✅ |
| Mic (tajweed, voice Alim) | getUserMedia | ✅ | ✅ |
| Camera/video create | getUserMedia + MediaRecorder | ✅ (codec quirks) | ✅ |
| Calls | WebRTC | ✅ in foreground | ✅ |
| Push | Push API | ⚠️ only if installed to Home Screen, iOS 16.4+ | ✅ |
| Custom notification sound (adhan) | — | ❌ | ❌ |
| Background audio when locked | — | ⚠️ unreliable | ⚠️ |
| Home-screen widget | — | ❌ | ❌ |
| Siri / Google Assistant | — | ❌ (only via Shortcuts + API key) | ❌ |
