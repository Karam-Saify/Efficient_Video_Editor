# Work log: 03-engineering
<!-- Append-only. Newest at bottom. Format: company/templates/LOG_ENTRY.md. Read the last 20 lines before starting any task (FM-1.3). -->

### 2026-11-21 · SETUP · T2 · DONE
- Did: position created with charter, playbook, checklists.
- Evidence: company/positions/03-engineering/
- Learned: —
- Next: contribute to M0 pre-mortem.

### 2026-11-22 · H-0003 · T2 · DONE
- Did: pyproject + pinned locks, src/manifest.py stage cache contract, CLI stubs for all 7 stages (legacy ingest/validate/render CLIs kept), tests (31), CI on Python 3.11.
- Evidence: company/handoffs/H-0003-return.md; `.venv/bin/ruff check .` clean; `.venv/bin/python -m pytest -q` 31 passed; clean-copy fresh-venv repro passed.
- Learned: PuLP 4.3.1 and numpy 2.5.5 require Python >= 3.12; a 3.11 floor conflicts with the .venv pins (open question to Founder).
- Next: Assurance review (H-0003-review.md); then H-0004 schema, updating tests/fixtures/timeline_min.json with it.

### 2026-11-22 · H-0004 · T2 · DONE
- Did: timeline schema v0 (int ms, ARCHITECTURE shape), validator with stable codes returning all issues, 5 valid + 5 invalid fixtures, v0→render input adapter; migrated timeline_min.json and stage-CLI tests. Uncommitted.
- Evidence: company/handoffs/H-0004-return.md; `.venv/bin/python -m pytest -q` 70 passed; `.venv/bin/ruff check .` clean; clean-copy run 70 passed; validate report byte-identical twice.
- Learned: v0 clips are back-to-back, so rule 3 "overlap" only makes sense as same-source range reuse (flagged). experiments/e6_captions.py still builds the old shape and now fails validation.
- Next: Assurance review H-0004; port e6_captions.py to v0 before H-0006.

### 2026-11-22 · H-0006 · T2 · DONE
- Did: ran EXP-006 §5 (preconditions, ENV, fingerprint check, 10 renders, SHA256SUMS) via new experiments/exp006_render.py, twice; not judged, images never viewed. Uncommitted.
- Evidence: company/handoffs/H-0006-return.md; render/frames_check/strings_check.txt ALL_MATCH=True; 10× png,1080,1920,rgb24; SHA256SUMS identical across 2 runs.
- Learned: libass falls back to NotoSans-Regular.ttf for 'i', '"', '–' (AR-05/08/10); libass wording is "Glyph 0x.. not found", which my first regex missed, so always grep render.log by hand.
- Next: Research classifies fallback (§8) before H-0007; Assurance RR row for NotoSans-Regular.

### 2026-11-22 · H-0009 · T2 · DONE
- Did: fixed H-0003 F1–F6 and H-0004 F1–F4 (floor 3.12, CI 3.12+3.14 with a full-lock job, stub/code-aware skip key, out-in-input guard, clean bad-JSON error, strict int, E_SOURCE_PATH, optional has_audio, e6 deprecated, one opencv). ADR-0002 Accepted, ADR-0003 Proposed. Uncommitted.
- Evidence: company/handoffs/H-0009-return.md; `ruff check .` clean; 116 passed on 3.14 (.venv) and on a fresh 3.12 full-lock venv; 108 passed + 8 skipped with the dev lock only.
- Learned: JSON Schema "integer" accepts 2000.0 (spec-correct), so v0 needs a strict type checker; PuLP 4 replaced LpVariable(...) with prob.add_variable(...); the protect hook blocks the held-out literal in Bash, so tests read PROTECTED_SOURCE_ROOTS.
- Next: Assurance H-0009 review; ingest must write has_audio from probe().

