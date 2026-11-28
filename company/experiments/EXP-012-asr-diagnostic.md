# EXP-012: Why does ASR fail on the Arabic dev clips? (diagnostic)
- **Lock:** DRAFT  <!-- unlocked; thresholds below may be edited ONLY until lock; research-lead signs, Assurance locks -->
- **Owner:** research-lead (S-13) · **Milestone:** M1 · **Linked:** ADR-0022, STATE blocker "ASR fails on Arabic" · **Evidence level if run:** E2 (n=10 dev clips, internal-only)
- **Decision it feeds:** which pipeline fix to build (default language policy, VAD policy, vocals separation = new dep T2).

## 1. Question and hypotheses
Single-window auto-detect on music-heavy audio mislabelled Arabic speech as en / no-speech (ADR-0022). Which cause dominates?
- H1 (detection window): multi-window majority vote recovers the Founder language label where single-window failed.
- H2 (VAD): VAD on drops speech under music (fewer words) vs VAD off.
- H3 (forcing): language='ar' yields Arabic-script text on Arabic-labelled clips where auto does not.
- H4 (music): Demucs vocals improves H1-H3 outcomes. Arm skips if Demucs not installed; H4 stays untested until a T2 dependency decision.
Null: no arm differs from baseline (auto_vad) on the metrics.

## 2. Dataset
`quarantine/dev/*.mp4` (10 clips). Ground truth ONLY `quarantine/dev/LABELS.csv` (Founder-filled; columns speech, languages). Does not run until all 10 rows are filled and `--confirm-labels` is passed. Dev-only: no held-out data, no publish use. Rights UNVERIFIED (ADR-0006).

## 3. Controlled variables
Model `large-v3-turbo` (faster-whisper 1.2.1, int8, CPU), beam 1, temperature 0, condition_on_previous_text False, same decoded 16 kHz audio per arm, windows = 5 evenly spaced 30 s (fewer if clip shorter). Deterministic decode; no seeds needed. Code: `experiments/asr_diagnostic/diag.py` (commit hash recorded in results).

## 4. Metrics (formulas)
- DetAcc_1 = clips whose FIRST window lang == label (baseline, mimics current ingest) / clips with speech.
- DetAcc_k = clips whose majority-of-k lang == label / clips with speech.
- ArFrac(arm, clip) = Arabic-script letters / all letters in the transcript.
- Recall proxy WPM(arm) = words per minute; ratio R_vad = WPM(vad)/WPM(novad) on speech clips.
- No WER here (no references); WER belongs to EXP-001.
Subset: clips the Founder labels Arabic speech (n_ar; report n, do not pool with others).

## 5. Thresholds (set before running; DRAFT, editable only until lock)
| Hypothesis | Supported if | Not supported if |
|---|---|---|
| H1 | DetAcc_k - DetAcc_1 >= 0.20 absolute AND DetAcc_k >= 0.70 | DetAcc_k - DetAcc_1 < 0.10 |
| H2 | median R_vad <= 0.80 on Arabic speech clips | median R_vad >= 0.95 |
| H3 | ar_* ArFrac >= 0.80 on >= 70 % of Arabic speech clips where auto ArFrac < 0.50 | < 40 % of those clips |
| H4 | demucs arm gains >= 0.15 ArFrac or >= 0.20 DetAcc_k over best non-demucs arm | otherwise (or NOT_INSTALLED: untested) |
Between the two columns = inconclusive; report as such. n=10 is small: report counts, no p-values claimed.
Kill/decision rule: if H3 supported and H1 not, default policy = force `ar` when Founder-confirmed Arabic market (product decision, not Research). If none supported, escalate: ASR model/data problem, go to EXP-001.

## 6. Procedure
Run command (after LABELS.csv filled): `.venv/bin/python experiments/asr_diagnostic/diag.py --dev --model large-v3-turbo --confirm-labels`. Outputs go to `company/experiments/explore/exp012/` (exploratory until locked; a locked rerun writes `confirm/`). Founder spot-checks a sample of transcripts by ear.

## 7. Limitations
Founder-only labels (single rater); music-heavy dev clips are not the target talking-head distribution; Latin-script vs Arabic-script fraction cannot separate dialect errors from MSA; large-v3-turbo only.
