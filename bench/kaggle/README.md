# Running the bench on Kaggle (H-0052)

One notebook run = one experiment (`EXPERIMENT = "R1" | "R2" | "R3"`). Rules for where compute runs and why GPU
numbers are model comparison only: [`docs/COMPUTE.md`](../../docs/COMPUTE.md).

## Before the first upload (once)
1. Assurance-lead adds the DATA_RIGHTS row and records your consent for Kaggle compute
   (`company/positions/05-assurance/DATA_POLICY.md` step 4). No partner footage, ever, without written consent.
2. Uploading held-out labels to Kaggle is a custody step: Assurance logs it in `data/heldout/ACCESS_LOG.md`
   (dataset slug, visibility, testset hash, who has access).

## Founder steps
1. **Create the private dataset** on kaggle.com: Datasets → New Dataset, name `vac-testset`, visibility **Private**,
   shared with nobody. Upload the frozen test-set folder exactly as Assurance froze it:
   `MANIFEST.csv`, `LABELS_dev.csv`, `LABELS_heldout.csv` (header-only for a dev-only dataset), `FROZEN.sha256`,
   `clips/<files named in MANIFEST.csv>`, and optionally `competitors/<tool>/<clip_id>.srt` (e.g. CapCut exports).
2. **Create the notebook**: Code → New Notebook → File → Import Notebook → upload `bench/kaggle/run_bench.ipynb`.
   Keep it **Private**.
3. **Settings** (right panel): Accelerator = **GPU** (T4 or P100), Internet = **On**,
   Add Input → your dataset `vac-testset` (it mounts at `/kaggle/input/vac-testset`).
4. **Edit only the config cell**: set `EXPERIMENT`; set `REPO_SHA` to the commit the Operator gives you (full
   40-character SHA); keep `SPLIT = "dev"` (only Assurance runs `"heldout"`); paste the logged hash into
   `EXPECTED_TESTSET_HASH` if Assurance gave you one.
5. **Run All**. The notebook refuses (`REFUSED: ...`) when the test-set hash differs, when no GPU is visible, or when
   the checked-out commit is not `REPO_SHA`.
6. **Download** from the Output tab: `results/<date>_<experiment>.json` and `<date>_<experiment>.notebook.json`
   into `bench/results/` of the repo. `results/private/` stays on your machine, never in git.

## What it does
config → install (ffmpeg check, `git fetch` of `REPO_SHA`, `pip install -r bench/kaggle/requirements-kaggle.txt`)
→ `python -m bench.testset.freeze --check` → `python -m bench.transcribe` per ASR system (`--device cuda
--compute-type float16`, models cached in `/kaggle/tmp/models`) → `python -m bench.run_all --experiment
$EXPERIMENT --systems $SYSTEMS --device cuda --compute-type float16` → KPI table + sidecar with repo SHA, hardware
and `pip freeze`.

## Local check (no Kaggle)
`.venv/bin/python -m pytest -q tests/test_bench_kaggle.py` runs every code cell on CPU against the synthetic smoke
fixture (`VAC_DRY_RUN=1`) and checks the notebook has no credentials, clip paths or Arabic text.

## Known risk (not verified from the Codespace)
Kaggle's image ships its own Python, torch and CUDA. `ctranslate2==4.9.0` needs CUDA 12 + cuDNN 9 libraries and a
Python version it has wheels for. If `pip install` fails or `ctranslate2` sees no GPU, stop and tell the Operator
(H-0052 escalation rule); do not change versions on Kaggle by hand.
