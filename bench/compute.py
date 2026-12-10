"""Compute portability for the bench (H-0051 Addendum A).

- `add_compute_args` / `resolve`: every bench CLI takes `--device cpu|cuda` and `--compute-type`
  (default int8 on cpu, float16 on cuda). Scripts that run no model only record them.
- `hardware(device, compute_type)`: the block every results JSON carries: GPU name (or null), CPU model, cores,
  RAM GB, device, compute type, and `latency_valid_for_kpi`. Latency KPIs are valid only from the target CPU
  server: true only when device == cpu AND the host declares itself with env `VAC_TARGET_SERVER=1`. Default false:
  a Codespace or Kaggle run is a model comparison, never a latency baseline.
- Paths from env: `VAC_TESTSET_DIR` (default bench/testset), `VAC_MODEL_CACHE` (default: faster-whisper's own).
"""
from __future__ import annotations

import argparse
import os
import platform
import subprocess
from pathlib import Path
from typing import Any

BENCH = Path(__file__).resolve().parent
DEFAULT_COMPUTE = {"cpu": "int8", "cuda": "float16"}


def add_compute_args(ap: argparse.ArgumentParser) -> None:
    ap.add_argument("--device", choices=tuple(DEFAULT_COMPUTE), default="cpu")
    ap.add_argument("--compute-type", default=None, help="default: int8 on cpu, float16 on cuda")


def resolve(a: argparse.Namespace) -> argparse.Namespace:
    if a.compute_type is None:
        a.compute_type = DEFAULT_COMPUTE[a.device]
    return a


def testset_dir() -> Path:
    v = os.environ.get("VAC_TESTSET_DIR")
    return Path(v) if v else BENCH / "testset"


def model_cache() -> Path | None:
    v = os.environ.get("VAC_MODEL_CACHE")
    return Path(v) if v else None


def _gpu_name() -> str | None:
    try:
        r = subprocess.run(["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"], capture_output=True,
                           text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return None
    names = [ln.strip() for ln in r.stdout.splitlines() if ln.strip()] if r.returncode == 0 else []
    return ", ".join(names) or None


def _cpu_model() -> str:
    try:
        for ln in Path("/proc/cpuinfo").read_text(encoding="utf-8").splitlines():
            if ln.startswith("model name"):
                return ln.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or platform.machine()


def _ram_gb() -> float | None:
    try:
        for ln in Path("/proc/meminfo").read_text(encoding="utf-8").splitlines():
            if ln.startswith("MemTotal:"):
                return round(int(ln.split()[1]) / 1024**2, 1)
    except OSError:
        pass
    return None


def hardware(device: str, compute_type: str) -> dict[str, Any]:
    return {"gpu_name": _gpu_name(), "cpu_model": _cpu_model(), "cpu_cores": os.cpu_count() or 1,
            "ram_gb": _ram_gb(), "device": device, "compute_type": compute_type,
            "latency_valid_for_kpi": device == "cpu" and os.environ.get("VAC_TARGET_SERVER") == "1"}
