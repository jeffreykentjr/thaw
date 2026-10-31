"""Tests for running the level-matrix runner many times on one machine.

Covers the simulator selection flag, the default batch id, orphaned spend
reservations, the probe registration mode, and several runners sharing one
out-dir. Offline: no sim, no controllers, no provider. Run from the repo root:

    python -m pytest tools/experiments/test_runner_parallel.py -q
"""

from __future__ import annotations

import json
import os
import stat
from pathlib import Path

import pytest

from tools.experiments import run_level_matrix as rlm


def _args(tmp_path, *argv, **overrides):
    parser = rlm.build_arg_parser()
    args = parser.parse_args(["--out-dir", str(tmp_path / "out"), *argv])
    for key, value in overrides.items():
        setattr(args, key, value)
    return args


def _fake_binary(path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("#!/bin/sh\nexit 0\n")
    path.chmod(path.stat().st_mode | stat.S_IXUSR)
    return path


def _offline(monkeypatch, *, run_seed=None, run_cond=None):
    """Stub everything run() touches outside the out-dir."""
    monkeypatch.setattr(
        rlm, "require_clean_head", lambda **k: {"commit": "deadbeef"}
    )
    monkeypatch.setattr(rlm, "runtime_provenance", lambda sim, **k: {"simulator_path": str(sim)})
    monkeypatch.setattr(rlm, "preflight_aws", lambda profile: None)
    monkeypatch.setattr(rlm, "run_condition", run_cond or (lambda **k: None))
    monkeypatch.setattr(rlm, "run_condition_seed", run_seed or (lambda **k: None))
    monkeypatch.setattr(rlm, "sync_dir_to_s3", lambda *a, **k: True)


# --------------------------------------------------------------------------- #
# --sim-binary
# --------------------------------------------------------------------------- #
def test_build_profile_from_cargo_layout(tmp_path):
    assert rlm.simulator_build_profile(tmp_path / "target" / "debug" / "thaw-sim") == "debug"
    assert rlm.simulator_build_profile(tmp_path / "target" / "release" / "thaw-sim") == "release"
    assert rlm.simulator_build_profile(tmp_path / "bin" / "thaw-sim") == "unknown"


def test_model_only_latency_option_reaches_the_agent_command(tmp_path):
    args = _args(tmp_path, "--llm-sample-model-latency-only")
    cells = rlm.enumerate_cells(batch_id="latency-control", family="econ",
                                k_grid=[1], rt_rates=[8])
    cell = next(item for item in cells if item["stratum"] == "llm")
    paths = {"trace": tmp_path / "trace.jsonl", "log": tmp_path / "run.log"}
    command = rlm.command_for_args(cell, 1, paths, args)
    assert "--sample-model-latency-only" in command


def test_request_allowance_is_opt_in_and_records_a_replay_snapshot(tmp_path):
    cells = rlm.enumerate_cells(batch_id="latency-control", family="econ", k_grid=[1], rt_rates=[8])
    cell = next(item for item in cells if item["stratum"] == "llm")
    paths = {"trace": tmp_path / "trace.jsonl", "log": tmp_path / "run.log"}
    ordinary = rlm.command_for_args(cell, 1, paths, _args(tmp_path))
    assert "--request-allowance-usd" not in ordinary
    assert "--final-snapshot" not in ordinary
    guarded = rlm.command_for_args(cell, 1, paths, _args(tmp_path, "--llm-request-allowance-usd", "5"))
    assert guarded[guarded.index("--request-allowance-usd") + 1] == "5.0"
    assert guarded[guarded.index("--final-snapshot") + 1] == "on"


def test_guarded_unknown_usage_keeps_full_ledger_reservation(tmp_path, monkeypatch):
    ledger = tmp_path / "ledger.jsonl"
    args = _args(tmp_path, "--llm-request-allowance-usd", "5", "--max-attempts", "1",
                 "--spend-ledger", str(ledger), "--max-spend-usd", "100",
                 "--registration", "none", "--episode-cost-estimate-usd", "10")
    cell = next(c for c in rlm.enumerate_cells(batch_id="unknown-usage", family="econ", k_grid=[1], rt_rates=[8])
                if c["stratum"] == "llm")
    row = dict(condition_id=cell["condition_id"], seed=1, attempt=1, outcome="infrastructure_failure",
               infra_excluded=True, cost_usd=.2, survival_fraction=None, request_allowance_accounting_verified=False)
    calls = []
    monkeypatch.setattr(rlm, "execute_attempt", lambda **kw: calls.append(kw) or row)
    monkeypatch.setattr(rlm, "check_projection", lambda *a: None)
    out = tmp_path / "out"
    out.mkdir()
    summary = out / "summary.jsonl"
    for _ in range(2):
        rlm.run_condition_seed(cell=cell, seed=1, out_dir=out, summary_path=summary, simulator=tmp_path / "sim", args=args)
    assert len(calls) == 1
    rows = rlm.read_ledger_rows(ledger)
    assert rlm.ledger_committed_spend_usd(rows) == 10
    assert rows[-1]["status"] == "orphaned"
    with pytest.raises(rlm.LedgerConflict, match="deliberate usage reconciliation"):
        rlm.recover_orphaned_attempt(condition_dir=out, summary_path=summary, cell=cell,
            seed=1, attempt=1, args=args, ledger_path=ledger, key="unknown-key")


def test_sim_binary_flag_exports_env(tmp_path, monkeypatch):
    monkeypatch.delenv("THAW_SIM_BINARY", raising=False)
    binary = _fake_binary(tmp_path / "target" / "release" / "thaw-sim")
    args = _args(tmp_path, "--sim-binary", str(binary))
    assert rlm.apply_sim_binary_flag(args) == "flag"
    assert os.environ["THAW_SIM_BINARY"] == str(binary.resolve())
    assert rlm.resolve_simulator() == binary.resolve()


def test_sim_binary_source_env_and_auto(tmp_path, monkeypatch):
    monkeypatch.delenv("THAW_SIM_BINARY", raising=False)
    assert rlm.apply_sim_binary_flag(_args(tmp_path)) == "auto"
    monkeypatch.setenv("THAW_SIM_BINARY", "/x/thaw-sim")
    assert rlm.apply_sim_binary_flag(_args(tmp_path)) == "env"


def test_paid_run_on_debug_binary_warns_and_records(tmp_path, monkeypatch, capsys):
    monkeypatch.delenv("THAW_SIM_BINARY", raising=False)
    _offline(monkeypatch)
    binary = _fake_binary(tmp_path / "target" / "debug" / "thaw-sim")
    args = _args(
        tmp_path, "--sim-binary", str(binary), "--family", "econ",
        "--conditions", "luna_E133B50_paused", "--seeds", "1",
        "--registration", "none", "--episode-cost-estimate-usd", "1.0",
        "--max-spend-usd", "5",
    )
    assert rlm.run(args) == 0
    err = capsys.readouterr().err
    assert "DEBUG thaw-sim" in err
    manifest = json.loads((tmp_path / "out" / "manifest.json").read_text())
    assert manifest["simulator_selection"] == {
        "path": str(binary.resolve()), "profile": "debug", "source": "flag",
    }


def test_scripted_run_on_debug_binary_is_quiet(tmp_path, monkeypatch, capsys):
    monkeypatch.delenv("THAW_SIM_BINARY", raising=False)
    _offline(monkeypatch)
    binary = _fake_binary(tmp_path / "target" / "debug" / "thaw-sim")
    args = _args(
        tmp_path, "--sim-binary", str(binary), "--conditions", "heuristic_L0_k1",
        "--seeds", "1",
    )
    assert rlm.run(args) == 0
    assert "DEBUG thaw-sim" not in capsys.readouterr().err


def test_cli_rejects_missing_sim_binary(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "sys.argv",
        ["run_level_matrix.py", "--out-dir", str(tmp_path), "--sim-binary",
         str(tmp_path / "nope")],
    )
    with pytest.raises(SystemExit):
        rlm.main()


# --------------------------------------------------------------------------- #
# --registration none
# --------------------------------------------------------------------------- #
PAID_PROBE = (
    "--family", "econ", "--conditions", "luna_E133B50_paused", "--seeds", "1",
    "--max-spend-usd", "5",
)


def test_registration_defaults_to_paper(tmp_path):
    args = _args(tmp_path)
    assert args.registration == "paper"
    assert rlm.is_paper_registration(args)


def test_probe_skips_prereg_and_records_it(tmp_path, monkeypatch):
    monkeypatch.delenv("THAW_SIM_BINARY", raising=False)
    _offline(monkeypatch)

    def no_prereg(*a, **k):
        raise AssertionError("prereg_check must not run under registration none")

    monkeypatch.setattr(rlm, "prereg_check", no_prereg)
    binary = _fake_binary(tmp_path / "target" / "release" / "thaw-sim")
    args = _args(
        tmp_path, *PAID_PROBE, "--sim-binary", str(binary),
        "--registration", "none", "--episode-cost-estimate-usd", "1.0",
    )
    assert rlm.run(args) == 0
    manifest = json.loads((tmp_path / "out" / "manifest.json").read_text())
    assert manifest["registration"] == "none"
    assert manifest["prereg_check"] == "skipped"
    assert manifest["prereg"] is None
    assert manifest["prereg_divergences"] == []


def test_paper_registration_still_refuses_divergence(tmp_path, monkeypatch, capsys):
    monkeypatch.delenv("THAW_SIM_BINARY", raising=False)
    _offline(monkeypatch)
    monkeypatch.setattr(rlm, "prereg_check", lambda *a, **k: ["args.family: x"])
    args = _args(tmp_path, *PAID_PROBE, "--episode-cost-estimate-usd", "1.0")
    assert rlm.run(args) == 2
    assert "--registration none" in capsys.readouterr().err


def test_probe_without_any_cost_basis_is_refused(tmp_path, monkeypatch, capsys):
    _offline(monkeypatch)
    args = _args(tmp_path, *PAID_PROBE, "--registration", "none")
    assert rlm.run(args) == 2
    err = capsys.readouterr().err
    assert "no measured per-episode cost" in err
    assert "luna_E133B50_paused" in err


def _summary(path: Path, rows) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r) + "\n" for r in rows))
    return path


