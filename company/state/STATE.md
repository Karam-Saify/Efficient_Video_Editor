# STATE: single source of truth
<!-- The Operator updates this at the end of every session (/close). Keep it under 60 lines.
     If a HALT line exists at the very top, ALL work stops until the Founder clears it. -->

**Last updated:** 2026-11-29 (mid-session snapshot 2, after restart) · **By:** Operator · **Session:** 5 (Studio, sequential steps on `proto/studio`)

**Work items live in `company/state/TRACKER.md`** (single source of truth; `python tools/tracker.py --check` runs in CI). This file is the session snapshot.

## Current milestone
**M0 → M1 in BUILD MODE** (ADR-0006, 2026-11-23 → review 2026-12-07). Two Founder exceptions allow parallel agents: ADR-0026 (level-up sprint) and **ADR-0027 (Studio prototype, ≤7 agents, branch `proto/studio`)**. The main tree is on `proto/studio` during the build.

## Now (running)
- **MVP sprint to 10 Dec (ADR-0029 + addendum 1; tracker epic E16 T-065..T-087).** Steps 1 and 2 done and reviewed (H-0047, H-0048). Running in parallel worktrees:
  - `step3/captions` (.claude/worktrees/step3-captions): readable captions + auto contrast, word highlight + pop, Arabizi/Arabic-French tests, render-qa frame checks (H-0049, resumed after the session restart; WIP 46c4664)
  - `step2b/access-editor` (.claude/worktrees/step2b-access): access token + rate limit, consent checkbox, caption editor (H-0050)
  - Integrate captions first, then 2b/3b; ONE assurance review for both. Then: Playwright tests/ui + `make ui-test`, ASR robustness (T-085), creative sets Auto lighting strength (T-072), `acceptance-3clip` on available clips (T-086), end-of-day docs/MILESTONE_SUMMARY.md
- Tooling: Playwright MCP 0.0.85 in .mcp.json (Chromium headless installed; tools load next session); skills acceptance-3clip, render-qa, daily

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
