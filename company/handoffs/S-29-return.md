# RETURN S-29
- **From:** product-lead
- **STATUS:** DONE (one Founder-consent flag raised, see Open questions 1)
- **SUMMARY (≤5 lines):**
  1. 16 claimed advantages labelled. Only A1 (Arabic caption rendering) has partial evidence of ours, and it holds only against OpusClip and Descript, who state non-support. A3 dialect and A4 code-switching are unproven or not ours today. "Cheap" is a thin wedge because Meta Edits and TikTok Symphony are free.
  2. 7-test positioning plan (PT-1..PT-7) with pass and kill bars, plus 4 named kill criteria (K-1..K-4).
  3. 23 competitor pains mapped to existing tracker IDs or 11 NEW proposed task lines (NEW-1..NEW-11). TRACKER.md untouched.
  4. Top finding: ADR-0010 claims (dialect, code-switching) have the least support and one live failure (Founder S1).
  5. Competitor tests must not use quarantine/dev footage (ADR-0006).
- **ARTIFACTS (paths):**
  - `/workspaces/Efficient_Video_Editor/docs/COMPETITIVE_ADVANTAGE.md`
  - `/workspaces/Efficient_Video_Editor/company/intel/COMPETITOR_PAINS.md`
- **EVIDENCE:** Read S-01..S-10 intel files (`company/intel/competitors/*.md`, `PRICING_WATCH.md`, `company/intel/research/*.md`), `docs/CAPABILITIES.md`, `STATE.md`, `TRACKER.md` (38 items), `decisions/INDEX.md`, `ROADMAP.md` M1 table. Every external fact cites its source file, which carries the link and the 2026-11-28 access date. I did no new web fetches. I did not re-read `docs/COST_BASELINE.md`, `EXP-011`, `experiments/E6.md`, or the S-01..S-10 return files (the intel files were the source), so A1 and A6 rest on the references in CLAUDE.md and STATE.md, labelled as such.
- **DONE-WHEN CHECK:**
  - ✅ Output exists and meets the objective: both files above (register, test plan, pains map).
  - ✅ Every external claim has link + date via the source intel file, or is labelled UNVERIFIED or E0/E1 in the text.
  - ✅ Return written with ROI note.
- **DEVIATIONS FROM BRIEF:** none. Brief field 2 listed `docs/CAPABILITIES.md` and TRACKER; both read. Non-code agent, no git writes.
- **OPEN QUESTIONS:**
  1. Founder: may the Founder run Arabic caption tests in CapCut, Captions and Meta Edits free tiers, and on which footage? Dev clips are internal-only and rights UNVERIFIED, so owned or self-recorded footage is needed. Terms and rights decision, not mine.
  2. Operator: number NEW-1..NEW-11 into TRACKER.md (I may not edit it). NEW-1 and NEW-2 are the priority; NEW-2 is blocked behind T-021/T-022.
  3. Research/Founder: Cohere Transcribe needs the Founder to accept HF terms (from the S-08 return).
  4. Creative: has EXP-006 produced a recorded 100% pass? I did not find it in my inputs, so A1 stays PARTIAL.
- **CONFIDENCE:** Medium. The competitor facts are E0-E1 (public pages and small samples; several Trustpilot counts conflict). The labels are conservative because we have no side-by-side.
- **NEXT RECOMMENDED STEP:** Founder decides question 1. Then run PT-1 (about 30 Founder minutes, 0 tokens). It is the cheapest test that can confirm or kill the Arabic-quality wedge.
- **ROI NOTE:** Cost about 20 tool calls, 0 paid API, 0 Founder minutes. Value: it stops internal copy (ADR-0010, PRFAQ) from claiming dialect and code-switching support we cannot show, and it turns the wedge into 7 tests costing about 2 Founder hours in total before M2.