def test_probe_cost_floor_from_reference_ledger_and_out_dir(tmp_path):
    reference = _summary(tmp_path / "ref" / "summary.jsonl", [
        {"condition_id": "luna_E133B50_paused", "cost_usd": 0.4},
        {"condition_id": "luna_E133B50_paused", "cost_usd": 0.9},
        {"condition_id": "heuristic_L0_k1", "cost_usd": 0.0},
    ])
    _summary(tmp_path / "out" / "summary.jsonl", [
        {"condition_id": "terra_E133B50_paused", "cost_usd": 3.0},
    ])
    ledger = _summary(tmp_path / "ledger.jsonl", [
        {"key": "b:luna_E133B50_replay_f1:seed=1:attempt=1", "status": "settled",
         "actual_usd": 7.5},
        {"key": "b:luna_E133B50_replay_f1:seed=2:attempt=1", "status": "reserved",
         "reserved_usd": 99.0},
    ])
    args = _args(
        tmp_path, "--registration", "none", "--cost-reference", str(reference.parent),
        "--spend-ledger", str(ledger),
    )
    assert rlm.measured_episode_cost_estimates(args) == {
        "luna_E133B50_paused": 0.9,
        "terra_E133B50_paused": 3.0,
        "luna_E133B50_replay_f1": 7.5,
    }
    cell = {"condition_id": "luna_E133B50_paused", "stratum": "llm"}
    assert rlm.episode_cost_floor(args, "luna_E133B50_paused", cell) == pytest.approx(0.9)
    # An unmeasured condition falls back to the scalar flag.
    args.episode_cost_estimate_usd = 1.25
    other = {"condition_id": "luna_L0_paused", "stratum": "llm"}
    assert rlm.episode_cost_floor(args, "luna_L0_paused", other) == pytest.approx(1.25)


