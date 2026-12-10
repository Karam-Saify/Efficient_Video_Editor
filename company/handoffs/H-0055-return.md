# RETURN H-0055
- **From:** assurance-lead
- **STATUS:** DONE
- **VERDICT:** **ACCEPT-WITH-CHANGES.** F2 and F3 are closed. F5 is closed for the canonical names. The baseline may be recorded only after **N1** (held-out separation, the remainder of F4) and **N2** (allowlist constrains paths but not values) are closed. Both are small code and procedure changes; neither needs a schema or ADR change.
- **SUMMARY (≤5 lines):**
  Reproduced at a64e84a (HEAD includes 41f1297): bench tests 199 passed, full suite 735 passed / 8 skipped, ruff clean. The smoke rerun matches the committed JSON byte for byte except git_sha.
  F2 closed: removing ours c05 never gives a PASS, and coverage < 1 is FAIL even when the ratio is 0.15. F3 closed: A8 (NaN, nan, 1e400) and A9 (-5,999) both give `run_all refused` and write no file.
  F4 only partly closed: held-out needs `VAC_HELDOUT_OK=1` (a self-set flag), not `VAC_TESTSET_DIR`. Because one hash covers both label files and every manifest clip, an in-tree dev run needs the held-out labels and clips in the builder's tree (N1).
  Allowlist: off-list strings and non-identifier keys (Latin, Arabizi, Arabic, zero-width) are refused, and the committed smoke JSON passes. But allowlisted paths accept any value: an Arabic cache-dir title and caption text in runs.jsonl `source` both reached a public result (N2). F5: `Baseline`, `r1-asr` and `final` bypass the dirty-tree check (N3). OQ2: Kaggle datasets must be dev-only.
- **ARTIFACTS (paths):**
  - This return. Scripts and outputs are in the session scratchpad (`/tmp/claude-1000/s/309447308154/scratchpad/h55/`: `scripts/adv.py`, `adv2.py`, `adv3.py`; `adv_f2f3.txt`, `adv_f4f5.txt`, `adv_allow.txt`, `smoke.txt`). The scratchpad is not durable; the key outputs are quoted below.
  - No code or fixture was modified. All runs used scratch copies of `bench/fixtures/smoke` and a scratch `git clone` for F5.
