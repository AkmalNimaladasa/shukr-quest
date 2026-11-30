# Shukr: how it's built, and how to turn it into a mobile app

A study course written from the real Shukr source code (`AkmalNimaladasa/shukr-app`, checked out at `/opt/data/projects/shukr`, refreshed 30 November 2026; includes the TikTok share and Instagram auto-reply modules).

The goal: by the end you can explain how Shukr works to a developer or an investor, decide whether it needs an app-store app, and know exactly what has to happen to ship one.

## Who this is for
You don't need to be a programmer. Every technical word is explained the first time it appears, and again in `09-glossary.md`. Code snippets are short, and each one comes with a plain-English explanation.

## The modules (study in this order)

| # | File | What you'll learn | Time |
|---|------|-------------------|------|
| 1 | `01-big-picture.md` | What Shukr is made of, drawn as one diagram | 20 min |
| 2 | `02-tech-stack.md` | Each technology, why it was picked, and what it could be swapped for | 30 min |
| 3 | `03-backend.md` | The server: plug-ins, database, logins, security, AI, push, payments | 45 min |
| 4 | `04-frontend.md` | The app on the phone: screens, router, bundle, service worker, offline | 40 min |
| 5 | `05-walkthroughs.md` | Four real actions traced end to end (log a prayer, adhan push, ask Alim, buy Premium) | 30 min |
| 6 | `06-build-test-deploy.md` | How code becomes the live app: build, tests, GitHub, Roar | 20 min |
| 7 | `07-pwa-vs-native.md` | **Does Shukr really need an app-store app?** An honest answer | 30 min |
| 8 | `08-mobile-app-roadmap.md` | **How to make it a mobile app**, step by step (Android and iOS) | 45 min |
| 9 | `09-glossary.md` | Every term in one place | reference |
| 10 | `10-exercises-and-quiz.md` | Hands-on exercises plus a 25-question quiz with answers | 60 min |

`Shukr-Study-Guide.html` contains all of the above as one page that opens in any browser and can be printed.

## The short version
1. **Shukr is one web app with two halves.** The **server** (Node.js + Express) stores data and does the heavy work (AI, push notifications, payments). The **client** (plain JavaScript in the browser) draws every screen. They talk over HTTPS with JSON.
2. **It is a PWA (Progressive Web App).** It installs from the browser, works offline, and receives push notifications, all without an app store.
3. **The database is unusual.** PGlite (a full Postgres database running *inside* the Node process) is saved to an S3 bucket every 20 seconds. That's cheap and simple, but it means only one server can run at a time. Module 3 explains why that matters at scale.
4. **Features are plug-ins.** There are 32 server modules in `lib/features/` and 29 client modules in `public/js/features/`, each owning its own routes, tables and CSS prefix.
5. **Is native needed?** It isn't needed for the app to *work*. For Shukr to *succeed at scale* (500M-downloads ambition, iPhone users, a reliable adhan) an app-store presence is close to required. The cheapest way there is to **wrap the existing web app** rather than rewrite it: a TWA for Android (already prepared in `store/`) and Capacitor for iOS.

## How to study
- Read a module, then open the real file it points to (paths are given everywhere) and find the thing described.
- Do the matching exercise in module 10 before moving on.
- When something is unclear, look it up in the glossary first.
