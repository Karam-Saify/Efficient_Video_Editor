# BRIEF H-0037: Studio UX spec, EN/AR copy, icon list, two-options comparisons (spec agent 1)
- **To:** creative-lead (sonnet, ADR-0006)
- **Tier / Milestone:** T2 (Studio prototype, ADR-0027) / M1 build mode
- **Date:** 2026-11-28

1. **Objective (with why):** Write the Studio UX spec that engineering will build exactly (`docs/STUDIO_UX.md`, ≤ 1 page), the complete UI copy in English and Arabic, and the icon list, and run the four two-option comparisons. Why: the Edit tab must let "a non-editor make their raw clip look professional in under 5 minutes, without learning anything", and the Create tab must give "a small business ready-to-post content for its page with almost no effort" (spec §7A). H-0039 (frontend) starts from your files.
2. **Inputs (exact paths):**
   - `company/handoffs/STUDIO-founder-spec.md` (the Founder's words; §1, §3, §4, §6, §7A/B/D/E/G/H), `company/handoffs/STUDIO-contract.md` (§5 tool ids, §6 ops + note vars + STYLE_PRESETS ids, §8 undo semantics, §9 API states, §12 labels, §13 text direction), `company/decisions/ADR-0027-studio-prototype-build.md`
   - `company/positions/04-creative/STYLE_GUIDE.md`, `ARABIC_QA.md`, `FOUNDER_TASTE.md`, `RUBRIC_v2.md`, your `LOG.md` (last 20 lines)
   - `company/intel/COMPETITOR_PAINS.md`, `company/intel/PRICING_WATCH.md`, `company/positions/01-product/FAKE_DOOR_COPY.md`, `company/positions/01-product/PERSONAS.md`
   - `recipes/*.json` (ids and intent, for `recipe.<id>.title/line`), `src/presets.py` (caption presets today), `docs/CAPABILITIES.md` (what renders today)
3. **Constraints (invariants, tools allowed/forbidden, budget):**
   - Contract §2: write ONLY `docs/STUDIO_UX.md`, `app/web/i18n/en.json`, `app/web/i18n/ar.json`, your sections of `docs/STUDIO_DECISIONS.md` and `docs/IDEAS_BACKLOG.md` (replace your placeholder line), and your return. Work in the main tree. No `git add/commit` (the Operator commits).
   - The op names and note vars in contract §6 are fixed: use exactly those `{var}` placeholders. If an op needs a var that isn't there, ask for it under DEVIATIONS ("CONTRACT CHANGE request") and do not invent one. The 6 STYLE_PRESETS ids are fixed; you write their title and one-line explanation.
   - Honesty (§7H): Beta / Lab / Curated / Coming soon labels wherever something is partial. No copy may promise a capability that doesn't exist. The trend label shows a real date (contract §12).
   - Arabic: decide the UI register (MSA-light vs Levantine) from STYLE_GUIDE and FOUNDER_TASTE and record it. Arabic strings must read naturally for a non-editor. Numbers, times and file sizes appear inside LTR isolation in RTL text.
   - §7E: turn at least 3 named pains from `COMPETITOR_PAINS.md` (for example credits, paying to export, slow processing, wrong-language captions, clutter) into explicit UX choices.
   - Budget: ≤ 40 tool calls, of which ≤ 6 may go to one "wow" exploration (§7C). Max 2 retries per failing action, then STATUS: BLOCKED.
4. **Output (format + exact path):**
   - `docs/STUDIO_UX.md` (≤ 70 lines): laptop/tablet/phone layout and the RTL mirroring rules; the tab order; the tool card order (spec §3 a–g, §4 a–d); for EACH tool, its panel (2–4 presets + at most 1 slider + Apply, each preset mapped to its contract §6 op + params); the "what I changed and why" line; undo / redo / version chips / before-after; the export flow; the Create flows (logo; ideas → "Create this" → content; photos; avatar fake door; AI-voice fake door); empty states; the progress rule (> 2 s); plain errors; labels; design tokens (colours with contrast ratios, radius, 8 px grid, type scale for Inter + Noto Sans Arabic); accessibility (≥ 44 px, focus, reduced motion); the icon list (tool → icon name → source + licence, e.g. own SVG or Lucide ISC).
   - `app/web/i18n/en.json` and `app/web/i18n/ar.json`: flat key → string maps with IDENTICAL key sets. They hold every UI string; `note.<op>` for every op in contract §6; `error.<code>` for E_OP_RANGE, E_OP_WORD, E_OP_PRESET, E_OP_EFFECT, E_OP_UNDO, E_OP_INVALID, E_UPLOAD_TYPE, E_UPLOAD_SIZE, E_UPLOAD_DURATION, E_INGEST, E_RENDER, E_BG_LIMIT, E_LLM_CAP, E_LLM_UNAVAILABLE, E_TOKEN, E_JOB_FAILED, E_NOT_FOUND, plus `error.generic` and `note.generic`; every enum label family in contract §6; `recipe.<id>.title/line` for every file in `recipes/`; `style.<id>.title/line` for the 6 style ids; job messages `job.<kind>.<state>`; the labels `label.beta/lab/curated/coming_soon`; and the fake-door texts (H-0044 writes product notes in parallel; reuse `FAKE_DOOR_COPY.md` now, and the critique round reconciles them).
   - `docs/STUDIO_DECISIONS.md`, section "## H-0037": four §7D comparisons (main layout, tool panel interaction, undo/history pattern, export flow). Each has option A vs B as ASCII sketches of ≤ 6 lines, the tap count for the spec §6 demo flow, feedback clarity, RTL quality, the pick and why. Also the §7E pains → choices table and any §7B deviations.
   - `docs/IDEAS_BACKLOG.md`, section "## H-0037": ≤ 2 ideas (§7F columns).
   - `company/handoffs/H-0037-return.md` (OPERATING_MODEL §4 + contract §15) and a ≤ 8-line chat reply.
5. **Done when:**
   - [ ] `STUDIO_UX.md` is ≤ 70 lines and every tool in spec §3 and §4 has a panel row mapped to contract §6 ops
   - [ ] Both JSON files parse, with identical key sets. Paste the output of `python3 -c "import json;a=json.load(open('app/web/i18n/en.json'));b=json.load(open('app/web/i18n/ar.json'));print(len(a),len(b),set(a)^set(b))"` in the return
   - [ ] Every contract §6 op has `note.<op>` in both languages, using only its listed vars
   - [ ] Four two-option comparisons with tap counts, and ≥ 3 pains → choices, recorded
   - [ ] Arabic self-check against `ARABIC_QA.md` done (list the checks in the return)
6. **Out of scope:** HTML, CSS, JS or any code; any file under `app/` except the two i18n files; the trend library and fake-door product notes (H-0044); git commands; judging rendered video (that is the critique round, H-0046).
7. **Effort budget:** max 40 tool calls · max 2 retries per failing action
8. **Escalate if:** a spec tool cannot meet its intent within 4 presets + 1 slider; a §7H guardrail conflicts with the sketch; the Arabic register cannot be decided from the files (then pick one, flag it, and continue).
9. **Termination condition:** `company/handoffs/H-0037-return.md` is written with STATUS, and every Done-when box is checked or explained.
10. **Consulted positions (from RACI) and what they must confirm:** engineering-lead (H-0039 builds from your spec; the contract §6 vars are the interface); product-lead (H-0044) writes the fake-door product notes in parallel; the critique round reconciles any copy differences.