def test_probe_with_reference_launches_without_scalar(tmp_path, monkeypatch):
    monkeypatch.delenv("THAW_SIM_BINARY", raising=False)
    _offline(monkeypatch)
    binary = _fake_binary(tmp_path / "target" / "release" / "thaw-sim")
    reference = _summary(tmp_path / "ref" / "summary.jsonl", [
        {"condition_id": "luna_E133B50_paused", "cost_usd": 0.9},
    ])
    args = _args(
        tmp_path, *PAID_PROBE, "--sim-binary", str(binary),
        "--registration", "none", "--cost-reference", str(reference),
    )
    assert rlm.run(args) == 0
    manifest = json.loads((tmp_path / "out" / "manifest.json").read_text())
    assert manifest["cost_references"] == [str(reference.resolve())]


# --------------------------------------------------------------------------- #
# Default batch id
# --------------------------------------------------------------------------- #
def test_generated_batch_id_is_out_dir_plus_timestamp(tmp_path):
    from datetime import datetime, timezone

    now = datetime(2026, 9, 23, 12, 0, 5, tzinfo=timezone.utc)
    assert rlm.generated_batch_id(tmp_path / "my probe:x", now) == "my-probe-x-20260923T120005Z"


def test_batch_id_persists_and_is_reused(tmp_path):
    args = _args(tmp_path)
    first = rlm.resolve_batch_id(args, persist=True)
    assert first.startswith("out-")
    assert (tmp_path / "out" / "batch_id").read_text().strip() == first
    # A resume or a parallel runner on the same out-dir adopts it.
    assert rlm.resolve_batch_id(_args(tmp_path), persist=False) == first
    # Passing the same id explicitly is fine; a different one is refused.
    assert rlm.resolve_batch_id(_args(tmp_path, "--batch-id", first), persist=True) == first
    with pytest.raises(ValueError, match="already recorded"):
        rlm.resolve_batch_id(_args(tmp_path, "--batch-id", "other"), persist=False)


