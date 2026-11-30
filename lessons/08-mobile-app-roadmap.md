# Module 8: How to turn Shukr into a mobile app (step by step)

Two tracks. **Track 1 (Android TWA)** is quick and already half done. **Track 2 (Capacitor, iOS + Android)** is the real native app.

Before both: **Step 0, the foundations.**

---
## Step 0: Foundations (do these first, whatever track)
1. **Own domain.** Put Shukr on e.g. `shukr.app` (Roar custom domain). Android's TWA is bound to one domain, and changing it later means a new release. Also nicer in the store listing.
2. **Managed Postgres.** Set `DATABASE_URL` (Neon/Supabase/RDS), migrate the PGlite data once (`pg_dump` from a PGlite snapshot → restore). That removes the one-server limit and the 20-second data-loss window before store traffic arrives.
3. **Off-site backups** of DB + uploads.
4. **Merge `origin/main` store-readiness work** (already done in git: `lib/features/legal.js`, `lib/pay-providers.js`, `store/`, the `X-Shukr-Client` guard, AI consent, full account deletion) and deploy it.
5. **Accounts:** Google Play Console (Terminus org, $25) and Apple Developer (Terminus org, $99/yr, needs D-U-N-S). Bundle/package id **`app.shukr`**, forever.
6. **Store assets:** icon 512 px, feature graphic 1024×500 (Play), screenshots (phone, 6.7" and 6.5" iPhone, optional tablet), short and long description, privacy policy URL `/privacy`, deletion URL `/delete-account`, support URL `/support`, a demo reviewer account.

---
## Track 1: Android Trusted Web Activity (TWA)
**What a TWA is:** a tiny Android app that opens your website in **full-screen Chrome** with no address bar. Android proves you own the site through a file on it (`/.well-known/assetlinks.json`). Push, cache, everything else is the same PWA.

```
Play Store app "Shukr" (app.shukr, ~1 MB)
   └─ launches Chrome custom tab in TWA mode → https://shukr.app/?client=play
           └─ verifies assetlinks.json (SHA-256 of signing key) → hides URL bar
```
### Steps (runbook in `store/README.md`)
1. Install tools: `npm i -g @bubblewrap/cli` (it downloads JDK 17 + Android SDK).
2. In `store/android/twa-manifest.json` replace `HOST` with the domain.
3. `bubblewrap build` → `app-release-bundle.aab` and `android.keystore`. **Back up the keystore and passwords.** (With Play App Signing on, Google holds the final key, but you still need the upload key.)
4. Play Console → Create app → **Internal testing** → upload `.aab`.
5. Copy the **App signing key SHA-256** (Play Console → App integrity) into Roar env `TWA_SHA256` → redeploy → check `https://HOST/.well-known/assetlinks.json`. If this is wrong, the app shows a browser bar.
6. Fill in the Data safety form (answers prepared in `store/README.md`), content rating questionnaire (13+), target audience, ads declaration.
7. Closed testing → Production. Review usually takes hours to a few days.

**What the app does differently:** `startUrl` has `client=play` → `core.js storeClient` → `X-Shukr-Client: play` header → server blocks digital purchases (Play policy) and the `.store-app` CSS hides buy buttons.

**Limits:** same as the PWA (no adhan sound, server push). That's why Track 2 follows.

---
## Track 2: Capacitor (iOS + Android)
**What Capacitor is:** a native app shell (Xcode project for iOS, Android Studio project for Android) that runs your web app in a WebView **and** gives JavaScript access to native features through plugins. Your existing JS stays. You add calls like `LocalNotifications.schedule(...)`.

```
Native shell (Swift/Kotlin, generated)
 ├─ WebView ─ runs Shukr's index.html + app.bundle.js
 │             └─ window.Capacitor.Plugins.LocalNotifications … (bridge)
 ├─ Plugins: local-notifications, push-notifications, geolocation, haptics,
 │           share, status-bar, splash-screen, app, preferences
 └─ Native extras: iOS WidgetKit widget, Android Glance widget, adhan sound files
```

### 8.1 Pick the loading strategy
| | A. Bundle the web files in the app | B. Load the live URL (`server.url`) |
|---|---|---|
| How | `npx cap copy` puts `public/` into the binary | Shell opens `https://shukr.app` |
| Offline first launch | ✅ | ⚠️ needs network once (then SW cache) |
| Updates | Store release, **or** live-update service (Capgo, Appflow) | Instant on every deploy |
| Apple review | ✅ preferred | ⚠️ more risk of the 4.2 "just a website" rejection, mitigated by real native features |
| Cookies/auth | Origin is `capacitor://localhost` → cross-site → switch to **Bearer token** | Same origin, cookies work |

**Suggested:** **A (bundled) + a live-update service** on iOS for review safety. B is acceptable on Android.

### 8.2 Server changes needed for option A
1. **Auth by token:** `auth()` already accepts `Authorization: Bearer`. Add a login response mode that returns the token for native clients and stores it in Keychain/Keystore (`@capacitor/preferences` or a secure-storage plugin). In `core.js api()`, when `window.Capacitor` exists, prefix `https://shukr.app` to `/api` paths and send the Bearer header.
2. **CORS:** allow origins `capacitor://localhost` and `https://localhost` for `/api` (today the server deliberately sends no CORS headers).
3. **CSRF:** Bearer requests already bypass the origin check. Keep it that way.
4. **CSP:** `connect-src` needs the API domain (already allows `https:`).
5. **Client flag:** send `X-Shukr-Client: ios|android-native` to apply store payment rules.

