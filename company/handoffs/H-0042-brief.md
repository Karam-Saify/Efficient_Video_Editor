# BRIEF H-0042: Still images in the renderer (S-19 folded in), logo → 3 s animated video, photos_to_video (spec agent 6)
- **To:** engineering-lead
- **Tier / Milestone:** T2 (Studio prototype, ADR-0027) / M1 build mode
- **Date:** 2026-11-28 · **Branch:** `proto/studio-6-stills` (first command `git checkout -b proto/studio-6-stills`)

1. **Objective (with why):** Three things. First, still-image sources in the renderer (finish S-19). Second, Logo → 3 s animated video: PNG/SVG logo plus brand colour, 5 templates (pop, reveal, glow, slide, spin), an optional sound sting, output at 1080×1920 AND 1080×1080; deterministic validated timelines rendered by `src.render`. Third, "Make a video from my photos" through `recipes/photos_to_video.json`. Why: spec §4a and §4c. The Create tab must give a small business page-ready videos with almost no effort, and they stay edit-as-code (§7H).
2. **Inputs (exact paths):**
   - `company/handoffs/STUDIO-founder-spec.md`, `company/handoffs/STUDIO-contract.md` (§2 incl. the exact `src/create/__init__.py` line, §4 your keys, §7, §10 your function signatures, §11, §14), `company/decisions/ADR-0027-studio-prototype-build.md`, `CLAUDE.md`, `company/positions/03-engineering/LOG.md` (last 20 lines)
   - Sprint WIP to port: `company/handoffs/S-19-brief.md` (original objective); worktree `/workspaces/Efficient_Video_Editor/.claude/worktrees/agent-a7c6d1e802622cb0b` (branch `sprint/19-stills`: an uncommitted schema diff, plus untracked `tests/test_stills.py` and `tests/fixtures/stills/`)
   - Engine: `schemas/timeline.schema.json`, `src/validate/__init__.py`, `src/capabilities.py`, `src/render/__init__.py`, `src/render/adapter.py`, `src/recipes/__init__.py`, `docs/RECIPE_LANGUAGE.md`, `recipes/photos_to_video.json`, `company/decisions/ADR-0021-photos-to-video-recipe.md`
3. **Constraints (invariants, tools allowed/forbidden, budget):**
   - **Step 0 (port the WIP):** in your worktree run `git -C /workspaces/Efficient_Video_Editor/.claude/worktrees/agent-a7c6d1e802622cb0b diff | git apply`, then copy `tests/test_stills.py` and `tests/fixtures/stills/` from that worktree into yours. The WIP is unreviewed and now yours. Never write to the old worktree.
   - Contract §2–§4: your paths and schema keys only (`sources[].kind`, `sources[].still`, and your logo-motion fields). Shared hook-ups ≤ 20 lines each, listed under DEVIATIONS. Create `src/create/__init__.py` with exactly the contract §2 line.
   - Stills: per the S-19 brief (fill/fit; Ken Burns optional and off by default; an image has no audio). Make sure nothing in the validator or renderer assumes 9:16, because the logo square output is 1080×1080.
   - Logo: each template lasts exactly 3.000 s at 30 fps (90 frames, tested). Use a brand-colour background (solid or a subtle gradient); the logo fits a safe area of ≤ 60 % of the width; PNG alpha is preserved. SVG: rasterise with a library you choose (licence and dependency listed), or reject it with a plain-language error, and record the decision. The slide direction follows the UI language (decide and record). The sting uses H-0041's SFX catalogue when `src.audio` is importable, otherwise none; tests generate a sine sting. Each output is a validated timeline (save the JSON beside the MP4).
   - Photos: 2–20 images. Pick a per-photo duration and log it. Ken Burns is on by default. Add an optional title overlay only if `tracks.overlays` (H-0040) exists on `proto/studio` when you start; otherwise skip it and say so. The result is a timeline that the Edit tools can keep editing.
   - Deterministic: the same inputs give the same timeline bytes (tested).
   - Commit each green unit every ~5 min. Budget: ≤ 80 tool calls (≤ 12 exploration; e.g. a "brand kit" that reuses the logo colour across templates). Max 2 retries per failing action, then STATUS: BLOCKED.
4. **Output (format + exact path):** `src/render/stills.py`, `src/create/__init__.py`, `src/create/logo/` (`TEMPLATES`, `render_logo`, per contract §10), `src/create/photos.py` (`photos_timeline`), `recipes/photos_to_video.json` (updated if needed), schema / validator / capabilities hook-ups + regenerated `docs/CAPABILITIES.md`, fixtures (≥ 5 valid and ≥ 5 invalid for stills, per S-19), `tests/test_stills*.py`, `tests/test_logo*.py`, `tests/test_photos*.py`, your sections of `docs/STUDIO_DECISIONS.md` and `docs/IDEAS_BACKLOG.md`, and `company/handoffs/H-0042-return.md` (OPERATING_MODEL §4 + contract §15). Chat reply ≤ 8 lines.
5. **Done when:**
   - [ ] Still sources validate and render (fill/fit/Ken Burns) with tests; the photos_to_video recipe compiles and renders
   - [ ] `render_logo` produces both sizes for all 5 templates at exactly 90 frames (test), from a PNG with alpha; SVG behaviour is decided and tested
   - [ ] Timing measured for one logo (both sizes) and for a 10-photo video
   - [ ] `pytest -q` and `ruff check .` are green; work is committed on `proto/studio-6-stills`
6. **Out of scope:** `app/**` (H-0038 wraps your functions), overlays and animations (H-0040), SFX (H-0041; you only consume them), `DATA_RIGHTS.md`, `TRACKER.md`, merging or pushing.
7. **Effort budget:** max 80 tool calls · max 2 retries per failing action
8. **Escalate if:** the timeline schema cannot express logo motion without a new top-level structure (propose it, and continue with your proposal behind a CONTRACT CHANGE entry); SVG support needs a dependency with an unclear licence.
9. **Termination condition:** the return file is written and the last green commit is on your branch, or STATUS: BLOCKED after 2 failed retries.
10. **Consulted positions (from RACI) and what they must confirm:** creative-lead (template look in the critique round); assurance-lead (any font or asset used in the templates).
