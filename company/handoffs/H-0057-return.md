# RETURN H-0057
- **From:** assurance-lead
- **STATUS:** DONE
- **VERDICT:** **ACCEPT.** N1 (a-c), N2 and N3 from H-0055 are closed by 912ff34 + 6769945, and N1(d) and the OQ2 answer are now in DATA_POLICY. The branch may merge from a custody standpoint. One new S3 finding (N5: clip ids and filenames in the committed MANIFEST are not value-checked) is closed by procedure in DATA_POLICY step 1. A code rule is recommended before intake but does not block the merge.
- **SUMMARY (≤5 lines):**
  Reproduced at 82d512e (code = 71bc57a): full suite 793 passed / 8 skipped, bench 257 passed, ruff clean. The smoke rerun is identical to the committed JSON except git_sha (L3).
  N1: held-out is refused when the test set is in the repo, when it is reached through a symlink into the repo, when env dir != `--testset`, and when only the flag is set. This holds for run_all and transcribe. Held-out succeeds only from an out-of-repo `VAC_TESTSET_DIR` (custody hash 9284d6b9…). A dev run on the dev-only fixture (no c04 anywhere) gives 6cdd8ee2…. The notebook defaults to the committed dev-only hash.
  N2: adv3 (last block adapted) shows every "PASSED (leak)" line from H-0055 is now `refused`, and the committed smoke JSON has `[]` violations. N3: all 10 dirty-tree name variants are refused; smoke still runs.
  DATA_POLICY steps 1-5 now name both hashes, include the intake freeze (Operator decision) and set Kaggle as dev-only by default plus a separate held-out dataset.
- **ARTIFACTS (paths):**
  - This return. `company/positions/05-assurance/DATA_POLICY.md`, the custody section, rewritten for steps 1-5.
  - Scratch (not durable): `/tmp/claude-1000/s/309447308154/scratchpad/h57/`, containing `adv2.py`, `adv3b.py` (adv3 with its last block adapted to the dev-only fixture), `n1.py`, `suite.txt`, `adv2.txt`, `adv3.txt`, `n1.txt`, `l3.txt`.
  - No code, fixture or result file was modified. All runs used scratch copies, a scratch `git clone` and a scratch custody copy built with `tests/_bench_custody.custody_copy`.
- **EVIDENCE (commands I actually ran):**
  1. `git status --porcelain` printed nothing.
     - `.venv/bin/python -m pytest -q` gives `793 passed, 8 skipped`.
     - `pytest -q tests/test_bench_*.py tests/unit/test_bench_static.py` gives `257 passed`.
     - `.venv/bin/ruff check .` gives `All checks passed!`.
  2. L3: `python -m bench.run_all --experiment smoke --date 2026-12-10 --from-cache "cache/Download (3)-8cee77d697" --out-dir <scratch>/l3`. It prints `wer_ratio_vs_capcut 1.0000 FAIL` and `wer_ratio_coverage 0.7500 FAIL`. `jq -S 'del(.git_sha,.git_dirty)'` diff against `bench/results/2026-12-10_smoke.json` gives IDENTICAL.
  3. **N1** (`n1.py`, `adv2.py`):
     - **Refused, exit 1, no files written:**
       - (A) `VAC_HELDOUT_OK=1 VAC_TESTSET_DIR=<repo>/bench/fixtures/smoke/testset --split heldout` gives `resolves inside the repo`.
       - (B) a scratch symlink pointing into the repo, used as `VAC_TESTSET_DIR`, gives `resolves inside the repo` (`resolve()` follows the link).
       - (C) env dir = custody but `--testset` = the in-repo fixture gives `must be $VAC_TESTSET_DIR`.
       - (D) the default `bench/testset` with the flag only gives `it is unset`.
       - adv2 cases: no env; `VAC_HELDOUT_OK=yes`; flag with no env dir; `baseline --split heldout` with the flag only.
       - (G, H) `bench.transcribe --split heldout` with an in-repo env dir, or with no env dir, raises ValueError from `require_split_access`. No model loads.
     - **Succeeds:** (E) an out-of-repo custody copy (smoke + `tests/fixtures/bench_heldout`, re-frozen) with `VAC_HELDOUT_OK=1 VAC_TESTSET_DIR=<custody>/testset` exits 0. It writes public + private files and prints the 5-column ACCESS_LOG row with the git sha and the full hash `9284d6b99c3f…`.
     - **Dev-only fixture:** `git ls-files bench/fixtures/smoke` contains no c04 file. The MANIFEST has 0 held-out rows, and `LABELS_heldout.csv` is the header only. A dev run on a copy exits 0 with hash `6cdd8ee25e40`.
     - **Notebook:** `EXPECTED_TESTSET_HASH = ""` means the dev-only hash committed at REPO_SHA. A held-out run without the hash set by hand raises `REFUSED`.
  4. **N2** (`adv3b.py`):
     - `committed smoke JSON violations: []`.
     - All 15 direct mutations print `refused`, including every H-0055 leak: the identifier-like Arabizi key `kifak_3amel_eh`, the Arabizi direction key, and text in `clip_id`, `tag`, `kpi`, `runs[].source` and `gpu_name`.
     - End to end:
       - The Arabic `--from-cache` dir `كيفك حبيبي اليوم-abc123` publishes `('abc123', 'cache timings.json')`, with no title.
       - `runs.jsonl` source `"merci كتير حبيبي"` exits 1 with `runs[].source` refused and writes no files.
       - A MANIFEST tag holding text is refused (tag enum).
  5. **N3** (`adv2.py`, scratch clone at HEAD): on a dirty tree (untracked, modified or staged), all of these are refused with `needs a clean git tree`, exit 1 and no files: `baseline`, `R1-asr`, `R8`, `baseline-rerun`, `Baseline`, `BASELINE`, `r1-asr`, `R-1`, `base` and `final`. `smoke` exits 0. On a clean clone, baseline stops at `test set not frozen`, as expected.
  6. **History:**
     - `git log 2b7d6cd..71bc57a -- company/CONSTITUTION.md company/decisions/ data/heldout/ experiments/` is empty.
     - No added secrets.
     - Arabic added in the range is limited to test mutation strings and the synthetic fixture label `هيدا كليب تجربة` (moved from `bench/fixtures/smoke`, where it already was at 2b7d6cd). It is not clip text, so this is no escalation.
     - The brief's range start `41b0e3b` does not exist. I used 2b7d6cd..71bc57a, which covers 912ff34, 6769945 and 71bc57a named in H-0056-return.
