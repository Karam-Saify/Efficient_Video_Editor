# RETURN S-13 asr-diag
- **STATUS:** DONE (harness ready, deliberately not run on dev clips)
- **Summary:** Built `experiments/asr_diagnostic/diag.py`: 5-window language detection, auto/forced-ar x VAD on/off, Demucs hook that skips NOT_INSTALLED. Guarded: refuses until LABELS.csv is complete and --confirm-labels is passed. EXP-012 prereg DRAFT (unlocked) with numeric support/not-supported thresholds. Self-test passes.
- **Artifacts:** experiments/asr_diagnostic/diag.py, experiments/asr_diagnostic/README.md, company/experiments/EXP-012-asr-diagnostic.md
- **Evidence:** `diag.py --selftest` output "[selftest] PASS arms=[auto_vad, auto_novad, ar_vad, ar_novad, demucs_ar] demucs=NOT_INSTALLED"; `diag.py --dev` output "WAITING_FOR_LABELS ... incomplete for 10 clip(s)"; `ruff check experiments/asr_diagnostic` passed. Selftest proves plumbing only (E0 for any ASR claim). No external claims; no web use.
- **Run command:** `.venv/bin/python experiments/asr_diagnostic/diag.py --dev --model large-v3-turbo --confirm-labels`
- **Deviations:** pytest not added/run (no tests dir in owned paths; selftest is the check). No git ops. Dev refusal check read LABELS.csv only, never decoded any clip.
- **Open questions:** (1) Founder fills LABELS.csv (speech as yes/no, languages containing "ar"). (2) Draft thresholds need research review before lock. (3) Demucs install = T2 decision. (4) large-v3-turbo may be slow on the 503 s clip; run `--model small` first?
- **Confidence:** high that harness plumbing works; low (untested) on real music-heavy audio and the Demucs path.
- **ROI:** cost ~12 tool calls, no compute; value: unblocks the S1 ASR blocker the moment labels arrive, one command.
