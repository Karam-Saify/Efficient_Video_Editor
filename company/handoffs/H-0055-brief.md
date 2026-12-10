# BRIEF H-0055
- **To:** assurance-lead
- **Tier / Milestone:** T2 re-review / ADR-0030 Step 0 (T-088)
- **Date:** 2026-12-10

1. **Objective (with why):** Re-review of the Step 0 harness after H-0054 so the baseline can be recorded. The H-0053 S2 findings F2-F4 must be closed before any number counts as evidence.
2. **Inputs:** `company/handoffs/H-0053-return.md`, `company/handoffs/H-0054-return.md`, branch `research/step0-harness` commits 6a9fe29..41f1297. Of these, f9ac5a6 is the public-result **allowlist** (it replaces the `PRIVATE_KEYS` denylist check, per I-2 notes a/b in H-0054) and 41f1297 is **F5** (baseline/R* runs are refused on a dirty tree). Also `bench/`, `tests/test_bench_*.py`, `company/positions/05-assurance/DATA_POLICY.md`.
3. **Constraints:** Read-only on code. Any fix is returned as a required change (I-2). No real clips. The repo is PUBLIC.
4. **Output:** `company/handoffs/H-0055-return.md` with the verdict (ACCEPT / ACCEPT-WITH-CHANGES / REJECT), findings ranked, and the repro commands you actually ran.
5. **Done when:**
   - [ ] F2 re-check: with c05 ours present vs absent, the ratio must not improve, and coverage < 1 gives FAIL
   - [ ] F3 re-check: repeat A8 (NaN) and A9 (out of range), and both must give `run_all refused`
   - [ ] F4 re-check: the dev/held-out label files are separate and frozen together, held-out needs `VAC_TESTSET_DIR`, and the ACCESS_LOG line is printed
   - [ ] F5 check: a dirty-tree baseline/R* run is refused and writes no file, while smoke still runs
   - [ ] Allowlist: try to get any text (Latin, Arabizi, Arabic, in values or keys) into a public result and confirm it is refused, and that the committed smoke JSON passes
   - [ ] Answer H-0054 OQ2: is a private Kaggle dataset holding `LABELS_heldout.csv` acceptable, or must Kaggle datasets be dev-only?
6. **Out of scope:** F6 (normaliser folding, research-lead R1 prereg), F7 (Levenshtein speed), the real Kaggle GPU run (Founder).
7. **Effort budget:** max 35 tool calls.
8. **Escalate if:** clip-derived text is found in pushed history (→ incident), or a fix needs a schema/ADR change.
9. **Termination:** the verdict is written and committed and pushed on `research/step0-harness`.
10. **Consulted:** engineering-lead fixes anything required. The Operator decides OQ1 (see below).

**Operator decision on H-0053 OQ1 (recorded here):** yes. Each R1-R8 held-out keep/drop run counts as a gate under I-6. Assurance runs it, and each one is logged in ACCESS_LOG.
