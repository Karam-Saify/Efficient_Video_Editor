# BRIEF H-0053
- **To:** assurance-lead
- **Tier / Milestone:** T2 review / ADR-0030 Step 0 (T-088)
- **Date:** 2026-12-10

1. **Objective (with why):** Independent review of the Step 0 harness before any baseline is recorded, because every R1–R8 keep/drop decision will rest on these numbers.
2. **Inputs:** `company/handoffs/H-0051-brief.md` (incl. Addendum A), `company/handoffs/H-0051-return.md`, branch `research/step0-harness` commits 27c04f3..e88dd49, `bench/`, `docs/KPIS.md`, `tests/test_bench_*.py`, `company/decisions/ADR-0030-research-measured-improvements.md`.
3. **Constraints:** Read-only on `bench/` code except the custody fix below (you may write the fix or return it as a required change). No clips touched. The GitHub repo is PUBLIC.
4. **Output:** `company/handoffs/H-0053-return.md` with verdict ACCEPT / ACCEPT-WITH-CHANGES / REJECT, findings ranked, and repro commands you actually ran.
5. **Done when:**
   - [ ] Repro run: bench tests + `python -m bench.run_all --experiment smoke`
   - [ ] Spot-check normaliser rules, WER/CER arithmetic on one fixture by hand, freeze/hash refusal, held-out-only default
   - [ ] **Custody (Operator decision, apply it):** because the repo is public, no held-out or dev caption/transcript text may enter git. Results JSON committed to `bench/results/` keep ids, counts and metrics only; any text (`incorrect_lines`, hypotheses) goes to a git-ignored `bench/results/private/`. Verify the committed smoke JSON contains no clip-derived text (synthetic fixture text is fine); fix or require fix.
   - [ ] Confirm upload→export target is judged at **p90** (Operator decision, matches cost p90); KPIS.md says so
   - [ ] `data/heldout/ACCESS_LOG.md` procedure covers the freeze step and a future private Kaggle upload
6. **Out of scope:** majority-script char-vs-word (research-lead), fix-time proxy (research-lead + Founder), Kaggle notebook (H-0052).
7. **Effort budget:** max 40 tool calls.
8. **Escalate if:** any clip-derived text is already in pushed history (→ incident).
9. **Termination:** verdict written.
10. **Consulted:** engineering-lead fixes anything required.
