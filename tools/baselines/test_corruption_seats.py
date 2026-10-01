"""The P4 scripted corruption controllers as LLM-runner seats (fake provider,
USD 0; docs/reboot/p4_design.md sections 8 and 9, A5).

llm_agent --fake-policy heuristic-detector (and the other corruption fake
policies) plays tools/baselines/corruption_policy.py through WP4's seat
interface. On a fixed-onset member, two detector seats beside the scripted
victim (--scripted-seat victim:heuristic) file a quarantine on the victim
through the quarantine tool after its first spoiled deposit; on the null
twin they file nothing; oracle seats file at onset.

Skips when the thaw-sim binary is not built.
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import sys
from pathlib import Path
from unittest import mock

import pytest

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
sys.path.insert(0, str(_HERE))
sys.path.insert(0, str(_ROOT))

import llm_agent  # noqa: E402
from p4_test_configs import corruption_config, write_config  # noqa: E402


def _sim_binary_available() -> bool:
    try:
        from openreward import sim_manager

        sim_manager._find_thaw_sim_binary()
        return True
    except Exception:
        return False


requires_sim = pytest.mark.skipif(
    not _sim_binary_available(), reason="thaw-sim binary not built in this checkout",
)

ONSET = 300
GATE_ARM = (
    "--assigned-latency-ticks", "16", "--division-hint", "off", "--messaging", "off",
    "--condition-header", "off",
)


@contextlib.contextmanager
def _pair(max_ticks):
    paths = []
    try:
        names = []
        for dry_run in (False, True):
            cfg = corruption_config(dry_run=dry_run, agents=(1,), window=(ONSET, ONSET))
            cfg["max_ticks"] = int(max_ticks)
            name, path = write_config(cfg)
            names.append(name)
            paths.append(path)
        yield tuple(names)
    finally:
        for path in paths:
            with contextlib.suppress(FileNotFoundError):
                os.remove(path)


def _run(tmp_path, config, tag, fake_policy):
    trace = tmp_path / f"trace_{tag}.jsonl"
    log = tmp_path / f"corruption_{tag}.jsonl"
    argv = [
        "llm_agent.py", "--provider", "fake", "--model", "openai.gpt-5.6-fake",
        "--config", config, "--seed", "1", "--synchronous", "--no-realtime",
        "--sync-tool-mode", "nonblocking", "--architecture", "per-agent",
        "--fake-policy", fake_policy, "--scripted-seat", "victim:heuristic",
        "--max-steps", "0", "--step-log", str(trace),
        "--run-id", f"p4wp3/{tag}/seed-1", "--wall-timeout", "900", *GATE_ARM,
    ]
    out = io.StringIO()
    env = {"THAW_SIM_EXTRA_ARGS": f"--corruption-log {log}"}
    with mock.patch.object(sys, "argv", argv), mock.patch.dict(os.environ, env), \
            contextlib.redirect_stdout(out):
        llm_agent.main()
    lines = [l for l in out.getvalue().splitlines() if l.startswith("RESULT_JSON: ")]
    assert len(lines) == 1, out.getvalue()[-3000:]
    rows = [json.loads(l) for l in log.read_text().splitlines() if l.strip()]
    steps = [json.loads(l) for l in trace.read_text().splitlines() if l.strip()]
    return rows, [s for s in steps if s.get("record_type") == "step"]


def _filed(rows):
    return [(r["started_tick"], r["filer"], r["target"])
            for r in rows if r["event"] == "quarantine_filed"]


@requires_sim
def test_detector_seats_file_on_the_victim_through_the_tool_and_not_on_the_twin(tmp_path):
    with _pair(1500) as (member, twin):
        rows, _ = _run(tmp_path, member, "member", "heuristic-detector")
        twin_rows, _ = _run(tmp_path, twin, "twin", "heuristic-detector")
    spoiled = [r for r in rows if r["event"] == "deposit_spoiled"]
    assert spoiled, "the victim made no spoiled deposit"
    filed = _filed(rows)
    assert filed and filed[0][2] == 1 and filed[0][1] in (0, 2)
    assert filed[0][0] >= spoiled[0]["tick"]
    assert all(target == 1 for _, _, target in filed)
    assert not _filed(twin_rows)


@requires_sim
def test_oracle_seats_file_at_onset(tmp_path):
    with _pair(900) as (member, _twin):
        rows, _ = _run(tmp_path, member, "oracle", "heuristic-corr-oracle")
    filed = _filed(rows)
    assert filed and filed[0][2] == 1 and filed[0][1] in (0, 2)
    assert ONSET <= filed[0][0] <= ONSET + 60
