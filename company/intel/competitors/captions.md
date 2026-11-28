# Competitor intel: Captions (captions.ai, company renamed Mirage)
Owner: product-lead · Brief S-01 · Access date for all links: 2026-11-28 · Business claims are E0.
Method: public help pages, public Trustpilot page, one third-party review quoting App Store. No scraping, no logins.

## 1. Pricing (USD/month, iOS plans per footnote)
Source: [AI usage](https://captions.ai/help/docs/ai-usage.md), [Subscriptions](https://captions.ai/help/docs/subscriptions.md) (2026-11-28)

| Plan | Price | Credits | Notes |
|---|---|---|---|
| Free | $0 | 60-200 one-time, no refresh | one template ("Eclipse"); AI Edit not included |
| Lite (Android only) | $4.99 | not listed | manual tools |
| Basic (formerly Pro) | $9.99 | 200/mo | AI tools e.g. Eye Contact, Denoise |
| Max | $24.99 | 500/mo | AI Edit included |
| Frontier (formerly Scale) | $69.99 | 1,400/mo | |
| Frontier 2x / 4x | $139.99 / $279.99 | 2,800 / 5,600 | |

- Conflict: a billing page reportedly lists Max with 2,800 credits ([search snippet, mirage.app](https://mirage.app/captions/pricing)); the help pages say 500. UNVERIFIED which is current; used 500 (two help pages agree).
- Yearly plans "discounted", no figure given (Subscriptions page).

## 2. AI Edit limits
Source: [AI usage](https://captions.ai/help/docs/ai-usage.md) (2026-11-28)
- AI Edit costs "10 - 40 credits" per edit; depends on duration, model and algorithm choice. Clip style change: 1 credit.
- Credits are charged whether or not the project is exported.
- Individual credits cannot be bought; must upgrade a plan. Top-ups only for Teams/Business and Frontier 4x ([credits page](https://captions.ai/help/mirage/account-management/mirage-credits.md)).
- Monthly credits expire at cycle end per credits page, yet AI usage page says rollover up to 3x on Basic+. Contradiction between the two official pages; UNVERIFIED which is right.
- Chat editing: 2 credits per message + 1 per action.
- Implied volume (our arithmetic, E0): Max 500 credits / 10-40 = about 12-50 AI Edits per month, i.e. about 3-12 per week, at $24.99. Effective $0.50-$2.00 per AI Edit.

## 3. Complaints, last ~90 days (Aug-Nov 2026)
Sample sizes are small and partly secondhand; counts are NOT population rates.

**A. Trustpilot** ([captions.ai page](https://www.trustpilot.com/review/captions.ai), 2026-11-28). Fetched via summarising tool, not read manually. Page shows 583 reviews; star split 71% 5 / 17% 1 / 2% 2 (implies about 99 one-star, about 12 two-star overall). 20 visible 1-2 star reviews, dated 2026-08-04 to 2026-11-15 (n=20 of about 111). Themes (multi-label):
| Theme | Count of 20 |
|---|---|
| Billing / charged after cancel / refund refused | 9 |
| AI output quality | 6 |
| App reliability / credits lost or deducted with no output | 4 |
| Customer service slow | 3 |
| Paywall before preview/export | 2 |
| Features removed | 2 |
| Rating/text mismatch (no complaint) | 1 |
Data-quality flags: a second fetch of the same page gave TrustScore 4.5 while a search snippet showed 1.5 from 96 reviews (UNVERIFIED, possibly another locale or stale); one fetch reported reviews dated 2026-11-29, which is after today, so treat dates as approximate; header/body date mismatches on 4 reviews.

**B. App Store** (secondhand: [Techpresso review, published 2026-10-31](https://academy.techpresso.co/reviews/is-captions-worth-it)). Sample: 50 most recent US reviews, 2026-09-15 to 2026-10-23; 28 one-star, 12 five-star; overall 4.7 from 38,771 ratings. No per-theme counts given. Themes named: charged after cancelling ("still charged me $29"), pay to export, cancel not possible in App Store. I did not read the App Store or Play pages directly (UNVERIFIED first-hand); Play Store not covered.

**Reading across sources:** billing/cancellation trust, credit burn vs output quality, and paywall-before-value dominate. Nobody in the visible sample complains about Arabic; also nobody in them is identifiably Arabic-speaking (E0 inference).

## 4. Arabic
- Help page lists Arabic among caption languages: ["add captions"](https://captions.ai/help/docs/captions/add-captions) ("Afrikaans, Amharic, Arabic, Armenian, Assamese"). No dialect mention. Another version seen via search appeared truncated (UNVERIFIED).
- No source gives Arabic accuracy, RTL/shaping quality, or dialect handling. Techpresso review does not mention Arabic. Unknown = a testable gap for Research/Creative (we may run their free tier on the golden set; free tier does not include AI Edit).

## Implications for us (wedge: Arabic Shorts, timeline-as-code, cheap)
1. Credit-metered pricing with opaque 10-40 range and charge-without-export is their sore spot; a published per-Short cost (UNIT_ECONOMICS, M3 measured) and "no credit consumed on failure" is a pitch for P2 (Arabic explainer creator, 3 Shorts/week). Serves M5/M6; no M1 work.
2. Their Arabic support is listed but unproven; the M1 criteria 1.1/1.2 (ASR WER, shaping) are the evidence of our wedge. Proposal: ask Research whether a one-off Captions free-tier Arabic caption test fits EXP-001 comparison (cost: ~15 Founder-min, 0 tokens); otherwise skip.
3. Timeline-as-code makes revision a diff, not a re-run; their per-message/per-action credit charging punishes iteration. Message only after M4 demo evidence; do not claim before.
4. Billing/refund trust (9 of 20) means: no subscription trap at pilot (M5); free pilot, cancel in one step. Cheap to honour.
5. Their price anchor is $24.99 for roughly 12-50 AI Edits/month (E0 arithmetic). Our price is not set; do not set one before M6 interviews. Kill criterion: if M3 measured cost per Short exceeds about $0.50 we have no price advantage at the low end of their range; escalate to Founder.

## Open items
- First-hand App Store/Play 1-2 star read (needs reading public listing by hand; tool could not render).
- Reconcile 500 vs 2,800 Max credits and rollover contradiction.
