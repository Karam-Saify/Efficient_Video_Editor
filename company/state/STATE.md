# STATE: single source of truth
<!-- The Operator updates this at the end of every session (/close). Keep it under 60 lines.
     If a HALT line exists at the very top, ALL work stops until the Founder clears it. -->

**Last updated:** 2026-11-28 21:15 UTC (mid-session snapshot) · **By:** Operator · **Session:** 4 (Studio build running on `proto/studio`)

**Work items live in `company/state/TRACKER.md`** (single source of truth; `python tools/tracker.py --check` runs in CI). This file is the session snapshot.

## Current milestone
**M0 → M1 in BUILD MODE** (ADR-0006, 2026-11-23 → review 2026-12-07). Two Founder exceptions allow parallel agents: ADR-0026 (level-up sprint) and **ADR-0027 (Studio prototype, ≤7 agents, branch `proto/studio`)**. The main tree is on `proto/studio` during the build.

## Now (running)
- **Studio build (E15, T-050..T-064):** Founder spec `company/handoffs/STUDIO-founder-spec.md`, binding contract `company/handoffs/STUDIO-contract.md`. Running: H-0037 creative (UX + copy), H-0044 product (trend library), H-0038 backend, H-0040 look, H-0041 fx, H-0042 stills/logo, H-0043 ideas. Queued: H-0039 frontend (after H-0037), then integration 1→7 by the Operator, the assurance licence pass (T-059), the creative critique (T-060) and ONE final review (T-061)
- **Level-up sprint (ADR-0026) was interrupted** ~20:39 UTC (the session ended mid-wave). Doc returns S-01..S-10, S-13, S-26, S-27, S-29 are on `t2/install-company-os` (`b21ad27`). S-16, S-19, S-20 and S-25 WIP are folded into H-0043, H-0042, H-0040 and H-0043. S-14, S-17, S-18 (rest), S-21, S-23, S-24, S-28 and S-30 are parked with WIP intact in `.claude/worktrees/` (T-063); `tools/labelstudio/` (S-14) is untracked in the main tree

## Next (ordered)
1. Integrate the Studio branches in order (H-0037 → H-0044 → H-0038 → H-0039 → H-0040 → H-0041 → H-0042 → H-0043); conflicts go back to the owning agent
2. Assurance licence pass on every asset before asset branches merge; creative critique (top 5 fixed); final review + spec §6 acceptance run
3. **Founder:** add `ANTHROPIC_API_KEY` as a Codespace secret for live Ideas/Content (T-062); run `make studio-public` only when you want the phone link public
4. Carry-overs: Founder `LABELS.csv` → EXP-012; H-0026 F1–F8 / H-0033 fixes (S-17, S-18 parked); PR `t2/install-company-os` → `main` (T-017); EXP-008 amendment (T-064)

## Blockers
- **ASR fails on Arabic** (Founder S1). Ground truth = `quarantine/dev/LABELS.csv` (Founder to fill); EXP-012 diagnoses. The Studio mitigates with a spoken-language choice on upload (IDEAS_BACKLOG OP-1 proposes a word fix)
- Rights for all footage still UNVERIFIED (dev-only, ADR-0006). The Studio marks projects made from `quarantine/dev` clips as dev-only
- No `ANTHROPIC_API_KEY`: Ideas/Content ship tested against a fake LLM plus a labelled offline mode (ADR-0027 item 9)

## Open decisions (awaiting Founder)
- ADR-0027 item 5: the Operator's reading of the "10× rule" (build only if value ≥ 10× cost) — correct it if you meant something else
- Sign ADR-0024 (90-day retention; the Studio's default) · ADR-0014 / ADR-0025 · determinism standard (F1) · drop duplicate `Download (4).mp4`
- From session 2: EXP-008 co-verdict · PR/FAQ chat-editor scope (T3) · sign ADR-0001
- Answered by the Founder's Studio spec: caption base direction = majority script (ADR-0027 item 6)

## Last gate
- None yet

## Key numbers
| Metric | Value | Target |
|---|---|---|
| Tests | 469 pass, 8 skip; 60 s (2026-11-28, before the Studio) | green |
| Demo duration error | 0 / 12 / 0 ms (3 runs), 33 ms weak run | ≤ 1 frame |
| Demo wall time | 35–152 s per 17–36 s Short (CPU, 2 cores) | set at M1 |
| Studio budgets | preview ≤ 15 s / 30 s clip · background ≤ 2 min / 30 s · demo flow ≤ 10 min | spec §6 |
| LLM tokens per Short | 0 (Claude only in Studio Ideas/Content; caps $0.01/request, $0.50/day) | set at M3 |
