# RETURN H-0056
- **From:** engineering-lead
- **STATUS:** DONE (T2: waiting for the assurance-lead re-verify (H-0057) before merge to main; branch `research/step0-harness`)
- **SUMMARY (≤5 lines):**
  N1(a): held-out access needs `VAC_HELDOUT_OK=1` and also needs the test set to come from `$VAC_TESTSET_DIR` and resolve outside the repo. This applies in run_all, transcribe and asr_eval, and the check runs before any model loads or any label is read.
  N1(b): a test set inside the repo must be dev-only (`require_dev_only`). The smoke fixture is now dev-only, and its committed hash `6cdd8ee25e40…` matches Assurance's two-dir hash. Held-out c04 moved to `tests/fixtures/bench_heldout/`, and tests build custody copies in tmp. N1(c): by default the Kaggle notebook expects the dev-only hash committed at REPO_SHA.
  N2: every allowlisted string path now has a value rule, and dict keys must be known field or system names. `from_cache` publishes only the video_id hash and a fixed `source`. N3: only `smoke` and `dev-*` may run on a dirty tree.
  Suite: 793 passed and 8 skipped at 6769945 (2 tests were red at 912ff34, see Deviations). Ruff is clean. Pushed.
- **ARTIFACTS (paths):**
  - `bench/asr_eval.py`: `require_split_access(split, testset)` checks the env flag, that the test set equals `$VAC_TESTSET_DIR`, and that it is outside REPO. Also adds `require_dev_only(testset)` and `COMPETITORS` / `KNOWN_SYSTEMS`.
  - `bench/run_all.py`:
    - `PUBLIC_STRING_PATHS` is now a dict from each path to its rule: a regex, an enum, a vocabulary or a callable.
    - Adds `PUBLIC_KEYS`, `SYSTEM_KEYED`, `KPI_NAMES` and `KPI_STATUSES`.
    - `needs_clean_tree` denies by default.
    - The out dir is created only after `public_result` passes.
    - `from_cache` errors now give `run_all refused`.
  - `bench/latency_cost.py`: adds `SOURCES` and `cache_hash()`. `from_cache` publishes `clip_id` = the hex suffix and `source` = `"cache timings.json"`. A dir name with no hex suffix is refused.
  - `bench/transcribe.py`: runs both custody checks before the model factory is called.
  - `bench/kaggle/run_bench.ipynb` and `README.md`: `EXPECTED_TESTSET_HASH = ""` now means "the committed dev-only `bench/testset/FROZEN.sha256` at REPO_SHA" (the smoke one in a dry run). A held-out run must set the custody hash by hand, or it is refused.
  - `bench/fixtures/smoke/testset/`: c04 is removed from MANIFEST, `LABELS_heldout.csv` is header-only, the set is re-frozen (`FROZEN.sha256` = `6cdd8ee25e40643c1298839482c39df3fb31f623693bfd105db751527c775b7d`), and `hyp/ours/c04.json` is moved out.
  - `tests/fixtures/bench_heldout/` (c04 clip, hypothesis, label, manifest row) and `tests/_bench_custody.py` (`custody_copy`).
  - `tests/test_bench_h0056.py` (new, 43 cases). Also changed: `tests/test_bench_findings.py`, `test_bench_harness.py`, `test_bench_compute.py`, `test_bench_kaggle.py` (+1). Test dates are now ISO, because the date has a value rule.
  - `tests/fixtures/bench_timings.json`.
  - `bench/results/2026-12-10_smoke.json` was regenerated at clean 912ff34.
  - Commits: 912ff34 (code and tests), 6769945 (smoke JSON), plus this return.