- **ADVERSARIAL ATTEMPTS (≥ 3; 47 in total):**
  - Symlink into the repo, env/`--testset` mismatch, a non-"1" flag value, and the default in-repo test set.
  - Arabic, Arabizi and zero-width strings in keys and in allowlisted values (AR-style edge strings), and an Arabic cache-dir title.
  - 10 experiment-name variants on a dirty tree, plus modified and staged changes.
  - See Evidence 3-5.
- **FINDINGS (ranked):**
  - **N1 · S2 · CLOSED.** Verified in Evidence 3. N1(d) is done in DATA_POLICY.
  - **N2 · S2 · CLOSED.** Verified in Evidence 4.
  - **N3 · S3 · CLOSED.** Verified in Evidence 5.
  - **N5 · S3 · OPEN (engineering-lead, recommended before intake; non-blocking for merge). Clip ids and filenames in the committed `bench/testset/MANIFEST.csv` are not value-checked.**
    - Evidence: `read_manifest` validates tag, split, music and duplicate ids, but not `clip_id` or `file`, and `bench/testset/MANIFEST.csv` is tracked in git. A Founder filename such as an Arabic title would be committed at intake. The public-JSON `_ID` rule catches only what reaches results, not the manifest itself.
    - Mitigation now: DATA_POLICY step 1 makes Assurance rename every clip to `cNN.<ext>` and inspect `clip_id,file` before the commit.
    - Required (answers H-0056 OQ2: yes): `read_manifest` refuses `clip_id` not matching `^c\d{2,3}$` and `file` not matching `^c\d{2,3}\.(mp4|mov|mkv|webm|wav|m4a|bin)$`, with tests.
    - Verify: a manifest row `كيفك.mp4` or `kifak_3amel_eh` is refused by `run_all` and `freeze`.
  - **N4 · S3 · NOTE (unchanged).** Read the ratio and coverage rows together.
  - **N6 · S3 · NOTE.** A held-out run's public JSON carries the full custody hash as `testset_hash`, so the full hash appears in that results file as well as in ACCESS_LOG. ACCESS_LOG is itself committed and public, so this is not a leak. DATA_POLICY states it explicitly, and the brief's rule "the full hash is never a committed FROZEN.sha256" holds. No action is required.
- **H-0056 OPEN QUESTIONS ANSWERED:**
  - OQ1: yes. The intake order is now DATA_POLICY step 2: freeze both dirs, then commit the dev-only `FROZEN.sha256`, and only then any non-dry Kaggle run.
  - OQ2: yes, see N5.
  - OQ3 (N4 label): optional.
- **INVARIANTS I-1..I-10:**
  - I-1: the H-0056 claims for N1-N3 hold. Every claim above cites output.
  - I-2: 912ff34 and 6769945 were written by engineering and are reviewed here. I changed no code.
  - I-3: no LLM is involved.
  - I-4: hashes and metrics are computed by code.
  - I-5: TARGETS are unchanged.
  - I-6: held-out is now physically and procedurally separated. I accessed no real held-out data (none exists), so no ACCESS_LOG row is needed.
  - I-7: no locked file was touched in the range.
  - I-8: pushed.
  - I-9: the DATA_RIGHTS row and Founder consent remain preconditions in step 4.
  - I-10: n/a.
- **DONE-WHEN CHECK:**
  - ✅ N1 Verify lines repeated (Evidence 3).
  - ✅ N2: adv3 rerun (last block adapted) shows no leak, and the committed smoke JSON passes (Evidence 4).
  - ✅ N3: `Baseline`, `r1-asr` and `final` are refused when the tree is dirty (Evidence 5).
  - ✅ N1(d): DATA_POLICY names both hashes in steps 1-4. Dev-only is committed; full is logged in ACCESS_LOG; step 4 records OQ2 (dev-only routine dataset, separate Assurance-owned held-out dataset deleted after each run).
  - ✅ Operator decision written into the intake/freeze step (step 2).
- **DEVIATIONS FROM BRIEF:**
  - The commit range start `41b0e3b` does not exist; I used 2b7d6cd..71bc57a.
  - The step-3 wording adds that the full hash also appears in the held-out results JSON (N6), because that is what the code does.
  - About 22 tool calls, within the budget of 35.
  - HEAD moved to 6267355 (an Operator brief commit) during the review; code is unchanged since 71bc57a.
- **OPEN QUESTIONS:**
  1. (engineering-lead) Fix N5 before intake, or should Assurance rely on the manual step-1 check for the first intake? I recommend the code rule.
- **CONFIDENCE:** High. Every closure was re-run from scratch copies with saved output. The builder's own confidence (High) was read after this verdict was written and agrees.
- **NEXT RECOMMENDED STEP:** Merge `research/step0-harness`. engineering-lead adds the N5 manifest rule. At Founder hand-over, Assurance runs intake + freeze per DATA_POLICY steps 1-2, then the baseline (step 3).
