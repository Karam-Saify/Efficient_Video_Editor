# Blind Human-Eval Protocol (Pilot) v1
Owner: creative-lead · Date: 2026-11-28 · Scoring items: `RUBRIC_v2.md`. Status: DRAFT, needs Founder + assurance-lead review.

## 1. Design
- Unit = one **job** (one source clip/brief). Each job yields **2 versions**: A and B (for example system edit vs. baseline/manual edit, or recipe X vs. recipe Y). Same source, same duration target (+/- 10%).
- Raters see only a neutral file and a random code. No logos, filenames, metadata or watermark that reveal the system. Strip metadata: `ffmpeg -i in.mp4 -map_metadata -1 -c copy out.mp4`.
- Only rights-cleared material (`DATA_RIGHTS.md` record exists) and only pilot partners' content with signed consent (ADR-0023). `quarantine/dev/` clips are never shown to outside raters.

## 2. Randomisation
- Per job and per rater, flip a fair coin (code, seeded and logged in `eval/assign.csv`: `job, rater, first_shown, seed`). Not a fixed A-first.
- Counterbalance: across all assignments each version must be shown first 50% +/- 10%; if not, re-draw.
- Job order is shuffled per rater. Max 8 jobs (16 clips) per session to limit fatigue; 2 min break after 4.
- The coin is drawn by someone who is not a rater and does not know the labels' meaning; the key (code -> system) is held by the Operator until all ratings are locked.

## 3. Procedure per job (rater)
1. Watch version 1 muted on a phone-size screen, then with sound. Score Q1, Q5, Q10 (muted) and Q2, Q3, Q7, Q8 (sound) and Q4a/Q4b/Q9 per rubric (absolute 1-5 with evidence for scores <= 2 or 5).
2. Same for version 2.
3. Pairwise forced choice: "Which would you rather post under your own name?" Answer 1, 2, or **Tie**. Then a one-line reason citing a timestamp (mandatory, Arabic or English).
4. Separate checkbox: any Arabic Sev-1 seen? (version, timestamp).

## 4. Rater instructions (give verbatim)
### English
You will watch pairs of short vertical videos. You do not know who or what made them. Watch each video twice: first with the sound OFF, then with sound. Score each item on the sheet from 1 to 5. If you give a 1, 2 or 5, write the time (mm:ss) where you saw it. After both videos, pick the one you would rather post under your own name, or choose Tie if you truly cannot separate them. Do not guess which is made by software. Do not discuss videos with other raters until all sheets are submitted. If a caption looks wrong in Arabic (letters not joined, words in the wrong order, a wrong word), tick the Arabic-error box and write the time.
### العربية
ستشاهد أزواجاً من الفيديوهات العمودية القصيرة، ولا تعرف من أو ما الذي صنعها. شاهد كل فيديو مرتين: الأولى بدون صوت، والثانية مع الصوت. قيّم كل بند في الورقة من 1 إلى 5. إذا أعطيت 1 أو 2 أو 5 فاكتب الوقت (دقيقة:ثانية) الذي لاحظت فيه السبب. بعد مشاهدة الفيديوين، اختر الفيديو الذي تفضّل نشره باسمك، أو اختر «تعادل» إذا لم تستطع التفريق فعلاً. لا تحاول تخمين أيهما صُنع بالبرنامج. لا تناقش الفيديوهات مع المقيّمين الآخرين قبل تسليم كل الأوراق. إذا بدا لك خطأ في الكتابة العربية (حروف غير متصلة، كلمات بترتيب خاطئ، كلمة خاطئة) فضع علامة في خانة «خطأ عربي» واكتب الوقت.

## 5. Raters
- Minimum 3 raters per job; at least 2 native Arabic readers, at least 1 fluent in the clip's dialect (Lebanese clips need a Levantine speaker). Founder counts as one rater but must not be the only one, and he rates blind like the others (he will know the project; flag his sheet `insider=1` and report results with and without him).
- Raters must not have edited, prompted or seen the source versions before.
- Raters are unpaid or paid under a recorded arrangement; no scraping or accounts. Any rater personal data follows ADR-0024 retention (UNVERIFIED whether accepted: ADR-0024 was Proposed on 2026-11-23).

