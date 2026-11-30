# Shukr Quest

A gamified study app that explains how the [Shukr](https://shukr-1467.roarai.app) app is built and what it takes to publish it on Google Play and the App Store.

**Play / install:** https://akmalnimaladasa.github.io/shukr-quest/
On Android, open the link in Chrome and tap **Install**. On iPhone, open it in Safari, tap **Share**, then **Add to Home Screen**.

## What's inside
- **v4 look & sound:** Prodigy-style chunky fantasy UI (thick outlines, bevelled buttons, Fredoka font), a scrolling world map across 3 zones with your companion standing at the next level, full-screen battle stage with a VS banner and screen shake, flying coins, and an original 8-bit sound set (coin, power-up, 1-up, jump/warp, fireball, stomp, star, game over) plus two original chiptune loops (overworld + battle). Music and sound each have their own toggle.
- **v3 game layer:** pick a starter companion, hatch 8 collectable companions from eggs (Common → Legendary), each levels up with your XP and evolves twice; level quizzes are monster battles with HP bars, damage numbers and companion crits; endless **Monster Arena** (3 hearts, waves, coins, an egg every 5th wave); coins + Shop (eggs, XP potions, streak freezes, 7 hats); 3 rotating daily quests with a bonus egg; 7-day login calendar; daily spin wheel; loot drops; combo coin bursts; streak-at-risk warning. No real money anywhere.
- 9 levels: big picture, tech stack, server, phone side, follow the data, build & ship, PWA vs App Store, road to the stores, **Launch Day** (the publishing checklist)
- Lessons are 77 bite-size cards built for phones (step-by-step flows, side-by-side comparisons, tech lists). No tables or code blocks, so there's never any sideways scrolling. Swipe left or tap Next
- Quick-check questions inside each lesson (+5 XP, try again until right)
- Match-up mini game: pair each piece of tech with its job
- **Unlimited hearts**: wrong answers come back as "second chances" until you get them right. Stars rate how many you got right the first time
- XP, combos (2× at 5, 3× at 10), 7 ranks with a rank-up celebration, a daily streak, a daily treasure chest, 15 badges
- Sound effects, vibration and confetti (mute in the top bar)
- Speed Round (60 seconds), the Final Boss exam (20 timed questions), and 47 glossary flashcards (swipe right if you knew it)
- Installable PWA that works offline. Progress is saved on your device only

## Editing
Lesson cards are in `cards.json` (types: text, flow, split, tech, stats, options, plan, check); the long-form study guide is in `lessons/*.md`; quiz questions are in `questions.json` (the first answer is the correct one, shuffled at play time). Run `python3 build.py` to regenerate `index.html` and `sw.js`, then push.
