# RETURN S-07
- **From:** product-lead
- **STATUS:** DONE
- **SUMMARY (≤5 lines):**
  - MENA/Arabic competitor scan written: 10 vendors, dialect claims, pricing anchors, complaint themes, 5 gaps, 5 implications.
  - Levantine/Lebanese is named by only a speech-to-text app (Soniox) and Fenek's 2023 "30 dialects" claim. No captions-plus-editing tool names it. Gap in claims, not a tested failure (E0).
  - No tool's official page claims correct RTL caption styling. Closest funded regional entrant, POPCORN ($1M pre-seed), generates ads from product links and does not edit footage.
  - Price anchor: Submagic 12-27 EUR/mo with per-video caps; CapCut Pro 34.99 EUR/mo. WTP is E0.
  - Trustpilot data are headline-only (Submagic 4.5/5, n=867; Kapwing 1.8/5, n=1,375, internally inconsistent). Nothing about Arabic or dialects.
- **ARTIFACTS (paths):** /workspaces/Efficient_Video_Editor/company/intel/competitors/mena.md
- **EVIDENCE:** 19 tool calls (≤40). Every claim in the file carries a link; all accessed 2026-11-28. Primary pages read: submagic.co/pricing, submagic.co/languages-supported, capcut.com/pricing, kapwing.com Arabic page, Trustpilot Submagic and Kapwing, zawya and wamda (POPCORN), menabytes (Fenek), jordannews (Bith.AI), soniox. Search-summary-only items are labelled UNVERIFIED in section 8.
- **DONE-WHEN CHECK:**
  - ✅ Output exists at the path and meets the objective (landscape, dialects, pricing, complaints with sample sizes, gaps, Implications ≤5 bullets).
  - ✅ Every external claim has a link (all accessed 2026-11-28) or is labelled UNVERIFIED.
  - ✅ Return file written with all fields including the ROI note.
- **DEVIATIONS FROM BRIEF:** I did not append to company/positions/01-product/LOG.md. The brief limits writes to OWNED PATHS plus this return, and the standing "append to LOG" rule conflicts with that. The Operator should add the log entry when committing. Web content was read via an automated summariser, so it is E1 at best. Two sources returned 403 (arabfounders.net) or no content (Trustpilot theme counts); I used the zawya/wamda copies instead.
- **OPEN QUESTIONS:**
  1. Founder (about 30 min): eyeball Submagic and CapCut pricing pages and run one Levantine clip through 2 free tiers to turn the dialect and RTL gap hypotheses into E1 evidence. Is this worth a slot before the M1 demo?
  2. Research: should an ASR check on Levantine be added to E1 to back the dialect claim?
  3. Operator: confirm adding the LOG entry and a COMPETITORS.md pointer (outside this brief's owned paths).
- **CONFIDENCE:** Medium (vendor-page and press-release evidence only; no hands-on tests; VEED, Descript and OpusClip Arabic status not re-checked).
- **NEXT RECOMMENDED STEP:** Run the side-by-side Levantine/RTL comparison on one of P1's real clips, and re-check POPCORN at the next gate.
- **ROI NOTE:** Cost about 19 tool calls and 0 Founder minutes, no paid API. Value: narrows the wedge to the claims no competitor makes (Levantine, RTL, re-editable edit) and avoids marketing "Arabic support", which four competitors already claim. The numbers are E0 and decide nothing until the side-by-side run exists.