def test_batch_id_read_from_legacy_manifest(tmp_path):
    out = tmp_path / "out"
    out.mkdir()
    (out / "manifest.json").write_text(json.dumps({"batch_id": "phase1-level-matrix-v1"}))
    assert rlm.resolve_batch_id(_args(tmp_path), persist=False) == "phase1-level-matrix-v1"


def test_batch_id_rejects_colon(tmp_path):
    with pytest.raises(ValueError, match="':'"):
        rlm.resolve_batch_id(_args(tmp_path, "--batch-id", "a:b"), persist=False)


def test_plan_only_does_not_create_out_dir(tmp_path, capsys):
    args = _args(tmp_path, "--plan-only", "--conditions", "heuristic_L0_k1")
    assert rlm.run(args) == 0
    assert not (tmp_path / "out").exists()
    assert "batch_id: out-" in capsys.readouterr().out


# --------------------------------------------------------------------------- #
# Orphaned reservations
# --------------------------------------------------------------------------- #
def _llm_cell(batch="b"):
    return {
        "batch_id": batch, "condition_id": "terra_L1_paused", "controller": "terra",
        "stratum": "llm", "level": "L1", "family": "6x", "config": "level1_6x",
        "max_ticks": 3000, "cadence_arm": "paused",
        "cadence_nominal": {"mode": "paused"}, "model": "openai.gpt-5.6-terra",
    }


def _dead_pid() -> int:
    import subprocess
    import sys

    proc = subprocess.Popen([sys.executable, "-c", "pass"])
    proc.wait()
    return proc.pid


def _reserve_as(ledger: Path, key: str, owner: dict | None, amount=2.0):
    row = {"key": key, "status": "reserved", "reserved_usd": amount, "timestamp": "t"}
    if owner is not None:
        row["owner"] = owner
    with ledger.open("a") as handle:
        handle.write(json.dumps(row) + "\n")


