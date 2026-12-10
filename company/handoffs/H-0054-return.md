# RETURN H-0054 (covers H-0052)
- **From:** engineering-lead
- **STATUS:** DONE (T2: awaiting assurance-lead review before merge to main; branch `research/step0-harness`)
- **SUMMARY (≤5 lines):**
  H-0053 F2, F3 and F4 are fixed with tests. F2: the WER ratio vs CapCut is now paired. A missing hypothesis counts as WER 1.0, coverage is shown in the table and stored in the JSON, and the ratio is FAIL whenever coverage < 100 %. The smoke ratio moves from 0.325 PASS to 1.0 FAIL. F3: label rows are validated, and both run_all and read_labels refuse invalid ones. F4: there are now two git-ignored label files and the legacy file is refused. The default split is dev, and held-out needs `VAC_HELDOUT_OK=1` and prints the ACCESS_LOG row.
  I-2 review of 5bee7b8: ACCEPT, with 2 S3 notes (below).
  H-0052: added the Kaggle notebook with a CPU dry run under test, plus `docs/COMPUTE.md`, `bench/kaggle/README.md` and a KPIS.md link. It has not been run on Kaggle (out of scope), so Kaggle dependency compatibility is not verified (OQ1).
  Suite: 702 passed, 8 skipped. Ruff is clean. All commits are pushed.
- **ARTIFACTS (paths):**
  - `bench/asr_eval.py`: `validate_label_rows`, `read_labels(testset, split)`, `require_split_access`, `paired_ratio`. Missing rows now carry `ref_words`/`ref_chars`.
  - `bench/run_all.py`: paired ratio + `wer_ratio_coverage` row (target ≥ 1.0), FAIL on coverage < 100 %, default `--split dev`, held-out gate, `access_log_row`.
  - `bench/testset/freeze.py`: hashes `MANIFEST.csv`, `LABELS_dev.csv`, `LABELS_heldout.csv` (both must exist).
  - `bench/transcribe.py`: `--split` defaults to dev.
  - `bench/fixtures/smoke/testset/`: `LABELS.csv` split into `LABELS_dev.csv` / `LABELS_heldout.csv`. Splits are swapped (c01-c03 and c05 are dev, c04 is held-out), the c01 rows are sorted, and the fixture is re-frozen as `9284d6b9…`. It is synthetic, so this is not a custody re-freeze.
  - `.gitignore`: `bench/testset/LABELS_dev.csv`, `bench/testset/LABELS_heldout.csv`.
  - `docs/KPIS.md`: new row `wer_ratio_vs_capcut` (paired + coverage gate), and notes on splits, label validation and the link to COMPUTE.md.
  - `bench/results/2026-12-10_smoke.json`: regenerated from a clean tree at 7e73ccd.
  - `bench/kaggle/run_bench.ipynb` (REPO_SHA = 7720ad11b53aefc192dfa26e86dc2a920329a38b), `bench/kaggle/requirements-kaggle.txt`, `bench/kaggle/README.md`, `docs/COMPUTE.md`.
  - Tests: `tests/test_bench_findings.py` (new, 29 tests), `tests/test_bench_kaggle.py` (new, 7 tests), updated `tests/test_bench_asr.py`, `tests/test_bench_harness.py`, `tests/unit/test_bench_static.py`.
  - Commits: 7e73ccd (F2-F4), d6bdc83 (smoke regen), 7720ad1 (H-0052), eea7956 (REPO_SHA pin). All pushed to origin/research/step0-harness.
- **EVIDENCE (commands + outputs):**
  1. `.venv/bin/python -m pytest -q` gives `702 passed, 8 skipped` (it was 666 + 8 before this brief). `.venv/bin/ruff check .` gives `All checks passed!`
  2. F2 on the smoke fixture: `.venv/bin/python -m bench.run_all --experiment smoke --date 2026-12-10 --from-cache "cache/Download (3)-8cee77d697"` gives `wer_ratio_vs_capcut 1.0000 FAIL` and `wer_ratio_coverage 0.7500 FAIL`. Ours lacks c05 (3 words), so errors are ours 1+3 = 4 against CapCut 4. The old unpaired ratio was 0.1/0.3077 = 0.325 PASS. Test `test_removing_an_ours_hypothesis_cannot_improve_the_ratio`: with ours c05 the coverage is 1.0; removing it gives a strictly larger ratio and FAIL.
  3. F3: parametrised refusals for NaN, inf, non-numeric values, start < 0, start ≥ end, end > duration + 0.5, a clip not in MANIFEST, and a clip with the other split. Also refused: unsorted rows and overlap > 0.1 s (0.1 s itself is accepted). `test_run_all_refuses_invalid_labels` re-freezes, so the hash passes, and then checks that `run_all refused: … not finite` is raised and no output is written. This repeats Assurance's A8.
  4. F4: `test_heldout_requires_env`, `test_heldout_with_env_prints_access_log_line` (6 pipes = 5 ACCESS_LOG columns, holding the sha, testset hash and results path), `test_legacy_single_label_file_is_refused`, `test_freeze_covers_both_label_files`, `test_real_split_label_files_are_git_ignored`, `test_default_split_is_dev`.
  5. H-0052 dry run: `.venv/bin/python -m pytest -q tests/test_bench_kaggle.py` gives `7 passed`. It runs every code cell with `VAC_DRY_RUN=1` on CPU against the smoke fixture. The results JSON has `git_sha` == HEAD and `hardware.device == cpu`. The sidecar `<date>_smoke.notebook.json` has `repo_sha`, `results_git_sha`, `hardware`, `testset_hash` and `pip_freeze`. With a tampered label file the run stops with `REFUSED` and writes no results.
  6. Determinism: `test_run_all_is_deterministic_for_same_input` (byte-identical results for two runs) still passes.
  7. Secrets: `git diff 6a9fe29..HEAD | grep -iE "^\+.*(api_key|secret|token)"` returned nothing beyond test regex literals. The notebook test scans for credentials, clip extensions, `samples/` and `cache/` paths, and Arabic characters.
