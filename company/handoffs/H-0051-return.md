# RETURN H-0051
- **From:** engineering-lead
- **STATUS:** DONE. Two KPI definitions are escalated for research-lead (Q1, Q2). Merge waits for Assurance ACCEPT.
- **SUMMARY (≤5 lines):**
  The Step 0 harness is built in `bench/` beside the phone JS bench: Arabic normaliser, WER/CER per clip and per tag, caption direction KPI, latency/cost p50/p90, freeze-by-hash, `run_all`, and `transcribe` for the `ours` / `whisper-large-v3` hypotheses.
  Addendum A is done: `--device/--compute-type` on every script, `--systems`, a `hardware` block, `latency_valid_for_kpi`, and the `VAC_TESTSET_DIR` / `VAC_MODEL_CACHE` env vars.
  `docs/KPIS.md` lists every baseline as "not measured". The real `run_all --experiment baseline` refuses today because the test set is not frozen (it waits for T-098 clips).
  Tests: 663 passed, 8 skipped (was 559 + 8). That is +104 new bench tests; 1 existing test was relaxed. ruff is clean.
  The direction algorithm gives the same visual order as libfribidi (the library libass uses) on all 34 oracle cases.
- **ARTIFACTS (paths):**
  - Code: `bench/__init__.py`, `bench/normalize_ar.py`, `bench/asr_eval.py`, `bench/direction_eval.py`, `bench/latency_cost.py`, `bench/run_all.py`, `bench/compute.py`, `bench/transcribe.py`, `bench/testset/{__init__.py,freeze.py,MANIFEST.csv,LABELS.csv}` (the CSVs have headers only)
  - Fixture: `bench/fixtures/smoke/` (testset with 5 synthetic clips, 4 heldout and 1 dev, frozen hash 910f2601…; hyp/ours, hyp/whisper-large-v3, competitors/capcut SRTs, runs/runs.jsonl)
  - Results: `bench/results/2026-12-10_smoke.json` (plumbing only, **not a baseline**)
  - Docs: `docs/KPIS.md`. Tests: `tests/test_bench_asr.py`, `tests/test_bench_direction.py`, `tests/test_bench_harness.py`, `tests/test_bench_compute.py`; `tests/unit/test_bench_static.py` was relaxed: `.py` files and the harness subfolders are now allowed, and a new check fails if media is tracked under `bench/`
  - `.gitignore`: `bench/hyp/` added, because real hypotheses are derived from Founder footage
  - Commits on `research/step0-harness` (pushed): 27c04f3, 4355eb1, 180b27c, be364c7, 36bb96e, 20e0957
- **EVIDENCE (commands + outputs / metric files):**
  - `.venv/bin/python -m pytest -q`: `663 passed, 8 skipped`. `.venv/bin/ruff check .`: `All checks passed!`
  - Reproduce: `.venv/bin/python -m bench.run_all --experiment smoke --from-cache "cache/Download (3)-8cee77d697"` prints the KPI table and the hardware line (cpu/int8, gpu None, Xeon 8370C, 2 cores, 7.8 GB, latency_valid_for_kpi=False), then writes `bench/results/2026-12-10_smoke.json`. The `--from-cache` record is a real dev-clip CLI run: 189.4 s, compute-only cost. The other run records are synthetic.
  - `.venv/bin/python -m bench.run_all --experiment baseline` exits 1 with `run_all refused: test set not frozen: …/bench/testset/FROZEN.sha256 missing`.
  - Determinism: `test_run_all_is_deterministic_for_same_input` runs it twice on the same input and gets byte-identical JSON.
  - Refusals: `test_run_all_refuses_hash_mismatch` (no file written) and `test_run_all_refuses_empty_labels` (refuses even when the empty labels file is correctly frozen).
