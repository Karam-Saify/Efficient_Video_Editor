"""S-16: LLM wrapper (src/llm). No network, no API key, no `anthropic` package needed.

Covers: prompt layout for caching (ADR-0019), structured output + validator + max 2 retries that feed back the
validator error, loud failure, usage.jsonl rows per attempt (stage, model, 4 token classes, latency), I-3 guard,
Anthropic adapter request shape via an injected fake SDK client, FakeLLM determinism (byte-identical usage log).
"""
from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from src.cost.usage import read_usage
from src.llm import (
    DEFAULT_MODEL,
    MAX_RETRIES,
    AnthropicLLM,
    FakeLLM,
    LLMCallError,
    LLMRequest,
    LLMResponse,
    LLMValidationError,
    PromptPart,
    call_structured,
)

SCHEMA = {
    "type": "object",
    "properties": {"pick": {"type": "string"}, "score": {"type": "integer", "minimum": 0, "maximum": 10}},
    "required": ["pick", "score"],
    "additionalProperties": False,
}


def _req(**kw) -> LLMRequest:
    base = dict(
        stage="score",
        stable=[PromptPart("system", "You score sentences."), PromptPart("rubric", "Score 0-10.")],
        variable="Sentence 1: مرحبا",
        schema=SCHEMA,
    )
    base.update(kw)
    return LLMRequest(**base)


class Clock:
    """Deterministic clock: each call advances 0.25 s."""

    def __init__(self) -> None:
        self.t = 0.0

    def __call__(self) -> float:
        self.t += 0.25
        return self.t


# ---------- request model / prompt layout ----------

def test_default_model_is_sonnet_5_5():
    assert DEFAULT_MODEL == "claude-sonnet-5-5"
    assert _req().model == "claude-sonnet-5-5"
    assert MAX_RETRIES == 2


def test_stable_prefix_hash_ignores_variable_part():
    a, b = _req(variable="clip A"), _req(variable="clip B")
    assert a.prefix_hash() == b.prefix_hash()
    assert _req(stable=[PromptPart("system", "other")]).prefix_hash() != a.prefix_hash()


def test_schema_text_is_canonical_so_prefix_is_stable():
    s1 = {"b": 1, "a": {"y": 2, "x": 1}}
    s2 = {"a": {"x": 1, "y": 2}, "b": 1}
    assert _req(schema=s1).prefix_hash() == _req(schema=s2).prefix_hash()


def test_request_requires_stage_and_stable_prefix():
    with pytest.raises(ValueError):
        _req(stage="")
    with pytest.raises(ValueError):
        _req(stable=[])


@pytest.mark.parametrize("bad", [b"\x00\x01", "data:video/mp4;base64,AAAA", "data:image/png;base64,iVBOR"])
def test_i3_guard_rejects_binary_or_media_payloads(bad):
    with pytest.raises(ValueError, match="I-3"):
        _req(variable=bad)


def test_i3_guard_rejects_media_in_stable_parts():
    with pytest.raises(ValueError, match="I-3"):
        _req(stable=[PromptPart("system", "data:video/mp4;base64,AAAA")])


# ---------- Anthropic adapter (injected fake SDK client) ----------

class _FakeMessages:
    def __init__(self, replies):
        self.replies = list(replies)
        self.calls: list[dict] = []

    def create(self, **kw):
        self.calls.append(kw)
        return self.replies.pop(0)


def _sdk_reply(text: str, *, stop="end_turn", model="claude-sonnet-5-5", usage=None):
    u = usage or {"input_tokens": 12, "output_tokens": 7, "cache_read_input_tokens": 900,
                  "cache_creation_input_tokens": 0}
    return SimpleNamespace(content=[SimpleNamespace(type="thinking", thinking=""),
                                    SimpleNamespace(type="text", text=text)],
                           stop_reason=stop, model=model, usage=SimpleNamespace(**u))


def _sdk(replies):
    msgs = _FakeMessages(replies)
    return SimpleNamespace(messages=msgs, beta=SimpleNamespace(messages=msgs)), msgs


