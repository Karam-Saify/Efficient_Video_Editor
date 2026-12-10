# Where compute runs (H-0052, ADR-0030 Step 0b)

| Job | Runs on | Why | Quota / limits |
|---|---|---|---|
| R-experiments that need a GPU (R1 model comparison, R2, R3): transcription + scoring | **Kaggle** notebook `bench/kaggle/run_bench.ipynb`, GPU accelerator | 4 Whisper models x 20 clips do not fit a 1-day time box on 2 CPU cores | ~30 GPU h/week (free tier, resets weekly); one session at most ~12 h (9 h on some images); 20 GB `/kaggle/working`; Internet must be switched on for clone + model download |
| Development, unit tests, `--experiment smoke`, the notebook dry run (`tests/test_bench_kaggle.py`) | **Codespace** | The repo lives here; tests need no GPU | 2 vCPU (Xeon 8370C), ~7 GB RAM, no GPU, monthly core-hours |
| Pilot and every latency KPI (upload→export p90, preview time) | **Target CPU server** (host sets `VAC_TARGET_SERVER=1`) | Latency must be measured where users are served | n/a until the server exists |

Kaggle quotas and session limits change; check the Kaggle settings page before planning a week of runs, and record
the GPU name the results JSON reports (`hardware.gpu_name`).

## Rules
1. **(a) Consent.** No partner footage on third-party compute (Kaggle, any cloud) without the partner's written
   consent. Founder-owned test clips go to Kaggle only after a row in
   `company/positions/05-assurance/DATA_RIGHTS.md` (owner Founder, purpose internal benchmark, third-party compute
   Kaggle) and the Founder's recorded consent, per `company/positions/05-assurance/DATA_POLICY.md` step 4.
2. **(b) GPU numbers compare models; they are never latency KPIs.** Every results JSON carries a `hardware` block and
   `latency_valid_for_kpi`, which is true only for `--device cpu` on a host with `VAC_TARGET_SERVER=1`. On Kaggle or
   the Codespace, latency rows read `info: not target server` (`bench/compute.py`, `docs/KPIS.md`).
3. **(c) Kaggle datasets and notebooks stay private.** The dataset `vac-testset` is PRIVATE and shared with no
   collaborator; the notebook and its outputs are private too (`results/private/` holds caption text). Held-out
   labels on Kaggle are custody-controlled: an upload is a logged row in `data/heldout/ACCESS_LOG.md`, and a
   `--split heldout` run is Assurance-only (`VAC_HELDOUT_OK=1`, ADR-0030 Addendum 1).
4. Reproducibility: the notebook pins `REPO_SHA`, installs only the pinned `bench/kaggle/requirements-kaggle.txt`,
   refuses a test set whose hash differs from `FROZEN.sha256`, and writes `<date>_<exp>.notebook.json` (repo SHA,
   hardware, Python, `pip freeze`) beside the results.