- **I-2 REVIEW OF 5bee7b8 (assurance's custody fix): ACCEPT.** The diff does what it claims. `public_result` deep-copies, pops `PRIVATE_KEYS` per direction system, re-scans the whole tree and refuses if text remains. The private file is written before the public one, which is harmless because both are under out-dir. The legacy `LABELS.csv` is untracked and ignored. The 3 guard tests are meaningful. S3 notes, not blocking:
  - (a) `PRIVATE_KEYS` is a denylist. Any future text field (for example a hypothesis excerpt) leaks unless someone adds it to the list. An allowlist of public keys would be safer.
  - (b) `test_committed_results_have_no_text` only detects Arabic. Arabizi or English label text (such as "kifak 3amel eh") would pass, so it would need a Latin-text heuristic or the allowlist from (a).
  - Also: `private/` is git-ignored only under `bench/results/`. A run with `--out-dir` elsewhere in the repo is not covered, though the README tells users to download into `bench/results/`.
- **DONE-WHEN CHECK (H-0054):**
  - ✅ F2-F4 fixed with tests (Evidence 2-4).
  - ✅ 5bee7b8 reviewed (above).
  - ✅ H-0052 Done-when met (below).
  - ✅ Full suite green (Evidence 1).
  - ✅ Pushed (`git status` clean; HEAD eea7956 on origin).
- **DONE-WHEN CHECK (H-0052):**
  - ✅ The notebook is valid and its CPU dry run on the fixtures writes a results JSON with hardware and repo sha (Evidence 5). Validation uses a stdlib nbformat-4 structure check plus `compile()` of each cell; see Deviation 2.
  - ✅ COMPUTE.md and kaggle/README.md are written, and KPIS.md links COMPUTE.md in the compute-portability note on the latency rule.
  - ✅ Test suite green; committed and pushed.
- **DEVIATIONS FROM BRIEF:**
  1. H-0052 asked the install cell to "pip install requirements". The notebook instead installs `bench/kaggle/requirements-kaggle.txt`, which holds only `faster-whisper==1.2.1` and `ctranslate2==4.9.0`, at the same pins as `requirements.txt`. The full lock needs Python ≥ 3.12 (ADR-0002) and would replace Kaggle's numpy and other packages next to torch/CUDA. Transitive dependencies therefore resolve against Kaggle's image, not a lock. To compensate, the notebook records `pip freeze` in the sidecar of every run. This is not a byte-reproducible environment (see OQ1).
  2. `nbformat` is not installed. Adding it would be a new dependency, so I did not. The test checks nbformat-4 structure with stdlib `json` and compiles each cell instead.
  3. Cells I added beyond the H-0052 list:
     - a transcribe step, because run_all only scores existing hypotheses and Kaggle has none;
     - a sidecar `.notebook.json`, so REPO_SHA is recorded without mutating run_all's byte-deterministic output;
     - `EXPECTED_TESTSET_HASH`, so a dataset with its own swapped FROZEN file is also refused;
     - a `HELDOUT_OK` switch.
  4. Smoke fixture splits are swapped, so the default dev run still scores 4 clips. This changes fixture clip IDs relative to H-0053's notes (c04 is now held-out).
  5. KPIS.md gained a row for `wer_ratio_vs_capcut`. The WER definition itself is unchanged, and the pairing and coverage rule is exactly what the brief mandated, so I did not escalate. Flagged here for Assurance and research-lead.
  6. H-0053 F5 (refuse baseline/R* runs on a dirty tree) is not in this brief, so it was not done and remains open.
  7. About 40 tool calls, within the 70 budget.
- **OPEN QUESTIONS:**
  1. (Operator / Founder at first Kaggle run) The H-0052 escalation trigger is unverified. I cannot check from the Codespace whether `ctranslate2==4.9.0` has wheels for Kaggle's current Python, or whether it finds CUDA 12 / cuDNN 9 next to Kaggle's torch. The notebook stops loudly if no GPU is visible. Do a 1-clip dev dry run on Kaggle before the R1 week.
  2. (assurance-lead) Re-check F2-F4. Also confirm that a private Kaggle dataset holding `LABELS_heldout.csv` is acceptable, or require dev-only datasets: `LABELS_heldout.csv` header-only plus a separate Assurance-owned dataset for the single held-out run.
  3. (assurance-lead / research-lead) `bench.transcribe` knows only `ours` and `whisper-large-v3`. R1's 4-model comparison needs more system entries, which belong to the R1 prereg. The notebook transcribes whatever `SYSTEMS` lists that is not a competitor folder.
  4. (engineering, next) Close F5 (dirty-tree refusal for baseline/R*) and the 5bee7b8 S3 notes (allowlist of public keys).
- **CONFIDENCE:** High for F2-F4 and the dry run. Medium for the notebook on real Kaggle, because the dependency/CUDA compatibility is unverified.
- **NEXT RECOMMENDED STEP:** assurance-lead reviews this diff. One-line reproduction: `git checkout eea7956 && .venv/bin/python -m pytest -q tests/test_bench_findings.py tests/test_bench_kaggle.py tests/test_bench_harness.py tests/test_bench_asr.py && .venv/bin/python -m bench.run_all --experiment smoke --out-dir /tmp/h0054 --date 2026-12-10`. After that, the Founder does a 1-clip dev run on Kaggle (OQ1).
