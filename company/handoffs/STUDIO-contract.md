# Studio shared contract (binds briefs H-0037 … H-0046)
<!-- Operator, 2026-11-28, ADR-0027 item 4. The Founder's spec is company/handoffs/STUDIO-founder-spec.md (spec §N below).
     This file fixes only what parallel agents must agree on: paths, schema keys, op names, API, storage.
     Internals are yours. To deviate: log it in docs/STUDIO_DECISIONS.md (your section, tag "CONTRACT CHANGE")
     and list it under DEVIATIONS in your return. Never silently. -->

## 1. Branches, worktrees, commits
- Integration branch: `proto/studio` (base `b21ad27` + Studio briefs). Order of integration (Operator): H-0037 → H-0044 → H-0038 → H-0039 → H-0040 → H-0041 → H-0042 → H-0043.
- Code agents work in their own worktree. First command: `git checkout -b proto/studio-<N>-<slug>` (N and slug are in your brief). Never merge, rebase onto anything but `proto/studio`, push, or touch another worktree except to READ the sprint WIP named in your brief.
- Commit each finished, test-green unit at least every ~5 min of work (Founder rule). Never commit red code, media, `cache/`, `studio_data/`, `out/`, `quarantine/`. Trailers: `Role: engineering-lead`, `Tier: T2`, `Brief: H-00NN`.
- When the Operator reports a merge conflict, you rebase onto the current `proto/studio` and resolve it (ADR-0026 rule). The Operator does not resolve conflicts.
- Non-code agents (creative, product) write in the main tree and do not run `git add/commit`; the Operator commits.

