# BRIEF H-0054
- **To:** engineering-lead
- **Tier / Milestone:** T2 / ADR-0030 Step 0 (T-088), then continue with H-0052 (T-100)
- **Date:** 2026-12-10

1. **Objective (with why):** Close the assurance findings that block a trustworthy baseline (H-0053 F2–F4), then build the Kaggle notebook (H-0052).
2. **Inputs:** `company/handoffs/H-0053-return.md` (findings F2, F3, F4 and the I-2 review of commit 5bee7b8), ADR-0030 Addendum 1 (held-out custody rule), `company/positions/05-assurance/DATA_POLICY.md`, `company/handoffs/H-0052-brief.md`.
3. **Constraints:** Branch `research/step0-harness`; commit each test-green unit; push. No clip-derived text in git (public repo). No `src/` changes.
4. **Output:**
   - F2: WER/CER ratio vs a competitor computed only on clips where BOTH systems were evaluated, with a missing hypothesis scored as WER 1.0 for the system that lacks it; result FAIL (not PASS) when coverage < 100%; coverage printed in the KPI table and stored in JSON; test.
   - F3: label validation (finite, 0 ≤ start < end ≤ clip duration + 0.5 s, sorted, no overlaps beyond 0.1 s); run_all refuses invalid labels; tests.
   - F4: separate files `bench/testset/LABELS_dev.csv` and `LABELS_heldout.csv` (both git-ignored); default split = dev; `--split heldout` requires env `VAC_HELDOUT_OK=1` and appends a line to `data/heldout/ACCESS_LOG.md` template output (print the line to add; do not edit `data/heldout/` yourself); freeze covers both; tests.
   - I-2: review commit 5bee7b8 (assurance's custody fix); note verdict in the return.
   - Then do all of H-0052.
   - Return `company/handoffs/H-0054-return.md` (cover H-0052 in the same return).
5. **Done when:** [ ] F2–F4 fixed with tests · [ ] 5bee7b8 reviewed · [ ] H-0052 Done-when met · [ ] full suite green · [ ] pushed
6. **Out of scope:** running a baseline; R-experiments; majority-script and fix-time definitions (research-lead).
7. **Effort budget:** max 70 tool calls.
8. **Escalate if:** a fix changes any KPI definition in docs/KPIS.md.
9. **Termination:** all done or budget hit → PARTIAL.
10. **Consulted:** assurance-lead re-checks F2–F4 in the next review.