def _win_row(cell, seed, attempt, cost_tokens=0):
    return rlm.build_summary_row(
        cell=cell, seed=seed, attempt=attempt,
        result={"outcome": "win", "survival_ticks": 3000}, parse_error=None,
        returncode=0, timed_out=False, interrupted=False, wall_seconds=1.0,
        tokens_prompt=cost_tokens, tokens_completion=0, served_model=None,
    )


def _seed_args(tmp_path, ledger, **overrides):
    args = _args(
        tmp_path, "--spend-ledger", str(ledger), "--max-spend-usd", "100",
        "--episode-cost-estimate-usd", "1.0", **overrides,
    )
    return args


def test_reservation_records_owner(tmp_path):
    ledger = tmp_path / "ledger.jsonl"
    rlm.reserve_aggregate_spend(ledger, key="b:c:seed=1:attempt=1", estimate=1.0, cap=None)
    row = rlm.load_jsonl(ledger)[0]
    assert row["owner"]["pid"] == os.getpid()
    assert rlm.reservation_owner_state(row) == "alive"
    row["owner"]["pid"] = _dead_pid()
    assert rlm.reservation_owner_state(row) == "dead"
    assert rlm.reservation_owner_state({"key": "k"}) == "unknown"
    row["owner"]["host"] = "elsewhere"
    assert rlm.reservation_owner_state(row) == "unknown"


def test_dead_runner_reservation_is_recovered_then_relaunched(tmp_path, monkeypatch):
    cell = _llm_cell()
    out = tmp_path / "out"
    condition_dir = out / cell["condition_id"]
    ledger = tmp_path / "ledger.jsonl"
    key = rlm.spend_ledger_key(cell, 1, 1)
    _reserve_as(ledger, key, {"pid": _dead_pid(), "host": rlm.socket.gethostname()})
    # The killed attempt left a partial trace with a torn last line.
    paths = rlm.output_paths(condition_dir, cell, 1, 1)
    paths["trace"].parent.mkdir(parents=True)
    paths["trace"].write_text(
        json.dumps({"tokens_prompt": 400_000, "tokens_completion": 0}) + "\n{\"tok"
    )
    summary = out / "summary.jsonl"
    summary.parent.mkdir(parents=True, exist_ok=True)
    summary.touch()
    launched = []

    def fake_execute(*, condition_dir, cell, seed, attempt, simulator, args):
        launched.append(attempt)
        return _win_row(cell, seed, attempt)

    monkeypatch.setattr(rlm, "execute_attempt", fake_execute)
    args = _seed_args(tmp_path, ledger)
    rlm.run_condition_seed(
        cell=cell, seed=1, out_dir=out, summary_path=summary,
        simulator=Path("/nonexistent"), args=args,
    )
    assert launched == [2]
    rows = rlm.load_jsonl(summary)
    assert [(r["attempt"], r["outcome"]) for r in rows] == [
        (1, "infrastructure_failure"), (2, "win"),
    ]
    assert rows[0]["cost_usd"] > 0
    state = rlm._ledger_state(rlm.load_jsonl(ledger))
    assert state[key]["status"] == "settled"
    assert state[key]["recovered_orphan"] is True
    assert state[key]["actual_usd"] == pytest.approx(rows[0]["cost_usd"])
    assert state[rlm.spend_ledger_key(cell, 1, 2)]["status"] == "settled"


def test_live_runner_reservation_is_a_conflict(tmp_path, monkeypatch):
    cell = _llm_cell()
    ledger = tmp_path / "ledger.jsonl"
    _reserve_as(ledger, rlm.spend_ledger_key(cell, 1, 1),
                {"pid": os.getpid(), "host": rlm.socket.gethostname()})
    out = tmp_path / "out"
    out.mkdir()
    (out / "summary.jsonl").touch()
    monkeypatch.setattr(rlm, "execute_attempt", lambda **k: pytest.fail("launched"))
    with pytest.raises(rlm.LedgerConflict, match="live runner"):
        rlm.run_condition_seed(
            cell=cell, seed=1, out_dir=out, summary_path=out / "summary.jsonl",
            simulator=Path("/nonexistent"), args=_seed_args(tmp_path, ledger),
        )


