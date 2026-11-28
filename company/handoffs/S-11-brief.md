# BRIEF S-11 (Level-up sprint, ADR-0026) — fleurs-asr
- **To:** research-lead
- **Tier / Milestone:** T2 / M1
- **Date:** 2026-11-28

1. **Objective (with why):** Public ASR baseline on FLEURS Arabic (ar_eg, CC BY 4.0; HF google/fleurs, public download, no account). Common Voice stays BLOCKED (H-0036, needs Founder account) — do NOT attempt it. Steps: (1) preregister EXP-013 in company/experiments/EXP-013-fleurs-asr-baseline.md (hypothesis, WER/CER formula with EXP-001 normalisation, thresholds, dataset id/split/seed, n≤150 test utterances, model versions) and mark LOCKED before any run; (2) WER script in experiments/asr_baseline/; (3) run faster-whisper large-v3-turbo (int8, CPU); run large-v3 only if total runtime stays ≤60 min, else report why skipped; (4) results to company/experiments/EXP-013-results.md with evidence level. Audio goes to quarantine/-style git-ignored cache only (check .gitignore); never commit data. Add an RR row proposal in your return (don't edit DATA_RIGHTS). Budget may go to 60 tool calls. Why: Level-up sprint; close known gaps fast so the M1 demo and pilot can move (ADR-0026).
2. **Inputs (exact paths):**
   - `CLAUDE.md`, `company/state/STATE.md`, `company/state/TRACKER.md` (read-only), `company/decisions/INDEX.md`, `docs/CAPABILITIES.md`
   - Any paths named in the objective
3. **Constraints (invariants, tools allowed/forbidden, budget):**
- Write ONLY inside your OWNED PATHS (plus your return file `company/handoffs/S-11-return.md`). Read anything. Never edit: CONSTITUTION, accepted ADRs, LOCKED experiments, data/heldout/, quarantine/ (read-only), company/state/TRACKER.md (Operator only).
- Code agents (16–21, 23–25, 28, 30): you run in a separate git worktree. First `git checkout -b sprint/11-fleurs-asr`, then commit your work there. Never merge, never push. Run `.venv/bin/python -m pytest -q` + `.venv/bin/ruff check .` before your final commit (if `.venv` is missing in the worktree, use `/workspaces/Efficient_Video_Editor/.venv/bin/...`). Shared-file edits outside OWNED PATHS (e.g. a render dispatcher or `schemas/timeline.schema.json`) only as minimal, additive hook-ups (≤ 20 lines) and list them under DEVIATIONS.
- Non-code agents: work in the main tree, do NOT run git commit / git add (the Operator commits).
- Research/intel agents: cite every claim with a link + access date; label unverified items UNVERIFIED; quote ≤ 1 line per source.
- Budget: ≤ 40 tool calls (research/product/creative), ≤ 80 (engineering). Max 2 retries per failing action, then STATUS: BLOCKED.
- No paid API calls (ANTHROPIC_API_KEY is not set; do not look for or create keys). No scraping, no logins, no accepting terms; official/public pages only.
- CPU only, 2 cores shared with other agents: keep test/compute runs short; no model downloads > 2 GB.
- Finish with `company/handoffs/S-11-return.md` (STATUS, summary ≤5 lines, artifacts, evidence, deviations, open questions, confidence, ROI note: est. cost vs value) and a ≤8-line chat reply.
   - OWNED PATHS: experiments/asr_baseline/, company/experiments/EXP-013*.md
   - Non-code agent: no git writes.
4. **Output (format + exact path):** see objective; return `company/handoffs/S-11-return.md`.
5. **Done when:**
   - [ ] Output exists at the path above and meets the objective
   - [ ] Every external claim has link + date or is labelled UNVERIFIED
   - [ ] Return file written with all fields incl. ROI note
6. **Out of scope:** anything outside OWNED PATHS; merging; pushing; editing TRACKER.md; paid API calls; work of other S-briefs.
7. **Effort budget:** max 60 tool calls · max 2 retries per failing action
8. **Escalate if:** a rule above blocks the objective; a licence/consent/rights question appears; you'd need a new dependency (T2: propose, don't add) — write STATUS: ESCALATE / BLOCKED in the return.
9. **Termination condition:** Done-when met, or budget hit, or BLOCKED — always write the return file.
10. **Consulted positions (from RACI) and what they must confirm:** assurance-lead batch review (S-REVIEW) after integration.
