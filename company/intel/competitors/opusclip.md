# Competitor intel: OpusClip (opus.pro)
Author: product-lead · Brief S-03 · Access date for all links: 2026-11-28 · Evidence grade: E1 (public pages, search summaries) unless noted. All business claims are E0/E1 until interviews or real data exist.
Method: official pages, help centre, public Trustpilot page, third-party blogs (labelled). No scraping, no logins. Fetch tool returns summaries of pages, so quotes are as returned by that tool; re-verify before external use.

## 1. Pricing (official page + third-party for credits)
| Plan | Price | Notes | Source |
|---|---|---|---|
| Free | $0 | Watermark on animated caption templates; 3-day export limit; up to 1080p | https://www.opus.pro/pricing (2026-11-28) |
| Starter | $15/mo | Watermark-free; 30-day export limit; 1 brand kit | same |
| Pro | $29/mo (third party: $174/yr) | No export limit; bulk export; up to 4 templates | same; https://creatify.ai/blog/opusclip-pricing-plans-and-what-you-ll-actually-pay-in-2026 |
| Business | Custom | API, larger volume | same |

- Credits: the official pricing page as fetched lists no per-plan credit amounts. Third-party blogs state Free 60, Starter 150, Pro 300 credits/month, about 1 credit per source minute, monthly credits expire after 60 days (https://www.castmagic.io/es/blog/opus-clip-pricing). UNVERIFIED against official page.
- Implication of per-source-minute billing: you pay for every minute processed, not per Short kept (third party, UNVERIFIED).
- Multi-language transcription is listed on all plans, no language count on the page (official pricing page).

## 2. Arabic / RTL (the wedge)
- Official help: "Unfortunately, we do not support any languages that read right to left, including Hebrew, Kurdish, Arabic or Persian." https://help.opus.pro/docs/article/does-opusclip-support-languages-right-left (2026-11-28). Only remedy offered is a feature request (opusclip.canny.io).
- Language counts conflict across sources (20+, 25+, 30+); none confirms Arabic. UNVERIFIED beyond the help article.
- Consistent with our earlier note in `company/positions/01-product/LOG.md` (2026-11-22).

## 3. Virality score
How it works (official): 0-99 score per clip; higher suggests "greater chance of engagement and shares"; factors Hook, Flow, Value, Trend; ClipAnything also checks prompt relevance; clips sorted high-to-low; Starter/Pro only; scores are relative to other clips from the same source, not absolute. https://help.opus.pro/docs/article/virality-score
Criticism:
- One hands-on reviewer (n=1 talk, 21 clips, nothing published): ranking looked sensible but "No idea, and neither does anyone who has used this for an afternoon" on whether it predicts views. Component definitions unpublished. https://marcandrews.com/?p=6263
- eesel.ai (competitor-published, not independent, no sample size): score called unreliable, some low scorers outperform high scorers. https://www.eesel.ai/blog/opusclip-reviews
- Claim that the model is trained on TikTok/Reels/Shorts performance data comes from OpusClip's own blog (https://www.opus.pro/blog/viral-moment-detection-api): UNVERIFIED, no public validation found.
- Takeaway: a ranking heuristic with no published validation. Nothing public shows it was ever checked against outcomes.

## 4. Brand templates ("Brand Kit")
Official: a kit stores logo (per aspect ratio), caption style, headline style, layout/crop, intro/outro, music, emoji position; one kit covers 9:16, 16:9, 1:1, 4:5. Slots: Free default only; Starter 1 (no custom logos/fonts/intros); Pro 2, up to 4 via packs; 100 GB shared storage. https://help.opus.pro/docs/article/how-to-add-a-brand-template
- Gap: no public statement that caption styles work for Arabic shaping (follows from section 2).

## 5. Data-use / training terms
- ToS (https://www.opus.pro/terms-of-service): licence grant to OpusClip is "royalty-free, perpetual, sublicensable, irrevocable, and worldwide"; also covers use for "OpusClip' marketing and promotional purposes" (public submissions). The page as fetched has no clause explicitly granting AI training on user content. Item 10 bars users from using output "to develop models that compete with OpusClip."
- Privacy Policy s.12 (https://www.opus.pro/privacy-policy): "you are free to opt out of any use of your personal data for our AI research and model-development activities." s.3 lists "improve product and services" for user-generated content. No explicit statement either way on training with videos/transcripts. Ambiguous, not a confirmed training right.
- Legal reading is not ours; flag to Founder if we cite this externally (licence/rights question, not decided here).

## 6. Complaints (public, small samples)
- Trustpilot (https://www.trustpilot.com/review/opus.pro): 4.0/5, 534 reviews; 5-star 63%, 1-star 20%. Only 24 reviews readable, 5 of them 1-star. Themes in those 5 (n=5, treat as anecdotal): support 3, billing/credits 2, editor usability 2, output/technical quality 2, account deletion 1.
- Search summary of other regional Trustpilot pages: billing after cancellation, outages, "Deceptive sale practices" title; company replies to negative reviews (UNVERIFIED snippets).
- eesel.ai (non-independent, no counts): charged after cancel, clips cut before punchline, captions error-prone and hard to edit, buggy B-roll, scheduler failures, slow processing.
- Reading: complaints centre on billing trust, credit burn, clip-context errors, and fixability of AI mistakes. No sample here supports statistical claims.

## Implications for us
1. Arabic is an uncontested hole: OpusClip states no RTL support. P1 (Arabic Shorts creator) cannot use it. Serves M1 demo framing; E1 evidence only, no demand proof yet (E0 on willingness to pay).
2. Do not copy a "virality score". It is unvalidated; our edge is an explainable, editable plan (timeline.json) the creator can fix, which answers the "hard to fix AI mistakes" complaint.
3. Pricing anchor: $15-29/mo with per-source-minute credits and expiry. Our local/CPU render cost should allow per-Short or flat pricing; cost line to confirm in UNIT_ECONOMICS.md (E0).
4. Brand kit is table stakes (caption style, logo, intro/outro). Ship a minimal Arabic-correct caption/brand preset, not a kit system.
5. Billing-trust is their weak point: transparent, no-surprise pricing and easy cancel/delete as a positioning line to test in interviews.

Cost line for this item: ~14 tool calls, ~0 Founder minutes, no paid API.
