---
name: acceptance-3clip
description: The T-086 MVP acceptance run (ADR-0029 R1). Runs the full Studio flow on 3 real clips (EN + AR), records timings and screenshots, and gives a verdict per feature (Works / Beta / Not yet). Use before marking any E16 feature "Works".
---
**Clips:** 3 real clips, at least 1 EN and 1 AR (2 AR once available). Use `quarantine/dev/` (dev-only; never commit media). List the clips used and say which language each is. If fewer than 3 clips or no AR clip exists, run on what exists and mark the verdict **"partial: R1 not met"**.

**Run** (Studio on port 8000 via `make studio`, started as a background task):
1. Drive the flow with `make ui-test` (tests/ui, Playwright) or the Playwright MCP at phone 390×844 and desktop, EN and AR UI: upload (+consent) → transcription → auto edit → caption style → caption animation → caption editor fix → lighting → zoom → remix → undo ×2 → redo → export 1080×1920.
2. Run transcription and render as background tasks; poll the job endpoint and do not block on them.
3. Time every step (wall seconds). Screenshot each step to `out/ui/<YYYY-MM-DD>/<clip>_<step>_<viewport>_<lang>.png`.
4. Check the export: `ffprobe` gives h264, 1080x1920, 30 fps, with audio, and the duration equals the timeline duration ±1 frame.
5. Run the **render-qa** skill on each export.

**Verdict table** → `out/ui/<date>/acceptance.md` (git-ignored) and a ≤15-line summary in `company/handoffs/T-086-<date>.md`:
`Feature | clip1 | clip2 | clip3 | Verdict (Works = all 3 pass / Beta / Not yet) | failure tag (ASR|LANGUAGE|RECIPE|RENDER|UX)`.
Update the E16 rows in `company/state/TRACKER.md` with the evidence path, then run `python tools/tracker.py --check`.
**Honesty:** a feature is "Works" only with 3 passing clips including AR. Untested = "Not yet tested", never "Works".
