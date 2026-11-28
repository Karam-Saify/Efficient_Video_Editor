# BRIEF H-0046: Studio creative critique round (spec §7G), top-5 issues, before/after screenshots
- **To:** creative-lead (sonnet, ADR-0006)
- **Tier / Milestone:** T2 (Studio prototype, ADR-0027) / M1 build mode
- **Date:** 2026-11-28 · **Starts after** all Studio branches are integrated on `proto/studio`

1. **Objective (with why):** Critique the WORKING, integrated prototype in EN and AR, on phone and laptop, using the spec §7G criteria: clarity, delight, speed perception, consistency, accessibility, Arabic correctness, "would I show this to a friend?". Pick the top 5 issues with exact fix instructions, so one fix pass makes the biggest difference before the final review. You have the final say on look and feel (§7D).
2. **Inputs (exact paths):**
   - `company/handoffs/STUDIO-founder-spec.md` (§7A intents, §7G), `docs/STUDIO_UX.md` (your spec), `app/web/i18n/*.json`, `docs/STUDIO_DECISIONS.md`, returns `company/handoffs/H-0038…H-0044-return.md`
   - The running app: `make studio` (localhost; the Operator gives you the URL and token), and `tools/studio_screenshots.py` (Playwright)
   - Rendered outputs from the Operator's integration run: `out/studio-integration/` (preview and export MP4s, frame PNGs of captions, overlays and logo templates)
   - `company/positions/04-creative/RUBRIC_v2.md`, `ARABIC_QA.md`, `STYLE_GUIDE.md`, `FOUNDER_TASTE.md`
3. **Constraints (invariants, tools allowed/forbidden, budget):**
   - Judge what you can see and measure: screenshots (Read the PNGs), rendered frame PNGs, the copy files, the tap counts of the spec §6 flow, and job times from the API. You cannot listen to audio: judge SFX by catalogue names and measured levels, and say so.
   - Write only `company/reports/2026-11-28/studio/critique-before/*.png`, your critique section in `docs/STUDIO_DECISIONS.md` ("## Critique round"), copy fixes in `app/web/i18n/*.json` (you own the strings), and your return. No code. No git commands (the Operator commits).
   - Each issue: what is wrong, who sees it, severity, the exact fix (file + change), the owner brief (H-0038…H-0043), and how to check it is fixed.
   - Budget: ≤ 40 tool calls. Max 2 retries per failing action.
4. **Output (format + exact path):** `company/reports/2026-11-28/studio/critique-before/` (8 PNGs: Edit + Create × EN + AR × phone + laptop, plus any close-ups); `docs/STUDIO_DECISIONS.md` "## Critique round" (a score per criterion, 1–5, with one line of evidence; the top-5 table); `company/handoffs/H-0046-return.md` (OPERATING_MODEL §4). Chat reply ≤ 8 lines.
5. **Done when:**
   - [ ] All 7 criteria scored with evidence, in EN and AR, on phone and laptop
   - [ ] Top-5 issues listed with exact fixes, owners and checks; copy-only fixes applied directly in the i18n files
   - [ ] Before screenshots saved
6. **Out of scope:** code changes (the fix pass is engineering's), the final verdict (H-0045), new features (they go to IDEAS_BACKLOG).
7. **Effort budget:** max 40 tool calls · max 2 retries per failing action
8. **Escalate if:** an Arabic rendering error appears in any video output (that is a §7H guardrail: mark it S1 and tell the Operator at once); the app cannot be started.
9. **Termination condition:** the return file is written with the top-5 table.
10. **Consulted positions (from RACI) and what they must confirm:** engineering-lead (fix pass owners); assurance-lead (uses your scores as SOP-A1 L6).
