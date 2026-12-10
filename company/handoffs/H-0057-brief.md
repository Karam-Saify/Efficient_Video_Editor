# BRIEF H-0057
- **To:** assurance-lead
- **Tier / Milestone:** T2 re-verify / ADR-0030 Step 0 (T-088)
- **Date:** 2026-12-10

1. **Objective (with why):** Check that the H-0056 fixes close H-0055 N1-N3, then write the custody procedure, so that the baseline can be recorded at intake.
2. **Inputs:** `company/handoffs/H-0055-return.md`, `H-0056-brief.md`, `H-0056-return.md`, branch `research/step0-harness` commits 41b0e3b..71bc57a (or the range named in H-0056-return), your scripts in `/tmp/claude-1000/s/309447308154/scratchpad/h55/scripts/`, `company/positions/05-assurance/DATA_POLICY.md`.
3. **Constraints:** Read-only on code. Required changes go back as findings (I-2). No real clips. The repo is PUBLIC.
4. **Output:** `company/handoffs/H-0057-return.md` with a verdict (ACCEPT / ACCEPT-WITH-CHANGES / REJECT), plus DATA_POLICY.md edits.
5. **Done when:**
   - [ ] N1 Verify lines from H-0055 repeated: an in-repo held-out run is refused; a dev run succeeds with no held-out labels or clips present; a held-out run succeeds only from an out-of-repo `VAC_TESTSET_DIR`; the notebook expects the dev-only hash.
   - [ ] N2: adv3.py rerun (adapt its last block to the dev-only fixture) shows no leak; the committed smoke JSON passes.
   - [ ] N3: `Baseline`, `r1` and `final` are refused on a dirty tree.
   - [ ] N1(d): DATA_POLICY steps 1-4 name both hashes. The dev-only hash is committed; the full hash is logged only in ACCESS_LOG. Step 4 records the OQ2 answer: Kaggle datasets are dev-only, and the held-out dataset is separate, Assurance-owned and deleted after each run.
   - [ ] **Operator decision (H-0056 OQ):** yes, Assurance freezes and commits the dev-only `bench/testset/FROZEN.sha256` at intake, before any non-dry Kaggle run. Write this into the intake step.
6. **Out of scope:** F6, F7, N4, and the intake itself (it waits for the Founder's labels and clips).
7. **Effort budget:** max 35 tool calls.
8. **Escalate if:** clip text is found in pushed history, or ADR-0030 needs a change.
9. **Termination:** the verdict and the DATA_POLICY edits are committed and pushed.
10. **Consulted:** engineering-lead fixes anything you require.
