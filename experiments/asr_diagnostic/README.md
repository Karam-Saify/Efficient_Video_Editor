# ASR diagnostic harness (EXP-012, S-13)
Status: READY, NOT RUN on dev clips (waits for Founder-filled `quarantine/dev/LABELS.csv`, ADR-0022).
Arms: multi-window language detection (default 5 x 30 s), auto/forced-`ar` x VAD on/off, Demucs-vocals hook (skips with `NOT_INSTALLED`; Demucs is not installed, new dep = T2).
Prereg (DRAFT, unlocked): `company/experiments/EXP-012-asr-diagnostic.md`.

Self-test (synthetic tone+noise, tiny model from local HF cache, ~seconds, no quarantine access):
`.venv/bin/python experiments/asr_diagnostic/diag.py --selftest`

Run (one line, after labels): `.venv/bin/python experiments/asr_diagnostic/diag.py --dev --model large-v3-turbo --confirm-labels`
Guards: refuses with WAITING_FOR_LABELS if any LABELS.csv row lacks speech/languages; refuses without --confirm-labels.
Output: `company/experiments/explore/exp012/{results.json,summary.csv}`. Cost: ~10 clips (one is 503 s), CPU int8 turbo, est. 20-40 min x 4 arms; consider `--model small` first.
Demucs hook: if later approved, `pip install demucs` makes the arm run unchanged (`demucs_vocals()`; untested, so treat first run as a smoke test).