def test_adapter_puts_stable_prefix_first_with_cache_breakpoint():
    client, msgs = _sdk([_sdk_reply('{"pick": "s1", "score": 3}')])
    llm = AnthropicLLM(client=client)
    resp = llm.complete(_req())
    kw = msgs.calls[0]
    assert kw["model"] == "claude-sonnet-5-5"
    system = kw["system"]
    assert [b["type"] for b in system] == ["text"] * len(system)
    assert system[0]["text"] == "You score sentences."
    # exactly one breakpoint, on the last stable block (schema), nothing variable in system
    marks = [i for i, b in enumerate(system) if "cache_control" in b]
    assert marks == [len(system) - 1]
    assert system[-1]["cache_control"] == {"type": "ephemeral"}
    assert "Sentence 1" not in json.dumps(system, ensure_ascii=False)
    # variable data last, in the user turn
    assert kw["messages"][-1]["role"] == "user"
    assert "Sentence 1: مرحبا" in json.dumps(kw["messages"][-1], ensure_ascii=False)
    # structured output requested
    assert kw["output_config"]["format"] == {"type": "json_schema", "schema": SCHEMA}
    assert "thinking" not in kw and "temperature" not in kw
    assert resp.text == '{"pick": "s1", "score": 3}'
    assert resp.usage == {"input_tokens": 12, "output_tokens": 7, "cache_read_input_tokens": 900,
                          "cache_creation_input_tokens": 0}


def test_adapter_request_is_byte_identical_across_calls():
    client, msgs = _sdk([_sdk_reply("{}"), _sdk_reply("{}")])
    llm = AnthropicLLM(client=client)
    llm.complete(_req())
    llm.complete(_req())
    dump = [json.dumps(c, sort_keys=True, ensure_ascii=False) for c in msgs.calls]
    assert dump[0] == dump[1]


def test_adapter_refusal_fallback_uses_beta_default_form():
    client, msgs = _sdk([_sdk_reply("{}")])
    AnthropicLLM(client=client, refusal_fallback=True).complete(_req())
    kw = msgs.calls[0]
    assert kw["betas"] == ["server-side-fallback-2026-07-01"]
    assert kw["fallbacks"] == "default"


@pytest.mark.parametrize("stop", ["refusal", "max_tokens"])
def test_adapter_raises_on_unusable_stop_reason(stop):
    client, _ = _sdk([_sdk_reply("{}", stop=stop)])
    with pytest.raises(LLMCallError, match=stop):
        AnthropicLLM(client=client).complete(_req())


def test_adapter_import_is_lazy_and_fails_loudly_without_sdk(monkeypatch):
    import builtins

    real = builtins.__import__

    def block(name, *a, **k):
        if name == "anthropic":
            raise ModuleNotFoundError("No module named 'anthropic'")
        return real(name, *a, **k)

    monkeypatch.setattr(builtins, "__import__", block)
    llm = AnthropicLLM()  # constructing must not import the SDK
    with pytest.raises(LLMCallError, match="anthropic"):
        llm.complete(_req())


# ---------- FakeLLM ----------

def test_fake_llm_is_deterministic_and_models_cache_hits():
    f = FakeLLM(['{"pick": "a", "score": 1}', '{"pick": "b", "score": 2}'])
    r1, r2 = f.complete(_req()), f.complete(_req(variable="other"))
    assert r1.usage["cache_creation_input_tokens"] > 0 and r1.usage["cache_read_input_tokens"] == 0
    assert r2.usage["cache_read_input_tokens"] == r1.usage["cache_creation_input_tokens"]
    assert r2.usage["cache_creation_input_tokens"] == 0
    g = FakeLLM(['{"pick": "a", "score": 1}'])
    assert g.complete(_req()).usage == r1.usage
    assert len(f.requests) == 2


def test_fake_llm_runs_out_loudly():
    f = FakeLLM([])
    with pytest.raises(LLMCallError, match="script"):
        f.complete(_req())


# ---------- call_structured: validator + retries + usage logging ----------

def test_structured_success_first_try_logs_one_row(tmp_path: Path):
    usage = tmp_path / "cache" / "vid" / "usage.jsonl"
    f = FakeLLM(['{"pick": "s2", "score": 7}'])
    out = call_structured(f, _req(), usage_path=usage, clock=Clock())
    assert out.data == {"pick": "s2", "score": 7}
    assert out.attempts == 1
    rows = read_usage(usage)
    assert len(rows) == 1
    r = rows[0]
    assert (r["stage"], r["model"], r["attempt"], r["ok"]) == ("score", "fake-llm", 1, True)
    assert r["latency_s"] == 0.25
    for k in ("input_tokens", "output_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"):
        assert isinstance(r[k], int)


