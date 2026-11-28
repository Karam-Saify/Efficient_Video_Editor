# BRIEF S-13 (Level-up sprint, ADR-0026) — asr-diag
- **To:** research-lead
- **Tier / Milestone:** T2 / M1
- **Date:** 2026-11-28

1. **Objective (with why):** Arabic ASR diagnostic harness for the 10 dev clips in quarantine/dev/ (read-only): multi-window language detection (e.g. 3–5 windows), VAD on/off, forced language='ar', and a Demucs-vocals arm that is a pluggable hook (do NOT install Demucs: it is a new dep, T2; the arm must skip cleanly with a NOT_INSTALLED note). READY TO RUN but do not run on dev clips: it waits for quarantine/dev/LABELS.csv from the Founder. Include a dry-run/self-test on a synthetic or samples/ clip, a prereg DRAFT (unlocked) for EXP-012 in company/experiments/EXP-012-asr-diagnostic.md, and a one-line run command. Read STATE.md blockers + ADR-0022. Why: Level-up sprint; close known gaps fast so the M1 demo and pilot can move (ADR-0026).
2. **Inputs (exact paths):**
   - `CLAUDE.md`, `company/state/STATE.md`, `company/state/TRACKER.md` (read-only), `company/decisions/INDEX.md`, `docs/CAPABILITIES.md`
   - Any paths named in the objective
3. **Constraints (invariants, tools allowed/forbidden, budget):**
- Write ONLY inside your OWNED PATHS (plus your return file `company/handoffs/S-13-return.md`). Read anything. Never edit: CONSTITUTION, accepted ADRs, LOCKED experiments, data/heldout/, quarantine/ (read-only), company/state/TRACKER.md (Operator only).
- Code agents (16–21, 23–25, 28, 30): you run in a separate git worktree. First `git checkout -b sprint/13-asr-diag`, then commit your work there. Never merge, never push. Run `.venv/bin/python -m pytest -q` + `.venv/bin/ruff check .` before your final commit (if `.venv` is missing in the worktree, use `/workspaces/Efficient_Video_Editor/.venv/bin/...`). Shared-file edits outside OWNED PATHS (e.g. a render dispatcher or `schemas/timeline.schema.json`) only as minimal, additive hook-ups (≤ 20 lines) and list them under DEVIATIONS.
- Non-code agents: work in the main tree, do NOT run git commit / git add (the Operator commits).
- Research/intel agents: cite every claim with a link + access date; label unverified items UNVERIFIED; quote ≤ 1 line per source.
- Budget: ≤ 40 tool calls (research/product/creative), ≤ 80 (engineering). Max 2 retries per failing action, then STATUS: BLOCKED.
- No paid API calls (ANTHROPIC_API_KEY is not set; do not look for or create keys). No scraping, no logins, no accepting terms; official/public pages only.
- CPU only, 2 cores shared with other agents: keep test/compute runs short; no model downloads > 2 GB.
- Finish with `company/handoffs/S-13-return.md` (STATUS, summary ≤5 lines, artifacts, evidence, deviations, open questions, confidence, ROI note: est. cost vs value) and a ≤8-line chat reply.
   - OWNED PATHS: experiments/asr_diagnostic/, company/experiments/EXP-012*.md
   - Non-code agent: no git writes.
4. **Output (format + exact path):** experiments/asr_diagnostic/README.md; return `company/handoffs/S-13-return.md`.
5. **Done when:**
   - [ ] Output exists at the path above and meets the objective
   - [ ] Every external claim has link + date or is labelled UNVERIFIED
   - [ ] Return file written with all fields incl. ROI note
6. **Out of scope:** anything outside OWNED PATHS; merging; pushing; editing TRACKER.md; paid API calls; work of other S-briefs.
7. **Effort budget:** max 40 tool calls · max 2 retries per failing action
8. **Escalate if:** a rule above blocks the objective; a licence/consent/rights question appears; you'd need a new dependency (T2: propose, don't add) — write STATUS: ESCALATE / BLOCKED in the return.
9. **Termination condition:** Done-when met, or budget hit, or BLOCKED — always write the return file.
10. **Consulted positions (from RACI) and what they must confirm:** assurance-lead batch review (S-REVIEW) after integration.
