"""Tests for the Phase A fake-vs-local trace parity check."""

from __future__ import annotations

import gzip
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import check_local_parity as clp  # noqa: E402


def _write(path: Path, header: dict, steps: list[dict], gz=False):
    lines = [json.dumps({"record_type": "episode_header", **header})] + [
        json.dumps({"record_type": "step", **s}) for s in steps
    ]
    text = "\n".join(lines) + "\n"
    if gz:
        with gzip.open(path, "wt") as fh:
            fh.write(text)
    else:
        path.write_text(text)


HEADER = {"system_prompt_sha256": "abc", "tool_schema_sha256": "def", "config_sha256": "cfg",
          "config": "level1_1x", "clock_mode": "paused", "dispatch_mode": "nonblocking",
          "compaction_mode": "tokens", "context_budget_tokens": 120000,
          "conversation_mode": "stateless", "reasoning_effort": "low", "max_output_tokens": 1024,
          "observation_char_limit": 6000, "mechanics_in_system_prompt": True,
          "trace_schema_version": 2, "endpoint": "mantle", "source": "fake_llm"}
STEP = {"step": 0, "tokens_prompt": 10, "served_model": "x", "endpoint": "mantle"}


def test_parity_passes_when_only_values_differ(tmp_path):
    fake = tmp_path / "fake.jsonl"
    local = tmp_path / "local.jsonl.gz"
    _write(fake, HEADER, [STEP])
    _write(local, dict(HEADER, endpoint="openai-compatible", source="local_llm"),
           [dict(STEP, tokens_prompt=99, served_model="qwen3-30b", endpoint="openai-compatible")], gz=True)
    report = clp.compare(fake, local)
    assert clp.parity(report)
    assert report["local_served_model"] == "qwen3-30b"
    assert clp.main(["--fake", str(fake), "--local", str(local), "--json", str(tmp_path / "r.json")]) == 0
    assert json.loads((tmp_path / "r.json").read_text())["local_endpoint"] == "openai-compatible"


def test_parity_fails_on_hash_or_key_differences(tmp_path):
    fake = tmp_path / "fake.jsonl"
    local = tmp_path / "local.jsonl"
    _write(fake, HEADER, [STEP])
    _write(local, dict(HEADER, system_prompt_sha256="zzz"), [dict(STEP, extra_key=1)])
    report = clp.compare(fake, local)
    assert not clp.parity(report)
    assert "system_prompt_sha256" in report["header_diffs"]
    assert report["row_keys_only_in_local"] == ["extra_key"]
    assert clp.main(["--fake", str(fake), "--local", str(local)]) == 1
    text = clp.render(report)
    assert "parity: FAIL" in text and "extra_key" in text