def test_structured_retry_feeds_back_validator_error(tmp_path: Path):
    usage = tmp_path / "usage.jsonl"
    f = FakeLLM(["not json", '{"pick": "s1", "score": 99}', '{"pick": "s1", "score": 9}'])
    out = call_structured(f, _req(), usage_path=usage, clock=Clock())
    assert out.data["score"] == 9 and out.attempts == 3
    # attempt 2 carries the JSON error, attempt 3 the schema error; earlier turns are appended, never edited
    second, third = f.requests[1], f.requests[2]
    assert "JSON" in second.feedback[-1].error
    assert "99" in third.feedback[-1].error and "maximum" in third.feedback[-1].error
    assert third.feedback[0] == second.feedback[0]
    assert second.prefix_hash() == third.prefix_hash() == f.requests[0].prefix_hash()
    rows = read_usage(usage)
    assert [(r["attempt"], r["ok"]) for r in rows] == [(1, False), (2, False), (3, True)]
    assert "error" in rows[0] and "error" not in rows[2]


def test_structured_fails_loudly_after_two_retries(tmp_path: Path):
    usage = tmp_path / "usage.jsonl"
    f = FakeLLM(["x", "y", "z", '{"pick": "never", "score": 1}'])
    with pytest.raises(LLMValidationError) as ei:
        call_structured(f, _req(), usage_path=usage, clock=Clock())
    assert len(f.requests) == 3  # 1 try + 2 retries, the 4th scripted reply is never requested
    assert len(ei.value.errors) == 3
    assert len(read_usage(usage)) == 3


def test_structured_extra_validator_runs_after_schema(tmp_path: Path):
    def no_s1(data):
        return ["pick must not be s1"] if data["pick"] == "s1" else []

    f = FakeLLM(['{"pick": "s1", "score": 1}', '{"pick": "s4", "score": 1}'])
    out = call_structured(f, _req(), usage_path=tmp_path / "u.jsonl", validator=no_s1, clock=Clock())
    assert out.data["pick"] == "s4"
    assert "pick must not be s1" in f.requests[1].feedback[-1].error


def test_structured_transport_error_is_logged_and_counts_as_attempt(tmp_path: Path):
    class Flaky:
        model = "flaky"

        def __init__(self):
            self.n = 0

        def complete(self, req):
            self.n += 1
            if self.n == 1:
                raise LLMCallError("boom")
            return LLMResponse(text='{"pick": "a", "score": 0}', model="flaky",
                               usage={"input_tokens": 1, "output_tokens": 1})

    usage = tmp_path / "u.jsonl"
    out = call_structured(Flaky(), _req(), usage_path=usage, clock=Clock())
    assert out.attempts == 2
    rows = read_usage(usage)
    assert rows[0]["ok"] is False and rows[0]["error"].startswith("call:")
    assert rows[0]["input_tokens"] == 0


def test_structured_requires_schema():
    with pytest.raises(ValueError):
        call_structured(FakeLLM(["{}"]), _req(schema=None), usage_path=None)


def test_usage_log_byte_identical_across_runs(tmp_path: Path):
    script = ["oops", '{"pick": "s3", "score": 4}']
    outs = []
    for i in range(2):
        p = tmp_path / f"run{i}" / "usage.jsonl"
        call_structured(FakeLLM(script), _req(), usage_path=p, clock=Clock())
        outs.append(p.read_bytes())
    assert outs[0] == outs[1] and outs[0]


def test_adapter_retry_messages_are_append_only(tmp_path: Path):
    client, msgs = _sdk([_sdk_reply("nope"), _sdk_reply('{"pick": "s1", "score": 2}')])
    out = call_structured(AnthropicLLM(client=client), _req(), usage_path=tmp_path / "u.jsonl", clock=Clock())
    assert out.attempts == 2
    first, second = msgs.calls
    assert first["system"] == second["system"]  # cached prefix untouched by the retry
    assert second["messages"][:1] == first["messages"]
    assert [m["role"] for m in second["messages"]] == ["user", "assistant", "user"]
    assert "invalid JSON" in second["messages"][-1]["content"]
    rows = read_usage(tmp_path / "u.jsonl")
    assert rows[1]["model"] == "claude-sonnet-5-5" and rows[1]["cache_read_input_tokens"] == 900
