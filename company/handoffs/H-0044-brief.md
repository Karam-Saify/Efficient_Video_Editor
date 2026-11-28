# BRIEF H-0044: Trend library v0 (20 curated, dated entries), fake-door/waitlist notes, honest labels (spec agent 7, product part)
- **To:** product-lead (sonnet, ADR-0006)
- **Tier / Milestone:** T2 (Studio prototype, ADR-0027) / M1 build mode
- **Date:** 2026-11-28

1. **Objective (with why):** Curate `company/intel/TREND_LIBRARY_v0.json`: 20 dated entries with source links, aware of Arabic/MENA audiences and useful to small-business pages. Also write the product notes for the avatar and AI-voice fake doors and the waitlist, and set an honest rule for the trend label. Why: the Ideas tool must cite real, dated trends (spec §4b) and every label must be true (spec §7H). H-0043 builds against this file's format.
2. **Inputs (exact paths):**
   - `company/handoffs/STUDIO-founder-spec.md` (§4b–d, §7E, §7F, §7H), `company/handoffs/STUDIO-contract.md` (§10 trend library format, §12 labels), `company/decisions/ADR-0027-studio-prototype-build.md` (items 5, 9)
   - `company/intel/research/*`, `company/intel/competitors/*`, `company/intel/PRICING_WATCH.md`, `company/intel/COMPETITOR_PAINS.md`
   - `company/positions/01-product/FAKE_DOOR_COPY.md`, `PERSONAS.md`, `RECIPE_BACKLOG.md`, `UNIT_ECONOMICS.md`, your `LOG.md` (last 20 lines)
   - `docs/RECIPE_LANGUAGE.md`, `recipes/*.json`, `docs/CAPABILITIES.md` (which formats we can actually produce)
   - `company/decisions/ADR-0024-data-retention-90-days.md` (waitlist emails are personal data)
3. **Constraints (invariants, tools allowed/forbidden, budget):**
   - Contract §2: write ONLY `company/intel/TREND_LIBRARY_v0.json`, `company/positions/01-product/STUDIO_COPY_NOTES.md`, your sections of `docs/STUDIO_DECISIONS.md` and `docs/IDEAS_BACKLOG.md` (replace your placeholder line), and your return. Work in the main tree. No `git add/commit`.
   - Sources: public, official or reputable dated pages only (platform newsrooms and creator blogs, published trend reports, dated marketing-industry articles). No scraping, no logins, no accepting terms. Open every page you cite and record the access time. Summaries are in your own words, quoting ≤ 1 line per source. Weak sources are labelled `"evidence": "E0"` and the summary says UNVERIFIED.
   - Each entry follows contract §10 exactly. `business_types` come from this fixed list: cafe, restaurant, beauty_salon, clothing, electronics, real_estate, fitness, clinic, education, ecommerce, services, any. `platforms` ⊂ {tiktok, reels, shorts}. `languages` ⊂ {ar, en, mixed}. `expires` = source_date + 60 days, or sooner if the trend is short-lived. Flag any format that needs something we cannot render today (see `docs/CAPABILITIES.md`).
   - Honesty: no "updated weekly" claim unless a weekly owner exists. Propose that owner and process in the notes; the Operator adds the TRACKER row.
   - Budget: ≤ 40 tool calls (≤ 6 exploration, §7C). Max 2 retries per failing action, then STATUS: BLOCKED.
4. **Output (format + exact path):**
   - `company/intel/TREND_LIBRARY_v0.json`: contract §10 format, ids TR-001..TR-020, `"updated": "2026-11-28"`, `"curator": "product-lead"`.
   - `company/positions/01-product/STUDIO_COPY_NOTES.md`: avatar and AI-voice fake-door notes in EN and AR (what it would do; that it is not built; that we collect the email only; why; the consent line; retention per ADR-0024). The waitlist consent/privacy line. The trend label rule (date-based) and the weekly-refresh proposal (owner, steps, ≤ 30 min/week, TRACKER row text). The honest "no credits, export is free" statement for the UI, if our model supports it (check `UNIT_ECONOMICS.md` and `PRICING_WATCH.md`).
   - `docs/STUDIO_DECISIONS.md`, section "## H-0044": your decisions and deviations (§7B format).
   - `docs/IDEAS_BACKLOG.md`, section "## H-0044": ≤ 2 ideas (§7F columns) and a 3-line note on how to rank ideas by 10× ROI.
   - `company/handoffs/H-0044-return.md` (OPERATING_MODEL §4 + contract §15, with the list of URLs opened and their access times) and a ≤ 8-line chat reply.
5. **Done when:**
   - [ ] The JSON parses, has 20 entries, and every contract §10 field is present (paste a one-line `python3 -c` check and its output)
   - [ ] Every `source_url` is a page you opened (listed in the return with access time); ≥ 8 entries are relevant to Arabic/MENA audiences; ≥ 5 business types are each covered by ≥ 3 entries
   - [ ] Fake-door, waitlist and label notes are written in EN and AR
6. **Out of scope:** UI copy JSON (H-0037 owns `app/web/i18n/*`), any code, `TRACKER.md`, paid tools, scraping, logins, social-media accounts.
7. **Effort budget:** max 40 tool calls · max 2 retries per failing action
8. **Escalate if:** fewer than 20 entries can be sourced honestly (then return the honest number and a plan to fill the rest, rather than padding); a source's terms forbid summarising; the "export is free" statement conflicts with the pricing work.
9. **Termination condition:** `company/handoffs/H-0044-return.md` is written with STATUS, and every Done-when box is checked or explained.
10. **Consulted positions (from RACI) and what they must confirm:** engineering-lead (H-0043 reads the library format, contract §10); creative-lead reviews the Arabic titles and summaries in the critique round (H-0046); assurance-lead checks the source list at the final review (H-0045).
