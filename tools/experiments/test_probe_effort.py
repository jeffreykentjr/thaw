"""Offline tests for the effort sizing probe: the local endpoint builds the
provider's OpenAI-compatible client without network or AWS, prices every
call at zero, and the Bedrock path is unchanged."""

from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import pytest

HERE = Path(__file__).resolve().parent
for p in (str(HERE), str(HERE.parent / "baselines")):
    if p not in sys.path:
        sys.path.insert(0, p)

import probe_effort as pe  # noqa: E402

CHAT_TOOL = {
    "type": "function",
    "function": {
        "name": "observe", "description": "Observe one agent.",
        "parameters": {"type": "object", "properties": {"agent_id": {"type": "integer"}},
                       "required": ["agent_id"]},
    },
}
TURN = {"system_prompt": "You control two agents.", "tool_schema": [CHAT_TOOL],
        "observation": '{"tick": 12}', "source": {"trace": "t"}}


class _Client:
    """Records the request kwargs and answers with one reasoning item, one
    function call, and Responses-shaped usage."""

    def __init__(self, *, reasoning_tokens=40, status="completed"):
        self.calls = []
        outer = self

        class Responses:
            @staticmethod
            def create(**kwargs):
                outer.calls.append(kwargs)
                usage = SimpleNamespace(
                    input_tokens=1000, output_tokens=120,
                    input_tokens_details=SimpleNamespace(cached_tokens=900, cache_write_tokens=100),
                    output_tokens_details=SimpleNamespace(reasoning_tokens=reasoning_tokens),
                )
                output = [
                    SimpleNamespace(type="reasoning", id="rs_1",
                                    summary=[SimpleNamespace(type="summary_text", text="think " * 10)]),
                    SimpleNamespace(type="function_call", id="fc_1", call_id="call_1",
                                    name="observe", arguments='{"agent_id": 0}'),
                ]
                return SimpleNamespace(status=status, output=output, usage=usage)

        self.responses = Responses()
        self.closed = False

    def close(self):
        self.closed = True


def test_endpoint_resolution(monkeypatch):
    monkeypatch.delenv("THAW_LM_STUDIO_BASE_URL", raising=False)
    with pytest.raises(SystemExit):
        pe.resolve_endpoint(SimpleNamespace(base_url=None, aws_profile=None))
    assert pe.resolve_endpoint(SimpleNamespace(base_url="http://strix:1235/v1", aws_profile=None)) == (
        "openai-compatible", "http://strix:1235/v1")
    assert pe.resolve_endpoint(SimpleNamespace(base_url=None, aws_profile="p")) == ("mantle", None)
    with pytest.raises(SystemExit):
        pe.resolve_endpoint(SimpleNamespace(base_url="http://strix:1235/v1", aws_profile="p"))
    monkeypatch.setenv("THAW_LM_STUDIO_BASE_URL", "http://localhost:1235/v1")
    assert pe.resolve_endpoint(SimpleNamespace(base_url=None, aws_profile=None)) == (
        "openai-compatible", "http://localhost:1235/v1")
    assert pe.pricing_basis_for("openai-compatible") == "local"
    assert pe.pricing_basis_for("mantle") == "bedrock_list"


def test_local_client_is_built_without_network():
    built = {}

    class Client:
        def __init__(self, **kwargs):
            built.update(kwargs)

    args = SimpleNamespace(base_url="http://strix:1235/v1", api_key="lm-studio", timeout=None,
                           aws_profile=None, aws_region="us-east-2")
    with mock.patch.dict(sys.modules, {"openai": SimpleNamespace(OpenAI=Client)}):
        with mock.patch("llm_providers.mint_mantle_token", side_effect=AssertionError("minted")):
            pe.make_client(args, "openai-compatible", "http://strix:1235/v1")
    assert built == {"base_url": "http://strix:1235/v1", "api_key": "lm-studio",
                     "max_retries": 0, "timeout": pe.LOCAL_TIMEOUT_SECONDS}
    assert pe.LOCAL_TIMEOUT_SECONDS == 600.0
    args.timeout = 45.0
    with mock.patch.dict(sys.modules, {"openai": SimpleNamespace(OpenAI=Client)}):
        pe.make_client(args, "openai-compatible", "http://strix:1235/v1")
    assert built["timeout"] == 45.0


def test_bedrock_client_path_is_unchanged(monkeypatch):
    seen = {}

    def fake_mint(**kwargs):
        seen.update(kwargs)
        return "client"

    monkeypatch.setattr(pe, "make_mantle_client", fake_mint)
    args = SimpleNamespace(base_url=None, api_key="lm-studio", timeout=None,
                           aws_profile="bedrock", aws_region="us-east-2")
    assert pe.make_client(args, "mantle", None) == "client"
    assert seen == {"profile": "bedrock", "region": "us-east-2",
                    "timeout_seconds": pe.BEDROCK_TIMEOUT_SECONDS}
    assert pe.BEDROCK_TIMEOUT_SECONDS == 180.0


def test_local_calls_cost_zero_and_size_the_reasoning():
    client = _Client()
    call = pe.one_call(client, "qwen/qwen3.8-27b", "high", TURN, 4096,
                       basis="local", send_prompt_cache_key=False)
    sent = client.calls[0]
    assert sent["reasoning"] == {"effort": "high", "summary": "auto"}
    assert sent["max_output_tokens"] == 4096
    assert "prompt_cache_key" not in sent
    assert call["status"] == "completed" and call["tool_calls"] == ["observe"]
    assert call["reasoning_tokens"] == 40 and call["reasoning_items"] == 1
    assert call["reasoning_chars"] == len("think " * 10)
    assert call["cost_usd"] == 0.0
    none_call = pe.one_call(client, "qwen/qwen3.8-27b", "none", TURN, 1024, basis="local")
    assert client.calls[1]["reasoning"] == {"effort": "none"}
    assert client.calls[1]["prompt_cache_key"] == "effort-probe:qwen/qwen3.8-27b"
    rows = pe.summarize([call, none_call])
    assert [r["effort"] for r in rows] == ["high", "none"]
    assert all(r["cost_per_call_usd"] == 0.0 for r in rows)
    assert rows[0]["reasoning_chars_mean"] == float(len("think " * 10))
    assert rows[0]["tool_call_rate"] == 1.0
    text = pe.render(rows, TURN["source"], 0.0, "local")
    assert "local pricing basis" in text and "rsn chars" in text


def test_bedrock_calls_are_priced_at_list():
    client = _Client()
    call = pe.one_call(client, "openai.gpt-5.6-terra", "low", TURN, 1024)
    assert client.calls[0]["prompt_cache_key"] == "effort-probe:openai.gpt-5.6-terra"
    assert call["cost_usd"] > 0.0
    text = pe.render(pe.summarize([call]), TURN["source"], call["cost_usd"])
    assert "Bedrock list" in text


def test_errors_are_recorded_not_raised():
    class Broken:
        class responses:
            @staticmethod
            def create(**kwargs):
                raise RuntimeError("server down")

    call = pe.one_call(Broken(), "m", "low", TURN, 64, basis="local")
    assert call["status"] == "error" and call["error"].startswith("server down")
    rows = pe.summarize([call])
    assert rows == [{"model": "m", "effort": "low", "n": 0, "errors": 1}]
    assert "| m | low | 0 | 1 |" in pe.render(rows, {}, 0.0, "local")
