"""DP-model verification of the authoritative 1x schedules.

The legacy compressed first-feasible schedules intentionally remain byte-for-
byte historical artifacts. They predate fixed action-visibility accounting and
do not verify under the corrected model; their hashes are locked separately.

Runs the optimizer CLI in --verify-only mode (no DP search; seconds).
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]

PRIMARY_PAIRS = tuple(
    (
        ROOT / "episodes" / f"{name}.toml",
        ROOT / "episodes" / "schedules" / f"schedule_{name}_exhaustive.json",
    )
    for name in (
        "level0_1x",
        "level1_1x",
        "spec_1x",
        "nonstat_1x",
        "scale4_1x",
    )
)

VERIFIED_MIN_RE = re.compile(r"verified_min=([0-9.]+)")


def assert_schedule_verifies_feasible(config_path, schedule_path):
    assert config_path.is_file(), config_path
    assert schedule_path.is_file(), schedule_path
    result = subprocess.run(
        [
            sys.executable,
            str(ROOT / "tools" / "dp_schedule_optimizer.py"),
            str(config_path),
            "--verify-only",
            str(schedule_path),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=300,
    )
    assert result.returncode == 0, result.stderr[-2000:]
    assert "INFEASIBLE" not in result.stdout, result.stdout[-2000:]
    assert "FEASIBLE" in result.stdout, result.stdout[-2000:]
    match = VERIFIED_MIN_RE.search(result.stdout)
    assert match, result.stdout[-2000:]
    assert float(match.group(1)) > 0.0, result.stdout[-2000:]


@pytest.mark.parametrize(
    "config_path,schedule_path", PRIMARY_PAIRS, ids=[p[0].stem for p in PRIMARY_PAIRS]
)
def test_primary_schedule_is_exhaustive_optimum(config_path, schedule_path):
    payload = json.loads(schedule_path.read_text())
    assert payload["solver_mode"] == "exhaustive_max_min"
    assert payload["objective"] == "maximize_minimum_subsystem_buffer"
    assert payload["optimality_status"] in {"search_complete", "ceiling_reached"}
    assert payload["verified_min"] >= 10.0
    assert_schedule_verifies_feasible(config_path, schedule_path)