## 2. Path ownership (write only here, plus your return file)
| Brief | Owner | Paths |
|---|---|---|
| H-0037 | creative-lead | `docs/STUDIO_UX.md`, `app/web/i18n/en.json`, `app/web/i18n/ar.json`, own sections of `docs/STUDIO_DECISIONS.md` + `docs/IDEAS_BACKLOG.md` |
| H-0038 | eng (backend) | `app/**` except `app/web/**`; `Makefile`; `requirements-studio.txt` (creates); `pyproject.toml` `studio` extra (creates); `.gitignore`; `.github/workflows/ci.yml`; `tests/test_app_*.py` |
| H-0039 | eng (web) | `app/web/**` (i18n: may ADD keys, never edit creative's strings); `tools/studio_screenshots.py`; `tests/test_web_*.py` |
| H-0040 | eng (look) | `src/edit/ops_look.py`, `src/edit/ops_overlay.py`, `src/render/look.py`, `src/render/overlay.py`, `src/render/captions_anim.py`, `src/presets.py`, `src/bidi.py`, `src/captions.py`, `add_zoom` in `src/edit/ops.py`, `tests/test_look_*.py`, `tests/test_overlay*.py`, `tests/fixtures/bidi_vectors.json` |
| H-0041 | eng (fx) | `src/fx/**`, `src/audio/**`, `tests/test_fx_*.py`, `tests/test_audio_*.py` |
| H-0042 | eng (stills) | `src/render/stills.py`, `src/create/__init__.py`, `src/create/logo/**`, `src/create/photos.py`, `recipes/photos_to_video.json`, `tests/test_stills*.py`, `tests/test_logo*.py`, `tests/test_photos*.py`, `tests/fixtures/stills/**` |
| H-0043 | eng (ideas) | `src/llm/**`, `src/cost/metrics.py`, `src/create/__init__.py`, `src/create/ideas/**`, `src/create/waitlist.py`, `src/prompts/studio_*.md`, `tests/test_llm*.py`, `tests/test_cost_metrics.py`, `tests/test_ideas*.py`, `tests/test_waitlist*.py` |
| H-0044 | product-lead | `company/intel/TREND_LIBRARY_v0.json`, `company/positions/01-product/STUDIO_COPY_NOTES.md`, own sections of `docs/STUDIO_DECISIONS.md` + `docs/IDEAS_BACKLOG.md` |
`src/create/__init__.py` is created by H-0042 AND H-0043 with exactly this one line, so the two adds merge cleanly: `"""Create-tab generators (Studio, ADR-0027)."""`

## 3. Shared files: additive hook-ups only (≤ 20 lines each, list them under DEVIATIONS)
`schemas/timeline.schema.json` (your keys, §4) · `src/validate/__init__.py` (rules for your keys) · `src/capabilities.py` + regenerated `docs/CAPABILITIES.md` · `src/render/__init__.py` and `src/render/adapter.py` (call your module; §7) · `requirements-studio.txt` / `pyproject.toml` `studio` extra (one line per dependency you add, sorted) · `docs/STUDIO_DECISIONS.md` and `docs/IDEAS_BACKLOG.md` (only under your own `## H-00NN` heading; replace the placeholder line).
Operator-only: `company/state/TRACKER.md`, `company/state/STATE.md`. Assurance-only: `company/positions/05-assurance/DATA_RIGHTS.md` (you list assets in your return, §11).

## 4. Timeline schema keys (all additive and optional; `version` stays "0.1")
Each new key needs: schema + semantic rule in `src/validate` + a `src/capabilities.py` entry (UNSUPPORTED_FIELD until rendered) + ≥3 valid and ≥3 invalid fixtures + a render test.
| Key | Owner | Meaning |
|---|---|---|
| `grade` (top level) | H-0040 | Lighting/colour: preset, strength, and the code-computed filter numbers (I-4) |
| `tracks.effects[]` zoom `mode` (+ new modes) | H-0040 | `punch_in` (today's behaviour, default) · `push_in` · `pull_out` · `ken_burns` |
| `tracks.captions[].anim`, `tracks.captions[].words` | H-0040 | Caption animation; per-word output times for word highlight |
| `tracks.overlays[]` | H-0040 | S-20 overlay, plus `kind` (title / price / cta), 3 safe-zone positions, `anim` |
| `background` (top level) | H-0041 | Person segmentation look: mode none / blur / color / image (+ color, image ref, strength) |
| `tracks.audio[]` | H-0041 | Voice-over (duck or replace the original) and SFX items (`kind`, `start_ms`, `gain_db`) |
| `sources[].kind`, `sources[].still` | H-0042 | S-19 still images; logo motion fields (your design) |
Look layers that Remix keeps: `grade`, `background`, voice-over items of `tracks.audio`. Time-anchored items (zooms, sfx, overlays) are dropped on Remix, and the note says so.

## 5. Op convention (every tool = a pure op on the timeline)
- Signature `fn(tl: Timeline, ctx: EditContext, **params) -> Timeline`: pure, returns a new dict, and its last step is `src.edit.ops._checked` (validate). Failures raise `OpError(code, message)` with a stable `E_OP_*` code. Do not add fields to `EditContext` (shared). Use params instead.
- Each op module exports `STUDIO_OPS: dict[str, dict]`, one entry per op:
  `{"fn": callable, "tool": "<tool id>", "params": {name: {"type": "enum|number|integer|string|bool|asset", "enum": [...], "min": x, "max": y, "default": d}}, "explain": callable(params, before_tl, after_tl) -> {"key": "note.<op>", "vars": {...}}, "prepare": None | callable(project_dir: Path, tl, params) -> dict, "label": None | "beta" | "lab"}`.
  `prepare` = cached, possibly slow analysis (runs as a job; it returns extra params, e.g. measured brightness). Numbers are computed by code, never by an LLM.
- The registry is `app/tools.py` (H-0038). It imports a fixed module list (`src.edit.ops_look`, `src.edit.ops_overlay`, `src.fx.ops`, plus the app's own core/remix ops). A module that is missing marks its tool "coming soon", so the backend runs before features merge. A duplicate op name is a startup error.
- Tool ids (card order is set by `docs/STUDIO_UX.md`): `lighting`, `background`, `voiceover`, `remix`, `zoom`, `effects`, `animation`.

## 6. Op names, params and note vars (the copy in `app/web/i18n/*.json` uses exactly these)
| Op | Owner | Params (default) | Note vars |
|---|---|---|---|
| `import` (v0) | H-0038 | — | `seconds`, `language` |
| `trim`, `set_duration`, `delete_words`, `set_caption_style` | H-0038 (wraps `src/edit/ops.py`) | as today | `start_s,end_s` · `seconds,removed_s` · `count` · `preset` |
| `apply_recipe` | H-0038 | `recipe` | `recipe`, `kept` (list of layer ids), `dropped` (list) |
| `shuffle_style` | H-0038 | `seed` (int) | `style` (STYLE_PRESETS id) |
| `make_it_pop` (Lab) | H-0038 | — | `steps` (list of op names) |
| `enhance_lighting` | H-0040 | `preset` auto/brighter/warm/cool (auto), `strength` 0–1 (0.6) | `preset`, `strength_pct`, `brightness_pct`, `contrast_pct`, `why` ∈ dark/bright/flat/balanced/warm_cast/cool_cast |
| `add_zoom` | H-0040 | `at_ms`, `duration_ms`, `scale`, `mode` (punch_in) | `mode`, `at_s`, `scale` |
| `zoom_out` | H-0040 | `at_ms`, `duration_ms`, `scale` | `at_s`, `scale` |
| `auto_zoom` | H-0040 | `intensity` low/medium/high (medium) | `count`, `mode` |
| `set_caption_animation` | H-0040 | `anim` none/pop/word_highlight/fade/slide_up/typewriter | `anim` |
| `add_text_overlay` | H-0040 | `kind` title/price/cta, `text`, `position` top/middle/bottom, `start_ms`, `end_ms`, `anim` | `kind`, `position`, `start_s`, `end_s` |
| `remove_text_overlay` | H-0040 | `id` | `kind` |
| `set_background` | H-0041 | `mode` none/blur/color/image, `color` #RRGGBB, `image` (asset or builtin id), `strength` 0–1 | `mode`, `color`, `image` |
| `add_voiceover` | H-0041 | `asset`, `mode` duck/replace (duck), `start_ms` (0) | `mode`, `seconds` |
| `remove_voiceover` | H-0041 | — | — |
| `add_sfx` | H-0041 | `sound`, `at_ms`, `gain_db` (tasteful default) | `sound`, `at_s` |
| `auto_sfx` | H-0041 | `intensity` low/medium/high (medium) | `count` |
| `clear_sfx` | H-0041 | — | `count` |
| `restore` (version chip) | H-0038 | `n` | `n` |
`STYLE_PRESETS` ids (H-0040 implements them in `src/presets.py` as bundles of caption preset + animation + zoom mode/intensity + caption chunk size; H-0037 writes the title and one-line explanation of each): `promo_fast`, `calm_clean`, `bold_hook`, `story_soft`, `energetic_pop`, `minimal`.
Enum labels in the copy: `preset.lighting.<id>`, `anim.<id>`, `zoom_mode.<id>`, `bg_mode.<id>`, `sfx.<id>`, `overlay_kind.<id>`, `position.<id>`, `intensity.<id>`, `why.lighting.<id>`, `style.<id>.title` / `style.<id>.line`, `recipe.<id>.title` / `recipe.<id>.line`. If a key is missing, the UI shows `note.generic` / `error.generic` and the screenshot check flags it.

## 7. Render contract
- One path for preview and export: `src.render.render(tl, out, preset, crf, *, allow_dev=False, size=None, progress=None)`. H-0038 adds `size` (e.g. (540, 960)) and `progress(fraction)` (from ffmpeg `-progress`). ASS `PlayResX/Y` stay at canvas size, so caption layout is identical at any size.
- Your feature's graph code lives in your module, and `build_command` / the adapter get a ≤20-line call-out. Video order after concat: `grade` → zooms (all modes) → overlays and captions (text never zooms) → output scale. Background is a cached pre-pass that yields a derived source (same timing, audio passed through) which the adapter swaps in. Audio order: original (or replaced) → voice-over ducking → SFX mix → loudness normalisation.
- Heavy work is cached per source sha256 + settings hash: `cache/<video_id>/<stage>/<settings_hash>/` with a manifest (`src/manifest.py`). Re-edits never recompute it.
- Preview = 540×960, fast x264 preset, cached by sha256(canonical timeline JSON + render settings). Export = 1080×1920 at 30 fps. A dev-only project (a `quarantine/dev` clip, ADR-0006 F2) gets the same dev-only marker as `src.demo`.

## 8. Project store, jobs, privacy
- `studio_data/` (git-ignored): `projects/<pid>/{project.json, upload/, assets/, versions/v<N>.json, versions/v<N>.note.json, head.json, previews/, exports/}`, `usage.jsonl` (LLM rows, `src/cost/usage` format), `jobs.jsonl` (render timings), `waitlist.jsonl`, `token`.
- Versions are immutable. `head.json` holds head plus the redo stack. Undo and redo move head; a new op after an undo drops the redo tail. `restore n` creates a new version that equals vN.
- Jobs: queue `cpu` (ingest, op prepare, preview, export, background, logo, photos) has 1 worker; queue `io` (ideas, content) has 1 worker. Every job reports `progress` 0–1 and a `message_key`.
- Privacy: uploads and derived files stay in the project folder and in `cache/<video_id>/` for that project's sources. "Delete project" removes both immediately. An automatic purge runs after `STUDIO_RETENTION_DAYS` (default 90, ADR-0024 Proposed). No third-party call except the Claude API in Ideas/Content, which receives text form fields only (I-3).
- Access: every `/api` and `/admin` route needs the install token (`?k=` once → HttpOnly cookie). `make studio` prints the link; `make studio-public` (run by the Founder) makes the Codespace port public.
- Limits (plain-language errors): video ≤ 200 MB and ≤ 60 s; background ≤ 30 s (`E_BG_LIMIT`); voice ≤ 60 s; logo PNG/SVG ≤ 5 MB; photos 2–20 × ≤ 15 MB.

## 9. HTTP API (JSON; errors `{"error": {"code", "message_key", "detail"}}`, never a stack trace)
- `POST /api/projects` multipart `file`, `spoken_language` ar/en/auto (default = UI language) → `{project_id, job_id}` (ingest = ASR + v0).
- `GET /api/projects/{pid}` → `{id, kind: video|photos, status, dev_only, language: {ui, spoken}, source: {duration_ms, width, height}, head, can_undo, can_redo, versions: [{n, op, note: {key, vars}, created}], preview: {status: ready|rendering|stale, url, job_id}, summary: {duration_ms, clips: [{id, start_ms, end_ms}], markers: [{kind: zoom|sfx|overlay|cut, at_ms}], grade, background, voiceover, caption_anim}, tools: {<tool>: {available, label}}}`. `DELETE` removes the project.
- `POST /api/projects/{pid}/ops` `{op, params}` → `{version, note, project}`, or `{job_id}` when the op has `prepare`. Every new head auto-queues its preview.
- `POST /api/projects/{pid}/undo` · `/redo` · `/restore/{n}` → `{project}`. `POST /api/projects/{pid}/preview` → `{job_id}`. `POST /api/projects/{pid}/export` → `{job_id}` → result `{url, width, height, duration_ms, size_bytes}`.
- `POST /api/projects/{pid}/assets` multipart `file`, `kind` voice/audio/image → `{asset_id, kind, duration_ms?}` (converted server-side; iOS gives mp4/aac, Chrome gives webm/opus).
- `GET /api/projects/{pid}/remix` → `[{recipe, fit}]` (3–5 recipes that compile for this footage, ranked by code; the UI shows `recipe.<id>.title` + `recipe.<id>.line`). `GET /api/tools` → registry (ops, params, labels, availability). `GET /api/catalog` → `{sfx: [{id, category, moments, preview_url}], backgrounds: [{id, thumb_url}], logo_templates, styles, recipes}`.
- `GET /api/jobs/{id}` → `{id, kind, status: queued|running|done|error, progress, message_key, eta_s, result, error}`. Files: `GET /api/projects/{pid}/files/{path}`.
- Create tab: `POST /api/create/logo` (multipart `logo`, `template`, `color`, `sting` bool) → job → `{vertical_url, square_url}` · `POST /api/create/photos` (multipart `images[]`, `title?`) → job → `{project_id}` (opens in the Edit tab) · `POST /api/create/ideas` `{business_type, audience, language: ar|en|mixed, platform: tiktok|reels|shorts}` → job → `{mode: claude|offline, ideas: [{id, title, hook, why, format, trend: {id, title, source_url, source_date}}], cost_usd, library: {version, updated}}` · `POST /api/create/content` `{idea, language}` → job → `{mode, hook, script: [{from_s, to_s, line}], duration_s, shots: [{n, shot, tip}], caption, hashtags, cost_usd}` · `POST /api/waitlist` `{feature: avatar|ai_voice, email, consent: true, ui_lang}` → `{ok}`.
- `GET /admin/costs` → HTML table of `usage.jsonl` (time, kind, model, uncached / cache-read / cache-write / output tokens, cost_usd, capped?) plus today's total and the render job timings.
- Claude caps (H-0043 enforces in code): ≤ $0.01 estimated per request (ADR-0011 order of magnitude) and ≤ $0.50 per day for the Studio. Above either cap → `E_LLM_CAP`. No key → offline mode, labelled.

## 10. Create-tab library functions (the backend wraps these; no HTTP inside them)
- H-0042: `src.create.logo.TEMPLATES = ("pop","reveal","glow","slide","spin")`; `render_logo(logo_path, template, color, out_dir, *, sting=None, progress=None) -> {"vertical": Path, "square": Path, "duration_ms": 3000, "timelines": [Path, Path]}`. Each output is a validated timeline rendered by `src.render`. `src.create.photos.photos_timeline(images, *, title=None, ken_burns=True) -> Timeline` (via `recipes/photos_to_video.json`).
- H-0043: `src.create.ideas.generate_ideas(form, *, llm=None, usage_path, library_path=company/intel/TREND_LIBRARY_v0.json) -> dict` and `generate_content(idea, language, *, llm=None, usage_path) -> dict` (shapes as §9). `src.create.waitlist.add_signup(store, feature, email, consent, ui_lang) -> dict`. Every idea cites a trend id that exists in the library, and code checks it.
- Trend library format (H-0044 writes, H-0043 reads): `{"version": "0", "updated": "YYYY-MM-DD", "curator": "product-lead", "entries": [{"id": "TR-001", "title", "title_ar", "summary", "summary_ar", "format", "hook_pattern", "platforms": [...], "business_types": [...], "languages": [...], "source_url", "source_title", "source_date", "accessed", "evidence": "E0|E1|E2", "expires"}]}`.

## 11. Assets and licences (I-9)
- No audio or video binaries in git (the push loop refuses them). Generate them deterministically at runtime (own work), or fetch them with a script that pins URL + sha256, into `cache/studio_assets/<feature>/`. Small own-work images or SVG (< 200 KB each) may be committed.
- List every asset under `ASSETS:` in your return: name, path, origin (own work or URL), licence + proof (≤ 1-line quote, URL, access date), sha256. Assurance verifies and writes the RR rows (RR-038 onward) before merge. Fonts: Inter (OFL-1.1, apt `fonts-inter`) + Noto Sans Arabic (RR-001), served from local files, never a CDN.

## 12. Honesty labels and flags
`app/flags.py` (H-0038) holds `LAB` flags, off by default and switched on with env `STUDIO_LAB=<flag>,...`. UI chips: **Beta** (background, anything with known failure cases), **Lab** (flagged wow features), **Curated** (trends; the label shows the library's real `updated` date; "updated weekly" only once a weekly-refresh owner exists in TRACKER), **Coming soon** (avatar, AI voice: they collect emails, nothing else). No fake capability.

## 13. Text direction and fonts (spec §3g, ADR-0027 item 6)
`majority_dir(text)`: count strong RTL (bidi R/AL) and strong LTR (L) characters. RTL if rtl ≥ ltr and rtl > 0; LTR if ltr > rtl; neutral-only text takes the UI language. Python in `src/bidi.py` (H-0040, which also sets the renderer base direction and the validator `dir` rule). The JS twin is in `app/web` (H-0039). Both are tested against `tests/fixtures/bidi_vectors.json` (H-0040). Video text uses the EXP-008 pair (`src/render/fontrun.py`). Arabic is never split inside a word by override tags (joining breaks); animate per word.

## 14. Tests, CI, performance
- Every new op: a validator test (valid + invalid) and a render test. Tests that need ffmpeg, fastapi, mediapipe, anthropic or playwright skip cleanly when it is absent (`pytest.importorskip` / `skipif`). H-0038 adds ffmpeg and the studio extra to CI, so they run there.
- Use synthetic media made in the test (`ffmpeg -f lavfi testsrc2/sine`, ≤ 3 s, ≤ 540×960). Six agents share 2 vCPU: run targeted tests while you work and the full suite (`.venv/bin/python -m pytest -q`, `.venv/bin/ruff check .`) before your final commit. If `.venv` is missing in your worktree, use `/workspaces/Efficient_Video_Editor/.venv/bin/...`.
- Budgets to measure and report (spec §6): preview ≤ 15 s for a 30 s clip; background ≤ 2 min for 30 s; full demo flow ≤ 10 min.

## 15. Return additions (on top of OPERATING_MODEL §4)
`ASSETS` (§11) · `DEPENDENCIES` (name==version, licence, why) · `CONTRACT DEVIATIONS` · `PERF` (measured numbers + commands) · `LAB` (flags + how to try them) · `IDEAS` (≤ 2, in IDEAS_BACKLOG) · `ROI note` · tool calls used / budget.