- **EVIDENCE (commands I actually ran):**
  1. `.venv/bin/python -m pytest -q` at 912ff34 gives 790 passed and 2 failed (the committed-JSON tests). At 6769945 it gives `793 passed, 8 skipped`. `.venv/bin/python -m pytest -q tests/test_bench_*.py tests/unit/test_bench_static.py` gives `257 passed`. `.venv/bin/ruff check .` gives `All checks passed!`.
  2. Determinism. I ran `git checkout 912ff34 && python -m bench.run_all --experiment smoke --date 2026-12-10 --from-cache "cache/Download (3)-8cee77d697" --out-dir <scratch>`, and `cmp` against the committed `bench/results/2026-12-10_smoke.json` printed `BYTE-IDENTICAL`. Against the previous commit, the JSON diff has exactly these changes:
     - `git_sha`;
     - `testset_hash` 9284d6b9… → 6cdd8ee2…;
     - `latency_cost.runs[3].clip_id` `"Download (3)-8cee77d697"` → `"8cee77d697"`;
     - `source` → `"cache timings.json"`.

     KPI values are unchanged: ratio 1.0 FAIL, coverage 0.75 FAIL.
  3. `adv3.py` (Assurance's script, run from scratch and not committed): **no "PASSED (leak)" line**. All 15 direct mutations print `refused`, including:
     - the identifier-like Arabizi key `kifak_3amel_eh` and the Arabizi direction system key;
     - text in `clip_id`, `tag`, `kpi`, `runs[].source` and `gpu_name`.

     `committed smoke JSON violations: []`. End to end:
     - an Arabic `--from-cache` dir publishes `('abc123', 'cache timings.json')` (exit 0, no title);
     - `runs.jsonl` source `"merci كتير حبيبي"` exits 1 with `string outside the public allowlist ... runs[].source` and writes no files.

     The script's last block (`F4 two-dir layout`) crashes on `c04.bin` unlink because the committed fixture is already dev-only. That block now describes the committed state.
  4. `adv2.py` (rc 0). Held-out:
     - no env: refused;
     - `VAC_HELDOUT_OK=yes`: refused;
     - `VAC_HELDOUT_OK=1` without `VAC_TESTSET_DIR`, in-tree: exit 1 with no files (before this change it exited 0);
     - `baseline --split heldout` with only the flag: `refused: held-out runs read the custody test set only from $VAC_TESTSET_DIR ... it is unset`.

     F5 on a dirty clone: `Baseline`, `BASELINE`, `r1-asr`, `R-1`, `base`, `final`, `baseline`, `R1-asr`, `R8` and `baseline-rerun` are all refused (`needs a clean git tree`, exit 1, no files). `smoke` exits 0. On a clean clone, baseline stops at `test set not frozen`.
  5. Tests in `tests/test_bench_h0056.py`:
     - N1(a): one entry point per test. run_all is refused with no env dir, with an env dir that is not the test set, with an in-repo env dir, and for an in-tree baseline. transcribe `run` is refused with no env dir and with an in-repo dir; the model factory raises if it is called. transcribe CLI and `read_labels` are also refused. The held-out run from an out-of-repo custody dir succeeds.
     - N1(b): in-repo test sets have no held-out rows, labels or c04 files. A dev run on the committed tree succeeds with hash 6cdd8ee…. A held-out-bearing set placed inside the repo (`out/`, git-ignored, removed afterwards) is refused by run_all and transcribe.
     - N1(c): `test_bench_kaggle.py::test_expected_hash_defaults_to_committed_dev_only_hash`. A correctly frozen custody set is refused with `is not the logged` and writes no results.
     - N2: 21 mutation cases (the Evidence 7 strings and their neighbours), a check that every path has a rule, 2 end-to-end tests, and a check that a competitor dir not on the list is refused.
     - N3: 13 name cases plus 9 dirty-refusal cases in `test_bench_harness.py`.
- **DONE-WHEN CHECK:**
  - ✅ N1(a): Evidence 4 and 5. Entry points covered: run_all, transcribe (`run` and CLI) and `asr_eval.read_labels`.
  - ⚠️ N1(b): the in-repo test set that exists today, the smoke fixture, is dev-only and its hash is committed. A dev run on the committed tree succeeds with no held-out data. The code refuses any in-repo test set that holds held-out data. `bench/testset` is header-only and has **no FROZEN.sha256 yet**. Freezing it is a custody act for Assurance at intake, so I did not create one (see OQ1). The full custody hash goes to ACCESS_LOG only, as the Operator decided.
  - ✅ N1(c): the notebook defaults to the committed dev-only hash. Notebook tests: 8 passed.
  - ✅ N2: Evidence 3. The committed smoke JSON passes and was regenerated at clean 912ff34.
  - ✅ N3: deny by default. `Baseline`, `r1` and `final` are refused when the tree is dirty (tests and adv2).
  - ✅ The full suite is green at 6769945, ruff is clean, and everything is pushed.
- **DEVIATIONS FROM BRIEF:**
  - Commit 912ff34 on its own has 2 red tests (`test_committed_results_have_no_text` and `test_committed_smoke_json_passes_the_value_rules`), because the brief requires the JSON to be regenerated at a clean commit. 6769945 makes them green. Amending the commit would have left `git_sha` pointing at a commit that is no longer reachable.
  - The out dir is now created only after the allowlist check passes. Before this change, a refused run left an empty dir behind, which contradicted "writes nothing".
  - The date must be `YYYY-MM-DD` (value rule). Tests now use `2000-01-01` instead of `d`.
  - `COMPETITORS = ("capcut",)`. Any other competitor dir is refused from public results until someone adds it on purpose.
  - About 35 tool calls, within the budget of 60.
- **OPEN QUESTIONS:**
  1. (assurance-lead) At intake, freeze the dev-only `bench/testset` and commit its `FROZEN.sha256`. The Kaggle notebook refuses non-dry runs until that file exists at REPO_SHA. Is that the intended order?
  2. (assurance-lead) `_ID` allows identifier-like Arabizi (for example `kifak_3amel_eh`) as a clip_id value. Manifest clip ids are custody-chosen, and the cache id is now a hex hash. Should clip ids be restricted further, for example to `^c\d{2,3}$`?
  3. N4 (optional): no change was made to the `wer_ours` label.
- **CONFIDENCE:** High. Every item has a test and an adversarial rerun, and the results JSON is byte-identical on rerun.
- **NEXT RECOMMENDED STEP:** assurance-lead re-verifies (H-0057) with adv2/adv3, then updates DATA_POLICY (N1(d) and OQ2). Then intake and freeze of the dev-only `bench/testset`, then the baseline.