### 8.3 Project setup (commands)
```bash
cd shukr-mobile               # new repo or a /mobile folder
npm init -y
npm i @capacitor/core @capacitor/cli @capacitor/ios @capacitor/android \
      @capacitor/local-notifications @capacitor/push-notifications \
      @capacitor/geolocation @capacitor/haptics @capacitor/share \
      @capacitor/status-bar @capacitor/splash-screen @capacitor/app @capacitor/preferences
npx cap init Shukr app.shukr --web-dir=www
# copy the built web app (index.html, app.bundle.*, sw.js, data/, icons/ …) into www/
npx cap add ios && npx cap add android
npx cap sync
```
`capacitor.config.json` (sketch):
```json
{ "appId": "app.shukr", "appName": "Shukr", "webDir": "www",
  "plugins": { "LocalNotifications": { "smallIcon": "ic_stat_shukr", "sound": "adhan_short.wav" },
               "SplashScreen": { "backgroundColor": "#FFF7F1" } } }
```

### 8.4 The killer feature: on-device adhan
```js
// native-adhan.js (only runs inside Capacitor)
import { LocalNotifications } from '@capacitor/local-notifications';
export async function scheduleAdhan(days = 7) {
  await LocalNotifications.requestPermissions();
  await LocalNotifications.cancel({ notifications: (await LocalNotifications.getPending()).notifications });
  const list = [];
  for (let d = 0; d < days; d++) {
    const date = addDays(new Date(), d);
    const t = computeTimes(date);                 // ← already exists in core.js
    for (const p of ['fajr','dhuhr','asr','maghrib','isha']) {
      if (t[p] > new Date()) list.push({ id: d*10 + idx(p), title: `${name(p)} time`,
        body: 'Hayya ʿala-s-salah', schedule: { at: t[p], allowWhileIdle: true },
        sound: p === 'fajr' ? 'adhan_fajr.wav' : 'adhan_short.wav',
        channelId: 'adhan', actionTypeId: 'prayer', extra: { url: '#/prayer?adhan=' + p } });
    }
  }
  await LocalNotifications.schedule({ notifications: list });
}
// re-run on app open, on settings change, and from a background task
```
Platform notes:
- **iOS:** max **64 pending** local notifications (5 prayers × 12 days fits), sound file ≤ **30 s** in the app bundle (`.caf/.wav/.aiff`). For a full adhan, open the app on tap and play it there.
- **Android:** create a notification **channel** "Adhan" with the sound; use exact alarms (`SCHEDULE_EXACT_ALARM` / `USE_EXACT_ALARM` permission, justify it as an alarm/prayer clock in the Play declaration); for full-length adhan use a foreground media service.
- Turn **off** the server-side prayer Web Push for native users (flag on the push subscription) to avoid double notifications. Keep server push for social, nudges and Tahajjud buddies.

### 8.5 Native push (for social/nudges)
- Android: **Firebase Cloud Messaging (FCM)** (free). iOS: **APNs** (via FCM or directly). The plugin gives a device token → `POST /api/push/subscribe {native:'fcm', token}`.
- Server: extend `pushUser()` in `lib/reminders.js` with a second sender (`firebase-admin` or HTTP v1 API) beside `web-push`. Same payloads, so all the existing features work unchanged.

### 8.6 Widgets (native code, small)
- iOS: a WidgetKit extension (Swift, ~150 lines) showing next prayer + countdown; the app writes tomorrow's times into a shared **App Group** container.
- Android: a Glance/AppWidget (Kotlin) reading the same values from SharedPreferences.

### 8.7 Other polish
Status bar colour per theme, splash screen, haptics on dhikr taps, native share sheet, deep links (`https://shukr.app/#/…` → app via Universal Links / App Links), "Rate us" prompt, Siri Shortcut "Next prayer" (via App Intents, later).

### 8.8 Payments in the app
- Default: digital purchases blocked in the app (already built). Users who bought on the web get Premium in the app automatically, because it's the same account.
- Later: **RevenueCat** + Play Billing / Apple IAP → its webhook → a new adapter that calls the same `ctx.onPaid['prp-sub']`. Price in-app plans higher (or accept the lower margin) to cover the 15–30%.

### 8.9 Build and release pipeline
```
GitHub push (mobile repo) → Codemagic / GitHub Actions
   Android: ./gradlew bundleRelease → .aab → Play internal track
   iOS:     xcodebuild archive (cloud Mac) → TestFlight → App Review → release
```
Signing: Android upload keystore (secret in CI); iOS distribution certificate + provisioning profile (App Store Connect API key in CI).

### 8.10 Store review checklist (both)
- [ ] Privacy policy, terms, support, account deletion inside the app **and** on the web
- [ ] Data safety / privacy nutrition labels match reality (location, mic, camera, UGC, AI)
- [ ] UGC: report, block, filter, moderation queue (built)
- [ ] Generative AI: consent + report (built)
- [ ] No digital goods sold via own IPG in the app (built: guard)
- [ ] Permission prompts explain why (location for prayer times, mic for tajweed…) via `Info.plist` usage strings
- [ ] Demo account in review notes
- [ ] Age rating 13+ / 17+ depending on UGC & DMs
- [ ] iOS: real native features present (guideline 4.2)
- [ ] Android: exact-alarm declaration, notification permission (Android 13+), target SDK = current requirement

## 8.11 A realistic plan
| Week | Work |
|---|---|
| 0 | Domain, managed Postgres, off-site backup, deploy store-readiness branch, open developer accounts |
| 1 | Android TWA → internal testing → production |
| 2–3 | Capacitor project, token auth + CORS, bundle loading, splash/status bar/haptics/share |
| 3–4 | On-device adhan scheduler + channels + sounds; FCM/APNs push in `pushUser()` |
| 5 | iOS widget + Android widget; deep links |
| 6 | TestFlight beta, fixes, App Review; Android Capacitor build replaces the TWA (same `app.shukr`, same signing key → normal update) |
