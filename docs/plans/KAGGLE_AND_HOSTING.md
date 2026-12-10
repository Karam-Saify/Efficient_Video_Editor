# Plan: running the whole system on Kaggle + free hosting for the website
Operator draft, 2026-12-10, for the Founder. Tier: the plan is T1; each execution step that exposes a URL or moves footage is T2 (Assurance review).
Free-tier facts checked on 2026-12-10; they change often, so re-check each one before you rely on it.

## 1. Short answer
| Need | Where | Cost |
|---|---|---|
| Heavy batch work (big Whisper models on GPU, bench R1–R3, bulk renders) | **Kaggle notebook**, Founder-only | free, ~30 GPU h/week |
| Landing page + waitlist | **GitHub Pages** (repo is public) or Cloudflare Pages | free |
| Studio for the Founder and 3–5 pilot creators, now | **Codespace or Founder laptop + Cloudflare Tunnel** (stable HTTPS URL, token already built) | free |
| Studio, always on, for the pilot | **Oracle Cloud Always Free ARM VM** (now reportedly 2 OCPU / 12 GB) | free; needs a card on file |
| Fallback if Oracle fails | Google Cloud Run (scale to zero, ~50–67 free vCPU-h/month) | free tier; billing must be on |

**Kaggle cannot host the website.** Its Acceptable Use Policy bans "server farming", its Terms allow only personal, non-commercial use and nothing for third parties, and sessions stop after ≤ 12 h. A tunnel from a Kaggle notebook for partners would break the terms and could get the account banned.
Kaggle is a free GPU worker the Founder runs by hand. It is not a server.

## 2. "Whole system on Kaggle" (Founder-only demo + GPU worker)
Goal: one private notebook, `kaggle/run_pipeline.ipynb`, takes a clip and produces a captioned 1080×1920 Short with the real pipeline.
It follows the pattern `bench/kaggle/run_bench.ipynb` already proves (pinned `REPO_SHA`, private dataset, refusal checks).

Steps (engineering-lead, after H-0058 merges):
1. **Compatibility spike (≤ 2 h).** On a Kaggle GPU session: `python --version`. The repo needs ≥ 3.12 (ADR-0002). If the image is older, install 3.12 with `uv`.
   Then install `apt-get install ffmpeg coinor-cbc fonts-noto-core fonts-hosny-amiri`, `pip install -r requirements.txt`, and run `pytest -q` on CPU.
   Record what breaks in `docs/COMPUTE.md`.
2. **Notebook cells:** config (REPO_SHA, CLIP, LANG, MODEL=`large-v3`) → install → `src.ingest --device cuda --compute-type float16`
   → select (MILP, CPU) → validate → render → MP4 + timeline.json + caption QA frames in `/kaggle/working/out/`.
   Cache stays in `/kaggle/working/cache/<video_id>/` per core rule 4; it is downloaded as a zip so re-edits run locally without new ASR.
3. **GPU worker mode (most useful):** Kaggle runs only the expensive stage (Arabic ASR with the large model). It returns
   `cache/<video_id>/ingest/` and the Studio (CPU host) does the rest. This bypasses the "ASR fails on Arabic" blocker
   if large-v3 on GPU beats small on CPU (R1 measures this).
4. **Optional Founder-only Studio preview inside Kaggle** via a quick tunnel, for personal testing only, never shared. Skip it if in doubt.
5. **Tests:** dry-run test like `tests/test_bench_kaggle.py` (runs the cells on CPU with `VAC_DRY_RUN=1`, checks there are no secrets or clip paths in the notebook).

Rules that already apply (docs/COMPUTE.md): private dataset + notebook; Founder-owned clips only, after a DATA_RIGHTS row + consent;
no partner footage on Kaggle without written consent; GPU timings never count as latency KPIs.

## 3. Website hosting
**Landing page / waitlist (static):** GitHub Pages from `/site` on `main`, or Cloudflare Pages (unlimited bandwidth, own domain).
The waitlist form posts to a free form backend or a Cloudflare Worker + KV, with consent text EN+AR. Work exists on `sprint/24-landing` (tests only so far).

**Studio (FastAPI + ffmpeg + faster-whisper, needs disk + CPU):**
- *Now (this week):* run `make studio` on the Codespace or the Founder's laptop, then `cloudflared tunnel` → fixed HTTPS URL. The access token + rate limit +
  consent from H-0050 are mandatory before sharing. Free and no new code, but it only works while the machine is on.
- *Pilot server:* Oracle Always Free Ampere A1 VM (ARM). Docker image `linux/arm64` (ctranslate2, onnxruntime, opencv have arm64 wheels; verify in the spike),
  Caddy for HTTPS, nightly backup of `studio_data/` project JSON (not footage), 90-day deletion (ADR-0024, needs Founder signature).
  It is also the "target CPU server" COMPUTE.md needs for real latency KPIs. Risks: the free allowance was reportedly cut in June 2026
  (4/24 → 2 OCPU/12 GB); idle instances can be reclaimed; ARM capacity is sometimes "out of stock" in a region.
- *Fallback:* Cloud Run. It needs work first: jobs move from an in-process thread to Cloud Run Jobs, and projects/media move to object storage, because the container is stateless.
- *Not recommended:* Hugging Face Spaces (Docker/Gradio Spaces now reportedly need PRO; docs and enforcement disagree), Render/Koyeb free (RAM too small for ffmpeg + Whisper).

## 4. Order and gates
1. H-0058 MVP integration → Assurance review (running now)
2. Landing page on Pages + Studio via Cloudflare Tunnel for the Founder (T2: Assurance checks token, consent, retention)
3. Kaggle compatibility spike → `run_pipeline.ipynb` + GPU-worker mode (T1, engineering-lead)
4. Oracle VM + Docker arm64 + backups (T2) → invite 3–5 pilot creators (T3 gate: data rights, consent kit, retention signed)

## 5. Founder actions
- Create a Kaggle account (phone-verified for GPU); confirm consent for your own clips on Kaggle (DATA_POLICY step 4)
- Create a Cloudflare account (free) and optionally buy a domain (~$10/year, the only non-free item)
- Create an Oracle Cloud account (card for verification; choose a home region with Ampere capacity, e.g. Frankfurt or Jeddah)
- Sign ADR-0024 (90-day retention) before any outside user
- Note: the GitHub repo is **public**, which includes company docs and handoffs. Decide whether to make it private (then use Cloudflare Pages instead of GitHub Pages)