- **DONE-WHEN CHECK:**
  - ✅ Normaliser unit tests cover each rule (11 tests, one per rule plus idempotence). WER/CER match hand-computed values: `test_wer_hand_computed` (2/4), `test_cer_hand_computed` (1/6), `test_evaluate_smoke_fixture_matches_hand_values` (capcut c01 2/3, corpus-level per-tag).
  - ✅ direction_eval passes on hand-built AR-EN, AR-FR and Arabizi lines, both correct and reversed, plus RLM- and FSI-fixed variants (`test_line_correct`, 8 cases). Pure Arabizi lines are excluded as not mixed-script. The libfribidi oracle test covers 17 lines × 2 base directions.
  - ✅ `python -m bench.run_all --experiment smoke` runs end to end on the fixtures and on 1 dev clip via `--from-cache`, and writes the results JSON.
  - ✅ run_all fails loudly on a hash mismatch, a missing freeze, or an empty LABELS.csv.
  - ✅ `docs/KPIS.md` exists and every baseline is "not measured".
  - ✅ Full suite is green and the commits are pushed.
- **DEVIATIONS FROM BRIEF:**
  1. The normaliser also removes invisible format characters (Unicode Cf: RLM, isolates, ZWJ) and applies NFC. Otherwise a caption carrying direction marks would score as word errors. Digits are kept for Arabizi. research-lead to confirm.
  2. `latency_valid_for_kpi` is true only on `--device cpu` **and** when env `VAC_TARGET_SERVER=1` is set. A host cannot tell by itself that it is the target server, so the default is false and latency rows read "info: not target server".
  3. `--from-cache` latency is the sum of the CLI stage wall_s values, not the Studio upload→export clock. Its cost is compute only (`cost_scope` field). The real Studio KPI needs run records in `bench/runs/*.jsonl` (schema in `bench/latency_cost.py`). Nothing writes those yet.
  4. On every script except transcribe, `--device/--compute-type` are only recorded, because those scripts run no model. `bench/transcribe.py` calls faster-whisper directly with the pipeline's decode settings (a test checks model and beam against `src.ingest` defaults), because `src.ingest` hard-codes cpu/int8 and `src/` was not to change. It was not run: no large-v3 weights, out of scope.
- **OPEN QUESTIONS (numbered, with who should answer):**
  1. **ESCALATE (research-lead): what does "majority script" count?** The code counts strong characters, the same rule as `src.bidi.text_dir`. So "بدي اعمل download" (7 Arabic letters, 8 Latin) is expected LTR and is judged wrong when rendered RTL, although 2 of its 3 words are Arabic. Counting words would flip this. It can change R6 keep/drop, so the unit must be locked in the prereg before the baseline. The current rule is pinned by `test_majority_is_by_strong_character_count_not_words`.
  2. **ESCALATE (research-lead + Founder): fix-time has no measurable proxy.** Proposal: time the Founder correcting each held-out SRT to publishable in a fixed editor, and record seconds per clip in `bench/runs/fixtime.jsonl`. A secondary proxy is the number of edit operations (word Levenshtein between system SRT and corrected SRT). The KPI shows "not measured" until this is decided.
  3. (assurance-lead) Custody: should the results JSON keep `incorrect_lines` (caption text from held-out clips) in git? Today it does.
  4. (assurance-lead) Is upload→export ≤ 90 s judged at p90 (as coded) or at p50?
  5. (Operator) Which host is the target CPU server that sets `VAC_TARGET_SERVER=1`?
- **CONFIDENCE:** High for WER/CER, freeze and direction (oracle-checked against libfribidi). Medium for latency_cost: the Studio does not emit run records yet.
- **NEXT RECOMMENDED STEP:** Assurance reviews branch `research/step0-harness` (repro: `.venv/bin/python -m pytest -q tests/test_bench_*.py tests/unit/test_bench_static.py && .venv/bin/python -m bench.run_all --experiment smoke`). research-lead answers Q1/Q2 in the R1/R6 prereg. Then the Founder's 20 clips arrive, Assurance runs `python -m bench.testset.freeze`, and `bench.transcribe` + `run_all --experiment baseline` produce the baseline.
