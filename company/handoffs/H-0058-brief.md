# BRIEF H-0058: Clean MVP integration (step3 captions + step2b access/editor → mvp/integrate)
- **To:** engineering-lead
- **Tier / Milestone:** T2 / M1 (ADR-0029 MVP; Founder directive 2026-12-10: "a very clean MVP soon")
- **Date:** 2026-12-10

1. **Objective (with why):** The Founder needs a clean, demo-ready Studio. Captions (H-0049) and access/consent/caption editor (H-0050)
   are built and tested on separate branches but were never merged, so the product branch `proto/studio` is still at 29 Nov.
   Integrate both, close the two DECIDED items, and make the UI clean: show only features that work, mark Beta honestly, and hide "Not yet".
   This is integration, not new features (it is consistent with ADR-0030's "no new product features").
2. **Inputs (exact paths):**
   - Branches `step3/captions` (35fb1b3) and `step2b/access-editor` (6ee6179); base `proto/studio` (277a35a)
   - Returns: `.claude/worktrees/step3-captions/company/handoffs/H-0049-return.md`, `.claude/worktrees/step2b-access/company/handoffs/H-0050-return.md`
   - Decisions: ADR-0027 item 6 (allow U+200E/U+200F direction marks for majority-script base direction); STATE.md R3 (cuts/auto edit KEEP
     `human_verified` captions, warn if a cut removes one; per-IP rate-limit bucket behind the proxy accepted for the pilot)
   - Tracker E16 rows T-065..T-087 in `company/state/TRACKER.md`
3. **Constraints:**
   - New worktree `.claude/worktrees/mvp-integrate`, new branch `mvp/integrate` from `proto/studio`. Merge step3 FIRST, then step2b. Resolve the
     expected conflicts in `schemas/timeline.schema.json`, `src/capabilities.py` and `docs/CAPABILITIES.md` by keeping both sides, then regenerate.
   - Schema first; LLM never computes timing; CPU only; no clips, secrets or `studio_data/` in git.
   - Commit each test-green unit as you go and push the branch (Founder rule: commit about every 5 min). Do not touch `proto/studio` or `main`;
     the Operator fast-forwards after the Assurance review.
4. **Output:** branch `mvp/integrate` pushed; return at `company/handoffs/H-0058-return.md` (on that branch), ≤ 60 lines, with the per-feature table.
5. **Done when:**
   - [ ] Both branches merged; full `pytest` green (counts reported); ruff clean
   - [ ] Majority-script base direction via LRM/RLM implemented + tested ("هيدا c'est parfait", "this is تمام يا زلمة", Arabizi)
   - [ ] Cuts/auto edit keep `human_verified` captions and warn; tested
   - [ ] Arabic QA frames actually VIEWED (render-qa skill) → `render_qa.json` written with pass/fail per frame
   - [ ] UI clean pass: every visible control works on a real clip; unfinished features (T-074, T-076, T-079, T-080, T-082, T-083 unless they work) hidden or labelled "Coming soon / قريباً"; Beta labelled
   - [ ] Playwright smoke `tests/ui/` + `make ui-test`: token link → consent → upload → transcript → captions → caption edit → export; phone-size screenshots EN + AR saved to `out/qa/2026-12-10/` (git-ignored) and listed in the return
   - [ ] Return table: feature | Works / Beta / Not yet | evidence (test name or screenshot path)
6. **Out of scope:** ASR model changes (ADR-0030 track, R1–R8), new features, LLM/API-key features, deployment.
7. **Effort budget:** max 150 tool calls · max 2 retries per failing action.
8. **Escalate if:** a merge conflict changes the meaning of the schema; Arabic frames fail render-qa in a way you cannot fix in ≤ 1 hour; the full suite has failures you did not cause.
9. **Termination condition:** all Done-when boxes ticked and pushed, OR budget reached → commit + push WIP, return marked PARTIAL with exact next steps.
10. **Consulted positions:** assurance-lead reviews the merged branch (T2) before the fast-forward to `proto/studio`; creative-lead confirms the Arabic frames in render_qa.json at that review.
