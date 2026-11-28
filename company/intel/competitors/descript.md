# Competitor intel: Descript / Underlord
Author: product-lead. Brief S-04 (ADR-0026). Access date for ALL links: 2026-11-28. All business claims are E0 (public pages, no interviews). Quotes ≤ 1 line.

## 1. Pricing (official page)
Source: https://www.descript.com/pricing (fetched 2026-11-28; page does not label annual vs monthly, lower figure assumed annual; third-party search snippet said Hobbyist $16 annual / $24 monthly, UNVERIFIED for other tiers).

| Plan | $/person/mo (annual / monthly) | Media hrs/mo | AI credits | Export | Notes |
|---|---|---|---|---|---|
| Free | 0 | 1 | 100 one-time | 720p | limited Underlord |
| Hobbyist | 16 / 24 | 10 | 400/mo | 1080p | Underlord access |
| Creator | 24 / 35 | 30 | 800/mo | 4K | full Underlord |
| Business | 50 / 65 | 40 | 1,500/mo | 4K | + top-ups |
| Enterprise | custom | custom | custom | - | sales |

- Search snippet mentions "bonus" hours/credits on Creator (40 h, 1,500 credits): looks promotional, UNVERIFIED.
- Two pools: media minutes and AI credits; neither rolls over; top-ups on Creator/Business. Source: https://help.descript.com/billing-payments-plans/track-and-understand-your-media-minutes-and-ai-credits.md
- Pricing migration of legacy plans began 2025-11-17: https://help.descript.com/hc/en-us/articles/40471885821325-Questions-and-concerns-we-ve-heard-from-the-customer-community ("We know no one likes a price change").

## 2. Underlord limits
- Credit cost is not fixed per action: depends on model routed and work size; "each chat message uses a few credits"; tool run costs reasoning + tool. Studio Sound / Remove Filler Words capped at 30 credits per file. (billing help page above.) No published per-edit price: cost to the user is unpredictable.
- Public user feedback (Descript's own feedback board, one thread, 2 votes, ~5 comments, June 2025, small sample): overwrites custom layouts/transitions; cannot chain or batch; cannot use custom fonts; reel extraction only takes contiguous transcript blocks. https://feedback.descript.com/feature-requests/p/problems-with-new-underlord-ai-features
- Underlord still described as beta in help centre (search snippet; UNVERIFIED on current status).
- Third-party blog says default captions are generic, centred (secondary source): https://chasejarvis.com/blog/descript-underlord-ai/ (UNVERIFIED, snippet only).

## 3. Arabic support (the wedge-critical finding)
- Official supported transcription list has ~26-27 languages, all Latin-script; "Currently, supported transcription languages are limited to those using the Latin alphabet." Arabic absent; no RTL/non-Latin script. https://help.descript.com/script-editing/supported-transcription-languages.md
- Descript's own feature-request board has Arabic/RTL asks: https://feedback.descript.com/feature-requests/p/arabic-transcription-and-dialects (title seen in search only; vote counts not read, UNVERIFIED).
- Caveat: a Descript blog says 23 languages; the pages disagree on counts, but none seen lists Arabic. Re-check before any public claim.

## 4. Complaints (Trustpilot, public page)
Source: https://www.trustpilot.com/review/descript.com . TrustScore 2.4, 301 reviews total (94 in last 12 months). Stars: 5★ 36%, 4★ 7%, 3★ 3%, 2★ 10%, 1★ 44%.
Themes from ~22 visible reviews only (about 7% of total; tallies approximate, not page totals; themes overlap):
- Billing, cancel, refunds: ~10
- Bugs / crashes / failed exports / corrupted projects: ~9
- AI credits burned on bad results needing redo: ~8
- Value for money: ~4
Bimodal ratings (36% 5★ vs 44% 1★). Not scraped; one page fetch. App-store listings not read (budget), UNVERIFIED.

## 5. API / MCP strategy
- Public API in early access; included at no extra cost for paying users; draws on plan credits/media minutes; token per Drive; Zapier, CLI, HTTP, MCP. Cannot download rendered media directly (must publish to get a URL). https://www.descript.com/api
- Strategy: "consolidate the core of our API on a single agentic endpoint" (Underlord); the API agent finishes without follow-ups; MCP is a separate interactive product on the same core. API launched March (open beta), MCP listed in Claude and ChatGPT marketplaces late May; claims 10x usage growth in 2 weeks after listing (self-reported, year not stated on page; assume 2026, UNVERIFIED). https://www.descript.com/blog/article/dont-ship-your-api-as-an-mcp
- MCP: https://api.descript.com/v2/mcp, OAuth, single Drive; tools: import, transcribe, Underlord edit, search, publish, job tracking; rate-limited; job history 30 days; no mention of Arabic. Clients: Claude, ChatGPT, Cursor, any MCP client. https://help.descript.com/api-and-mcp/mcp.md
- Third-party wrappers exist (Composio, Gumloop, Scalekit, Merge), vendor marketing: https://composio.dev/toolkits/descript_mcp
- Read: Descript's agent is a black-box natural-language endpoint; there is no inspectable edit artifact exposed to callers (inference from the above, not a Descript statement).

## Implications for us (wedge: Arabic Shorts, timeline-as-code, cheap)
1. Arabic is an open door today: Descript lists no Arabic/RTL transcription. Persona fit: Lebanese explainer creator. Action: verify with a one-off Arabic upload by Founder only if Founder already has an account (no new logins by agents); otherwise keep as E0 and do not put it in public copy.
2. Descript's credit model is unpredictable per edit and 8 of ~22 sampled reviews cite credits burned on poor results. A fixed, shown-upfront cost per Short (our cached, code-enforced pipeline) is a credible cheap positioning; our cost line must be measured, not claimed (E0 until M3 data).
3. Their agent edits via an opaque endpoint; ours produces a reviewable timeline.json (diffable, re-editable without recompute). Underlord's reported inability to batch/chain or keep styling is the gap timeline-as-code closes; worth one demo comparison, not a feature.
4. Do not compete on general editing, 4K, or MCP breadth: Descript already ships API+MCP in Claude/ChatGPT. Our MCP/API surface, if any, should be rejected for M1 unless it maps to an exit criterion (not evaluated here; Operator to check ROADMAP).
5. Price anchor to beat (E0): Hobbyist $16-24/mo and Creator $24-35/mo. Pricing for us is a Founder recommendation, not decided here; interviews needed before any WTP claim.

Not read, per brief inputs: STATE.md, TRACKER.md, CAPABILITIES.md, ROADMAP.md exit criteria (mapping of the bullets above to named M1 criteria is therefore pending).
