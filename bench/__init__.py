"""Step 0 measurement harness (ADR-0030 rule 1, H-0051).

Python modules here judge every research experiment (R1-R8) against a recorded baseline:
- `bench.normalize_ar`: Arabic/Latin text normalisation applied before WER/CER.
- `bench.asr_eval`: WER + CER per clip and per tag, per system (ours, whisper-large-v3, competitors).
- `bench.direction_eval`: % of mixed-script caption lines in the correct visual order.
- `bench.latency_cost`: upload->export s, preview s, cost/export, AI tokens/export, success rate (p50/p90).
- `bench.testset.freeze`: sha256 over manifest + labels + clip bytes; `run_all` refuses on mismatch.
- `bench.run_all`: prints the KPI table and writes `bench/results/<date>_<experiment>.json`.

The phone JS bench (H-0030: index.html, *.js) lives beside it and is unrelated.
"""
