"""src.llm (S-16): provider-agnostic LLM wrapper. Prompt caching layout (ADR-0019), structured output with
validator + max 2 retries, usage.jsonl per attempt, Anthropic adapter (lazy SDK import) and a deterministic FakeLLM.

    from src.llm import AnthropicLLM, LLMRequest, PromptPart, call_structured
    out = call_structured(AnthropicLLM(), LLMRequest(stage="score", stable=[PromptPart("system", SYS)],
                          variable=window_text, schema=SCHEMA), usage_path=cache_dir / "usage.jsonl")
"""
from src.llm.anthropic_adapter import AnthropicLLM, build_params
from src.llm.fake import FakeLLM
from src.llm.structured import StructuredResult, call_structured
from src.llm.types import (
    DEFAULT_MODEL,
    MAX_RETRIES,
    Feedback,
    LLMCallError,
    LLMClient,
    LLMRequest,
    LLMResponse,
    LLMValidationError,
    PromptPart,
    canonical_json,
)

__all__ = [
    "DEFAULT_MODEL", "MAX_RETRIES", "AnthropicLLM", "FakeLLM", "Feedback", "LLMCallError", "LLMClient",
    "LLMRequest", "LLMResponse", "LLMValidationError", "PromptPart", "StructuredResult", "build_params",
    "call_structured", "canonical_json",
]
