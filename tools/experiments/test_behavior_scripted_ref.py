"""Offline tests for the scripted reference driver (no sim, no controllers).

Run from the repo root:

    python -m pytest tools/experiments/test_behavior_scripted_ref.py -q
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from tools.experiments import behavior_scripted_ref as bsr
from tools.experiments import run_level_matrix as rlm

ALL_LEVELS = list(bsr.CELL_PLAN)
FULL_GRID = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16,
             20, 24, 28, 32, 40, 48, 64)
DP_GRID = (1, 2, 4, 6, 8, 10, 12, 13, 16, 20, 24, 28, 32, 40, 48, 64)


def flag_value(command: list[str], flag: str) -> str:
    return command[command.index(flag) + 1]


@pytest.fixture
def fake_sim(tmp_path: Path) -> Path:
    binary = tmp_path / "thaw-sim-fake"
    binary.write_text("#!/bin/sh\nexit 0\n")
    binary.chmod(0o755)
    return binary


def test_default_plan_matches_cell_plan():
    cells = bsr.plan_cells("b", ALL_LEVELS)
    expected = 0
    for _config, _family, heur, dp, cw in bsr.CELL_PLAN.values():
        expected += len(heur) + len(dp) + len(cw)
    assert len(cells) == expected
    by_level = {}
    for cell in cells:
        by_level.setdefault((cell["level"], cell["controller"]), []).append(
            cell["interval_k"]
        )
    assert by_level[("LATSTRESS", "heuristic")] == [1, 4, 7, 8, 13, 22, 24, 32]
    assert by_level[("LATSTRESS", "dp_replay")] == [1]
    assert ("LATSTRESS", "heuristic_cw") not in by_level
    assert ("FLOODR3", "dp_replay") not in by_level
    assert ("L0", "dp_replay") not in by_level
    assert all(cell["jitter_cv"] == 0.0 for cell in cells)
    for cell in cells:
        assert flag_value(bsr.build_command(cell, 1), "--action-interval-jitter-cv") == "0.0"


def test_build_command_default_shape_unchanged():
    cell = bsr.plan_cells("b", ["LATSTRESS"])[0]
    command = bsr.build_command(cell, 2)
    assert command[:2] == [str(rlm.PYTHON), str(rlm.HEURISTIC_AGENT)]
    assert command[2:] == [
        "--config", "latstress_1x", "--synchronous", "--no-realtime",
        "--seed", "2", "--action-interval-ticks", "1",
        "--action-interval-jitter-cv", "0.0", "--action-interval-scope", "global",
        "--max-steps", str(rlm.SCRIPTED_MAX_STEPS),
    ]


def test_jitter_cv_reaches_every_controller_command():
    cells = bsr.plan_cells("b", ["THAW"], jitter_cv=0.5)
    assert {c["controller"] for c in cells} == {"heuristic", "dp_replay", "heuristic_cw"}
    for cell in cells:
        command = bsr.build_command(cell, 1)
        assert flag_value(command, "--action-interval-jitter-cv") == "0.5"
        assert cell["cadence_nominal"] == {"interval_k": cell["interval_k"], "jitter_cv": 0.5}


def test_k_grid_applies_to_both_heuristic_variants_on_every_level():
    cells = bsr.plan_cells("b", ALL_LEVELS, k_grid=FULL_GRID)
    for level in ALL_LEVELS:
        for controller in ("heuristic", "heuristic_cw"):
            ks = [c["interval_k"] for c in cells
                  if c["level"] == level and c["controller"] == controller]
            assert ks == list(FULL_GRID), (level, controller)
    # dp_replay keeps its CELL_PLAN grid when --dp-k-grid is absent.
    dp = [(c["level"], c["interval_k"]) for c in cells if c["controller"] == "dp_replay"]
    assert dp == [(level, 1) for level in ALL_LEVELS
                  if bsr.CELL_PLAN[level][3] == (1,)]


def test_dp_k_grid_report_mode_above_one_and_schedule_wiring():
    cells = bsr.plan_cells("b", ALL_LEVELS, dp_k_grid=DP_GRID,
                           controllers=("dp_replay",))
    assert all(c["controller"] == "dp_replay" for c in cells)
    levels_with_dp = sorted({c["level"] for c in cells})
    # flood_r3bypass_1x has no planned schedule; level0_1x has one.
    assert "FLOODR3" not in levels_with_dp
    assert "L0" in levels_with_dp
    assert len(cells) == len(DP_GRID) * (len(ALL_LEVELS) - 1)
    for cell in cells:
        command = bsr.build_command(cell, 1)
        assert command[1] == str(rlm.DP_REPLAY_AGENT)
        policy = flag_value(command, "--divergence-policy")
        assert policy == ("gate" if cell["interval_k"] == 1 else "report")
        assert flag_value(command, "--action-interval-ticks") == str(cell["interval_k"])
        assert Path(flag_value(command, "--schedule")).is_file()
        assert flag_value(command, "--overrun-tolerance-ticks") == "0"


def test_controllers_subset_and_order():
    cells = bsr.plan_cells("b", ["E133B50"], controllers=("heuristic_cw", "heuristic"))
    assert {c["controller"] for c in cells} == {"heuristic", "heuristic_cw"}
    # Plan order follows CONTROLLERS regardless of the subset's order.
    order = [c["controller"] for c in cells]
    assert order == sorted(order, key=bsr.CONTROLLERS.index)


def test_parse_int_grid():
    assert bsr.parse_int_grid(None) is None
    assert bsr.parse_int_grid("") is None
    assert bsr.parse_int_grid("1, 2,2,64") == (1, 2, 64)
    with pytest.raises(ValueError):
        bsr.parse_int_grid("0,1")


def test_cli_dry_run_fixed_cadence_sweep(fake_sim: Path, tmp_path: Path, capsys):
    rc = bsr.main([
        "--out-dir", str(tmp_path / "out"), "--sim-binary", str(fake_sim),
        "--batch-id", "t", "--jitter-cv", "0", "--seeds", "1",
        "--controllers", "heuristic,heuristic_cw,dp_replay",
        "--k-grid", ",".join(str(k) for k in FULL_GRID),
        "--dp-k-grid", ",".join(str(k) for k in DP_GRID),
        "--workers", "12", "--dry-run",
    ])
    assert rc == 0
    out = capsys.readouterr().out
    lines = [line for line in out.splitlines() if " seed=" in line]
    assert len(lines) == len(FULL_GRID) * 7 * 2 + len(DP_GRID) * 6
    assert "cells=418 episodes planned=418" in out
    assert "FLOODR3 (flood_r3bypass_1x) has no planned schedule" in out
    assert all("--action-interval-jitter-cv 0.0" in line for line in lines)
    report = [line for line in lines if "--divergence-policy report" in line]
    gate = [line for line in lines if "--divergence-policy gate" in line]
    assert len(gate) == 6 and len(report) == (len(DP_GRID) - 1) * 6
    # A dry run writes no manifest and no summary.
    assert not (tmp_path / "out" / "manifest.json").exists()
    assert not (tmp_path / "out" / "summary.jsonl").exists()


def test_cli_dry_run_jittered_ten_seeds(fake_sim: Path, tmp_path: Path, capsys):
    rc = bsr.main([
        "--out-dir", str(tmp_path / "out"), "--sim-binary", str(fake_sim),
        "--jitter-cv", "0.5", "--seeds", "1,2,3,4,5,6,7,8,9,10",
        "--controllers", "heuristic,heuristic_cw",
        "--k-grid", ",".join(str(k) for k in FULL_GRID), "--dry-run",
    ])
    assert rc == 0
    out = capsys.readouterr().out
    lines = [line for line in out.splitlines() if " seed=" in line]
    assert len(lines) == len(FULL_GRID) * 7 * 2 * 10
    assert sum(" seed=10 " in line for line in lines) == len(FULL_GRID) * 7 * 2
    assert not any("dp_replay" in line for line in lines)
    assert all("--action-interval-jitter-cv 0.5" in line for line in lines)
    assert sum("--commit-window" in line for line in lines) == len(lines) // 2


def test_cli_seed_ranges_and_bad_inputs(fake_sim: Path, tmp_path: Path, capsys):
    rc = bsr.main([
        "--out-dir", str(tmp_path / "out"), "--sim-binary", str(fake_sim),
        "--levels", "LATSHORT", "--seeds", "1-10", "--controllers", "heuristic",
        "--dry-run",
    ])
    assert rc == 0
    out = capsys.readouterr().out
    assert sum(" seed=" in line for line in out.splitlines()) == 6 * 10
    for bad in (["--controllers", "terra"], ["--k-grid", "0"],
                ["--jitter-cv", "-1"], ["--levels", "NOPE"]):
        with pytest.raises(SystemExit):
            bsr.main(["--out-dir", str(tmp_path / "out"),
                      "--sim-binary", str(fake_sim), "--dry-run", *bad])


def test_manifest_records_provenance_and_grids(fake_sim: Path, tmp_path: Path,
                                               monkeypatch, capsys):
    """Run the driver with the controller subprocess mocked and check the
    manifest fields the ledger gate reads."""
    def fake_run_controller(cmd, simulator, run_id, timeout, metrics_path=None):
        result = {"outcome": "win", "survival_ticks": 3500, "gate": {
            "realized_mean_gap": 4.0, "realized_cv": 0.0,
            "realized_dispatch_count": 10, "gap_unit": "sim_ticks",
            "mode": "synchronous"}}
        return "RESULT_JSON: " + json.dumps(result) + "\n", 0, False, 0.01

    monkeypatch.setattr(rlm, "run_controller", fake_run_controller)
    monkeypatch.setattr(bsr, "summarize_episode", lambda trace, metrics: {})
    monkeypatch.setattr(bsr, "metrics_hash_nowall", lambda path, up_to_tick=None: (None, 0, 0))
    out_dir = tmp_path / "out"
    rc = bsr.main([
        "--out-dir", str(out_dir), "--sim-binary", str(fake_sim),
        "--batch-id", "tb", "--levels", "LATSHORT", "--jitter-cv", "0.5",
        "--seeds", "1,2", "--controllers", "heuristic,dp_replay",
        "--k-grid", "2,4", "--dp-k-grid", "1,4", "--workers", "2",
    ])
    assert rc == 0
    manifest = json.loads((out_dir / "manifest.json").read_text())
    assert manifest["simulator_sha256"] == rlm.sha256_file(fake_sim)
    assert manifest["jitter_cv"] == 0.5
    assert manifest["k_grid"] == [2, 4]
    assert manifest["dp_k_grid"] == [1, 4]
    assert manifest["controllers"] == ["heuristic", "dp_replay"]
    assert manifest["seeds"] == [1, 2]
    assert len(manifest["git"]["commit"]) == 40
    level = manifest["levels"]["LATSHORT"]
    assert level["heuristic_k"] == [2, 4]
    assert level["dp_replay_k"] == [1, 4]
    assert level["heuristic_cw_k"] == []
    assert level["schedule"] == "episodes/schedules/schedule_latshort_1x_exhaustive.json"
    assert set(manifest["command_template"]) == {"heuristic", "dp_replay"}
    assert "--action-interval-jitter-cv 0.5" in manifest["command_template"]["heuristic"]
    assert manifest["episode_count"] == 8
    assert "finished_utc" in manifest and "started_utc" in manifest
    rows = [json.loads(line) for line in (out_dir / "summary.jsonl").read_text().splitlines()]
    assert len(rows) == 8
    assert all(row["cadence_nominal"]["jitter_cv"] == 0.5 for row in rows)
    assert all(row["realized_mean_gap"] == 4.0 for row in rows)
    assert {row["condition_id"] for row in rows} == {
        "heuristic_LATSHORT_k2", "heuristic_LATSHORT_k4",
        "dp_replay_LATSHORT_k1", "dp_replay_LATSHORT_k4",
    }
    assert os.access(fake_sim, os.X_OK)
