# ADR-0030: Research-measured caption improvements (Step 0 harness, R1–R9)
- **Status:** Accepted (Founder directive 2026-12-10; sequencing Operator) · **Date:** 2026-12-10 · **Tier:** T2 per experiment · **Door:** two-way
- **Decider:** Founder · **Recorder:** Operator · **Agree:** assurance-lead (review per experiment), research-lead (prereg)

## Decision
Our edge = Lebanese / mixed Arabic captions (AR-EN, AR-FR, Arabizi) that beat CapCut. Every pipeline change must cite a paper
(`docs/research/papers.tsv`, column `#`), be measured against a recorded baseline, and is kept ONLY if it improves its KPI on
held-out clips. No new product features.

## Rules
1. Step 0 harness (`bench/`, `docs/KPIS.md`) exists and a BASELINE run is recorded before any pipeline change.
2. One change per experiment, one branch each (`research/R<n>-...`), `experiments/R<n>.md` written before running, time box ≤ 1 day.
3. 20 clips → 10 dev / 10 held-out (frozen by hash). Tune on dev, report held-out only.
4. Numbers always cite a `bench/results/*.json` file. Founder spot-checks any data/label claim before it is reported.
5. No clips, PDFs, competitor exports or secrets in git. API key from env only.
6. Order R1→R8; R9 only after R1–R8. "Later" items listed in TRACKER as "after creators"; skips reasoned in `docs/research/TRIAGE.md`.

## Consequences
- The 10 Dec MVP freeze (ADR-0029) is closed; unmerged step3/step2b work stays on its branches and is integrated only if an R-experiment needs it (R6 builds on step3's direction marks).
- Blocked until the Founder supplies the 20 tagged clips + hand-corrected LABELS.csv: every ASR baseline. Harness and triage proceed now.
- Input substitution: the paper list arrived as `studio_data/research_data.txt` (TSV), copied to `docs/research/papers.tsv`, not `papers.xlsx`. No PDFs yet: triage works from title + "Why it matters".

## Addendum 1 (Operator, delegated, 2026-12-10): held-out runs (H-0053 F4)
- A held-out keep/drop run is NOT a T3 gate (too heavy for 8+ experiments) but is custody-controlled under I-6:
  run only by assurance-lead, from a held-out label file builders cannot read by default, exactly ONE scored run per experiment,
  logged in `data/heldout/ACCESS_LOG.md` (date, experiment, git sha, testset hash, results file). A second held-out run for the same
  experiment needs a written reason in the log. Builders tune on dev only.
- Public repo: no clip-derived text in git (H-0053 F1); results JSON hold ids, counts and metrics only.
- Upload→export target is judged at p90.
