# Quality Rubric v2 (draft; supersedes v1 once the Founder confirms calibration)
Owner: creative-lead · Date: 2026-11-28 · Builds on `RUBRIC.md` (v1), `STYLE_GUIDE.md`, `ARABIC_QA.md`.
Blind human-eval protocol for the pilot: `EVAL_PROTOCOL.md`.
Status: UNCALIBRATED. No Founder scores exist yet (`FOUNDER_TASTE.md` is empty; no `calibration-001.csv`). Every numeric anchor below is a proposal until ρ >= 0.4 per item is measured.

## What changed from v1 and why
| Change | Why (evidence) |
|---|---|
| Anchors are now observable (a timestamp, a count, a pixel ratio), not adjectives | H-0016: mixed-font captions judged "off" until numeric anchors were added; my eye misjudged tatweel lengths that measured equal |
| Q4 split into Q4a (⛔ shaping/order/words) and Q4b (digits, Latin, dialect, sync), tied to `ARABIC_QA.md` Sev levels | One item hid Sev-1 and Sev-3 in the same 1-5 score |
| New Q9 mixed-script size parity (⛔ at Sev-2 or worse is NOT auto-fail; it caps Q4b at 2) | EXP-008 result: AR-04/05 Latin/digits 1.61-1.63x alef height (Sev-2) |
| New Q10 sound-off completeness | Most Shorts are watched muted; v1 only scored caption size |
| Hook (Q1) gets a 1.5 s evidence rule and a muted test | First 1.5 s decide the scroll |
| Pairwise mode added (A vs B) for the pilot | Absolute 1-5 scores are noisy for few raters; pairwise needs fewer ratings to detect a difference |
| Weights re-balanced to 100% over 10 items; ⛔ items unchanged in spirit | See table |

## Scoring rules
- Scale 1-5, anchors for 1, 3, 5. 2 and 4 are "between"; the rater writes the evidence timestamp for every score of 1, 2 or 5.
- Evidence rule: every score <= 2 needs `mm:ss.s` timestamp(s) + one-line what-is-visible/audible. No evidence = score is void and re-asked ("it feels off" is never a finding).
- ⛔ items: a score of 1 = automatic FAIL of the Short. For Q4a a Sev-1 is also a Creative veto (see `ARABIC_QA.md`).
- Overall = weighted mean of Q1..Q10 (Q4a/Q4b/Q9 scored separately, weights below).
- Raters watch each Short twice: pass 1 muted at phone size, pass 2 with sound. Q1, Q5, Q10 are scored from pass 1 only; Q2, Q3, Q7, Q8 from pass 2.

