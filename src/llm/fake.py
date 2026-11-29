"""Deterministic FakeLLM for tests and offline runs (S-16). Replies come from a script; usage is derived from
text length only (chars // 4, min 1), with a simulated prompt cache keyed by `prefix_hash()`: first call with a
prefix writes it, later calls read it. Same script + same requests -> identical responses and usage.
"""
from __future__ import annotations

from collections.abc import Iterable

from src.llm.types import LLMCallError, LLMRequest, LLMResponse


def _tok(s: str) -> int:
    return max(1, len(s) // 4)


class FakeLLM:
    model = "fake-llm"

    def __init__(self, replies: Iterable[str]) -> None:
        self._replies = list(replies)
        self.requests: list[LLMRequest] = []
        self._cached: set[str] = set()

    def complete(self, request: LLMRequest) -> LLMResponse:
        self.requests.append(request)
        if not self._replies:
            raise LLMCallError("FakeLLM script exhausted")
        text = self._replies.pop(0)
        prefix = sum(_tok(b) for b in request.stable_blocks())
        tail = _tok(request.variable) + sum(_tok(f.reply) + _tok(f.error) for f in request.feedback)
        key = request.prefix_hash()
        hit = key in self._cached
        self._cached.add(key)
        usage = {"input_tokens": tail, "output_tokens": _tok(text),
                 "cache_read_input_tokens": prefix if hit else 0,
                 "cache_creation_input_tokens": 0 if hit else prefix}
        return LLMResponse(text=text, model=self.model, usage=usage)
