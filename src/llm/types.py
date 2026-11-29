"""Provider-agnostic request/response types for every pipeline LLM call (S-16, ADR-0019).

A request is split into a STABLE prefix (system, schema, recipe definitions, rubric: identical across calls of a
stage) and a VARIABLE tail (footage text, user data). Adapters must send the stable part first so prompt caching
can hit; `prefix_hash()` lets callers and tests check that the prefix did not drift. Retry feedback is appended
after the variable part, never inserted before it, so retries reuse the cache too.
"""
from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any, Protocol

DEFAULT_MODEL = "claude-sonnet-5-5"
MAX_RETRIES = 2  # engineering rule: max 2 retries that feed back the validator error, then fail loudly

# I-3: no raw video or frame dumps to an LLM. This wrapper is text-only; keyframes (if ever allowed) need their
# own reviewed path. Any data: URI for media, or non-text payload, is rejected at construction.
_MEDIA_URI = re.compile(r"data:(video|image|audio)/[\w.+-]+;base64,", re.IGNORECASE)


class LLMCallError(RuntimeError):
    """Transport/provider failure or unusable reply (refusal, truncation, missing SDK)."""


class LLMValidationError(RuntimeError):
    """The reply never passed the validator within 1 try + MAX_RETRIES retries."""

    def __init__(self, stage: str, errors: list[str]):
        self.stage = stage
        self.errors = errors
        super().__init__(f"{stage}: no valid output after {len(errors)} attempts; last error: {errors[-1]}")


def canonical_json(obj: Any) -> str:
    """Byte-stable JSON for prompt text (sorted keys, no whitespace drift, UTF-8 kept)."""
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def _check_text(where: str, value: Any) -> str:
    if not isinstance(value, str):
        raise ValueError(f"I-3: {where} must be text, got {type(value).__name__}")
    if _MEDIA_URI.search(value):
        raise ValueError(f"I-3: {where} contains an embedded media payload; send text/timeline JSON only")
    return value


@dataclass(frozen=True)
class PromptPart:
    """One named block of the stable prefix (e.g. "system", "rubric", "recipes")."""

    name: str
    text: str

    def __post_init__(self) -> None:
        if not self.name:
            raise ValueError("PromptPart.name is required")
        _check_text(f"stable part {self.name!r}", self.text)


@dataclass(frozen=True)
class Feedback:
    """One failed attempt fed back to the model: what it said and what the validator said."""

    reply: str
    error: str


@dataclass(frozen=True)
class LLMRequest:
    stage: str
    stable: list[PromptPart]
    variable: str
    schema: Mapping[str, Any] | None = None
    model: str = DEFAULT_MODEL
    max_tokens: int = 4096
    feedback: tuple[Feedback, ...] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        if not self.stage:
            raise ValueError("stage is required")
        if not self.stable:
            raise ValueError("a stable prefix (>= 1 PromptPart) is required for caching (ADR-0019)")
        if not self.model:
            raise ValueError("model is required")
        _check_text("variable", self.variable)

    def stable_blocks(self) -> list[str]:
        """Stable prefix texts in send order; the schema (canonical JSON) is the last stable block."""
        blocks = [p.text for p in self.stable]
        if self.schema is not None:
            blocks.append("Reply with one JSON object that validates against this JSON Schema:\n"
                          + canonical_json(self.schema))
        return blocks

    def prefix_hash(self) -> str:
        h = hashlib.sha256()
        h.update(self.model.encode())
        for b in self.stable_blocks():
            h.update(b"\x00" + b.encode("utf-8"))
        return h.hexdigest()

    def with_feedback(self, fb: Feedback) -> LLMRequest:
        return LLMRequest(self.stage, self.stable, self.variable, self.schema, self.model, self.max_tokens,
                          self.feedback + (fb,))


@dataclass(frozen=True)
class LLMResponse:
    text: str
    model: str
    usage: Mapping[str, int]
    stop_reason: str = "end_turn"


class LLMClient(Protocol):
    """Every provider adapter implements this. `model` is the configured default model ID."""

    model: str

    def complete(self, request: LLMRequest) -> LLMResponse: ...
