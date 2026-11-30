# Module 9: Glossary

| Term | Meaning |
|---|---|
| **API** | The list of URLs the server answers (`/api/prayer` …). The app and server talk through it |
| **APNs** | Apple Push Notification service. Delivers pushes to iPhones |
| **App Group** | iOS shared storage between an app and its widget |
| **assetlinks.json** | File on your site proving to Android that the TWA app and the domain have the same owner |
| **Bearer token** | A login token sent in the `Authorization` header instead of a cookie. Used by native apps and API keys |
| **Bubblewrap** | Google's command-line tool that builds a TWA from a PWA manifest |
| **Bundle (JS)** | Many source files merged into one optimised file (`app.bundle.js`) |
| **Cache-first / network-first** | Service-worker strategies: use the saved copy first vs try the internet first |
| **Capacitor** | Framework that wraps a web app in a native iOS/Android shell with plugins for native features |
| **CDN** | Servers worldwide that cache files close to users |
| **CI** | Continuous Integration: robots that build and test every code push (GitHub Actions) |
| **CORS** | Browser rule controlling which other origins can call your API |
| **CSP** | Content-Security-Policy: header listing which scripts/sources a page may load. Blocks injected code |
| **CSRF** | Attack where another site makes your browser perform actions on Shukr. Blocked by origin checks + SameSite cookies |
| **ctx** | Shukr's shared server toolbox object passed to every module |
| **Embedding** | A list of numbers representing the meaning of text. Similar meanings give close numbers. Used for Alim's memory |
| **esbuild** | Fast bundler/minifier used by `build.sh` |
| **Express** | Node.js web framework that maps URLs to handler functions |
| **FCM** | Firebase Cloud Messaging: Google's push service (Android, and can relay to iOS) |
| **Hash router** | Navigation using the `#/path` part of the URL, handled entirely in the browser |
| **HttpOnly / Secure / SameSite** | Cookie flags: hidden from JS / HTTPS only / not sent from other sites |
| **IAP / Play Billing** | Apple's and Google's mandatory in-app payment systems for digital goods |
| **IIFE** | A bundle format that runs immediately as one script (works on old browsers) |
| **IPG** | Internet Payment Gateway, e.g. PayHere |
| **Local notification** | A notification scheduled by the app on the device itself (no server). The key to a reliable adhan |
| **Manifest** | `manifest.webmanifest`: describes the PWA (name, icons, colours, shortcuts) |
| **Maskable icon** | Icon with safe padding so Android can crop it to any shape |
| **Minify** | Shrink code by removing spaces and shortening names |
| **Node.js** | JavaScript runtime for servers |
| **PGlite** | PostgreSQL compiled to WebAssembly, running inside the Node process |
| **Plug-in (feature module)** | A self-contained feature file pair (server + client) with its own tables, routes and CSS prefix |
| **PWA** | Progressive Web App: a website that installs, works offline and receives push |
| **RAG** | Retrieval-Augmented Generation: look up relevant facts, then give them to the AI with the question |
| **Route** | One URL + method the server handles, e.g. `POST /api/prayer` |
| **S3** | Object storage for files (DB snapshots, uploads) |
| **Service worker** | Background script for the site: caching, push, notification clicks |
| **Session** | Server record that a given token = a logged-in user |
| **SPA** | Single-Page App: one HTML page; JS swaps screens |
| **SQL** | Language for querying databases |
| **TWA** | Trusted Web Activity: Android app that shows your PWA full-screen in Chrome |
| **TURN** | Relay server that helps WebRTC calls through strict firewalls |
| **VAPID** | Key pair that signs Web Push messages so push services know they're from you |
| **WASM** | WebAssembly: fast compiled code that runs in browsers and Node (how PGlite works) |
| **WebRTC** | Browser tech for direct phone-to-phone audio/video |
| **WebView** | A browser engine embedded inside a native app (what Capacitor uses) |
| **Web Push** | Standard browser push notifications delivered via the browser vendor's push service |
| **Widget** | Small live panel on the home/lock screen. Native only |
