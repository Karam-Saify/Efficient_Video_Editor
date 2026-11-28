# ADR-0026: Level-up sprint, a one-off exception to ADR-0006's "no parallel agents"
- **Status:** Accepted · **Date:** 2026-11-28 · **Decider:** Founder (chose "Trimmed sprint" when the Operator asked) · **Door:** two-way · **Review:** at sprint close

**Decision (one line):** For this one sprint only, the Operator may run up to 27 subagents in parallel waves. Product, research and creative agents run on sonnet. Engineering agents each work in their own git worktree on `sprint/<NN>-<slug>`. Integration is sequential, followed by ONE assurance-lead batch review (S-REVIEW). Every other ADR-0006 rule stays in force.

**Context:** The Founder pasted a 30-agent "Level-up sprint" brief (T2). It conflicts with ADR-0006, which says "no parallel agents". The Operator found 5 briefs that duplicate done or blocked work: 11 (Common Voice is blocked because it needs the Founder's account, H-0036), 12 (SHAMS NOT USABLE, H-0034), 14 (annotation schema already exists, ADR-0025), 15 (consent kit done, H-0034) and 22 (storyboard done, H-0035). The Codespace has 2 CPU cores.

**Trim:** 12, 15 and 22 are dropped. 11 is narrowed to FLEURS only (no account needed). 14 is narrowed to the Label Studio config only. Brief 13 stays ready-to-run, but it waits for LABELS.csv and does not install Demucs (a new dependency, T2). The brief's "10× rule" is not defined anywhere in the repo, so it is not applied. `ANTHROPIC_API_KEY` is absent, so agent 21's smoke test is stubbed.

**Consequences:** Spending is high for one day, and the STOP RULE applies (stop dispatching when plan usage nears its limit). Merge conflicts in shared files (`src/render/`, `schemas/timeline.schema.json`) go back to the owning agent. The Operator does not resolve them.