### 2026-11-22 · H-0013 · T2 · DONE
- Did: EXP-008 consultation; scratch probe reproduced the §5.3 tagged-text table, ran the fc-query coverage check, rendered AR-05 tagged + CTRL-01 + 3 invariance variants (images never viewed); signed the Engineering line with objections G1–G3 (paths exp007→exp008, exact regex for rule (b) not-found case, `0xE01` upper-case). Uncommitted.
- Evidence: company/handoffs/H-0013-return.md; probe MISMATCHES 0; AR-05 log resolves exactly the two declared files; CTRL-01 fires rule (a)+(b) on NotoSansThai; C2 flags AR-05/08/10; two runs identical; 5× png,1080,1920,rgb24.
- Learned: libass prints glyph codes in upper-case hex (`0xE01`) and may log `Glyph … not found` after the fallback fontselect line; redundant `\fn` tags (same font) leave the PNG byte-identical, even mid-word.
- Next: research applies G1–G3 and locks; then the render brief (experiments/exp008_render.py, render/exp008/).

### 2026-11-22 · H-0015 · T2 · DONE
- Did: wrote experiments/exp008_render.py (EXP-008 §5.4 steps 1–9) + tests/unit/test_exp008_splitter.py; ran it twice from a clean render/exp008/; not judged, images never viewed. Uncommitted.
- Evidence: company/handoffs/H-0015-return.md; COVERAGE_OK/CTRL_OK/LOG_OK/PNG_OK/INSTRUMENT_UNCHANGED all True; C2 flags AR-05/08/10; 10× png,1080,1920,rgb24; PNG/.ass/check files identical across runs; ruff clean, 125 passed.
- Learned: ffmpeg default-level logs are not byte-reproducible (context pointers + stats lines); compare the normalised logcheck.txt instead, and add -nostats to future locked commands. §5.3 has U+061C both in the A range and the X list.
- Next: Assurance review of H-0015; then Creative judges AR-01..10 (step 10).

### 2026-11-22 · H-0017 · T2 · DONE
- Did: closed H-0009 review N1 (control char / lone surrogate / unresolvable source path → E_SOURCE_PATH; is_file/hash OSError → E_SOURCE_MISSING) and N4 docstring; wrote ADR-0004 (has_audio, Proposed) + INDEX; corrected ARCHITECTURE has_audio wording. Uncommitted.
- Evidence: company/handoffs/H-0017-return.md; new tests 14 failed before, 30 passed after; ruff clean; 155 passed + 8 skipped on 3.14 and on a fresh 3.12.3 dev venv.
- Learned: Python 3.12 Path.is_file() re-raises errnos outside ENOENT/ENOTDIR/EBADF/ELOOP (3.14 swallows them), so validator stat calls need their own try; python3.12 -m venv lacks ensurepip here, use `virtualenv -p python3.12`.
- Next: Assurance N1 spot re-check; ingest brief must write has_audio from probe().

### 2026-11-23 · H-0024 · T2 · DONE
- Did: G2a stubs exit 2 NOT_IMPLEMENTED (no manifest); G2b UNSUPPORTED_FIELD from src/capabilities.py + generated docs/CAPABILITIES.md; G3 ingest --language auto, src/captions.caption_track, src/bidi, EXP-008 font pair in render (src/render/fontrun.py); G1 experiments/dev_catalog.py run on 9 clips. Commits 21b24a6, 01a48a7, 9f05860, e526cdb (not pushed).
- Evidence: company/handoffs/H-0024-return.md; ruff clean; 221 passed + 8 skipped; out/h0024/frame_ar_en.png libass resolves only NotoSansArabic-Regular + NotoSans-Regular, byte-identical on rerun.
- Learned: ASS cannot force RTL (Encoding -1 = first strong char), so `dir` is only honest when it matches that; Download (2)=(4) duplicate; faster-whisper reports en 0.601 on no-speech clips; dev set has no Arabic speech clip.
- Next: H-0025 flips style/zoom rows in src/capabilities.py; resolve majority-vs-first-strong dir for Latin-initial Arabic lines.

