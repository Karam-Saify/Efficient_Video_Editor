# BRIEF H-0051
- **To:** engineering-lead
- **Tier / Milestone:** T2 / ADR-0030 Step 0 (tracker T-088)
- **Date:** 2026-12-10

1. **Objective (with why):** Build the measurement harness so every research experiment (R1–R8) is judged against a recorded baseline on held-out clips; without it no change can be kept or dropped (ADR-0030 rule 1).
2. **Inputs (exact paths):**
   - `company/decisions/ADR-0030-research-measured-improvements.md` (rules)
   - Founder spec: Step 0 is reproduced verbatim in section "Spec" below
   - `src/ingest/__main__.py` (our ASR path = "ours"), `src/bidi.py`, `src/captions.py` (caption lines for direction_eval)
   - `docs/COST_BASELINE.md`, `src/cost/` (existing cost telemetry), `src/timings.py`
   - `quarantine/dev/LABELS.csv`, `quarantine/dev/dev_manifest.csv` (10 dev clips, mostly English, transcripts EMPTY: use only for a smoke run of latency_cost)
   - `bench/README.md`: `bench/` already holds a phone JS bench; keep it, add Python beside it
3. **Constraints:**
   - Branch `research/step0-harness` (already checked out in the main tree). Commit each test-green unit (~every 5 min); do not push to main.
   - CPU only, 2 cores, 7 GB RAM, ~9 GB disk free. No new heavy deps; `jiwer` acceptable if needed, else implement WER/CER (Levenshtein) yourself.
   - No clips, competitor SRTs or secrets in git (`.gitignore` already covers `bench/testset/clips/`, `bench/competitors/**/*.srt`).
   - Never invent baseline numbers. KPIs with no measurement say "not measured".
   - Do NOT change the pipeline (`src/`) behaviour. Read-only import is fine.
4. **Output (format + exact path):**
   - `bench/__init__.py`, `bench/testset/MANIFEST.csv` schema (clip_id, file, tag ∈ {lebanese_ar, ar_en, ar_fr, arabizi}, split ∈ {dev, heldout}, music ∈ {0,1}, duration_s) + `bench/testset/LABELS.csv` schema (clip_id, start_s, end_s, text) + `bench/testset/freeze.py` (sha256 over manifest + labels + clip bytes → `bench/testset/FROZEN.sha256`; run_all refuses on mismatch)
   - `bench/normalize_ar.py` (alef forms أإآٱ→ا, ى→ي, ة→ه, strip diacritics U+064B–U+0652 U+0670, tatweel U+0640, punctuation, Latin lowercase, whitespace)
   - `bench/asr_eval.py` (WER + CER per clip and per tag after normalisation; systems: `ours`, `whisper-large-v3` plain, and every `bench/competitors/<tool>/<clip_id>.srt`; `--split heldout` default)
   - `bench/direction_eval.py` (% of mixed-script caption lines whose visual order is correct; define "correct" in code using Unicode Bidi with majority-script base direction as the expected order; document the definition)
   - `bench/latency_cost.py` (upload→export s, preview s, cost/export, AI tokens/export, success rate; p50/p90)
   - `bench/run_all.py` (`python -m bench.run_all --experiment baseline`) prints the KPI table and writes `bench/results/<YYYY-MM-DD>_<experiment>.json` with git sha, testset hash, per-clip rows
   - `docs/KPIS.md`: KPI | definition | baseline (measured, cite results file, else "not measured") | target | source. Targets: WER ≤ 50% of CapCut's; fix-time −50% vs CapCut; direction ≥ 95%; upload→export ≤ 90 s; cost/export ≤ $0.01 at p90; export success ≥ 98%
   - Tests in `tests/test_bench_*.py` with tiny synthetic fixtures (text-only SRT + labels; no video needed for WER/direction)
   - Return file `company/handoffs/H-0051-return.md`
5. **Done when:**
   - [ ] Normaliser unit tests cover each rule; WER/CER match hand-computed values on fixtures
   - [ ] direction_eval passes on hand-built AR-EN / AR-FR / Arabizi lines (correct + reversed cases)
   - [ ] `python -m bench.run_all --experiment smoke` runs end to end on fixtures (and latency_cost on ≥1 dev clip if time allows) and writes a results JSON
   - [ ] run_all fails loudly when the testset hash mismatches or LABELS.csv is empty
   - [ ] `docs/KPIS.md` exists with every baseline "not measured" (or measured with source)
   - [ ] Full test suite green; commits made
6. **Out of scope:** Running the real BASELINE (blocked on Founder's 20 clips, T-098); any R1–R9 change; TRIAGE.md; downloading large-v3 weights beyond what's already cached; merging step3/step2b.
7. **Effort budget:** max 80 tool calls · max 2 retries per failing action
8. **Escalate if:** a KPI definition is ambiguous enough to change a keep/drop result (e.g. fix-time has no measurable proxy yet: propose one, do not guess); a new dependency > 50 MB is needed.
9. **Termination condition:** all Done-when boxes checked, or budget hit → return with STATUS: PARTIAL and the list of what's left.
10. **Consulted positions:** assurance-lead reviews before merge (held-out custody, hash freeze); research-lead confirms the normalisation rules and direction definition match the prereg language in R1/R6.

## Spec (Founder, verbatim excerpt)
1. bench/testset/: manifest of 20 clips tagged lebanese_ar / ar_en / ar_fr / arabizi; LABELS.csv; freeze with a hash.
2. bench/asr_eval.py: WER + CER per clip and per tag, after Arabic normalisation (alef forms, ya/alef maqsura, ta marbuta, diacritics, tatweel). Systems: ours, plain whisper large-v3, competitors from bench/competitors/<tool>/<clip>.srt (founder exports by hand).
3. bench/direction_eval.py: % mixed-language caption lines in correct reading order.
4. bench/latency_cost.py: upload→export s, preview s, cost/export, AI tokens/export, success rate (p50/p90).
5. python -m bench.run_all → prints KPI table, writes bench/results/<date>_<experiment>.json.
6. docs/KPIS.md: KPI, definition, baseline (measured only, else "not measured"), target, source.

## Addendum A (Founder, 2026-12-10): compute portability
- Every bench script takes `--device cpu|cuda` and `--compute-type` (default cpu/int8; cuda/float16) and `run_all` takes `--systems <list>`.
- Every results JSON logs hardware: GPU name (or null), CPU model, core count, RAM, device, compute type.
- KPIS.md: latency KPIs are valid only from the target CPU server; GPU runs are for model comparison only (flag in the JSON: `latency_valid_for_kpi`).
- Clip and model paths come from env/config (`VAC_TESTSET_DIR`, `VAC_MODEL_CACHE`), not hard-coded, so a Kaggle notebook can point at `/kaggle/input/vac-testset`.
- Out of scope for H-0051: the notebook itself and docs/COMPUTE.md (brief H-0052 follows).
