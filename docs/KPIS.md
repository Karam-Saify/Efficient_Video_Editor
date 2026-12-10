# KPIs for research-measured caption improvements (ADR-0030, H-0051)

Every R1–R8 experiment is kept only if it improves its KPI on the **held-out** split against the recorded
BASELINE (ADR-0030 rules 1, 3, 4). Numbers come only from `bench/results/*.json`, written by
`python -m bench.run_all --experiment <name>`. A KPI without a measurement says **not measured**.

**BASELINE status (2026-12-10): not run.** `bench/testset/` holds headers only. The baseline is blocked until the
Founder supplies 20 tagged clips + hand-corrected labels (`LABELS_dev.csv` / `LABELS_heldout.csv`, T-098). `run_all --experiment baseline` refuses
today (`test set not frozen`). The only results file is `bench/results/2026-12-10_smoke.json`. It comes from a
**synthetic fixture** and checks the plumbing only, so none of its values are a baseline.

| KPI | Definition (code is authoritative) | Baseline | Target | Source |
|---|---|---|---|---|
| WER (ours), per tag + ALL | Word Levenshtein (sub+del+ins) / reference words, after `bench/normalize_ar.py`. Per tag = corpus-level sum of errors / sum of reference words over held-out clips that have a hypothesis (coverage `clips_scored/clips_total` reported) | not measured | ≤ 50 % of CapCut's WER (`wer_ratio_vs_capcut` ≤ 0.5) | `bench/asr_eval.py` |
| WER ratio vs CapCut (`wer_ratio_vs_capcut`) | H-0053 F2: ours' word errors / CapCut's word errors over the clips evaluated for **both** systems, a missing hypothesis counted as WER 1.0 (errors = reference words) for the system that lacks it (`asr_eval.paired_ratio`, stored as `asr.paired_vs_capcut`). Coverage `wer_ratio_coverage` = clips where both have a hypothesis / clips paired; the ratio is **FAIL whenever coverage < 100 %**. The WER definition above is unchanged | not measured | ≤ 0.5 at coverage 100 % | `bench/asr_eval.py`, `bench/run_all.py` |
| CER (ours) | Character Levenshtein over normalised text, single spaces counted / reference characters | not measured | none set (reported beside WER) | `bench/asr_eval.py` |
| WER (whisper-large-v3 plain, competitors) | Same as WER, per system: `bench/hyp/whisper-large-v3/`, `bench/competitors/<tool>/<clip_id>.srt` | not measured | reference points, not targets | `bench/asr_eval.py` |
| Caption direction correct | % of mixed-script caption lines (≥1 strong L and ≥1 strong R/AL) whose visible characters come out in the same visual order as the Unicode Bidi Algorithm gives at the **majority-script** base direction (strong-character count; ties → LTR). The rendered order uses the renderer's base direction: the first strong character outside isolates (libass `Encoding: -1`). Checked against libfribidi in tests | not measured | ≥ 95 % | `bench/direction_eval.py` |
| Fix-time | Founder time to correct an exported caption file to publishable. **No measurable proxy yet; escalated (H-0051 return)** | not measured | −50 % vs CapCut | none yet |
| Upload→export time | Seconds from upload to finished export, successful attempts; p50 / p90 (target checked at p90). Valid only from the target CPU server (`latency_valid_for_kpi`) | not measured | ≤ 90 s | `bench/latency_cost.py` |
| Preview time | Seconds to a playable preview, successful attempts; p50 / p90 | not measured | none set | `bench/latency_cost.py` |
| Cost per export | USD per successful attempt, p50 / p90; plus ADR-0015 `cost_per_success_usd` (all spend incl. failures / successes) | not measured | ≤ $0.01 at p90 | `bench/latency_cost.py`, `docs/COST_BASELINE.md` |
| AI tokens per export | Sum of the 4 token classes in `usage.jsonl` per successful attempt; p50 / p90 | not measured | none set | `bench/latency_cost.py` |
| Export success rate | ok attempts / all attempts | not measured | ≥ 98 % | `bench/latency_cost.py` |

## Measurement notes
- **Compute portability (Addendum A):** every bench script takes `--device cpu|cuda` and `--compute-type`
  (default int8 on cpu, float16 on cuda). `run_all` also takes `--systems <list>`. Every results JSON has a
  `hardware` block (GPU name or null, CPU model, cores, RAM, device, compute type) and `latency_valid_for_kpi`.
  **Latency KPIs are valid only from the target CPU server**, so the flag is true only when `--device cpu` runs on
  a host that sets `VAC_TARGET_SERVER=1`. Anywhere else (Codespace, Kaggle GPU), latency rows read
  `info: not target server` and are for model comparison only. Paths come from env: `VAC_TESTSET_DIR` (test set,
  default `bench/testset`) and `VAC_MODEL_CACHE` (whisper weights for `bench/transcribe.py`). Where each job runs
  and why latency must come from the target CPU server: [`docs/COMPUTE.md`](COMPUTE.md).
- **Normalisation** (scoring only; the pipeline never normalises Arabic): NFC; remove invisible format chars (Cf);
  أ إ آ ٱ → ا; ى → ي; ة → ه; remove U+064B–U+0652 and U+0670; remove tatweel; punctuation → space; Latin
  lowercase; collapse whitespace. Digits are kept (Arabizi). research-lead to confirm against the R1 prereg.
- **Splits (H-0053 F4, ADR-0030 Addendum 1):** labels live in two git-ignored files, `LABELS_dev.csv` and
  `LABELS_heldout.csv`; the legacy single `LABELS.csv` is refused. `--split dev` is the default. `--split heldout`
  is Assurance-only: it needs env `VAC_HELDOUT_OK=1` and prints the row to append to `data/heldout/ACCESS_LOG.md`.
  Tune on dev, report held-out only (ADR-0030 rule 3).
- **Label validation (H-0053 F3):** finite numbers, 0 ≤ start_s < end_s ≤ duration_s + 0.5 s, rows sorted by
  start_s within a clip, overlaps ≤ 0.1 s, clip present in MANIFEST with the file's split. `run_all` refuses otherwise.
- **Freeze:** `python -m bench.testset.freeze` hashes the manifest, both label files and every clip's bytes into
  `bench/testset/FROZEN.sha256`. `run_all` refuses any mismatch. Re-freezing is a custody act for assurance-lead.
- **Latency/cost from a CLI cache** (`--from-cache cache/<video_id>`): sums `wall_s` of ingest, scenes_keyframes,
  edit and render from `timings.json`. This is a sequential CLI run, not the Studio upload→export clock. Cost is
  compute only, with storage and LLM dollars excluded (`cost_scope` field). The Studio clock needs run records in
  `bench/runs/*.jsonl` (schema in `bench/latency_cost.py`).
- Known UBA simplifications in `direction_eval`: no explicit embeddings/overrides (such lines are reported as
  `unsupported`) and no N0 bracket pairs.
