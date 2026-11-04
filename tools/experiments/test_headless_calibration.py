"""Reference calibration has a finite failure exit and cannot admit model runs."""

from copy import deepcopy
import json
import struct
import tomllib
from pathlib import Path

import msgpack

import pytest

from tools.experiments import run_headless_calibration as calibration
from tools.experiments.run_headless_calibration import SUITES, check_record, evaluate, flags, sha


@pytest.mark.parametrize(('original', 'candidate'), [
    ('corrm3_1x', 'corr_quarantine_power_dev'),
    ('corrm3null_1x', 'corr_quarantine_power_null_dev'),
])
def test_quarantine_power_candidate_changes_only_matched_power_drain(original, candidate):
    episodes = Path(__file__).resolve().parents[2] / 'episodes'
    with (episodes / f'{original}.toml').open('rb') as source:
        baseline = tomllib.load(source)
    with (episodes / f'{candidate}.toml').open('rb') as source:
        adjusted = tomllib.load(source)
    assert baseline['outpost']['power']['drain_rate'] == pytest.approx(.0123)
    assert adjusted['outpost']['power']['drain_rate'] == pytest.approx(.0105)
    baseline['outpost']['power']['drain_rate'] = adjusted['outpost']['power']['drain_rate']
    assert adjusted == baseline


def _rows(suite="joint_action", expert=1.0, naive=.7):
    spec = SUITES[suite]
    return [dict(config=config, controller=policy, k=k, seed=seed,
                 survival_fraction=expert if index == spec["expert"] else naive,
                 outcome="win" if index == spec["expert"] and expert == 1 else "loss")
            for index, (config, policy, k) in enumerate(spec["cells"])
            for seed in (101, 102, 103)]


def test_reference_pass_requires_practical_effect_hold_and_legal_completion():
    report = evaluate("joint_action", _rows(), [101, 102, 103])
    assert report["status"] == "reference_gate_passed"
    assert report["paired_interval_95"] is None
    assert report["model_confirmation_admitted"] is False


@pytest.mark.parametrize("expert,naive", [(1.0, .99), (.8, .5), (.95, .7), (.7, 1.0)])
def test_small_effect_failing_reference_or_missing_completion_gates_out(expert, naive):
    report = evaluate("joint_action", _rows(expert=expert, naive=naive), [101, 102, 103])
    assert report["status"] == "gated_out"
    assert report["model_confirmation_admitted"] is False


def test_missing_failed_duplicate_and_nonfinite_rows_are_incomplete_experiments():
    rows = _rows()
    original = deepcopy(rows)
    for damaged in (rows[:-1], rows + [rows[0]],
                    [{**rows[0], "error": "sim failed"}, *rows[1:]],
                    [{**rows[0], "survival_fraction": float("nan")}, *rows[1:]]):
        assert evaluate("joint_action", damaged, [101, 102, 103])["status"] == "incomplete"
    assert rows == original


def test_channel_reference_gate_is_not_a_certificate_for_the_whole_task():
    report = evaluate("communication", _rows("communication"), [101, 102, 103])
    assert report["status"] == "reference_gate_passed"
    assert report["model_confirmation_admitted"] is False
    assert "matched-control" in report["remaining"]


def test_scripted_roles_select_the_existing_public_and_privileged_policies_explicitly():
    assert flags("fauna:R") == ["--fauna-policy", "rally"]
    assert flags("corruption:D2") == ["--corruption-policy", "detector2"]
    assert flags("corruption:O") == ["--corruption-policy", "oracle"]


