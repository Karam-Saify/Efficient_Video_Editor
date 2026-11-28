# ADR-0027: Studio prototype build on proto/studio (≤7 parallel agents, shared contract, interrupted sprint folded in)
- **Status:** Accepted
- **Date:** 2026-11-28 · **Tier:** T2 per feature (Founder) · **Door:** two-way (prototype branch; nothing is published)
- **Decider:** Founder for items 1 and 7 (`company/handoffs/STUDIO-founder-spec.md`); Operator for items 2–6 and 8–10, under the Founder's standing delegation of reversible medium-term decisions · **Recommender:** Operator · **Agree (veto holders):** assurance-lead at the Studio review (H-0045) · **Input:** ADR-0006, ADR-0026, sprint worktree state checked 2026-11-28 20:54 UTC

## Context
- The Founder asked for a "Studio" web prototype with ≤7 agents working in parallel in separate worktrees, integrated in order 1→7, with one assurance-lead review at the end (spec §5, §6). ADR-0006 forbids parallel agents, and ADR-0026 lifted that for the level-up sprint only. This build needs a second exception, and the Founder made it.
- **The ADR-0026 sprint was interrupted.** Every sprint worktree was last written between 20:37 and 20:39 UTC. No agent was running at 20:54 (`ListAgents`: only idle peer sessions). S-14, S-16–S-21, S-23–S-25, S-28 and S-30 have no return. Uncommitted WIP (E0, unreviewed): S-16 `src/llm/` (tests commit `90a859a`); S-19 schema diff, `tests/test_stills.py` and fixtures; S-20 schema and validator diff (tests commit `3bb2d1a`); S-23 `tests/test_protect.py`; S-24 `landing/test_landing.py`; S-25 `src/cost/metrics.py` (tests commit `ab3fff8`); S-30 edits `tests/unit/test_tracker.py`; S-14 `tools/labelstudio/` sits untracked in the main tree.
- Environment, checked this session: 2 vCPU, 7 GB RAM, 12 GB free disk, Python 3.14.2, no headless browser, `ANTHROPIC_API_KEY` unset. `mediapipe 1.2.3` resolves, but it pulls in `opencv-contrib-python` next to the pinned `opencv-python`, and both ship `cv2`. FastAPI, uvicorn, python-multipart and playwright resolve. `fonts-inter` is available from apt. The suite passes 469 tests and skips 8, in 60 s.

## Options considered
| Question | Option | Pros | Cons |
|---|---|---|---|
| Interrupted sprint | A. Finish the sprint, then build the Studio | Clean sprint close | Delays the Studio by one wave; S-16, S-19, S-20 and S-25 are Studio prerequisites anyway |
| | **B. Fold the overlapping items into the Studio briefs and park the rest with WIP intact** | No duplicated work; the Studio gets stills, overlay, LLM wrapper and metrics | Parked items wait; the folded WIP is unreviewed |
| | C. Ignore the WIP | Simplest briefs | Two competing implementations of four features |
| Parallel coordination | A. Seven agents start at once, conflicts fixed at merge | Fastest start | Schema, renderer and registry collisions found late |
| | **B. A shared interface contract inside the brief set, then parallel work** | Owned paths, owned schema keys and a fixed API, so collisions are small and expected | The contract may be wrong in places, so deviations have to be logged |
| | C. Sequential (ADR-0006 default) | No conflicts | About 7× slower; the Founder asked for parallel work |

## Decision
1. **(Founder)** Build the Studio on `proto/studio`, branched from `t2/install-company-os` at `b21ad27`. Tier T2 per feature. Up to 7 agents may run in parallel, as an exception to ADR-0006 for this build only. Branches are integrated in order 1→7. There is ONE assurance-lead review at the end, and an assurance licence pass happens before any branch that carries assets is merged.
2. **(Operator)** Spec agent 7 is split by position: H-0044 product-lead (trend library, fake-door copy, competitor pains → design choices) and H-0043 engineering-lead (ideas/content code). H-0039 (frontend) starts when H-0037 (UX spec) returns. That keeps at most 7 agents running at once and follows the spec's "creative writes first".
3. **(Operator)** Folded in: S-16 and S-25 → H-0043; S-19 → H-0042; S-20 → H-0040; the majority-script direction part of S-18 → H-0040. **Parked**, with worktrees and uncommitted WIP left untouched until after the Studio review: S-14, S-17, the rest of S-18, S-21, S-23, S-24, S-28 and S-30.
4. **(Operator)** `company/handoffs/STUDIO-contract.md` binds every Studio brief. An agent may deviate from it only through a logged `docs/STUDIO_DECISIONS.md` entry plus a line in its return.
5. **(Operator interpretation of the "10× rule"; the Founder may correct it)** This prototype builds something only if its estimated value is at least 10× its estimated cost (hours, tokens, $). Everything else goes to `docs/IDEAS_BACKLOG.md` with the estimate. ADR-0026 found the rule undefined; spec §7F gives the ROI form used here.
6. **(Operator, carrying out spec §3g)** The base direction of captions and overlays follows the majority script. This replaces the first-strong-character rule (E6). EXP-008 is locked (I-5), so research-lead owes an amendment record after the Studio. The STATE.md open decision on "mostly-Arabic lines starting with a Latin word" is answered by the Founder's spec.
7. **(Founder: public port, with an Operator safeguard)** The app needs a per-install access link (`?k=<token>`, which is not a sign-up). The port is made public only by an explicit `make studio-public` that the Founder runs. Reason: a public Codespace URL would otherwise expose uploads and Claude spend to anyone who has the link.
8. **(Operator)** Retention defaults to ADR-0024 (90 days, still Proposed) through `STUDIO_RETENTION_DAYS`, plus an immediate "Delete project". The Founder's signature on ADR-0024 (T-034) sets the final value.
9. **(Operator)** With no API key, Ideas/Content ship with a live Claude path (tested against a fake) and an honest, labelled offline mode. The live acceptance check needs the Founder to add `ANTHROPIC_API_KEY` as a Codespace secret.
10. **(Operator)** Budgets: engineering briefs ≤80 tool calls (as in ADR-0026); product and creative ≤40 (sonnet, ADR-0006). Both include ≤15% exploration (spec §7C). The Claude caps are in contract §9.

## Consequences
- Positive: no duplicated sprint work; every agent knows its paths and schema keys before it starts; the honesty labels and the access gate are decided up front.
- Negative: spend is high for one build. Six engineering agents share 2 vCPU, so tests and renders are slow; the contract asks for tiny fixtures. Conflicts in shared files go back to the owning agent, and the Operator does not resolve them (as in ADR-0026). The main working tree stays on `proto/studio` for the whole build.
- Harder: parked sprint items now have stale bases and will need a rebase when they resume.

## Reversal plan
`proto/studio` is a branch: keep it or drop it, and `t2/install-company-os` is untouched. The parked sprint WIP is still in its worktrees. Items 5–9 are one-line config or copy changes.

## Dissent
None recorded yet. assurance-lead may file dissent at H-0045.

## Review date / trigger
At the Studio final review (H-0045), and at the ADR-0006 review on 2026-12-07.
