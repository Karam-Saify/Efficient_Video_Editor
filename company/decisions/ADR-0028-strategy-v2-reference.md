# ADR-0028: Adopt "Arabic Creative Intelligence Platform – Master Strategy v2" as long-term reference (no new workstreams)
- **Status:** Accepted (Founder) · sequencing = Operator proposal, Founder may correct
- **Date:** 2026-11-29 · **Tier:** T2 (items touch schema, metrics, eval) · **Door:** two-way
- **Decider:** Founder · **Recommender:** Operator (sequencing only)

## Decision (Founder, verbatim intent)
- Strategy v2 is a LONG-TERM REFERENCE in `docs/STRATEGY_V2.md` (archival style; top table maps its 8 workstreams onto existing pillars/epics). Execution stays in TRACKER.md. Not adopted: 12-month phase timing, 8-workstream org structure.
- Adopt now: (1) Arabic Creative Vocabulary v0, `data/vocabulary/arabic_creative_vocab.json`, ≥50 entries, creative-lead owns, Founder reviews 20 Lebanese entries; (2) Arabizi + Arabic-French in code-switch and caption render tests; (3) METRICS/EVAL rules: per-dialect reporting with n, error-source tag ASR|LANGUAGE|RECIPE|RENDER|UX on every failure, readiness judged on rendered video only; (4) failure-to-fix loop: tracker/incident rows carry the tag, weekly count by source in /daily on Sundays; (5) Director: ambiguous or high-impact request → safe default + one-line why, OR one short question; log which; (6) ACID record fields merged into `schemas/annotation.schema.json`, consent tier + provenance mandatory.
- Deferred (need evidence first): credit metering (test in the fake door), model shortlist (Jais/Qwen/Gemma), fine-tuning, extra studio modules, numeric KPI targets before baselines.

## Sequencing (Operator proposal: the Studio stays the main line, each item lands where it is used)
| Item | When | Why |
|---|---|---|
| 3 + 4 rules (≤15 lines in METRICS.md; failure rows titled "[TAG] …", no TRACKER column change) | Now, small | Cheap; makes every Studio failure count from today |
| 2 Arabizi/French caption tests | Folded into Studio Step 3 (caption animations) | Same code path; one agent, one review |
| 1 Vocabulary v0 | Small creative-lead job alongside Step 2 (data/ only, no code conflict) | Data asset; its consumer (Director, chat edits) does not exist yet |
| 5 Director rule | Applied when the Director is built; the Studio's "what changed" note already follows it | No Director code exists today |
| 6 ACID fields | Waits for the ACID field list from the Founder + LABELS/annotation work | Annotation schema is not used by the Studio |
| `docs/STRATEGY_V2.md` | When the Founder supplies the v2 text | Text not in the repo on 2026-11-29 |

## Revert
Delete this ADR and the reference doc; no code depends on it.

## Amendments
- **2026-11-29 (Operator; flagged by assurance H-0048 review F2):** the sequencing row for items 3 + 4 originally read "≤15 lines total in METRICS.md + a tag column in TRACKER". As built (dde7f23), failure rows are titled "[TAG] …" and the TRACKER columns are unchanged, so `tools/tracker.py` needed no change. The row was edited in place in 33aa93a; this note records that change. Decision content (items 1–6) is unchanged.
