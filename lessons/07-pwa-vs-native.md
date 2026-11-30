# Module 7: Does Shukr really need a mobile (app-store) app?

## 7.1 The honest answer first
**To work: no.** Shukr already installs, runs offline, sends push notifications and uses the mic, camera and location as a PWA.

**To succeed at the scale you're aiming for (hundreds of millions of installs): yes, an app-store presence is close to required.** That doesn't mean a rewrite. It means **wrapping the existing web app** and adding a few native pieces where the web can't do the job.

The deciding factors are **discovery, trust, iPhone, and the adhan**, not speed or looks.

## 7.2 Where the PWA is good enough (keep it)
| Area | Why PWA is fine |
|---|---|
| Updates | Instant, no store review. Ship 5 times a day |
| Cost | $0 store fees, no 15–30% commission on web payments |
| Reach via links | Share a link, it opens. No install needed to try it |
| Most features | Qur'an, journal, Alim, feed, marketplace, courses: pure UI + API |
| Android push | Web Push on Android Chrome is reliable |
| Development | One codebase, one person can run it |

## 7.3 Where the PWA falls short (the real reasons)

### 1. Discovery and trust: the biggest one
- People search for "prayer times", "Qur'an", "Muslim app" **inside the Play Store and App Store**, not on Google. Muslim Pro, Athan, Pillars and Quran.com all live there. A PWA is invisible in that search.
- Many users, especially older and less technical ones, believe "a real app comes from the store". A browser "Install" button feels unsafe to them.
- Store ratings and reviews are social proof you can't get otherwise.
- **You can't reach 500M downloads without the stores.** "Downloads" are a store metric.

### 2. iPhone limitations
| Problem on iOS PWA | Impact on Shukr |
|---|---|
| No install prompt. Users must find Share → Add to Home Screen | Big drop-off. Most never install |
| Push only works **after** Add to Home Screen (iOS 16.4+) | Prayer reminders silently don't work for most iPhone users |
| Storage can be evicted if the app isn't used for a while | Offline Qur'an/data may vanish |
| Background audio and wake are restricted | Adhan / recitation stops when locked |
| No widgets, no Siri, no Live Activities | No "next prayer" on the lock screen, which is a key habit loop in competitor apps |
| EU: Apple has threatened before to remove PWA home-screen support | Platform risk |

iPhone share is high in the Gulf, UK, US and Malaysia, exactly the markets with the most paying Muslim users.

### 3. The adhan: Shukr's centre
A prayer app lives or dies on **the adhan going off on time, every time, with the adhan sound**.
- Web Push **can't play a custom sound**. The phone plays its default "ding".
- Web Push depends on **your server being up and the push service delivering on time**. Android's Doze mode and iOS can delay "normal" pushes.
- A native app schedules **local notifications** for the next week's prayer times *on the device*. No server, no internet, exact to the minute, with the adhan audio (iOS: clip ≤ 30 s; Android: a custom notification channel sound, and the full adhan through an alarm/foreground service).

That's a functional gap, not a cosmetic one. It's the strongest product reason for native.

### 4. Other native-only wins that drive habit
- Home-screen and lock-screen **widgets** (next prayer, daily ayah, streak)
- **Exact alarms** for Fajr and Tahajjud ("last third of the night")
- **Siri / Google Assistant**: "When is Maghrib?"
- Haptics, better camera/video performance, background downloads of recitations
- Apple Watch / Wear OS later

## 7.4 Costs and catches of going native
| Item | Cost |
|---|---|
| Google Play developer account | $25 once (org account under Terminus; org accounts skip the "12 testers for 14 days" rule that applies to new personal accounts) |
| Apple Developer Program | $99 / year (org needs a D-U-N-S number) |
| Mac for iOS builds | Not needed: cloud builds (Codemagic free tier ~500 macOS minutes/month, or GitHub Actions macOS runners) |
| Store commission | 15% (small business / subscriptions) to 30% on **digital** goods sold in the app |
| Review | Apple reviews every release (1–3 days). Guideline **4.2 "minimum functionality"** rejects apps that are "just a website in a wrapper", so the iOS app **must** include real native features (local adhan notifications, widgets, native share/haptics) |
| Compliance | Privacy labels, account deletion in-app (already built: `/delete-account`), UGC moderation (built: report/block), AI disclosure (built: consent sheet) |
| Maintenance | OS updates each year, plugin updates, two extra build pipelines |

## 7.5 Decision matrix
| Option | Effort | Stores | Adhan reliability | iOS quality | Update speed | Verdict |
|---|---|---|---|---|---|---|
| A. PWA only (today) | none | ❌ | ⚠️ server push, no adhan sound | ❌ weak | instant | Fine for beta, not for scale |
| B. Android TWA (Bubblewrap) | 1–2 days | Play ✅ | same as PWA | – | instant | **Do first**: already prepared in `store/` |
| C. Capacitor wrapper + native plugins (Android + iOS) | 2–6 weeks | both ✅ | ✅ local notifications + adhan sound | ✅ good | instant for web parts (remote URL or live updates) | **Recommended target** |
| D. Full native rewrite (Swift + Kotlin) or React Native/Flutter | 6–12+ months | both | ✅ | ✅ best | store release each time | Not worth it now: 22,000 lines would have to be rewritten |

## 7.6 Recommendation
1. **Now:** keep the PWA as the core. Move the database to managed Postgres before any big launch (Module 2.5).
2. **Step 1:** ship the **Android TWA** to Google Play (cheap, prepared, gets Play search and ratings).
3. **Step 2:** build a **Capacitor app** (iOS first, then Android replaces the TWA under the same `app.shukr` id) with native local-notification adhan, push, widgets and haptics. Most of the app stays the same web code.
4. **Later:** in-app purchases (Play Billing / Apple IAP via RevenueCat) only once Premium revenue justifies the 15–30% fee. Until then, sell on the web.

> In one sentence: **the web app is the product; the store apps are its distribution and its alarm clock.**
