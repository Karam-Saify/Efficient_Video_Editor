# RETURN S-27 (creative-lead)
- **STATUS:** DONE (anchors UNCALIBRATED, honest gap)
- **Summary:** Rubric v2: 11 scored items (Q4 split into Q4a/Q4b, new Q9 mixed-script parity, Q10 sound-off), observable anchors, evidence rule, pairwise mode, auto-outcomes. Eval protocol: 2 versions/job, seeded randomised order, ar+en rater instructions, tie rules, kappa/alpha checks, explicit win rule. Sample size: about 37 decisive jobs for 70% preference (80% power); pilot of 5-12 jobs is directional only.
- **Artifacts:** company/positions/04-creative/RUBRIC_v2.md, company/positions/04-creative/EVAL_PROTOCOL.md
- **Evidence:** sign-test p-values recomputed with python math.comb (6/6 .016, 8/10 .055, 9/10 .011, 10/12 .019, 15/20 .021). Anchors derive from RUBRIC.md v1, ARABIC_QA.md, STYLE_GUIDE.md, EXP-008 results (1.6x height ratio, per LOG H-0016). Power figure (about 37) is a normal approximation computed inline, not scipy-checked.
- **Deviations:** none. No git writes, no external sources.
- **Open questions:** Founder: first pilot A/B pairing; who are the 2 native Arabic raters; ADR-0024 (rater data retention) status; Founder calibration scores (FOUNDER_TASTE.md empty) needed before anchors are real.
- **Confidence:** medium on structure, low on numeric anchors and weights (unfitted).
- **ROI:** about 12 tool calls, sonnet-level cost; unblocks pilot eval design and pre-registration.