### 2026-11-23 · H-0025 · T2 · DONE
- Did: G4 pure edit ops (trim/delete_words/set_caption_style/add_zoom/set_duration, frame-grid snapping, caption re-timing, History+undo); G4 render presets clean/bold_box/hook + punch-in zoom, E_EFFECT_BOUNDS, fps-before-trim; G5 `python -m src.demo` + 3 rule-based ops files; 3 English runs + weak Arabic run. Commits cd00569, 8352262, c7b9690 (not pushed).
- Evidence: company/handoffs/H-0025-return.md; ruff clean; 266 passed + 8 skipped; all runs within 1 frame of timeline; run 1 rerun byte-identical mp4/timeline/ass; fontselect only the EXP-008 pair.
- Learned: validator's quarantine protection blocks dev renders, so I added an explicit allow_dev opt-in (D1, needs Assurance ruling); "no ASR words" is not silence on music clips; tail snap in source time can land exactly at the 1-frame limit.
- Next: Assurance H-0026 reproduces run 1; fix tail snap to output grid; audio-energy gap test with creative-lead.

### 2026-11-23 · H-0027 · T2 · DONE
- Did: `src/timings.py` (`run_measured` via os.wait4, `measure`, `record` → cache/<id>/timings.json, cost model); `src.demo` records ingest/edit/render; `experiments/cost_baseline.py` measure+report; measured 8 unique dev clips cold; `docs/COST_BASELINE.md`.
- Evidence: company/handoffs/H-0027-return.md; experiments/results/H-0027_cost_measurements.json; ruff clean; 279 passed + 8 skipped. Median $0.0080 (under $0.01, over $0.005); P90 $0.0111; planning big-model miss is 68% (estimate).
- Learned: RUSAGE_CHILDREN maxrss is the largest child ever reaped, so it is useless for per-stage RSS (use wait4 per child); whisper model load is a ~20 CPU-s floor per ASR run; the 1080x1920 CRF-20 export is larger than the TikTok source.
- Next: replace the token ESTIMATE with count_tokens/usage.jsonl actuals once the recipe prompt exists.

### 2026-11-23 · H-0029 · T2 · DONE
- Did: recipe language v0: `schemas/recipe.schema.json`, 12 recipes (R11 replaced by `photos_to_video`, Founder), pure compiler `src/recipes/` + CLI compile/check, UNRENDERED via `FEATURES` in src/capabilities.py, `provenance.recipe` (ADR-0014 Proposed), F2 `ADR-0006 dev-only` marker in compiler and demo, docs/RECIPE_LANGUAGE.md. Stretch (text overlay) not done.
- Evidence: company/handoffs/H-0029-return.md (36-cell matrix: 33 valid timelines + 3 designed E_RECIPE_SOURCE_KIND); 363 passed + 8 skipped; ruff clean; R05 recompile cmp IDENTICAL; renders out/h0029/{Download5__R01,Download3__R05,Download6__R10}.mp4 at 35.001/35.001/18.000 s.
- Learned: without a model, beats can only be proportional windows; clean/bold_box presets sit at ~83 % height, below the style guide's 72 % bound; a schema-property classification test is what keeps "never silently dropped" true.
- Next: Assurance H-0029 review; text-overlay op (unblocks 7 recipes); image sources need a source-type ADR.

### 2026-11-23 · H-0032 · T2 · DONE
- Did: `src/cost/` (meter moved from timings, model + usage_cost cached/uncached, usage.jsonl hook, attempt Ledger, expected_cost_per_success); `src/timings.py` re-export; cost-per-successful-export sweep in `experiments/cost_baseline.py` + COST_BASELINE.md; ARCHITECTURE.md module map + router order. Commits 258b07d, 99f954a, d92e7ad (not pushed).
- Evidence: company/handoffs/H-0032-return.md; 381 passed + 8 skipped; ruff clean; report byte-identical on rerun; old §3 output unchanged. Per successful export median/P90: 0 % $0.0080/$0.0111, 5 % $0.0084/$0.0117, 20 % $0.0100/$0.0139.
- Learned: a 20 % failure rate uses up the whole ceiling at the median; cached retries save only ~0.4 m$ because planning + render dominate a retry; Sonnet/Opus 5.5 cache-read prices are not 0.1x of input (they are 0.05x), so price dicts carry explicit cache prices.
- Next: wire Ledger.add and log_llm_call into the first orchestrator/LLM-stage brief; replace OBSERVED with ledger actuals.