## Items
| # | Item | Wt | 1 (bad) | 3 (acceptable) | 5 (excellent) | How to measure |
|---|---|---|---|---|---|---|
| Q1 | **Hook (0-1.5 s)** | 18% | By 1.5 s no claim/question/payoff: greeting, filler ("اهلا", "يعني"), silence, or a dark/blank frame | By 1.5 s a relevant statement is visible/audible but no open question | By 1.5 s a surprising claim, question, number or payoff creates a gap the viewer wants closed, AND a caption is on screen in the first 0.5 s | Scrub 0.0-1.5 s; list what is shown; muted pass only |
| Q2 | **Coherence** | 15% | Starts or ends mid-thought; refers to context not in the clip ("زي ما قلت") | Understandable; 1-2 jumps a viewer must infer | Setup, point, payoff in order; a stranger can retell it in one sentence | Rater writes the one-sentence retell; if impossible, score <= 2 |
| Q3 | **Cut quality** | 10% | A cut lands mid-word or clips a word's onset/tail; audible pop | Cuts on words; 1-2 pauses > 0.6 s or abrupt breath cuts | Every cut at a breath/phrase boundary; no pause > 0.4 s that is not intentional | Count bad cuts; 0 = 5, 1-2 = 3-4, >= 3 = 1-2 |
| Q4a | ⛔ **Arabic correctness: shaping, order, words** | 15% | Any `ARABIC_QA.md` Sev-1: unjoined letters, reversed word/letter order, missing lam-alef ligature, meaning-changing wrong word, mid-word caption cut | No Sev-1; <= 2 Sev-2/3 items in the Short | Zero defects at 200% zoom on every distinct caption; spelling follows the speaker | Check vs raw transcript string; log each defect with Sev |
| Q4b | **Arabic fidelity: digits, Latin, dialect, sync** | 7% | >= 3 Sev-2: digits flipped, Latin breaking line order, MSA-ised dialect, caption > 300 ms out of sync | 1-2 Sev-2, or sync drifts 150-300 ms | Digits/Latin in correct order, dialect untouched (Lebanese stays Lebanese), word sync within 100 ms | Spot-check 5 captions incl. every digit/Latin one; read sync at 3 points |
| Q5 | **Readability muted** | 8% | Any caption in UI zone (outside 18-72% height or right 12%), > 2 lines, or on screen < 0.7 s | Safe zone, <= 2 lines, occasionally > 12 words | Safe zone, <= 2 lines, <= ~12 words, contrast >= 4.5:1 against the frame behind it, never < 0.7 s | Frame-extract at each caption start; measure bbox vs safe zone |
| Q6 | **Pacing / retention design** | 7% | One shot > 8 s with no visual change (cut, zoom, emphasis) | A change at least every 6 s | A purposeful change every 2-4 s; zooms 1.05-1.20 within style-guide limits | Mark visual-change timestamps; max gap = score driver |
| Q7 | **Ending** | 5% | Cuts off mid-word/sentence or trails > 1 s of nothing | Clean end, no payoff | Last 1 s is a payoff line or loops back to the hook | Watch last 2 s |
| Q8 | ⛔ **Technical integrity** | 8% | A/V desync > 80 ms, black/frozen frames, not 1080x1920 | One minor glitch (single-frame flash, loudness jump < 3 LU) | 1080x1920, synced, loudness within -14 +/- 1 LUFS, no glitches | `ffprobe` + `ffmpeg -af ebur128` for a measured number |
| Q9 | **Mixed-script size parity** | 3% (N/A if no Latin/digits) | Latin/digit glyph height > 1.6x or < 0.6x adjacent Arabic alef | Between 1.3x and 1.6x, or baseline step visible | Within 0.9-1.1x of alef height; baseline aligned | Measure px from a 200% crop (anchors from EXP-008 O1; UNCALIBRATED 1.3x/0.6x) |
| Q10 | **Sound-off completeness** | 4% | With sound off the point is lost (key info only spoken, no caption, or captions missing for > 3 s of speech) | Point survives; some speech uncaptioned for 1-3 s | Every spoken sentence captioned; any unspoken key info (price, name) has an overlay | Muted pass: retell the point; list uncaptioned speech spans |

Weights: 18+15+10+15+7+8+7+5+8+3+4 = 100. When Q9 is N/A its 3% is redistributed pro rata.

## Automatic outcomes
- FAIL: any ⛔ score of 1 (Q4a, Q8), or Q1 = 1 AND Q10 = 1.
- Veto (Creative): Q4a = 1 on any caption, regardless of mean.
- PASS for shipping: no FAIL, mean >= 3.5, Q1 >= 3, Q4a >= 3.
- Q9 at 1 or 2 caps Q4b at 2 (so a font-switch defect cannot be hidden by a good Q4b).

## Calibration (replaces v1 protocol; Research co-owns)
1. Founder picks 3 reference Shorts (good / average / weak) that are rights-cleared in `DATA_RIGHTS.md` (dev TikTok clips under `quarantine/dev/` are internal-only, ADR-0006; do not use in pilot eval material).
2. Founder and creative-lead score independently on a blank sheet: `calibration-001.csv` with columns `short_id, rater, Q1..Q10, evidence_ts`.
3. Per item: Spearman rho; with only 3 Shorts rho is nearly meaningless (n=3), so ALSO report exact-agreement within +/-1 point. Rewrite an anchor when rho < 0.4 or within-1 agreement < 80%.
4. Expand to 8 Shorts before M3. Target rho >= 0.6.
5. Record every rewritten anchor and the Founder's reason in `FOUNDER_TASTE.md` with a date.

## Known limits
- No rater data yet: all anchors are proposals. Weights reflect short-form priorities (hook + coherence + Arabic = 48%) and are not fitted.
- Q9 thresholds depend on the font pair in the renderer; re-measure if the font changes.
- Sev definitions for Arabic come from `ARABIC_QA.md`; dialect policy there is still "Founder to confirm".
