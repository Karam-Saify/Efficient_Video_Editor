# BRIEF H-0052
- **To:** engineering-lead
- **Tier / Milestone:** T2 / ADR-0030 Step 0b (tracker T-100)
- **Date:** 2026-12-10
- **Starts after:** H-0051 returns DONE (needs its `--device` / `--systems` flags)

1. **Objective (with why):** Run the GPU-heavy experiments (R1 model comparison, R2, R3) on Kaggle's free GPUs (~30 GPU h/week), because the Codespace has 2 CPU cores and cannot compare 4 Whisper models on 20 clips within a 1-day time box.
2. **Inputs (exact paths):**
   - `company/handoffs/H-0051-brief.md` incl. Addendum A, and `H-0051-return.md`
   - `bench/run_all.py` and the other bench scripts (after H-0051)
   - `company/decisions/ADR-0030-research-measured-improvements.md`
   - Repo is PUBLIC on GitHub (`Karam-Saify/Efficient_Video_Editor`): the notebook can `pip install` / `git clone` it at a pinned commit with no token
3. **Constraints:**
   - Branch `research/step0-harness`. Commit each unit; push.
   - The notebook never contains clips, labels text, tokens or secrets. Clips come only from a PRIVATE Kaggle dataset `vac-testset`, path from env/config (`VAC_TESTSET_DIR`, default `/kaggle/input/vac-testset`).
   - The notebook pins the repo commit in one variable at the top (`REPO_SHA`) and records it in the results.
   - Model downloads cached per session (`VAC_MODEL_CACHE=/kaggle/working/models` or `/kaggle/tmp`); one notebook run = one experiment (`EXPERIMENT = "R1" | "R2" | "R3"`).
   - You cannot run Kaggle from the Codespace. Validate the notebook locally: valid JSON (nbformat), and its command cells run on CPU against the text fixtures with `--device cpu` (e.g. via a `DRY_RUN` flag).
4. **Output (format + exact path):**
   - `bench/kaggle/run_bench.ipynb`: cells = config (REPO_SHA, EXPERIMENT, SYSTEMS, DEVICE=cuda, COMPUTE_TYPE=float16) → install (ffmpeg check, clone at REPO_SHA, pip install requirements) → hash check of the testset (refuse on mismatch with `FROZEN.sha256`) → `python -m bench.run_all --experiment $EXPERIMENT --systems $SYSTEMS --device cuda --compute-type float16` → copy results JSON to `/kaggle/working/` → print the KPI table
   - `bench/kaggle/README.md`: Founder steps (create private dataset `vac-testset` with clips + MANIFEST.csv + LABELS.csv + FROZEN.sha256; enable GPU + Internet; set EXPERIMENT; run; download JSON into `bench/results/`)
   - `docs/COMPUTE.md`: table of where each job runs (Kaggle = experiments, Codespace = dev + unit tests, CPU server = pilot + latency KPIs), quotas (Kaggle ~30 GPU h/week, session limits; Codespace 2 cores / 7 GB), and the rules: (a) no partner footage on third-party compute without written consent; (b) GPU numbers are for model comparison only, latency KPIs must come from the target CPU server; (c) Kaggle datasets stay private
   - Tests: `tests/test_bench_kaggle.py` (notebook parses; config cell has REPO_SHA/EXPERIMENT; no secrets/paths to clips in it)
   - Return `company/handoffs/H-0052-return.md`
5. **Done when:**
   - [ ] Notebook valid; dry run on CPU with fixtures writes a results JSON containing hardware + repo sha
   - [ ] COMPUTE.md and kaggle/README.md written; KPIS.md links COMPUTE.md for the latency rule
   - [ ] Test suite green; committed and pushed
6. **Out of scope:** running on Kaggle; uploading anything to Kaggle; the R1–R3 experiments themselves; any `src/` change.
7. **Effort budget:** max 40 tool calls · max 2 retries per failing action
8. **Escalate if:** a dependency needed on Kaggle conflicts with Kaggle's preinstalled torch/CUDA; the harness needs a change that alters H-0051 KPI definitions.
9. **Termination condition:** Done-when all checked, or budget hit → STATUS: PARTIAL with what's left.
10. **Consulted positions:** assurance-lead confirms the consent rule and that held-out labels uploaded to a private Kaggle dataset don't break held-out custody (`data/heldout/ACCESS_LOG.md` entry needed).