### 2026-11-23 · H-0030 · T2 · DONE
- Did: static `bench/` page (no build): Whisper ladder base/WebGPU → tiny/WebGPU → tiny/WASM via transformers.js 4.3.2; 30 s 1080×1920 H.264 export via WebCodecs + mp4-muxer 5.2.2 with logged 720 retry; EXP-008 webfonts; per-step isolation; localStorage crash watchdog; Copy results; README (hosting, URLs, licences, schema); tests/unit/test_bench_static.py; experiments/bench_smoke.mjs. Commits 902e2ed, 1942c6c (not pushed).
- Evidence: company/handoffs/H-0030-return.md; experiments/results/H-0030_*; headless Chrome for Testing 143: 0 console errors, export_1080 ffprobe h264 High 1080x1920 30/1 900 frames 30.000 s; tiny/WASM RTF 0.47; 404 passed + 8 skipped.
- Learned: open-source Chromium and the headless shell have no H.264 WebCodecs encoder (use Playwright channel "chromium" = Chrome for Testing); Linux Chrome has no AAC encoder (Opus fallback); WebCodecs H.264 is not byte-identical run to run (audio is); performance.memory is coarse, so a crash is the real memory signal.
- Next: Assurance H-0030 review; Founder phone runs; ADR on determinism scope if render moves on-device; Mediabunny replaces deprecated mp4-muxer later.

### 2026-11-23 · H-0035 · T2 · DONE
- Did: `schemas/annotation.schema.json` v0.1 (source + job; label_origin on every label; rights_id; 11 job keys 1:1 with FF-v0.1) + validator + 6/12 fixtures; ADR-0025 Proposed; `src/describe` Footage Intelligence v0 (annotate, descriptions to-do, offline storyboard with Export, apply-descriptions, import-corrections, validate); docs/FOOTAGE_INTELLIGENCE.md; experiments/storyboard_offline_check.mjs. Commits 3644b41, bb67e00, 726c845 on t2/H-0035 (not pushed).
- Evidence: company/handoffs/H-0035-return.md; 463 passed + 8 skipped; ruff clean; 2 dev clips validate with machine + human_verified labels; headless check: 0 external requests, a real Export download imported back.
- Learned: jsonschema accepts 3000.0 as an integer (needs an explicit float guard); a blob: download is the only way to export from a file:// page without a network; the two "0 wpm" dev clips are music-only by VAD, so the right flag is LOW_VAD_SPEECH, not ASR_SUSPICIOUS.
- Next: Assurance review; rerun on a dev clip with speech; t_start_ms ruling.

### 2026-11-29 · H-0047 · T2 · DONE
- Did: Studio Step 1 skeleton: `app/` (FastAPI server, 1-thread jobs, core ops auto_edit/auto_zoom/caption/remix), one-page mobile UI with EN/AR + RTL, `History.redo`, render `size`/`progress`, `make studio`, tests/test_app.py
- Evidence: company/handoffs/H-0047-return.md; 476 passed + 8 skipped; ruff clean; E2E on dev clip: previews 8.0-8.9 s for 34-37 s, export 51 s 1080x1920; screenshots out/h0047_phone_{en,ar}.png
- Learned: a zoom as split+crop+overlay over the whole stream costs one full-frame scale per zoom per frame (44 s preview); trimming the zoom branch to its window (trim keeps source timestamps, no setpts) and running the graph at preview size gives 8.4 s with identical frames.
- Next: Assurance review; install token; ingest progress; measure a smaller ASR model for fresh uploads (142 s for 36 s on CPU).

### 2026-11-29 · H-0047 review fixes · T2 · DONE
- Did: the 5 fixes from H-0047-review.md (recipe id enum, coded JSON errors, streaming 413 + ffprobe before ASR, ui_language/empty upload, render stderr drained) plus the AR bidi isolate. Each has a test.
- Evidence: commits 7848d67..05377f7 on proto/studio; pytest 491 passed, 8 skipped; ruff clean.
- Learned: FastAPI treats an empty form field as missing, so it gets the default. An upload limit needs ASGI middleware because Starlette spools the multipart body before the handler runs.
- Next: Assurance re-check of fix 1, then merge.