def test_unknown_owner_conflict_names_the_release_command(tmp_path, monkeypatch):
    cell = _llm_cell()
    ledger = tmp_path / "ledger.jsonl"
    key = rlm.spend_ledger_key(cell, 1, 1)
    _reserve_as(ledger, key, None)
    out = tmp_path / "out"
    out.mkdir()
    (out / "summary.jsonl").touch()
    monkeypatch.setattr(rlm, "execute_attempt", lambda **k: _win_row(cell, 1, k["attempt"]))
    args = _seed_args(tmp_path, ledger)
    with pytest.raises(rlm.LedgerConflict, match="spend_ledger.py"):
        rlm.run_condition_seed(
            cell=cell, seed=1, out_dir=out, summary_path=out / "summary.jsonl",
            simulator=Path("/nonexistent"), args=args,
        )
    # After the operator releases it, the runner recovers and relaunches.
    from tools.experiments import spend_ledger

    assert spend_ledger.main([str(ledger), "release", key]) == 0
    rlm.run_condition_seed(
        cell=cell, seed=1, out_dir=out, summary_path=out / "summary.jsonl",
        simulator=Path("/nonexistent"), args=args,
    )
    assert [r["attempt"] for r in rlm.load_jsonl(out / "summary.jsonl")] == [1, 2]


def test_live_orphan_child_blocks_recovery(tmp_path, monkeypatch):
    cell = _llm_cell()
    out = tmp_path / "out"
    ledger = tmp_path / "ledger.jsonl"
    _reserve_as(ledger, rlm.spend_ledger_key(cell, 1, 1),
                {"pid": _dead_pid(), "host": rlm.socket.gethostname()})
    paths = rlm.output_paths(out / cell["condition_id"], cell, 1, 1)
    pid_path = rlm.child_pid_path(paths["metrics"])
    pid_path.parent.mkdir(parents=True)
    pid_path.write_text(f"{os.getpid()}\n")  # stands in for a live controller
    (out / "summary.jsonl").touch()
    monkeypatch.setattr(rlm, "execute_attempt", lambda **k: pytest.fail("launched"))
    with pytest.raises(rlm.LedgerConflict, match="still running"):
        rlm.run_condition_seed(
            cell=cell, seed=1, out_dir=out, summary_path=out / "summary.jsonl",
            simulator=Path("/nonexistent"), args=_seed_args(tmp_path, ledger),
        )


def test_key_settled_by_another_run_is_a_conflict(tmp_path, monkeypatch):
    cell = _llm_cell()
    ledger = tmp_path / "ledger.jsonl"
    key = rlm.spend_ledger_key(cell, 1, 1)
    _reserve_as(ledger, key, None)
    rlm.settle_aggregate_spend(ledger, key=key, actual=0.5)
    out = tmp_path / "out"
    out.mkdir()
    (out / "summary.jsonl").touch()
    monkeypatch.setattr(rlm, "execute_attempt", lambda **k: pytest.fail("launched"))
    with pytest.raises(rlm.LedgerConflict, match="same batch"):
        rlm.run_condition_seed(
            cell=cell, seed=1, out_dir=out, summary_path=out / "summary.jsonl",
            simulator=Path("/nonexistent"), args=_seed_args(tmp_path, ledger),
        )


def test_row_written_but_not_settled_is_settled_on_resume(tmp_path, monkeypatch):
    cell = _llm_cell()
    ledger = tmp_path / "ledger.jsonl"
    key = rlm.spend_ledger_key(cell, 1, 1)
    _reserve_as(ledger, key, {"pid": _dead_pid(), "host": rlm.socket.gethostname()}, amount=9.0)
    out = tmp_path / "out"
    out.mkdir()
    row = _win_row(cell, 1, 1, cost_tokens=100_000)
    (out / "summary.jsonl").write_text(json.dumps(row) + "\n")
    monkeypatch.setattr(rlm, "execute_attempt", lambda **k: pytest.fail("launched"))
    rlm.run_condition_seed(
        cell=cell, seed=1, out_dir=out, summary_path=out / "summary.jsonl",
        simulator=Path("/nonexistent"), args=_seed_args(tmp_path, ledger),
    )
    state = rlm._ledger_state(rlm.load_jsonl(ledger))
    assert state[key]["status"] == "settled"
    assert state[key]["actual_usd"] == pytest.approx(row["cost_usd"])


