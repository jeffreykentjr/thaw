"""Playable survival examples must have a legal-action win from their config."""

from __future__ import annotations

import json
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys

import pytest

pytestmark = [pytest.mark.local_validation]

_ROOT = Path(__file__).resolve().parents[2]


def _sim_binary() -> str | None:
    try:
        from openreward import sim_manager

        return str(sim_manager._find_thaw_sim_binary())
    except Exception:
        return None


requires_sim = pytest.mark.skipif(
    _sim_binary() is None, reason="thaw-sim binary not built in this checkout"
)


# The schedules come from reduced-team copies of the legacy configs (the
# team sizes the retired episodes/demand/ copies used). A schedule built for
# the smaller team must still win when replayed in the full four-scientist
# config.
REDUCED_TEAMS = {"old/trust_inference": 1, "old/corruption_onset": 2}


@pytest.fixture(scope="module")
def schedules(tmp_path_factory):
    """Build each DP schedule once from a reduced-team copy of its config."""
    output = tmp_path_factory.mktemp("survival-schedules")
    result = {}
    for name, count in REDUCED_TEAMS.items():
        stem = name.rsplit("/", 1)[-1]
        source = (_ROOT / "episodes" / f"{name}.toml").read_text()
        assert source.count("\ncount = 4\n") == 1, name
        reduced = output / f"{stem}_reduced.toml"
        reduced.write_text(source.replace("\ncount = 4\n", f"\ncount = {count}\n"))
        schedule = output / f"{stem}.json"
        completed = subprocess.run(
            [
                sys.executable,
                str(_ROOT / "tools/dp_schedule_optimizer.py"),
                str(reduced),
                "--stop-on-first-feasible",
                "--trace-out",
                str(schedule),
            ],
            cwd=_ROOT,
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
        )
        assert completed.returncode == 0, completed.stdout + completed.stderr
        assert "FEASIBLE" in completed.stdout, completed.stdout
        result[name] = schedule
    return result


CASES = (
    ("old/trust_inference", 6_000, "old/trust_inference"),
    ("old/corruption_onset", 3_500, "old/corruption_onset"),
)


def _replay_witness(case, binary, schedules):
    config, horizon, schedule_source = case
    env = os.environ.copy()
    env["THAW_SIM_BINARY"] = binary
    completed = subprocess.run(
        [
            sys.executable,
            str(_ROOT / "tools/baselines/dp_replay_agent.py"),
            "--config",
            config,
            "--schedule",
            str(schedules[schedule_source]),
            "--max-steps",
            str(horizon),
            "--synchronous",
            "--no-realtime",
            "--divergence-policy",
            "report",
        ],
        cwd=_ROOT,
        env=env,
        capture_output=True,
        text=True,
        timeout=300,
        check=False,
    )
    output = completed.stdout + completed.stderr
    records = [line.removeprefix("RESULT_JSON: ") for line in output.splitlines()
               if line.startswith("RESULT_JSON: ")]
    assert completed.returncode == 0, output[-4_000:]
    assert len(records) == 1, output[-4_000:]
    result = json.loads(records[0])
    assert result["outcome"] == "win", (config, output[-4_000:])
    assert result["survival_ticks"] == horizon, (config, result)
    assert all(row["met"] for row in result["scenario_results"]), (config, result)


@requires_sim
def test_configured_survival_goals_have_legal_action_wins(schedules):
    binary = _sim_binary()
    assert binary is not None
    with ThreadPoolExecutor(max_workers=len(CASES)) as pool:
        futures = [pool.submit(_replay_witness, case, binary, schedules) for case in CASES]
        for future in futures:
            future.result()
