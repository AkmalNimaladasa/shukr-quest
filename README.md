# Shukr Quest

A gamified study course on how the [Shukr](https://shukr-1467.roarai.app) app is built.

**Play:** https://akmalnimaladasa.github.io/shukr-quest/

- 8 levels (big picture → tech stack → server → phone side → data walkthroughs → build & ship → PWA vs App Store → road to the stores)
- Read the lesson, then beat a quiz with 3 hearts to unlock the next level (1–3 stars)
- XP, combos, ranks, a daily streak and 10 badges
- 47 glossary flashcards
- A timed Final Boss exam that unlocks after all 8 levels

Progress is saved in your browser (localStorage). Nothing is sent anywhere.

## Editing
Lessons come from the study-guide markdown; quiz questions are in `questions.json` (the first answer is the correct one, shuffled at play time). Run `python3 build.py` to regenerate `index.html` from `template.html`.