def test_spend_ledger_open_and_release_dead(tmp_path, capsys):
    from tools.experiments import spend_ledger

    ledger = tmp_path / "ledger.jsonl"
    host = rlm.socket.gethostname()
    _reserve_as(ledger, "b:x:seed=1:attempt=1", {"pid": _dead_pid(), "host": host})
    _reserve_as(ledger, "b:x:seed=2:attempt=1", {"pid": os.getpid(), "host": host})
    assert spend_ledger.main([str(ledger), "open"]) == 0
    out = capsys.readouterr().out
    assert "(dead)" in out and "(alive)" in out and "2 open" in out
    assert spend_ledger.main([str(ledger), "release", "--dead"]) == 0
    state = rlm._ledger_state(rlm.load_jsonl(ledger))
    assert state["b:x:seed=1:attempt=1"]["status"] == "orphaned"
    assert state["b:x:seed=2:attempt=1"]["status"] == "reserved"
    # Orphaned reservations still count against the cap.
    assert rlm.ledger_committed_spend_usd(rlm.load_jsonl(ledger)) == pytest.approx(4.0)
    # A live owner is never released.
    assert spend_ledger.main([str(ledger), "release", "b:x:seed=2:attempt=1"]) == 1


def test_run_returns_2_on_ledger_conflict(tmp_path, monkeypatch, capsys):
    monkeypatch.delenv("THAW_SIM_BINARY", raising=False)

    def conflict(**kwargs):
        raise rlm.LedgerConflict("SPEND LEDGER: test conflict")

    _offline(monkeypatch, run_seed=conflict)
    binary = _fake_binary(tmp_path / "target" / "release" / "thaw-sim")
    args = _args(
        tmp_path, *PAID_PROBE, "--sim-binary", str(binary),
        "--registration", "none", "--episode-cost-estimate-usd", "1.0",
    )
    assert rlm.run(args) == 2
    assert "test conflict" in capsys.readouterr().err
    status = json.loads((tmp_path / "out" / "run_status.json").read_text())
    assert status["completed"] is False and status["cap_hit"] is False


# --------------------------------------------------------------------------- #
# Several runners on one out-dir
# --------------------------------------------------------------------------- #
def _manifest(conditions, created, **extra):
    manifest = {
        "batch_id": "b", "created": created, "conditions": conditions,
        "levels": {"L0": "level0_1x"}, "runner_command": ["x", created],
        "git": {"commit": "c1"}, "runtime": {"simulator_sha256": "s1"},
    }
    manifest.update(extra)
    return manifest


def test_manifest_merges_conditions_across_invocations(tmp_path, capsys):
    out = tmp_path / "out"
    out.mkdir()
    rlm.write_invocation_manifest(out, _manifest(["a", "b"], "t1"))
    rlm.write_invocation_manifest(
        out, _manifest(["c"], "t2", levels={"L1": "level1_1x"})
    )
    merged = json.loads((out / "manifest.json").read_text())
    assert merged["conditions"] == ["a", "b", "c"]
    assert merged["levels"] == {"L0": "level0_1x", "L1": "level1_1x"}
    assert [inv["conditions"] for inv in merged["invocations"]] == [["a", "b"], ["c"]]
    assert [inv["manifest"] for inv in merged["invocations"]] == [
        "manifests/t1.json", "manifests/t2.json",
    ]
    assert "invocations_differ" not in merged
    assert sorted(p.name for p in (out / "manifests").iterdir()) == ["t1.json", "t2.json"]
    assert "WARNING" not in capsys.readouterr().err


def test_manifest_flags_differing_invocations(tmp_path, capsys):
    out = tmp_path / "out"
    out.mkdir()
    rlm.write_invocation_manifest(out, _manifest(["a"], "t1"))
    rlm.write_invocation_manifest(
        out, _manifest(["b"], "t2", runtime={"simulator_sha256": "s2"})
    )
    merged = json.loads((out / "manifest.json").read_text())
    assert merged["invocations_differ"] == ["runtime.simulator_sha256"]
    assert "differ in runtime.simulator_sha256" in capsys.readouterr().err