### 2026-12-10 · H-0051 · T2 · DONE (2 escalations to research-lead)
- Did: Step 0 harness in `bench/`: normalize_ar, asr_eval (WER/CER per clip/tag/system), direction_eval (stdlib UBA subset), latency_cost (p50/p90, ADR-0015 cost/success), testset freeze-by-hash, run_all, transcribe; Addendum A (--device/--compute-type, --systems, hardware block, latency_valid_for_kpi, VAC_* env); docs/KPIS.md all "not measured".
- Evidence: company/handoffs/H-0051-return.md; pytest 663 passed + 8 skipped; ruff clean; bench/results/2026-12-10_smoke.json; commits 27c04f3..20e0957 on research/step0-harness (pushed).
- Learned: libfribidi via ctypes (fribidi_log2vis with the V->L map, not its shaped output) is a free oracle for bidi order; majority-by-characters judges "بدي اعمل download" LTR, so the KPI unit must be fixed in the prereg; a class named Test* in a test import gets collected by pytest.
- Next: Assurance review; research-lead locks majority unit + fix-time proxy; baseline after T-098 clips.

### 2026-12-10 · H-0054 (+ H-0052) · T2 · DONE
- Did: H-0053 F2 (paired WER ratio, missing = WER 1.0, FAIL on coverage < 100 %, `wer_ratio_coverage`), F3 (label validation, run_all refuses), F4 (LABELS_dev/LABELS_heldout, legacy refused, default dev, held-out needs VAC_HELDOUT_OK=1 + prints ACCESS_LOG row); I-2 review of 5bee7b8 = ACCEPT (S3: denylist, Arabic-only scan); H-0052 Kaggle notebook + COMPUTE.md + kaggle README.
- Evidence: company/handoffs/H-0054-return.md; pytest 702 passed + 8 skipped; ruff clean; smoke ratio 0.325 PASS -> 1.0 FAIL (cov 0.75); notebook dry run in tests/test_bench_kaggle.py; commits 7e73ccd, d6bdc83, 7720ad1, eea7956 (pushed).
- Learned: an unpaired corpus ratio rewards a system for failing on hard clips; a notebook can be tested without nbformat/nbclient by keeping cells magic-free and exec'ing them with a DRY_RUN env; the full runtime lock cannot go to Kaggle (Python >= 3.12, numpy next to torch), so pin only faster-whisper + ctranslate2 and record pip freeze.
- Next: Assurance review; 1-clip Kaggle dev run to verify ctranslate2/CUDA; F5 dirty-tree refusal.

### 2026-12-10 · H-0056 · T2 · DONE
- Did: H-0055 N1(a) (held-out needs VAC_HELDOUT_OK=1 + test set = $VAC_TESTSET_DIR outside the repo; run_all, transcribe, asr_eval), N1(b) (in-repo test sets dev-only, `require_dev_only`; smoke fixture dev-only, hash 6cdd8ee25e40; c04 moved to tests/fixtures/bench_heldout), N1(c) (Kaggle EXPECTED_TESTSET_HASH defaults to committed dev-only hash), N2 (value rule per allowlisted path, known keys/systems, from_cache publishes hash suffix), N3 (dirty tree deny by default: only smoke/dev-*).
- Evidence: company/handoffs/H-0056-return.md; pytest 793 passed + 8 skipped; ruff clean; adv3.py no "PASSED (leak)"; adv2.py Baseline/r1-asr/final refused dirty; smoke JSON byte-identical rerun at 912ff34; commits 912ff34, 6769945.
- Learned: a results JSON that records git_sha must be regenerated in its own commit after the code commit (an amend orphans the sha); a refused run should create its out dir only after every check.
- Next: Assurance re-verify (H-0057); Assurance freezes dev-only bench/testset at intake; baseline.