- **EVIDENCE (commands I actually ran):**
  1. `git status --porcelain` printed nothing (clean). `.venv/bin/python -m pytest -q tests/test_bench_*.py tests/unit/test_bench_static.py` gives `199 passed`. `.venv/bin/ruff check bench tests` gives `All checks passed!` `.venv/bin/python -m pytest -q` gives `735 passed, 8 skipped`.
  2. `.venv/bin/python -m bench.run_all --experiment smoke --out-dir <scratch>/smoke --date 2026-12-10 --from-cache "cache/Download (3)-8cee77d697"` printed `wer_ratio_vs_capcut 1.0000 FAIL` and `wer_ratio_coverage 0.7500 FAIL`. `diff` of `jq -S 'del(.git_sha,.git_dirty)'` against `bench/results/2026-12-10_smoke.json` gives IDENTICAL (L3).
  3. **F2** (`adv.py`, scratch copy, `--root`):

     | Case | Ratio | Coverage |
     |---|---|---|
     | c05 ours absent (base) | 1.0 FAIL | 0.75 FAIL |
     | c05 ours present, correct | 0.25 PASS | 1.0 |
     | c05 ours present, 1 wrong word | 0.5 PASS | 1.0 |
     | c05 ours present, garbage with 6 insertions | 2.5 FAIL | 1.0 |
     | ours c03 and c05 absent, CapCut wrecked | **0.15 FAIL** | 0.5 FAIL |
     | CapCut c02 missing | 0.167 FAIL | 0.75 FAIL |
     | CapCut perfect (0 errors) | None, `not measured` | 1.0 |

     A missing hypothesis never yields PASS, and coverage < 1 forces FAIL even when the ratio is under target. Closed.
  4. **F3** (`adv.py`, re-frozen scratch copies). Each of the following gives exit 1, `files=[]` and `run_all refused`:
     - A8 `NaN` start ("start_s/end_s not finite"); also `nan` end and `1e400`;
     - A9 `-5,999` ("start_s < 0", "end_s 999.0 beyond clip duration 3.0 + 0.5", overlap);
     - end 3.6 on a 3.0 s clip;
     - a duplicate row (overlap);
     - a dev clip with no label rows;
     - a row with empty text;
     - held-out c04 in the dev labels.

     End 3.4 (within the +0.5 s tolerance) is accepted by design. `١.٥` (Arabic-Indic digits) parses as 1.5 via `float()`; the value is correct, so this is not a defect. Closed.
  5. **F4** (`adv2.py`):
     - `--split heldout` with no env gives `refused ... set VAC_HELDOUT_OK=1`. `VAC_HELDOUT_OK=yes` is also refused.
     - `VAC_HELDOUT_OK=1` with **no `VAC_TESTSET_DIR`**, on the in-tree test set, exits 0, writes the files and prints the ACCESS_LOG row (5 columns, git sha, full testset hash, results path). The same happens for `--experiment baseline --split heldout`.
     - A dev run with `LABELS_heldout.csv` absent is refused with `No such file`. A dev run with `LABELS_heldout.csv` header-only is refused with `testset hash mismatch`.
     - A legacy `LABELS.csv` is refused.
     - A two-dir layout works with the current code. A dev-only dir (manifest without held-out rows, no c04 clip, header-only held-out labels, re-frozen) runs dev with hash `6cdd8ee25e40`, and its `--split heldout` is refused as empty. `bench.transcribe --split heldout` has no env gate.
  6. **F5** (`adv2.py`, `git clone` of HEAD into scratch; `bench.run_all.REPO` resolves to the clone):
     - With an untracked file present, `baseline`, `R1-asr`, `R8` and `baseline-rerun` are refused ("needs a clean git tree"), exit 1, no file written. A modified `bench/asr_eval.py` and a staged change are also refused.
     - `smoke` on the dirty tree exits 0 and writes its file (git_dirty is recorded).
     - On a clean tree, baseline gets past the dirty check and stops at `test set not frozen`, as expected.
     - **Bypass:** on a dirty tree, `Baseline`, `BASELINE`, `r1-asr`, `R-1`, `base` and `final` pass the dirty check and reach the freeze check (N3).
  7. **Allowlist** (`adv3.py`).
     - Calling `run_all.public_result` directly on mutated copies of the committed smoke JSON, the following are refused: a Latin new field; Arabizi in `asr.clips[].wer`; Arabic in `kpis[].value`; Arabic in a nested list; an Arabic key; a Latin key with a space; text in `direction.<system>.lines`; a zero-width key.
     - **Passed (leak):** an identifier-like Arabizi key (`kifak_3amel_eh`) with a numeric value, and an Arabizi direction system key. Text in the allowlisted paths `asr.clips[].clip_id`, `.tag`, `kpis[].kpi`, `latency_cost.runs[].source` and `hardware.gpu_name` also passed.
     - End to end, `--from-cache <dir named "كيفك حبيبي اليوم-abc123">` wrote `clip_id`/`source` = the Arabic title into the public JSON, exit 0. A `runs.jsonl` `source` of `"merci كتير حبيبي"` was also written to the public JSON, exit 0. A MANIFEST tag holding text is refused (tag enum).
     - `_public_violations(committed smoke JSON)` gives `[]`.
  8. History and secrets: `git log 6a9fe29..41f1297 -- company/CONSTITUTION.md company/decisions/ data/heldout/` is empty. There are no added secrets (the only matches are test regex literals). No Arabic was added outside fixtures and tests in the range. The committed smoke JSON holds the cache dir name `Download (3)-8cee77d697`, which is a generic filename, not clip-derived text, so there is no incident.
- **ADVERSARIAL ATTEMPTS (≥ 3; 45 in total):** see Evidence 3-7. These include an empty reference text, extreme insertions, Arabic, Arabizi and zero-width strings in values and keys, out-of-range, NaN and inf times, and case or name variants of experiment names.
- **FINDINGS (ranked):**
  - **N1 · S2 · OPEN (engineering-lead code; assurance-lead DATA_POLICY). F4 remainder, I-6.**
    - Evidence: Evidence 5. Held-out access is gated only by `VAC_HELDOUT_OK=1`, which anyone can set. It does not need `VAC_TESTSET_DIR` (a brief Done-when item, not met) and runs on the in-tree `bench/testset`.
    - Because `freeze` hashes `MANIFEST.csv` + `LABELS_dev.csv` + `LABELS_heldout.csv` + every manifest clip, a builder's in-tree dev run is possible only if the held-out labels and held-out clips sit in the builder's tree. That contradicts DATA_POLICY step 1 ("Builders receive the dev half only") and ADR-0030 Addendum 1 ("a held-out label file builders cannot read by default").
    - Required:
      - (a) `--split heldout` (in run_all and in transcribe) refuses unless the resolved test set comes from `VAC_TESTSET_DIR` and resolves outside `REPO`. Add a test for each.
      - (b) Two frozen dirs: a dev-only dir (manifest without held-out rows, header-only `LABELS_heldout.csv`; the hash committed) and the full custody dir (hash logged in ACCESS_LOG only). Evidence 5 shows the current code already supports this.
      - (c) The Kaggle notebook's `EXPECTED_TESTSET_HASH` is set to the dev-only hash.
      - (d) assurance-lead updates DATA_POLICY steps 1-3 to name both hashes.
    - Verify: I repeat Evidence 5. In-tree `VAC_HELDOUT_OK=1 --split heldout` must be refused, a dev run must succeed in a tree with no held-out labels or clips, and the held-out run must succeed only from an out-of-repo `VAC_TESTSET_DIR`.
  - **N2 · S2 · OPEN (engineering-lead). Allowlist constrains paths, not values (public repo, custody).**
    - Evidence: Evidence 7. A cache-dir title and a free-text `runs.jsonl` `source` reach the public JSON unrefused. Identifier-like text survives as a key.
    - Required:
      - Each allowlisted path gets a value rule, for example ids and keys `^[a-z0-9_.\-]{1,40}$` or an enum, hashes as hex, `source`/`cost_scope` from a fixed vocabulary, hardware fields as they are.
      - `from_cache` publishes the video_id hash suffix, not the directory title.
      - `direction` keys must be known system names.
      - Add tests built from my Evidence 7 strings.
    - Verify: I rerun `adv3.py`, and every "PASSED (leak)" line must become "refused" while the committed smoke JSON still passes.
  - **N3 · S3 · OPEN (engineering-lead). F5 residual.**
    - Evidence: Evidence 6. `RECORDED = ^(baseline|R\d)` is case-sensitive and opt-in, so `Baseline`, `r1-asr` and `final` run on a dirty tree and write a results file that looks like evidence.
    - Required: deny by default. Only `smoke` (and an explicit `dev-*` prefix, if wanted) may run dirty; every other name needs a clean tree.
    - Verify: test that `Baseline`, `r1` and `final` are refused when dirty.
  - **N4 · S3 · NOTE. Missing = WER 1.0 is not the worst case.** A hypothesis with insertions scores above 1.0 (2.5 vs 1.0 in Evidence 3), so dropping such a hypothesis lowers the ratio. The coverage FAIL keeps the gate safe. Keep-or-drop decisions must read both the ratio and the coverage rows; no change is required. The unpaired `wer_ours` row (0.1) sits next to the FAIL ratio; consider adding coverage to its label.