def test_manifest_merge_keeps_legacy_manifest_as_first_invocation(tmp_path):
    out = tmp_path / "out"
    out.mkdir()
    (out / "manifest.json").write_text(json.dumps(_manifest(["a"], "t0")))
    rlm.write_invocation_manifest(out, _manifest(["b"], "t1"))
    merged = json.loads((out / "manifest.json").read_text())
    assert [inv["created"] for inv in merged["invocations"]] == ["t0", "t1"]
    assert merged["conditions"] == ["a", "b"]


def test_parallel_manifest_writes_lose_nothing(tmp_path):
    import concurrent.futures

    out = tmp_path / "out"
    out.mkdir()
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        list(pool.map(
            lambda i: rlm.write_invocation_manifest(out, _manifest([f"c{i}"], "same")),
            range(16),
        ))
    merged = json.loads((out / "manifest.json").read_text())
    assert sorted(merged["conditions"]) == sorted(f"c{i}" for i in range(16))
    assert len(merged["invocations"]) == 16
    assert len(list((out / "manifests").iterdir())) == 16


def test_same_condition_in_two_runners_is_a_runner_conflict(tmp_path):
    condition_dir = tmp_path / "out" / "heuristic_L0_k1"
    condition_dir.mkdir(parents=True)
    with rlm.condition_lock(condition_dir):
        with pytest.raises(rlm.RunnerConflict, match="own --conditions"):
            with rlm.condition_lock(condition_dir):
                pass


def test_run_status_keeps_latest_ending_per_condition(tmp_path):
    out = tmp_path
    summary = out / "summary.jsonl"
    summary.touch()
    rlm.write_run_status(out, summary, True, conditions=["a"])
    rlm.write_run_status(out, summary, False, conditions=["b"])
    status = json.loads((out / "run_status.json").read_text())
    # b completing does not hide that a stopped at the cap.
    assert status["cap_hit"] is True and status["completed"] is False
    rlm.write_run_status(out, summary, False, conditions=["a"])
    status = json.loads((out / "run_status.json").read_text())
    assert status["cap_hit"] is False and status["completed"] is True
    assert set(status["conditions"]) == {"a", "b"}


def test_two_runs_on_one_out_dir_share_batch_and_manifest(tmp_path, monkeypatch):
    monkeypatch.delenv("THAW_SIM_BINARY", raising=False)
    _offline(monkeypatch)
    binary = _fake_binary(tmp_path / "target" / "release" / "thaw-sim")
    for condition in ("heuristic_L0_k1", "heuristic_L0_k8"):
        args = _args(
            tmp_path, "--sim-binary", str(binary), "--conditions", condition,
            "--seeds", "1",
        )
        assert rlm.run(args) == 0
    out = tmp_path / "out"
    merged = json.loads((out / "manifest.json").read_text())
    assert merged["conditions"] == ["heuristic_L0_k1", "heuristic_L0_k8"]
    assert merged["batch_id"] == (out / "batch_id").read_text().strip()
    assert len(merged["invocations"]) == 2


@pytest.mark.parametrize("architecture,seats", [("centralized", 1), ("per-agent", 2)])
@pytest.mark.parametrize("historical_cost", [.01, 100])
def test_guarded_floor_cannot_shrink_below_team_allowances(tmp_path, monkeypatch, architecture, seats, historical_cost):
    args = _args(tmp_path, *PAID_PROBE, "--registration", "none", "--llm-request-allowance-usd", "15")
    cid = "luna_E133B50_paused"
    monkeypatch.setattr(rlm, "registered_episode_cost_estimates", lambda _: {cid: historical_cost})
    cell = dict(condition_id=cid, stratum="llm", architecture=architecture, agent_count=2)
    assert rlm.episode_cost_floor(args, cid, cell) == max(historical_cost, 15 * seats)
