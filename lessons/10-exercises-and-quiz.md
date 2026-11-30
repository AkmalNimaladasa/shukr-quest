# Module 10: Exercises and quiz

## Part A: Hands-on exercises (use the real repo)
Clone: `gh repo clone AkmalNimaladasa/shukr-app && cd shukr-app && npm install`

1. **Find the plug-in loader.** Open `server.js`, search `readdirSync`. Write down what happens if a plug-in throws while loading. *(It's caught and logged; the server keeps running.)*
2. **Read one plug-in.** Open `lib/features/tahajjud.js`. List its 4 tables, 3 of its routes, and what its timer does.
3. **Run it locally.** `PORT=3322 node server.js`, open `http://127.0.0.1:3322`, register, then in DevTools → Network watch the `/api/me` call. Find the `sid` cookie in Application → Cookies. Why can't the page's JavaScript read it?
4. **Watch the service worker.** DevTools → Application → Service Workers. Tick "Offline", reload. What still works? (The shell, cached data.) What fails? (`/api` calls.)
5. **Trace a route.** Pick `#/tahajjud`. Find it in `public/js/features/tahajjud.js` `routes`, find the `api('/tahajjud/…')` calls, then find the matching `app.get('/api/tahajjud/…')` on the server.
6. **Build.** Run `bash build.sh`. Compare `public/js/app.js` with `public/app.bundle.js`. Why does the bundle look unreadable?
7. **Lighthouse.** In Chrome DevTools run Lighthouse → "Progressive Web App". Read the installability checks.
8. **Design exercise.** On paper, design the on-device adhan scheduler (Module 8.4): when do you reschedule? What if the user flies to another time zone? *(On app open, on location/settings change, on time-zone change event, daily background task.)*
9. **Decision exercise.** Write one paragraph to an investor explaining why Shukr is web-first with store wrappers instead of native code. Use Module 7.

## Part B: Quiz (25 questions)
1. What two halves is Shukr made of, and how do they talk?
2. Where are prayer times calculated, and name two benefits.
3. What is PGlite and where does it live?
4. How often is the live DB snapshot saved, and to where?
5. Name two limits of the PGlite + snapshot design.
6. What single env variable switches Shukr to a managed database?
7. What is `ctx`?
8. What three things does a typical plug-in define?
9. Why does every feature have its own CSS prefix?
10. What flags does the `sid` cookie carry, and what does each prevent?
11. Name three protections in `lib/security.js`.
12. What does `build.sh` produce, and why target Safari 12?
13. Why must there be no `build` script in package.json?
14. What is the difference between cache-first and network-first, and which does Shukr use for JS?
15. How does a data file update reach phones despite cache-first?
16. Describe the path of a prayer reminder from server to screen.
17. Why can't the PWA play the adhan as the notification sound?
18. What must an iPhone user do before PWA push works?
19. Where does the Alim AI key live, and why?
20. What is RAG in Alim's memory?
21. Why does the store build block Premium purchases, and how?
22. What is a TWA, and what proves domain ownership?
23. What is Capacitor, and what's the difference between bundling and loading the live URL?
24. What is Apple guideline 4.2, and how does Shukr satisfy it?
25. What should be done *before* a big store launch, even before native work?

## Answers
1. Server (Node/Express + DB) and client (JS in the browser/PWA); HTTPS JSON calls to `/api/...`.
2. On the phone (`adhan.js`, `computeTimes`): free, offline, private, works worldwide.
3. Postgres compiled to WebAssembly, running inside the Node server process.
4. Every 20 s to the app's S3 bucket (`db/shukr-pgdata.tar.gz`), plus daily snapshots for 30 days.
5. Only one server instance; up to ~20 s data loss on crash; RAM-bound; growing snapshot time.
6. `DATABASE_URL`.
7. The shared toolbox object (app, q, auth, pushUser, todayFor …) passed to every server module.
8. Prefixed tables, prefixed API routes, optional background timer (+ client routes/screens).
9. So feature styles never collide and silently restyle each other.
10. HttpOnly (JS can't steal it), Secure (HTTPS only), SameSite=Lax (not sent on cross-site posts → CSRF).
11. Any three: CSP, frame blocking, CSRF origin check, rate limits, login lockout, path-traversal blocking, hashed sessions.
12. `app.bundle.js/css` (one minified IIFE); older iPhones/in-app browsers white-screened on modern module syntax.
13. Roar runs `npm run build` on an Alpine image without bash, so the deploy fails.
14. Cache-first uses the saved copy; network-first tries fresh first. JS/HTML/CSS are network-first.
15. `data-versions.js` adds `?h=<hash>` to the URL, so a changed file has a new URL.
16. 60 s `tick()` → computes user's times → `once()` dedupe → `webpush.sendNotification` → push service → `sw.js` `push` → `showNotification`.
17. Web Push has no custom-sound option; the OS default sound plays.
18. Add the PWA to the Home Screen (iOS 16.4+) and grant permission from inside it.
19. Only on the server (env `ROAR_API_KEY`): anything on the phone can be extracted and abused.
20. Retrieve relevant past memories via embedding similarity and add them to the prompt.
21. Store rules require their billing for digital goods; store builds send `X-Shukr-Client`, the server 403s digital kinds, and CSS hides buy buttons.
22. An Android app that shows the PWA full-screen in Chrome; `/.well-known/assetlinks.json` with the signing-key SHA-256.
23. A native shell + plugins around a WebView; bundled = files inside the app (offline, review-safe, needs live updates); live URL = instant updates, more review risk and same-origin cookies.
24. Apps must offer more than a repackaged website; Shukr adds local adhan notifications, widgets, native push, haptics and share.
25. Own domain, managed Postgres, off-site backups, deploy the store-readiness branch, open developer accounts.

## Part C: Explain it back (the real test)
Close the notes and explain out loud, in 2 minutes each:
- How a prayer tick gets saved.
- Why the adhan is the best argument for a native app.
- The 4-step path from today's PWA to both stores.