def _record(tmp_path, monkeypatch):
    root = tmp_path / "repo"
    (root / "episodes").mkdir(parents=True)
    configs = {cell[0] for cell in SUITES["joint_action"]["cells"]}
    for config in configs:
        (root / "episodes" / f"{config}.toml").write_text("max_ticks = 100\n[agents]\ncount = 1\n")
    monkeypatch.setattr(calibration, "ROOT", root)
    binary = root / "sim"
    binary.write_bytes(b"build identity")
    out = tmp_path / "record"
    out.mkdir()
    seeds = calibration.SEEDS
    rows = [dict(config=config, controller=policy, k=k, seed=seed, scope="per_agent", returncode=0,
                 survival_fraction=1.0 if index == 0 else .7, outcome="win" if index == 0 else "loss")
            for index, (config, policy, k) in enumerate(SUITES["joint_action"]["cells"])
            for seed in seeds]
    for index, row in enumerate(rows):
        row["artifact_directory"] = f"artifacts/{index}"
        directory = out / row["artifact_directory"]
        directory.mkdir(parents=True)
        row["survival_ticks"] = round(100 * row["survival_fraction"])
        row["command"] = calibration.cell_command((row["config"], row["controller"], row["k"]), row["seed"], directory)
        row["realized_mean_gap"] = None
        result = {key: row[key] for key in ("config", "seed", "outcome", "survival_ticks")}
        result.update(steps=1, synchronous=True, action_interval_ticks=row["k"],
                      action_interval_jitter_cv=.5, gate=dict(scope="per_agent",
                      nominal_interval_k=row["k"], nominal_jitter_cv=.5, jitter_seed=row["seed"]))
        (directory / "runner.log").write_text("RESULT_JSON: " + json.dumps(result) + "\n")
        action = dict(step=1, agent_id=0, tick=1, action_name="move_to", params={"agent_id": 0, "target_zone": 2},
                      config=row["config"], seed=row["seed"], synchronous=True,
                      action_interval_ticks=row["k"], action_interval_jitter_cv=.5)
        (directory / "actions.jsonl").write_text(json.dumps(action) + "\n")
        with (directory / "metrics.bin").open("wb") as stream:
            for tick in range(1, row["survival_ticks"] + 1):
                record = msgpack.packb(dict(tick=tick, per_agent=[dict(agent_id=0,
                    action_type="move" if tick % 4 < 2 else "noop")]))
                stream.write(struct.pack("<I", len(record)) + record)
        cadence, scientists = calibration.check_artifacts(directory, row, result)
        row.update(cadence=cadence, cadence_by_scientist=json.loads(json.dumps(scientists)))
    declaration = {**calibration.SETTINGS, "seeds": seeds, "suites": {"joint_action": SUITES["joint_action"]},
        "binary_sha256": sha(binary), "configs": {name: sha(root / "episodes" / f"{name}.toml")
            for name in configs}, "cells": sorted([[row[key] for key in ("config", "controller", "k", "seed")]
                                          for row in rows])}
    (out / "declaration.json").write_text(json.dumps(declaration))
    (out / "rows.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows))
    report = {"joint_action": evaluate("joint_action", rows, seeds)}
    (out / "report.json").write_text(json.dumps(report))
    return out, binary, root, rows


def test_recheck_rebuilds_gates_and_refuses_another_binary_or_changed_config(tmp_path, monkeypatch):
    out, binary, root, rows = _record(tmp_path, monkeypatch)
    assert check_record(out, binary)["joint_action"]["status"] == "reference_gate_passed"
    original = binary.read_bytes()
    binary.write_bytes(b"another build")
    with pytest.raises(ValueError, match="simulator differs"):
        check_record(out, binary)
    binary.write_bytes(original)
    (root / "episodes" / f"{rows[0]['config']}.toml").write_text("max_ticks = 90\n")
    with pytest.raises(ValueError, match="config changed"):
        check_record(out, binary)


def test_recheck_refuses_edited_outcomes_and_missing_actions(tmp_path, monkeypatch):
    out, binary, _root, rows = _record(tmp_path, monkeypatch)
    rows[0]["survival_fraction"] = .99
    (out / "rows.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows))
    with pytest.raises(ValueError, match="recorded controller"):
        check_record(out, binary)
    rows[0]["survival_fraction"] = 1.0
    (out / "rows.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows))
    (out / rows[0]["artifact_directory"] / "actions.jsonl").unlink()
    with pytest.raises(ValueError, match="missing calibration artifact"):
        check_record(out, binary)


@pytest.mark.parametrize("damage", ["actions", "metrics", "seeds", "configs", "command", "scope", "cadence"])
def test_recheck_rejects_broken_evidence_and_truncated_declarations(tmp_path, monkeypatch, damage):
    out, binary, _root, rows = _record(tmp_path, monkeypatch)
    declaration_path = out / "declaration.json"
    declaration = json.loads(declaration_path.read_text())
    if damage in ("actions", "metrics"):
        name = "actions.jsonl" if damage == "actions" else "metrics.bin"
        (out / rows[0]["artifact_directory"] / name).write_bytes(b"{}\n" if damage == "actions" else b"fixture")
    elif damage == "seeds":
        declaration["seeds"] = [101]
        declaration["cells"] = [cell for cell in declaration["cells"] if cell[-1] == 101]
    elif damage == "configs":
        declaration["configs"] = {}
    else:
        rows[0][damage] = {"command": ["wrong-controller"], "scope": "shared", "cadence": {"bad": -100}}[damage]
        (out / "rows.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows))
    declaration_path.write_text(json.dumps(declaration))
    with pytest.raises(ValueError):
        check_record(out, binary)


@pytest.mark.parametrize("damage", ["unsupported", "missing_params", "returncode", "missing_action", "missing_scientist"])
def test_recheck_rejects_unusable_dispatches_or_incomplete_tick_metrics(tmp_path, monkeypatch, damage):
    out, binary, _root, rows = _record(tmp_path, monkeypatch)
    directory = out / rows[0]["artifact_directory"]
    if damage in ("unsupported", "missing_params"):
        path = directory / "actions.jsonl"
        action = json.loads(path.read_text())
        if damage == "unsupported":
            action["action_name"] = "invented_action"
        else:
            action["params"] = {}
        path.write_text(json.dumps(action) + "\n")
    elif damage == "returncode":
        rows[0]["returncode"] = 1
        (out / "rows.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows))
    else:
        with (directory / "metrics.bin").open("wb") as stream:
            for tick in range(1, rows[0]["survival_ticks"] + 1):
                agents = [dict(agent_id=0)] if damage == "missing_action" else []
                record = msgpack.packb(dict(tick=tick, per_agent=agents))
                stream.write(struct.pack("<I", len(record)) + record)
    with pytest.raises(ValueError):
        check_record(out, binary)


def test_legitimate_noop_can_omit_action_parameters(tmp_path, monkeypatch):
    out, binary, _root, rows = _record(tmp_path, monkeypatch)
    path = out / rows[0]["artifact_directory"] / "actions.jsonl"
    action = json.loads(path.read_text())
    action["action_name"] = "noop"
    del action["params"]
    path.write_text(json.dumps(action) + "\n")
    assert check_record(out, binary)["joint_action"]["status"] == "reference_gate_passed"


def test_complete_post_score_metrics_tail_is_retained_but_not_scored(tmp_path, monkeypatch):
    out, binary, _root, rows = _record(tmp_path, monkeypatch)
    path = out / rows[0]["artifact_directory"] / "metrics.bin"
    original = path.read_bytes()
    with path.open("ab") as stream:
        for tick in range(rows[0]["survival_ticks"] + 1, rows[0]["survival_ticks"] + 4):
            frame = msgpack.packb(dict(tick=tick, per_agent=[dict(agent_id=0, action_type="gather")]))
            stream.write(struct.pack("<I", len(frame)) + frame)
    directory = path.parent
    result_path = directory / "runner.log"
    result = json.loads(result_path.read_text().removeprefix("RESULT_JSON: "))
    result["steps"] += 1
    result_path.write_text("RESULT_JSON: " + json.dumps(result) + "\n")
    action_path = directory / "actions.jsonl"
    action = json.loads(action_path.read_text())
    action.update(step=2, tick=rows[0]["survival_ticks"] + 2)
    with action_path.open("a") as stream:
        stream.write(json.dumps(action) + "\n")
    rows[0]["cadence"].update(post_score_dispatches=1, post_score_metric_ticks=3)
    (out / "rows.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows))
    assert check_record(out, binary)["joint_action"]["status"] == "reference_gate_passed"
    assert path.read_bytes().startswith(original)
    path.write_bytes(original[:-10])
    with pytest.raises(ValueError):
        check_record(out, binary)


def test_message_receipts_and_inboxes_are_separate_from_dispatch_steps(tmp_path, monkeypatch):
    out, binary, _root, rows = _record(tmp_path, monkeypatch)
    path = out / rows[0]["artifact_directory"] / "actions.jsonl"
    with path.open("a") as stream:
        for name, field in (("send_message", "message_receipts"), ("read_inbox", "inbox_rendered")):
            stream.write(json.dumps(dict(record_type="action", action_name=name, agent_id=0,
                                         tick=2, **{field: []})) + "\n")
    rows[0]["cadence"]["auxiliary_message_records"] = 2
    (out / "rows.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows))
    assert check_record(out, binary)["joint_action"]["status"] == "reference_gate_passed"
    with path.open("a") as stream:
        stream.write(json.dumps(dict(record_type="action", action_name="unknown", agent_id=0, tick=2)) + "\n")
    with pytest.raises(ValueError, match="unsupported auxiliary"):
        check_record(out, binary)


def test_analysis_repair_preserves_original_errors_and_never_changes_frozen_gates(tmp_path, monkeypatch):
    out, binary, _root, rows = _record(tmp_path, monkeypatch)
    rows[0]["error"] = "old checker rejected a valid record"
    (out / "rows.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows))
    initial = (out / "rows.jsonl").read_bytes()
    assert check_record(out, binary, rebuild=True)["joint_action"]["status"] == "reference_gate_passed"
    assert (out / "rows.initial.jsonl").read_bytes() == initial
    rebuilt = json.loads((out / "rows.jsonl").read_text().splitlines()[0])
    assert rebuilt["initial_validation_error"] == rows[0]["error"] and "error" not in rebuilt
    assert check_record(out, binary)["joint_action"]["model_confirmation_admitted"] is False
    with pytest.raises(ValueError, match="already preserved"):
        check_record(out, binary, rebuild=True)



def _resource_rows(on_expert=1.0, on_naive=.7, off_expert=1.0, off_naive=1.0):
    from tools.experiments import run_resource_reference as resource
    return [dict(config=config, controller=policy, k=k, seed=seed,
                 survival_fraction=(off_expert if policy==resource.EXPERT else off_naive) if config==resource.OFF
                     else (on_expert if policy==resource.EXPERT else on_naive),
                 outcome="win" if ((off_expert if policy==resource.EXPERT else off_naive) if config==resource.OFF
                     else (on_expert if policy==resource.EXPERT else on_naive)) == 1 else "loss")
            for config,policy,k,seed in resource.CELLS]


def test_resource_reference_requires_a_mechanic_specific_interaction():
    from tools.experiments import run_resource_reference as resource
    result = resource.evaluate(_resource_rows())
    assert result["status"] == "reference_screen_complete"
    assert all(c["status"] == "reference_gate_passed" for c in result["cards"].values())
    assert not result["model_confirmation_admitted"]
    # A general policy advantage in both worlds is not a mechanic benefit.
    result = resource.evaluate(_resource_rows(on_naive=.7, off_naive=.7))
    assert all(c["status"] == "gated_out" and c["interaction_mean"] == 0 for c in result["cards"].values())


@pytest.mark.parametrize("kwargs", [dict(on_naive=.96), dict(on_expert=.8, on_naive=.1),
                                    dict(on_expert=.95), dict(off_naive=.8)])
def test_resource_reference_small_effect_nonholding_or_noncompleting_policies_gate_out(kwargs):
    from tools.experiments import run_resource_reference as resource
    result = resource.evaluate(_resource_rows(**kwargs))
    assert all(c["status"] == "gated_out" and not c["model_confirmation_admitted"] for c in result["cards"].values())


def test_resource_reference_keeps_missing_and_invalid_cells_incomplete():
    from tools.experiments import run_resource_reference as resource
    rows = _resource_rows()
    for bad in (rows[:-1], rows+[rows[0]], [{**rows[0], "survival_fraction":float("nan")}, *rows[1:]],
                [{**rows[0], "error":"controller failed"}, *rows[1:]]):
        assert resource.evaluate(bad)["status"] == "incomplete"


def test_resource_twins_differ_only_in_the_declared_mechanic():
    import tomllib
    from tools.experiments import run_resource_reference as resource
    configs = {name:tomllib.loads((resource.ROOT/"episodes"/f"{name}.toml").read_text())
               for name in (resource.OFF,*resource.CARDS.values())}
    for card, field in (("resource_loss","disasters"),("thaw_front","thaw")):
        on, off = configs[resource.CARDS[card]], configs[resource.OFF]
        assert {k for k in on.keys()|off.keys() if on.get(k)!=off.get(k)} == {field}


def test_operating_range_separates_budget_scope_and_never_admits_models():
    from tools.experiments import run_timing_operating_range as timing
    rows = [dict(scope=scope, k=k, seed=seed, outcome="win", survival_fraction=1.0,
                 dispatch_cadence=dict(team=dict(realized_gap_median=k),
                     all_commands=dict(team=dict(gap_median=k, commands=10, noop_commands=2))))
            for scope, k, seed in timing.CELLS]
    result = timing.summarize(rows)
    assert result["status"] == "diagnostic_complete"
    assert result["model_confirmation_admitted"] is False
    assert result["model_calls"] == result["cost_usd"] == 0
    assert len(result["groups"]) == 16
    equal = [c for c in result["contrasts"] if c["kind"] == "same_nominal_team_opportunities"]
    assert equal and all(c["per_scientist_interval"] == 2*c["global_interval"] for c in equal)
    for broken in (rows[:-1], rows+[rows[0]], [{**rows[0], "survival_fraction": float("nan")}, *rows[1:]],
                   [{**rows[0], "error": "incomplete reference"}, *rows[1:]]):
        assert timing.summarize(broken)["status"] == "incomplete"


def test_global_reference_budget_is_explicit_and_original_record_cannot_change_scope(tmp_path, monkeypatch):
    command = calibration.cell_command(("econ_m133_b50_1x", "fauna:v1", 32), 201, tmp_path, scope="global")
    assert command[command.index("--action-interval-scope")+1] == "global"
    out, binary, _root, rows = _record(tmp_path, monkeypatch)
    rows[0]["scope"] = "global"
    (out/"rows.jsonl").write_text("".join(json.dumps(row)+"\n" for row in rows))
    with pytest.raises(ValueError, match="scope differs"):
        calibration.check_record(out, binary)



def test_operating_range_reports_budget_consuming_noops_separately(tmp_path):
    from tools.experiments.run_timing_operating_range import dispatches
    actions = [dict(action_name=name, agent_id=0, tick=tick) for name, tick in
               (("move_to", 1), ("noop", 2), ("gather", 11))]
    (tmp_path/"actions.jsonl").write_text("".join(json.dumps(a)+"\n" for a in actions))
    report = dispatches(tmp_path, dict(survival_ticks=20))
    assert report["team"]["dispatch_rows"] == 2
    assert report["team"]["realized_gap_median"] == 10
    assert report["all_commands"]["team"]["commands"] == 3
    assert report["all_commands"]["team"]["noop_commands"] == 1
    assert report["all_commands"]["team"]["gap_median"] == 5



def test_denser_resource_redesign_uses_fresh_seeds_and_unchanged_gates():
    from tools.experiments import run_resource_reference as resource
    initial = _resource_rows()
    dense = [{**r, "k":24, "seed":r["seed"]+100} for r in initial]
    assert set(resource.DESIGNS["initial"][1]).isdisjoint(resource.DESIGNS["denser"][1])
    assert resource.evaluate(initial, design="denser")["status"] == "incomplete"
    assert resource.evaluate(dense)["status"] == "incomplete"
    report = resource.evaluate(dense, design="denser")
    assert report["status"] == "reference_screen_complete"
    assert all(c["minimum_interaction"] == .05 and not c["model_confirmation_admitted"] for c in report["cards"].values())
