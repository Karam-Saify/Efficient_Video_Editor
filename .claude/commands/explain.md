---
description: Write a plain-language summary of the project (what it is, features, how it works, technical side) for non-technical readers
argument-hint: [optional audience, e.g. "investor", "partner creator", "new engineer"]
---

# Goal
Write docs/PROJECT_EXPLAINED.md: a clear, honest, human-friendly explanation of Video-as-Code as it exists TODAY in this repo.
Audience: $ARGUMENTS (default: a smart person with no technical background).

# Read first (facts only from these; never invent)
- company/state/TRACKER.md (status, stats, daily log)
- docs/CAPABILITIES.md, docs/MILESTONE_SUMMARY.md (if present), docs/STRATEGY_V2.md (if present)
- company/decisions/ (accepted ADRs — titles + decisions only)
- src/ and the Studio app: skim structure, don't read every file
- latest test run: run the test suite once, record pass/fail count
If something is unclear or unverified, say "not yet proven" — do not guess.

# Writing rules
- Simple words. Short sentences (aim ≤ 20 words). No jargon without a one-line plain explanation the first time.
- Explain each idea with an everyday comparison (e.g. "the timeline file is like a recipe; the renderer is the cook").
- Say what it DOES for the user before how it works.
- Be honest: separate "works today", "in progress", "planned". No hype words (revolutionary, cutting-edge, seamless).
- Numbers must come from the repo (tests, measured timings, costs). Cite the file next to each number in brackets.
- Total length: 1,200–1,800 words. Use headings and short lists; one small diagram in plain text is welcome.

# Structure (use exactly these sections)
1. **In one paragraph** — what the product is, who it's for, why it matters.
2. **The problem we solve** — why video editing is hard/expensive today, especially for Arabic and mixed-language creators.
3. **How it works, simply** — the core idea (AI writes an edit plan, reliable code does the cutting) in 5–7 steps, with one everyday comparison.
4. **Features** — table: Feature | What the user gets | Status (Works / In progress / Planned) | What powers it (plain words: "rules", "speech recognition", "AI model", "video engine").
5. **Where AI is used — and where it is not** — and why (efficiency over cool).
6. **The technical side, explained** — the main building blocks (upload, transcription, edit plan + checker, renderer, captions with Arabic support, Studio app, hosting). For each: what it is, what it does, one plain comparison, which tool it uses.
7. **Quality and safety** — tests, the checker, data and consent rules, deletion of footage.
8. **Costs and speed** — measured numbers only.
9. **What's honest to say today** — real strengths, unproven claims, biggest risks.
10. **What's next** — the next milestones up to the MVP date, in plain words.
11. **Glossary** — 8–12 terms, one line each.

# Finish
- Re-read the document as the target reader: replace any sentence a non-technical person would stumble on.
- Check every number against its source file; remove any you can't verify.
- Do not modify any other file. Report: file path, word count, and any facts you marked "not yet proven".
- Note: work on `step3/captions` and `step2b/access-editor` counts as "in progress" until it is merged into `proto/studio` and reviewed.
