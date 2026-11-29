# ADR-0029: MVP sprint to 10 Dec 2026, rules R1–R4 and fixed scope
- **Status:** Accepted (Founder) · **Date:** 2026-11-29 · **Tier:** T2 per feature · **Door:** two-way
- **Decider:** Founder · **Recorder:** Operator · **Agree:** assurance-lead (one review per step)

## Rules
- **R1 Works > impressive.** A feature ships only if it works end to end on ≥3 real clips (EN + AR).
- **R2 AI only where no better alternative exists** (deterministic code, rules or a human step first). Every AI use is listed with "why no alternative".
- **R3 Every AI step has a human fallback in the UI** (e.g. a caption editor for ASR errors).
- **R4 Not solid by 7 Dec → "Beta" label or cut.** No new features after 7 Dec; 8–10 Dec = fixes, partner test, freeze.

## Fixed MVP scope
- **Edit tab:** upload + consent checkbox → transcription (Whisper, background job with progress) → auto edit (silence/filler rules + recipe structure) → readable captions (outline/box, safe zones) + caption editor (text/timing inline) → caption animations (word highlight, pop) → lighting (Auto/Brighter/Warm/Cool) → zoom in/out (rules) → sound effects (rules, licensed CC0) → remix (recipes) → voice-over (own voice + ducking) → undo/redo → export 1080×1920. Background change = Beta, only if it works on 3 clips by 7 Dec.
- **Create tab:** logo → 3 s video (5 templates, 2 sizes) · photos → video · ideas + script/shot list (LLM, capped, labelled curated trend list).
- **Waitlist cards:** avatar, AI voice. **Access:** password/token on every request + rate limit, required before any partner.

## Milestones
M1 Core edit loop safe (1 Dec) · M2 Readable, correctable Arabic captions (3 Dec) · M3 Create tab basics (5 Dec) · M4 Pilot-ready: token, consent, partner flow, ASR fixed (7 Dec) · M5 MVP freeze + 3 partner jobs (10 Dec).

## Consequences
- Supersedes the open-ended Studio step list; the sequential, one-agent-at-a-time build (2026-11-29) continues. ADR-0028 deferrals stay deferred.
- Status "Works" in TRACKER/E16 needs R1 evidence (3 real clips, EN + AR). Until then a working feature is "Doing".
- Revert: a Founder ADR that changes the date or the scope.

## Addendum 1 (Founder, 2026-11-29)
1. **Parallelism:** Step 3 (captions) and Step 2b+3b (access token, rate limit, consent checkbox, caption editor) run in two git worktrees (`step3/captions`, `step2b/access-editor`), one engineering agent each, owned paths only, caps as before. Integrate captions first, then 2b/3b; one review covers both.
2. **Playwright MCP:** configured for agents; `tests/ui/` drives the Studio at phone (390×844) and desktop, EN and AR: upload → auto edit → caption style → lighting → remix → undo/redo → export. Screenshots go to `out/ui/<date>/` and are linked from TRACKER rows. `make ui-test` target.
3. **Image checks:** for caption work, 3 frames per test clip are reviewed visually (connected Arabic letters, right-to-left order, mixed English words, outline readability, safe zones), with pass/fail recorded per frame.
4. **Plan first** at the start of every step; transcription and render run as background tasks during acceptance runs.
5. **Skills:** `.claude/skills/acceptance-3clip` (the T-086 run), `.claude/skills/render-qa` (frame extraction + visual caption check), and `/daily` converted into a skill.
6. **Checkpoints:** if an experiment breaks the tree, rewind; do not patch forward.
7. **Post-MVP backlog (not started):** headless nightly regression, GitHub Actions PR review, Agent SDK for the Director.
- T-086 runs as soon as LABELS.csv + 2 Arabic clips exist; until then it runs on the clips we have and the result is reported honestly.
