# Competitor intel: CapCut (ByteDance)
Author: product-lead (S-02, ADR-0026). Access date for all links: 2026-11-28. All claims are E0 (public web, no interviews, no own data) unless stated. UNVERIFIED = single third-party source or inconsistent.
Method: public pages only, no logins, no scraping. Counts below come from what was readable on the page, not from the full review base.

## 1. What it is
Free-to-start editor (mobile, desktop, web) with auto captions, templates and AI credits; the edit lives in a proprietary project, not in portable code. Apple App Store: 4.6/5 from about 1.1M ratings, "English plus 20 more" languages, Arabic included ([App Store listing](https://apps.apple.com/us/app/capcut-photo-video-editor/id1500855883)).

## 2. Pricing and 2026 tier changes
| Item | Claim | Source | Status |
|---|---|---|---|
| Plan restructure | CapCut "upgraded both Standard and Pro" plans (March 2026 per search summary; page itself gives no date) | [help: capcut-pro-price](https://www.capcut.com/help/capcut-pro-price) | official, date UNVERIFIED |
| Pro | AI credits 550 -> 1,200; cloud storage 100 GB -> 1 TB; aimed at professional/marketing creators | [help: new-capcut-subscription-pricing](https://www.capcut.com/help/new-capcut-subscription-pricing) | official |
| Standard (new) | "more budget-friendly option compared to Pro" | same page | official |
| Prices | Not published on help pages; vary by region, device, promotion; see in-app | [help: how-much-does-capcut-pro-cost](https://www.capcut.com/help/how-much-does-capcut-pro-cost) | official |
| US prices | Standard $9.99/mo (1080p cap); Pro $19.99/mo or $179.99/yr (4K/HDR); Ultra $79/mo; Teams $12.49/seat | [Pixflow, 2026-10-14](https://pixflow.net/blog/capcut-pro-price/) | UNVERIFIED third party; article internally inconsistent on Pro credits (200 vs 1,200) |
| Corroboration | Pro $19.99/mo, $179.99/yr seen on App Store (Pro Monthly $19.99, Standard Monthly $9.99, Yearly $89.99 listed) | [App Store](https://apps.apple.com/us/app/capcut-photo-video-editor/id1500855883) | partly official; yearly price ambiguous |
| Prior Pro price | $9.99/mo or $89.99/yr before the split | Pixflow (above) | UNVERIFIED |

Read: Pro monthly price roughly doubled (about $10 to about $20) in 2026 by third-party account; a price-rise explainer page exists on the official help centre ([Why Has My CapCut Pro Price Increased?](https://www.capcut.com/help/capcut-pro-price)).

## 3. Arabic caption behaviour
- Arabic is listed as supported for desktop auto captions, but the English-audio -> Arabic bilingual caption route is the documented workflow; the page gives no language list ([CapCut resource: translate to Arabic](https://www.capcut.com/resource/translate-videos-to-arabic)). Same page: "provide high accuracy" (marketing, no benchmark).
- RTL rendering: not documented anywhere I could read. No CapCut-specific bug reports found in a public search (access 2026-11-28); generic Arabic shaping failures exist in other editors (e.g. [Kdenlive bug 513925](https://bugs.kde.org/show_bug.cgi?id=513925)). CapCut RTL quality: UNVERIFIED, needs a hands-on test.
- Dialect: help page lists dialects and non-native accents as causes of misrecognition; no dialect support claimed ([help: auto-captions-in-capcut (ar-eg)](https://www.capcut.com/ar-eg/help/auto-captions-in-capcut)).
- Accuracy claims: marketing only ("remarkable accuracy", no rate) ([auto-caption tool page](https://capcut.com/tools/auto-caption-app)); that page never mentions Arabic and describes captions as English transcription plus translation.
- Operational limits: cloud processing, wrong language setting yields no or wrong captions ([help: auto-captions](https://www.capcut.com/help/auto-captions)); desktop cannot re-recognise a selected span, workaround is export-audio-and-redo.
- Third-party rival claim that CapCut auto captions are reliable only in English and a few major languages: [CaptionX](https://caption-x.com/capcut-captions/arabic), competitor source, UNVERIFIED.
- AI video maker does not list Arabic ([help](https://www.capcut.com/help/other-languages-in-ai-video-maker-feature)); not the caption feature.

## 4. Complaint themes (Trustpilot)
Source: [trustpilot.com/review/capcut.com](https://www.trustpilot.com/review/capcut.com). TrustScore 1.2/5, 1,420 reviews, 88% 1-star (page figures). Theme counts are from the roughly 23 reviews visible (dated 2026-09-02 to 2026-11-27), not random, n=23 of 1,420 (1.6%); a theme count can overlap.
| Theme | Count (n=23) |
|---|---|
| Support unreachable/automated | 8+ |
| Billing continues after cancel | 6 |
| AI credits consumed, no usable result | 6 |
| Cancellation difficulty | 5 |
| Bugs/lag | 5 |
| Paywall hit at export | 4 |
| Refund refused | 3 |
| Account locked | 2 |
No Arabic-specific complaint visible in this sample. App-store review themes not sampled (store pages return rating only).

## 5. Implications for us (wedge: Arabic Shorts, timeline-as-code, cheap)
1. Arabic quality is our open lane, but unproven: CapCut documents no RTL or dialect handling. Cost to confirm: Founder about 20 min to run one Lebanese-dialect clip through CapCut auto captions and screenshot; maps to M1 demo comparison. Until then "better Arabic" stays E0.
2. Price anchor is soft: CapCut Pro about $20/mo (UNVERIFIED) with credits that can burn for nothing. A flat, local-render, per-Short price with no credit meter targets the 6-of-23 "credits wasted" and 4-of-23 "paywall at export" themes. Pricing claim E0 until pilot interviews.
3. Trust is the competitor's weakness (billing, cancel, support). Our pilot (Lebanese explainer creator persona) should be offered no-lock-in: the timeline.json export is the portable proof. Do not over-weight: sample is 23 reviews.
4. Do not chase CapCut on templates, effects or cloud storage; none map to M1 exit criteria. Reject as scope.
5. Kill/re-check trigger: if CapCut shows correct RTL plus dialect-aware captions in the Founder test, the Arabic-quality wedge weakens and the wedge reduces to cost and editability; escalate to Founder.

Cost of this note: 14 tool calls, 0 paid tokens beyond session, 0 Founder minutes.
