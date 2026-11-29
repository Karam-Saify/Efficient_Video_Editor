"""Structured LLM call: JSON parse -> JSON Schema -> optional code validator, max 2 retries that feed back the
validator error, then fail loudly (S-16, engineering rules). Every attempt, failed or not, is one usage.jsonl row
via `src.cost.usage.log_llm_call` (stage, model ID, attempt, ok, latency, 4 token classes, error).

I-4: this module never computes durations/timestamps for the model; callers' validators must reject any timing
field the LLM is not allowed to set, and code (MILP) owns all time arithmetic.
"""
from __future__ import annotations

import json
import time
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

from src.cost.usage import log_llm_call
from src.llm.types import MAX_RETRIES, Feedback, LLMCallError, LLMClient, LLMRequest, LLMValidationError

Validator = Callable[[Any], list[str]]


@dataclass(frozen=True)
class StructuredResult:
    data: Any
    attempts: int
    model: str
    usage: Mapping[str, int]


def _schema_errors(schema: Mapping[str, Any], data: Any) -> list[str]:
    v = Draft202012Validator(schema)
    errs = sorted(v.iter_errors(data), key=lambda e: (list(e.absolute_path), e.message))
    return [f"{'/'.join(map(str, e.absolute_path)) or '<root>'}: {e.message}" for e in errs]


def call_structured(llm: LLMClient, request: LLMRequest, *, usage_path: Path | None,
                    validator: Validator | None = None, max_retries: int = MAX_RETRIES,
                    clock: Callable[[], float] = time.perf_counter) -> StructuredResult:
    if request.schema is None:
        raise ValueError("call_structured needs request.schema (structured output only)")
    if not 0 <= max_retries <= MAX_RETRIES:
        raise ValueError(f"max_retries must be in 0..{MAX_RETRIES}")
    Draft202012Validator.check_schema(request.schema)
    errors: list[str] = []
    req = request
    for attempt in range(1, max_retries + 2):
        t0 = clock()
        try:
            resp = llm.complete(req)
        except LLMCallError as e:
            err = f"call: {e}"
            errors.append(err)
            if usage_path is not None:
                log_llm_call(usage_path, stage=req.stage, model=req.model or llm.model, attempt=attempt, ok=False,
                             latency_s=max(0.0, clock() - t0), usage={}, error=err)
            continue  # a transport failure has no reply to feed back; retry the same request
        latency = max(0.0, clock() - t0)
        err = None
        try:
            data = json.loads(resp.text)
        except json.JSONDecodeError as e:
            err = f"invalid JSON: {e.msg} at char {e.pos}"
        else:
            msgs = _schema_errors(request.schema, data)
            if not msgs and validator is not None:
                msgs = list(validator(data))
            if msgs:
                err = "; ".join(msgs[:5])
        if usage_path is not None:
            log_llm_call(usage_path, stage=req.stage, model=resp.model, attempt=attempt, ok=err is None,
                         latency_s=latency, usage=resp.usage, error=err)
        if err is None:
            return StructuredResult(data=data, attempts=attempt, model=resp.model, usage=dict(resp.usage))
        errors.append(err)
        req = req.with_feedback(Feedback(reply=resp.text, error=err))
    raise LLMValidationError(request.stage, errors)
