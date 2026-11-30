# Launch Day: publishing Shukr to Google Play and the App Store

This level is the checklist you need before pressing "Publish". It comes from the real runbook in the Shukr repo (`store/README.md`).

## The one idea to remember
**The store apps are thin shells around the live web app.** You are not building a second app. Android gets a TWA (the website shown full-screen by Chrome, with no address bar). iOS gets a Capacitor shell (a native wrapper with a WebView inside, plus native pieces such as local notifications). Because the shells load Shukr's web code, **every web deploy updates the store apps too**, with no store review for normal changes.

```
 Play Store app (TWA)  ─┐
 App Store app (Capacitor)─┼──►  https://<your domain>  ──►  Shukr server (Node + Express)
 Browser / installed PWA ─┘                                   database + S3 bucket on Roar
```
Plain English: three doors, one house. Fix the house once and every door sees the fix.

## Step 0: things you must decide before building
| Decision | Why it must come first |
|---|---|
| **Package / bundle id = `app.shukr`** | It can **never** change after the first upload. It has no company name in it, so it moves with the app if you transfer it later |
| **Own domain** (e.g. shukr.app) | The Android app is locked to one domain through Digital Asset Links. Moving from `shukr-1467.roarai.app` later means a new store release |
| **Managed database** (`DATABASE_URL`) | Today's PGlite runs as one copy saved every 20 s. Store traffic needs a real Postgres that survives crashes and can scale |
| **Off-site backup** | User data and its 30 daily snapshots live in the same Roar bucket. One delete loses everything |
| **Developer accounts** | Google Play: $25 once. Apple: $99 per year and the org needs a D-U-N-S number. Both are under **Terminus (Pvt) Ltd** for now |

## Who owns the app (now and later)
- **Now:** published by Terminus's org accounts, taking payments through Terminus's IPG (internet payment gateway).
- **Later:** you register your own business, open your own accounts, then **app-transfer** both listings. Google takes about 2 business days; on Apple you accept within 60 days.
- Users and data don't move, because they live on Shukr's server, not with Terminus. Only env settings change: `LEGAL_ENTITY`, `SUPPORT_EMAIL`, `PAY_PROVIDER` and the IPG keys.

## Android: the TWA track (prepared in `store/android/`)
1. Put the final domain into `twa-manifest.json`.
2. `bubblewrap build` makes the `.aab` file you upload, plus `android.keystore`. **Back up the keystore and its passwords.**
3. Play Console → Create app → upload to **Internal testing** first, then Production.
4. Copy the **app signing SHA-256** from Play Console into the Roar env `TWA_SHA256` and redeploy. The server then serves `/.well-known/assetlinks.json`.
5. If assetlinks is wrong, the app opens **with a browser address bar**. That's the classic TWA mistake.

## iOS: the Capacitor track (next, not built yet)
- Wraps the bundled web files and adds native plugins: **local notifications for the adhan** (scheduled on the phone with the adhan sound), push through APNs, splash screen, haptics and share.
- Built in the cloud on **Codemagic** (free macOS minutes), so you don't need a Mac. Then TestFlight beta → App Review.
- Apple rule **4.2 (minimum functionality)**: an app that is "just a website" gets rejected. The native adhan, widgets and push are what get Shukr through.

## Money: the rule that gets apps rejected
- Store rules: **digital goods** (Premium, courses, coins, add-ons) bought inside a store app must use Google Play Billing / Apple In-App Purchase, which take a 15% fee.
- Shukr's answer is already built. Store builds send the header `X-Shukr-Client: play` or `ios`. The server then **refuses digital purchases with 403**, and the app hides the buy buttons. Users buy Premium on the website instead.
- **Real-world services** between people (freelance orders, scholar consultations) may keep using the IPG. They're listed in `STORE_EXTERNAL_KINDS`.

## The pages and forms both stores ask for
| They ask for | Shukr has |
|---|---|
| Privacy policy URL | `/privacy` |
| Account deletion | in-app + `/delete-account` page |
| Support URL | `/support` |
| Terms | `/terms` |
| Data safety form | Name, email, location, user content, audio, purchases, diagnostics. Not sold, no third-party ads or tracking, encrypted in transit |
| Generative AI | Alim asks for consent before first use, and answers can be reported |
| User-generated content | Report + block on posts, comments, DMs, accounts, listings and more, a profanity filter, and an admin queue |
| Age rating | 13+ (Apple may say 16+ because of DMs) |
| Reviewer login | A demo account written in the review notes |

## The realistic order
1. Domain + managed Postgres + off-site backup + developer accounts
2. Android TWA → internal testing → production (about a week)
3. Capacitor iOS + Android with the on-device adhan, native push, then widgets (about 4–5 weeks)
4. TestFlight → App Review. The Android Capacitor build replaces the TWA as a normal update, because it has the same `app.shukr` and the same signing key
