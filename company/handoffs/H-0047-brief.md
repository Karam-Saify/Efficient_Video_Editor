# BRIEF H-0047: Studio Step 1, working skeleton (replaces the parallel plan H-0038/H-0039)
- **To:** engineering-lead
- **Tier / Milestone:** T2 / M1 (build mode, ADR-0006)
- **Date:** 2026-11-29

1. **Objective (with why):** The first usable Studio: the Founder opens one page on a phone, uploads a clip, and gets back a captioned, edited 1080x1920 Short that can be undone and redone. It wires existing code (ingest, ops, history, recipes, render) behind a UI. Nothing exists yet, and this is what turns the engine into a product.
2. **Inputs (exact paths):**
   - `src/demo/__main__.py` (pipeline to reuse), `src/edit/ops.py`, `src/edit/history.py`, `src/recipes/`, `recipes/*.json`, `src/render/`
   - `company/handoffs/STUDIO-contract.md` (endpoint names only; skip anything not needed for this step)
   - A test clip from `quarantine/dev/` (dev-only, never commit media)
3. **Constraints:**
   - FastAPI + uvicorn (add them to requirements). Frontend = one `app/web/index.html` + one JS file + one CSS file, no framework.
   - Every UI action = an op on timeline.json, validated, saved through `History`. Add redo to `History`.
   - Preview uses the same render path at 540x960. Cache everything under `cache/<video_id>/`.
   - EN / عربي toggle with `dir="rtl"`. Mobile-first: tool buttons in a horizontal row under the preview. Touch targets ≥44px.
   - Background jobs: a thread plus `GET /jobs/{id}` polling, with a progress bar.
   - **No new .md files** apart from a ≤10-line run note added to the README.
   - **Commit + push after each green unit, and commit + push all WIP (as `wip:`) before you reach 80% of your budget. Never end with uncommitted work.**
4. **Output:** `app/` (server.py, jobs.py, web/), tests in `tests/test_app.py`, a `make studio` target (create a Makefile if there is none), commits on `proto/studio`.
5. **Done when:**
   - [ ] `make studio` serves the page on port 8000
   - [ ] Flow works end to end on a dev clip: upload → spoken-language choice (ar/en/auto) → auto edit → preview → caption style (presets) → auto zoom → Remix (pick 1 of 3 recipes) → undo ×2 → redo → export 1080x1920 MP4 download
   - [ ] Each action shows a one-line "what changed" note
   - [ ] pytest green, ruff clean, existing 469 tests still pass
   - [ ] Two screenshots (EN, AR, phone width) saved in `out/` (git-ignored), paths reported
6. **Out of scope:** lighting, background, voice-over, SFX, animations, Create tab, waitlists, logins, design polish.
7. **Effort budget:** max 120 tool calls · max 2 retries per failing action.
8. **Escalate if:** the render path can't produce a preview in ≤15 s for a 30 s clip; any change needed to the schema beyond adding fields.
9. **Termination condition:** Done-when all checked and pushed, OR 80% of budget used → commit+push WIP and return what's left.
10. **Consulted positions:** assurance-lead reviews before merge (one review).

**Return:** ≤15 lines in `company/handoffs/H-0047-return.md`: what works, what doesn't, the commands to run, wall times.
