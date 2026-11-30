# Module 5: Four real actions traced end to end

Tracing a request is the fastest way to understand a system. For each one, follow the arrows and open the files.

---
## Walkthrough A: User taps "✓ Asr" in the prayer tracker
```
1. Phone   views-worship.js / features/quick-prayer.js
           button click → api('/prayer', {body:{prayer:'asr', status:'ontime', day:'2026-11-26'}})
2. Network POST https://shukr-1467.roarai.app/api/prayer   Cookie: sid=…
3. Server  security.js: same-origin? rate limit ok? JSON content-type?
           express.json parses body (≤256 KB)
           auth(): hash(sid) → sessions → users row → req.user
           handler: validate prayer name/status → day = given day or todayFor(user)
           q('INSERT … ON CONFLICT (user_id,day,prayer) DO UPDATE …')
           also feeds XP / quests / streaks (they read these tables)
4. Server  res.json({ ok:true, … })
5. Phone   update the ring/tick UI, maybe a toast, haptic vibrate
6. Later   the 20-second snapshot copies the DB (incl. this row) to S3
```
**Lesson:** the phone never writes to the database directly. Every write goes through an authenticated, validated route.

---
## Walkthrough B: The Asr adhan notification
```
1. Earlier  user enabled reminders → browser asked permission → pushManager.subscribe()
            → POST /api/push/subscribe → push_subs row
2. 15:12    reminders.js tick() (every 60 s) → for this user: compute today's times
            (adhan lib + their lat/lng, method, tz) → Asr = 15:12 → once(user,'asr',day)
3.          webpush.sendNotification(sub, {title:'Asr time', adhan:'makkah', actions…})
            → Apple / Google push service → device
4. Phone    sw.js 'push' → showNotification(… actions ▶ Play adhan / Dismiss)
            if the app window is open → postMessage → app plays the adhan audio
5. Tap      'notificationclick' → open '#/prayer?adhan=asr' → adhan plays in the page
            or "✓ I prayed" action → fetch POST /api/prayer from the SW itself
```
**Weak points (why native matters):**
- If the server is down or busy at 15:12, the notification is late or missing.
- The notification itself can't *sound* like the adhan. It uses the system sound.
- On iPhone, nothing arrives unless the PWA was added to the Home Screen.

**Native fix:** the app computes the next ~7 days of times on the device (it already can) and schedules **local notifications** with an adhan sound file. No server, no internet, exact time.

---
## Walkthrough C: Asking Alim a question
```
1. Phone   views-alim.js → POST /api/chat (streaming response)
2. Server  auth → safety.js pre-check (crisis words → fixed safe reply + resources)
           embedFast(question) → recall() top memories by cosine similarity
           build prompt: system rules + user stats (statsBrief) + memories + history
           fetch ROAR_BASE_URL/chat/completions  stream:true  model=CHAT_MODEL
           tools: web search / Qur'an & hadith lookup from bundled JSON
           stream tokens back to the phone as they arrive
           afterwards: extractMemories() → store new facts as embeddings
3. Phone   renders tokens live; report button → reports queue
```
**Lesson:** the AI key, the prompts and the safety rules all live on the server. A native app changes nothing here. It calls the same endpoint.

---
## Walkthrough D: Buying Premium (web) vs inside a store app
**On the website / PWA:**
```
#/premium → choose yearly → POST /api/premium/subscribe {plan:'premium_year'}
→ ctx.createCheckout(kind 'prp-sub') creates payments row (pending) → pay-providers adapter → signed form fields
→ phone auto-posts form to PayHere → user pays → PayHere calls /api/pay/payhere/notify
→ signature verified → onPaid['prp-sub'] → subscriptions row → Premium unlocked
```
**Inside the Play/iOS app (store build):**
```
api() adds X-Shukr-Client: play → server: digital kind? → 403
UI (.store-app CSS) hides the buy buttons
```
Why? Apple and Google require that **digital goods** used inside the app (subscriptions, unlocks, coins, courses) are sold through **their** billing (Google Play Billing / Apple In-App Purchase), which takes a 15–30% commission. Using your own gateway for those gets the app rejected. Physical goods and real-world person-to-person services are exempt, so freelance orders and scholar consultations keep the IPG.

Choices later:
1. Keep it as now: users buy on the website, the app reflects their Premium (allowed as long as the app doesn't link or steer to the web purchase, except where the law now allows it, e.g. US/EU rules; check before relying on this).
2. Add Play Billing + Apple IAP (via a plugin such as RevenueCat) and have their server notifications call the same `onPaid` handlers.
