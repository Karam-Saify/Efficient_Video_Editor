# H-0050 return: Studio Step 2b+3b (access, consent, caption editor)
STATUS: PARTIAL (all 3 units built and tested; full-suite re-run after unit 3 not done because of the Operator's token stop)
Branch: step2b/access-editor (worktree .claude/worktrees/step2b-access). Not merged. Needs Assurance review (T2).

Works (evidence):
1. Token + rate limit: app/auth.py (pure ASGI Guard, outermost). Every /api call needs X-Studio-Token, Bearer or HttpOnly cookie; hmac.compare_digest. Buckets per client IP: general 60/min, read 600/min (job polls, video), upload 5/h, export 10/h, failed sign-ins 20/min -> 429 E_RATE + Retry-After; 401 E_AUTH. tests/test_auth.py 17 passed.
2. Consent: checkbox EN+AR (Upload disabled until ticked); server 400 E_CONSENT before storing a byte; record (EN+AR statement, shown language, UTC time, version, filename) in project.json["consent"] + studio_data/consent.jsonl. tests/test_consent.py; full suite after unit 2: 584 passed, 9 skipped; ruff clean (commit 15d4c10).
3. Caption editor: app/editor.py op `edit_caption` (frame-snapped, inside its free slot: E_CAPTION_OVERLAP/BOUNDS/SHORT, text NFC + no ASS braces), sets human_verified, recomputes dir; GET /api/projects/{pid}/captions; app/web/editor.js (dir="auto" text inputs, LTR number inputs). Undo/redo via History; test proves no re-transcription, words.json unchanged, only that caption changes. tests/test_editor.py 29 passed; capabilities + validate tests 137 passed; ruff clean.

Founder token flow: 1) `make studio` 2) copy the printed link `http://localhost:8000/?t=<token>` (or `make studio-token` later) 3) open it once: it sets the cookie and strips the token from the URL 4) use the Studio normally. To pin a token: `STUDIO_TOKEN=... make studio`. Token file: studio_data/token (0600, git-ignored).

SCHEMA CHANGE (Operator): schemas/timeline.schema.json adds optional `tracks.captions[].human_verified: boolean`; row in src/capabilities.py + regenerated docs/CAPABILITIES.md; fixtures tests/fixtures/timelines/human_verified/{valid,invalid} (5+5). Likely merge conflict with step3/captions in these 3 files (small).

Remains / open: full pytest re-run on the last commit; Playwright UI check of editor + RTL; per-client = per IP, so behind the Codespaces proxy all users share one bucket. TOP OPEN QUESTION: auto_edit / cuts call _recaption and regenerate captions from words, which DISCARDS human edits; needs a rule (preserve human_verified captions, or warn) before R3 counts as done.