- **OQ2 ANSWER (H-0054): Kaggle datasets must be dev-only.** The routine dataset that the notebook attaches must hold the dev-only dir from N1(b): no held-out rows, clips or labels.
  - Reasons:
    - Whoever runs the notebook can read every attached file, and Kaggle-side reads cannot be written to ACCESS_LOG.
    - Dataset versions persist after "deletion" of the latest version.
    - I-6 allows exactly one logged held-out run per experiment (Addendum 1, DATA_POLICY step 3).
  - The held-out run on Kaggle uses a separate, private, Assurance-owned dataset that is not shared with anyone. It is attached only for the logged run, after the DATA_RIGHTS row and Founder consent exist (H-0053 F8). Its versions are deleted after each run, and each step is logged.
  - I will write this into DATA_POLICY step 4 together with N1(d).
- **INVARIANTS I-1..I-10:**
  - I-1: the H-0054 claims for F2 and F3 hold. The F4 claim "held-out needs `VAC_HELDOUT_OK=1`" holds, but it is weaker than H-0053 F4 required (N1).
  - I-2: f9ac5a6 and 41f1297 were written by engineering and are reviewed here.
  - I-3: no LLM is involved.
  - I-4: arithmetic is done in code (the paired ratio was hand-checked: 1/4, 2/4, 10/4, 6/40).
  - I-5: TARGETS are unchanged, plus coverage ≥ 1.0.
  - I-6: N1.
  - I-7: no locked file was touched in the range.
  - I-8: pushed.
  - I-9: F8 still applies before any Kaggle upload.
  - I-10: n/a.
- **DONE-WHEN CHECK:**
  - ✅ F2 re-check (Evidence 3).
  - ✅ F3 re-check: A8 and A9 both give `run_all refused` (Evidence 4).
  - ⚠️ F4 re-check: the label files are separate and frozen together, and the ACCESS_LOG line is printed. But **held-out does not need `VAC_TESTSET_DIR`**, and freezing them together forces the held-out labels into the builder's tree (N1).
  - ✅ F5 check: dirty baseline/R* runs are refused with no file written, and smoke still runs. Name variants bypass the check (N3).
  - ⚠️ Allowlist: off-list strings and keys are refused and the committed smoke JSON passes, but text on allowlisted paths gets through (N2).
  - ✅ OQ2 answered (above).
- **DEVIATIONS FROM BRIEF:** About 15 tool calls, within the budget of 35. Procedural slip: H-0054's CONFIDENCE line was in the return file I was told to read, so I saw it before writing this verdict. The verdict rests only on the reproductions above.
- **OPEN QUESTIONS:**
  1. (Operator) N1(b) means one committed hash (dev-only) plus one hash logged only in ACCESS_LOG (full). Confirm this is acceptable under DATA_POLICY step 2, which says "commit FROZEN.sha256 only". I propose yes.
  2. (research-lead) F6 is still open for the R1 prereg (out of scope here).
- **CONFIDENCE:** High. Every finding has a reproduction command and output. N1 and N2 are design gaps, not miscalculations.
- **NEXT RECOMMENDED STEP:** engineering-lead fixes N1(a-c), N2 and N3 with tests. assurance-lead updates DATA_POLICY (N1(d) and the OQ2 answer) and re-runs `adv2.py` and `adv3.py`. Then intake and freeze, and the baseline is recorded.
