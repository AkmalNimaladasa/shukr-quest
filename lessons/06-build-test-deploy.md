# Module 6: From code to the live app

```
 edit code ─► bash build.sh ─► run tests ─► git commit + push (GitHub, private)
                                              │  └─► GitHub Actions CI (checks + tests)
                                              ▼
                     shukr-deploy.sh: clean archive (no .env, node_modules, uploads, .git)
                                              ▼
                     Roar: create_upload_link → upload → deploy_upload → build image
                           (node:24-alpine, npm install, start: node server.js)
                                              ▼
                     container starts → restores DB snapshot from S3 → live
                                              ▼
                     verify: /healthz, bundle SHA-256 matches local, smoke tests
```

## 6.1 Build
- `bash build.sh` (described in Module 4). The bundle is **committed prebuilt**.
- ⚠️ There must be **no `build` script** in package.json: Roar's Alpine image runs `npm run build` and has no bash, so the deploy would fail. The script is called `build:bundle`.

## 6.2 Tests
- `tests/*.cjs`: Node's built-in runner, run serially (`--test-concurrency=1`) because PGlite (WASM) is memory-hungry.
- Feature API tests (`scratch/*_test.py`) start a local server and drive real HTTP calls: register, act, assert.
- CI (`.github/workflows/ci.yml`) runs on every push/PR: `npm ci`, `node --check` on files, build, `npm test`, secret scan.

## 6.3 Environments and secrets
- `.env.example` lists names only. Real values live in **Roar → Environment** (never in git).
- Important ones: `ROAR_API_KEY`, `S3_*`, `VAPID_*`, `PAYHERE_*`, `PAYMENTS_OPEN`, `ADMIN_EMAILS`, `CHAT_MODEL`, `DATABASE_URL` (unset today), and on origin/main `LEGAL_ENTITY`, `SUPPORT_EMAIL`, `PAY_PROVIDER`, `TWA_SHA256`.

## 6.4 Git discipline
- `origin` = `AkmalNimaladasa/shukr-app` (private) is the source of truth; every live build is a commit.
- PRs from branches/worktrees (`shukr-legal`, `shukr-sadaqah`) are merged to main; always `git fetch` before deploying, or you overwrite merged work.

## 6.5 Updating users
- PWA: the next app open fetches the new bundle (network-first), so there's no store review. **This is a superpower of the web**, and wrapped native apps (TWA/Capacitor loading the live URL) keep it.
- A fully bundled native app (web files inside the binary) would need a store release for every change, unless you use live updates (Capgo / Ionic Appflow).

## 6.6 Backups (know your risk)
| What | Where | Off-site? |
|---|---|---|
| Code | GitHub | ✅ |
| Live DB | S3 `db/shukr-pgdata.tar.gz` every 20 s | ❌ same bucket |
| Daily DB | S3 `db/daily/…` 30 days | ❌ same bucket |
| Uploads | S3 | ❌ |

Deleting the Roar app deletes the bucket. An automatic copy elsewhere (e.g. Google Drive / another S3) is still an open decision.
