# RETURN H-0048 (Studio Step 2: enhance lighting, caption position, AR labels, ffprobe error)
- **From:** engineering-lead
- **STATUS:** DONE (T2, waiting for Assurance review; on proto/studio, not merged)
- **SUMMARY:**
  1. New `set_look` op (Auto / Brighter / Warm / Cool, strength 0-100, undoable). Auto measures mean luma and contrast on 8 frames, cached per source content hash (`src/look.py`). The render path is hqdn3d, then eq, then a lutyuv chroma shift for warm or cool. It is applied once after concat, so preview and export share it. The UI has a lighting card with the presets, a slider, a Before/After toggle, and a one-line EN/AR note that names what changed and why.
  2. New `set_caption_position` op (Auto / top / middle / bottom). Auto picks the band with the lowest density of static edges, i.e. burned-in text, and it runs by default after `auto_edit`. On `Download (5).mp4` the bottom band scores 0.131 and top/middle score 0.0, so captions go to the top and stay clear of the price tag.
  3. Arabic names now exist for caption styles, recipe titles, look presets and positions. The `label()` helper falls back to English only when a name is missing.
  4. When ffprobe is missing, the upload returns 503 `E_TOOL_MISSING` instead of a 500.
- **ARTIFACTS:**
  - Schema and validator: `schemas/timeline.schema.json` (`look`, `caption_layout`), `src/capabilities.py`, `docs/CAPABILITIES.md`
  - Code: `src/look.py`, `src/render/__init__.py`, `src/render/adapter.py`, `app/tools.py`, `app/server.py` (RENDER_GRAPH 3), `app/web/{app.js,index.html,style.css}`
  - Tests and fixtures: `tests/fixtures/timelines/look/{valid(5),invalid(7)}`, `tests/unit/test_look.py`, `tests/test_app.py`
  - Commits: c11b9d9, 0c9acc0, 28dc0e1 (pushed)
- **EVIDENCE:**
  - `.venv/bin/python -m pytest -q tests`: 551 passed, 8 skipped
  - `ruff check src app tests`: clean
  - End-to-end run on `quarantine/dev/Download (5).mp4` (real ingest cache, real renders, timeline 34.3 s, 540x960):
    - preview without a look: 8.8 s
    - preview with Warm 80: 11.8 s; with Auto 60: 10.9 s (target is 15 s or less)
    - auto_edit op plus preview: 17.6 s, which includes waiting behind the queued import preview
    - export 1080x1920: 57.1 s
  - The first version used colortemperature, and the Warm preview took 19.7 s. Timings of the chain with `ffmpeg -f null` at 540x960 over 37 s: null 4.7 s, eq 5.1 s, hqdn3d 6.7 s, colortemperature 15.2 s, colorbalance 24.2 s, lutyuv 5.2 s.
  - Reproduce: `.venv/bin/python <scratchpad>/e2e48.py "quarantine/dev/Download (5).mp4"`. The script is in the session scratchpad and is not committed.
- **DONE-WHEN CHECK:**
  - ✅ Look op with presets, slider and Auto measurement: `test_set_look_is_an_undoable_op_with_a_before_variant`, `test_look_values_*`
  - ✅ Schema and validator: 5 valid and 7 invalid fixtures; every look value at every preset and strength passes the schema
  - ✅ Same render path for preview and export: `test_render_graph_applies_look_once_before_zoom_and_moves_captions`
  - ✅ A real render moves colour the right way: `test_real_render_warm_is_warmer_than_cool`
  - ✅ Undo
  - ✅ Before/After: "before" is the head without its look and is already cached
  - ✅ EN/AR note
  - ✅ Preview 15 s or less: 10.9 to 11.8 s for 34.3 s
  - ✅ Caption position op, plus Auto after auto edit: `test_caption_position_op_manual_and_auto`, `test_measure_finds_burned_in_text_band`, `test_dev_clip_with_burned_in_text_gets_captions_off_the_text`
  - ✅ AR labels: `test_every_ui_label_has_an_arabic_string`
  - ✅ ffprobe missing gives a coded error: `test_upload_without_ffprobe_is_a_coded_error`
  - ✅ Screenshots in `out/` (git-ignored): `h0048_phone_{en,ar}_{before,after}.png` and `h0048_phone_ar_captions.png`. Width 390 px, dir=rtl, touch targets at least 44 px, no horizontal scroll, 0 console errors.
- **DEVIATIONS FROM BRIEF:**
  - Warm and Cool use a `lutyuv` chroma shift instead of colortemperature or colorbalance, for speed. `temperature_k` stays in the schema, and code maps it to an offset of 250 K per level.
  - LOG.md was not appended, because the brief says not to touch company/positions/.
- **OPEN QUESTIONS:**
  1. Creative: is Auto 60 strong enough? It gives +9% mid-tones on this clip, and the before/after difference is subtle.
  2. Creative: the EN notes say "captions at the Top", with the position label capitalised mid-sentence.
  3. Should "clearer" also add sharpening (unsharp)? It is not measured yet and would cost preview time.
- **CONFIDENCE:** Medium. The biggest doubt is that the band heuristic (static Canny edges, 8 frames) has been tested on one real clip and two synthetic clips only. A static, detailed background could read as text, and a bottom-band tie goes to the bottom band.
- **NEXT RECOMMENDED STEP:** Assurance review of c11b9d9..28dc0e1, then Creative rates the look on 3 or more dev clips.

## Operator summary (15 lines or fewer)
STATUS: DONE (T2, waiting for Assurance). Branch proto/studio, commits c11b9d9, 0c9acc0, 28dc0e1, pushed.
Lighting: set_look op (Auto/Brighter/Warm/Cool + strength), Auto from cached luma stats, hqdn3d+eq+lutyuv in the shared render path, undoable, Before/After toggle, EN/AR note with the reason.
Captions: set_caption_position (auto/top/middle/bottom). Auto runs after auto_edit and picks the top band on Download (5).mp4 (bottom 0.131 vs 0.0), so captions no longer sit on the price tag.
AR names for caption styles, recipes, look presets and positions (EN fallback only when missing). ffprobe missing gives 503 E_TOOL_MISSING.
Wall times (34.3 s timeline, 540x960): preview without look 8.8 s, Warm 11.8 s, Auto 10.9 s (15 s or less OK); export 1080x1920 57.1 s.
Perf fix: colortemperature added about 10 s per preview, so it was replaced by a lutyuv chroma shift (+0.5 s).
Tests: 551 passed, 8 skipped; ruff clean; schema has 5 valid and 7 invalid look fixtures.
Screenshots: out/h0048_phone_en_before.png, out/h0048_phone_en_after.png, out/h0048_phone_ar_before.png, out/h0048_phone_ar_after.png, out/h0048_phone_ar_captions.png
Gaps: the band heuristic is checked on 1 real and 2 synthetic clips only; Auto 60 is subtle; no sharpening; LOG.md was not updated (company/positions/ is out of scope).
