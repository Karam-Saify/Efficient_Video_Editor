# BRIEF H-0056
- **To:** engineering-lead
- **Tier / Milestone:** T2 / ADR-0030 Step 0 (T-088)
- **Date:** 2026-12-10

1. **Objective (with why):** Close H-0055 N1(a-c), N2 and N3 so the baseline can be recorded. The held-out set must stay separate from builders (I-6), and the public repo must never receive clip text.
2. **Inputs:** `company/handoffs/H-0055-return.md` (the Required and Verify lines for N1-N3 are the spec), `H-0053-return.md`, `H-0054-return.md`, `bench/`, `tests/test_bench_*.py`, `bench/kaggle/`. Assurance's adversarial scripts are in `/tmp/claude-1000/s/309447308154/scratchpad/h55/` (adv2.py, adv3.py). Use them to reproduce, but do not commit them.
3. **Constraints:** Branch `research/step0-harness`. No real clips. No new dependencies. Results JSON stays byte-deterministic. The repo is PUBLIC. Do not edit DATA_POLICY.md (Assurance owns it, N1(d)).
4. **Output:** code and tests committed and pushed, plus `company/handoffs/H-0056-return.md` (standard return format with the evidence commands you actually ran).
5. **Done when:**
   - [ ] N1(a): `--split heldout` in run_all AND transcribe refuses unless the test set comes from `VAC_TESTSET_DIR` and resolves outside the repo. One test per entry point.
   - [ ] N1(b): the in-repo test set is dev-only: no held-out rows in the manifest, and `LABELS_heldout.csv` is header-only. Its hash is committed. A dev run succeeds with no held-out labels or clips present. The full custody dir's hash is logged only in ACCESS_LOG (Operator decision, H-0055 OQ1: accepted).
   - [ ] N1(c): the Kaggle notebook's `EXPECTED_TESTSET_HASH` is the dev-only hash, and the notebook tests still pass.
   - [ ] N2: every allowlisted string path has a value rule (id regex, hex hash, enum or fixed vocabulary). `from_cache` publishes the video_id hash suffix, not the directory title. Direction keys must be known system names. Tests use the H-0055 Evidence 7 strings, and adv3.py shows no "PASSED (leak)". The committed smoke JSON still passes; regenerate it at a clean commit if its content changes.
   - [ ] N3: deny by default. Only `smoke` and a `dev-` prefix may run on a dirty tree. Tests show that `Baseline`, `r1` and `final` are refused when dirty.
   - [ ] Full suite green, ruff clean, pushed.
6. **Out of scope:** F6 (normaliser), F7 (speed), N4 apart from an optional coverage note on the `wer_ours` label, and DATA_POLICY text.
7. **Effort budget:** max 60 tool calls.
8. **Escalate if:** N1(b) needs a change to ADR-0030, or any fix would break determinism.
9. **Termination:** return written, committed and pushed.
10. **Consulted:** assurance-lead re-verifies (H-0057) and updates DATA_POLICY N1(d) plus the OQ2 answer.
