"""Tests for build_injected_latency.py: row filter, pool format, gz traces,
and a check against the committed equivalence-probe replay trace."""

from __future__ import annotations

import gzip
import hashlib
import json
import sys
from pathlib import Path

import pytest

_HERE = Path(__file__).resolve().parent
for _p in (str(_HERE), str(_HERE.parent), str(_HERE.parents[1])):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import build_injected_latency as bil  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
C_REPLAY = REPO / "rebuttal" / "runs" / "instrument_equivalence_v1" / "C_replay"


def _write_trace(path: Path, rows, gz: bool):
    text = "\n".join(json.dumps(r) for r in rows) + "\n"
    if gz:
        with gzip.open(path, "wt", encoding="utf-8") as handle:
            handle.write(text)
    else:
        path.write_text(text)


def _rows(seed, latencies, api_model="openai.gpt-5.6-terra"):
    rows = [{"record_type": "episode_header", "api_model": api_model, "seed": seed}]
    for i, ms in enumerate(latencies):
        rows.append({"record_type": "step", "agent_id": i % 2, "step": i,
                     "inference_wall_ms": ms, "tokens_prompt": 10})
    # Control rows and non-step records must not count.
    rows.append({"record_type": "step", "agent_id": -1, "inference_wall_ms": 99999.0,
                 "action_name": "provider_failure"})
    rows.append({"record_type": "step", "agent_id": 0, "inference_wall_ms": None})
    return rows


def _run_dir(tmp_path, gz=True):
    cond = tmp_path / "run" / "terra_L1_replay_f1" / "traces"
    cond.mkdir(parents=True)
    suffix = ".jsonl.gz" if gz else ".jsonl"
    _write_trace(cond / f"terra_L1_replay_f1_s1_a1{suffix}", _rows(1, [1000.0, 1500.0]), gz)
    # Seed 2 has a retried attempt; only a2 counts.
    _write_trace(cond / f"terra_L1_replay_f1_s2_a1{suffix}", _rows(2, [5.0]), gz)
    _write_trace(cond / f"terra_L1_replay_f1_s2_a2{suffix}", _rows(2, [700.0, 2000.0, 900.0]), gz)
    return tmp_path / "run"


@pytest.mark.parametrize("gz", [True, False])
def test_pool_from_synthetic_traces(tmp_path, gz):
    run_dir = _run_dir(tmp_path, gz=gz)
    out = tmp_path / "pool.json"
    assert bil.main([str(run_dir), "--condition", "terra_L1_replay_f1",
                     "--seeds", "1-2", "--out", str(out)]) == 0
    pool = json.loads(out.read_text())
    assert pool["kind"] == bil.KIND
    assert pool["schema_version"] == 1
    assert pool["model"] == "openai.gpt-5.6-terra"
    assert pool["controller"] == "terra" and pool["level"] == "L1"
    assert pool["seeds"] == [1, 2]
    assert pool["values_ms"] == [700.0, 900.0, 1000.0, 1500.0, 2000.0]
    assert pool["n"] == 5
    assert pool["values_sha256"] == hashlib.sha256(
        json.dumps(pool["values_ms"], separators=(",", ":")).encode()
    ).hexdigest()
    assert pool["stats"]["min_ms"] == 700.0 and pool["stats"]["max_ms"] == 2000.0
    assert {t["seed"]: t["attempt"] for t in pool["source_traces"]} == {1: 1, 2: 2}
    assert all(len(t["sha256"]) == 64 for t in pool["source_traces"])
    assert pool["row_filter"] == bil.ROW_FILTER
    assert "generated_utc" in pool and "source_run_git_sha" in pool


def test_missing_seed_is_an_error(tmp_path):
    run_dir = _run_dir(tmp_path)
    with pytest.raises(SystemExit):
        bil.main([str(run_dir), "--condition", "terra_L1_replay_f1",
                  "--seeds", "1-3", "--out", str(tmp_path / "p.json")])


def test_model_override(tmp_path):
    run_dir = _run_dir(tmp_path)
    out = tmp_path / "pool.json"
    bil.main([str(run_dir), "--condition", "terra_L1_replay_f1", "--seeds", "1",
              "--out", str(out), "--model", "openai.gpt-5.6-fake"])
    assert json.loads(out.read_text())["model"] == "openai.gpt-5.6-fake"


def test_loader_roundtrip(tmp_path):
    sys.path.insert(0, str(REPO / "tools" / "baselines"))
    import llm_agent  # noqa: E402

    run_dir = _run_dir(tmp_path)
    out = tmp_path / "pool.json"
    bil.main([str(run_dir), "--condition", "terra_L1_replay_f1", "--seeds", "1-2",
              "--out", str(out)])
    pool = llm_agent.load_injected_latency(out, "openai.gpt-5.6-terra")
    assert pool["n"] == 5


@pytest.mark.skipif(not C_REPLAY.is_dir(), reason="committed C_replay run not present")
def test_committed_c_replay_pool(tmp_path):
    out = tmp_path / "c_replay_pool.json"
    assert bil.main([str(C_REPLAY), "--condition", "terra_L1_replay_f1",
                     "--seeds", "101", "--out", str(out)]) == 0
    pool = json.loads(out.read_text())
    assert pool["model"] == "openai.gpt-5.6-terra"
    assert pool["n"] > 1000
    assert abs(pool["stats"]["p50_ms"] - 1187.0) / 1187.0 < 0.05


def test_rows_without_record_type_count_as_steps():
    """Matches episode_metrics._is_step: a missing record_type is a step."""
    import build_injected_latency as bil
    rows = [{"record_type": "episode_header", "api_model": "openai.gpt-5.6-terra", "seed": 1},
            {"agent_id": 0, "inference_wall_ms": 500.0, "tokens_prompt": 10},
            {"record_type": "step", "agent_id": 1, "inference_wall_ms": 700.0, "tokens_prompt": 10},
            {"record_type": "control", "agent_id": 1, "inference_wall_ms": 900.0}]
    assert sorted(bil.latencies_from_rows(rows)) == [500.0, 700.0]