## 6. Sample size and what the numbers can show
Unit of analysis = job (average a job's raters into one preference; majority of raters, Tie if split evenly). Ties are removed for the sign test and reported.
Exact one-sided sign test (H0: p = 0.5) on decisive jobs, computed by me, not looked up:
| decisive jobs n | wins needed for p < 0.05 (one-sided) | Example |
|---|---|---|
| 6 | 6/6 (p = 0.016) | 5/6 p = 0.109, not enough |
| 8 | 7/8 (p = 0.035) | 6/8 p = 0.145 |
| 10 | 9/10 (p = 0.011) | 8/10 p = 0.055, borderline |
| 12 | 10/12 (p = 0.019) | 9/12 p = 0.073 |
| 20 | 15/20 (p = 0.021) | 14/20 p = 0.058 |
- Power: to detect a true 70% preference with 80% power, one-sided alpha 0.05, normal approximation needs about **37 decisive jobs** (about 47 two-sided). With a true 80% preference, about 15.
- **Pilot reality:** the pilot will probably have 5-12 jobs. At that size the result is **directional only** except for a clean sweep. State this in every report; do not claim "better" from 7/10.
- Plan: **target 40 jobs (>= 37 decisive after ties)** for a confirmatory claim; **minimum 10 jobs** for a go/no-go signal. Pre-register n and the win rule (`/prereg`) before any rating is opened.

## 7. Ties and missing data
- A rater Tie counts 0.5 for each version in the rater-level win rate; at job level, Tie if the rater majority is Tie or evenly split.
- Report tie rate. If ties > 40% of jobs, the versions are not distinguishable at this sensitivity: report "no detectable difference", not a win.
- A rater who skips a job: drop that rater-job, require >= 2 raters remaining per job, else the job is excluded and logged (never silently).
- Stopping rule: no peeking. Open the key only after all sheets are locked.

## 8. Inter-rater check
- Pairwise choice: Fleiss' kappa over raters per job (3 raters, 3 categories: A, B, Tie); report % raw agreement too, since kappa misbehaves with few items.
- Item scores: per-item Krippendorff's alpha (ordinal) across raters, computed after the pilot.
- Thresholds: kappa >= 0.4 acceptable; < 0.4 means the question or raters are unreliable. Then do not report a win; instead rewrite the anchors with the lowest agreement and rerun on a fresh set (this is the same rule as the rubric calibration).
- Founder vs. non-Founder agreement is reported separately (calibration of my taste against his; rewrite anchors that disagree).
- Seed 20% of jobs as **duplicates** (same pair re-shown with flipped order, different code) to measure within-rater consistency. Consistency < 70% flags that rater's sheets.

## 9. What counts as a win
A version **wins** the pilot only if ALL hold:
1. **Preference:** it is chosen on more decisive jobs and the exact sign test gives p < 0.05 (one-sided, pre-registered direction); for n < 37, the result is labelled "directional" and cannot trigger a launch claim by itself.
2. **No safety regression:** zero Arabic Sev-1 in its clips that were not flagged in the other version, and no ⛔ FAIL (Q4a, Q8). A single Sev-1 = loses that job regardless of votes (Creative veto).
3. **Quality floor:** its mean rubric score >= 3.5 and not more than 0.3 below the other version on Q1 and Q4a.
4. **Reliability:** kappa >= 0.4 (section 8).
5. **Counterbalance held** (section 2) and key opened only after lock.
Otherwise: "no win" (inconclusive or loss). A loss is reported with the same weight as a win.

## 10. Outputs and storage
- `eval/<pilot_id>/assign.csv`, `sheets/<rater>.csv` (`job, version_code, Q1..Q10, evidence_ts, choice, reason, arabic_sev1`), `key.csv` (sealed), `report.md` with n, ties, p-value, kappa, with/without Founder.
- Rater sheets contain no personal data beyond a rater id.

Measurement rules: per-dialect results with n, one error-source tag (ASR|LANGUAGE|RECIPE|RENDER|UX) per failure, readiness judged on the rendered video only; see `company/state/METRICS.md` "Measurement rules".

## 11. Open items
- Founder to decide: A vs. B pairing for the first pilot (system vs. manual edit or recipe vs. recipe).
- Rater pool: who are the 2 native Arabic raters? Not available in the repo.
- ADR-0024 retention status for rater data (Proposed on last STATE).
- Statistical figures above: exact binomials computed with a short python math.comb script (Binomial(n, 0.5), values matched); assurance-lead should recompute (`scipy.stats.binomtest`) before relying on them.
