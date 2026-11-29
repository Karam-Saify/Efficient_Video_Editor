"""Anthropic Messages API adapter (S-16, ADR-0019). The `anthropic` SDK is imported lazily on first call, so tests
and offline runs need neither the package nor a key. The SDK is NOT a pinned dependency yet (T2: proposed, not added).

Layout (prefix match, render order tools -> system -> messages):
  system   = stable blocks in order; ONE cache_control breakpoint on the last stable block
  messages = user(variable) [, assistant(bad reply), user(validator error)]*   (append-only on retries)
Structured output via `output_config.format` (json_schema). No `thinking` or sampling params: Sonnet 5.5 runs
adaptive thinking by default and rejects non-default sampling values.
"""
from __future__ import annotations

from typing import Any

from src.llm.types import DEFAULT_MODEL, LLMCallError, LLMRequest, LLMResponse

TOKEN_FIELDS = ("input_tokens", "output_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")
FALLBACK_BETA = "server-side-fallback-2026-07-01"


def build_params(req: LLMRequest) -> dict[str, Any]:
    """Pure function: the exact kwargs sent to messages.create. Deterministic for equal requests."""
    blocks = req.stable_blocks()
    system: list[dict[str, Any]] = [{"type": "text", "text": t} for t in blocks]
    system[-1]["cache_control"] = {"type": "ephemeral"}
    messages: list[dict[str, Any]] = [{"role": "user", "content": req.variable}]
    for fb in req.feedback:
        messages.append({"role": "assistant", "content": fb.reply or "(empty reply)"})
        messages.append({"role": "user", "content": "Your previous reply was rejected by the validator:\n"
                         + fb.error + "\nReply again with only the corrected JSON object."})
    params: dict[str, Any] = {"model": req.model, "max_tokens": req.max_tokens, "system": system,
                              "messages": messages}
    if req.schema is not None:
        params["output_config"] = {"format": {"type": "json_schema", "schema": dict(req.schema)}}
    return params


def _usage(u: Any) -> dict[str, int]:
    out = {}
    for k in TOKEN_FIELDS:
        v = getattr(u, k, None) if not isinstance(u, dict) else u.get(k)
        out[k] = int(v or 0)
    return out


class AnthropicLLM:
    def __init__(self, *, model: str = DEFAULT_MODEL, client: Any = None, refusal_fallback: bool = False,
                 timeout_s: float = 120.0) -> None:
        self.model = model
        self._client = client
        self.refusal_fallback = refusal_fallback
        self.timeout_s = timeout_s

    def _sdk(self) -> Any:
        if self._client is None:
            try:
                import anthropic  # lazy: optional dependency
            except ModuleNotFoundError as e:
                raise LLMCallError("the 'anthropic' SDK is not installed (optional dependency)") from e
            # max_retries=0: transport retries are counted by call_structured, so every attempt is logged.
            self._client = anthropic.Anthropic(timeout=self.timeout_s, max_retries=0)
        return self._client

    def complete(self, request: LLMRequest) -> LLMResponse:
        client = self._sdk()
        params = build_params(request)
        try:
            if self.refusal_fallback:
                resp = client.beta.messages.create(betas=[FALLBACK_BETA], fallbacks="default", **params)
            else:
                resp = client.messages.create(**params)
        except LLMCallError:
            raise
        except Exception as e:  # SDK errors (rate limit, 5xx, connection) become one failed, logged attempt
            raise LLMCallError(f"{type(e).__name__}: {e}") from e
        stop = getattr(resp, "stop_reason", None) or "end_turn"
        if stop in ("refusal", "max_tokens"):
            raise LLMCallError(f"unusable stop_reason {stop!r}")
        text = "".join(b.text for b in resp.content if getattr(b, "type", None) == "text")
        return LLMResponse(text=text, model=getattr(resp, "model", None) or request.model,
                           usage=_usage(resp.usage), stop_reason=stop)
