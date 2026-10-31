"""A failed source cell must prevent every later hosted launch."""
import json

import pytest

from tools.experiments import clock_source_probe as probe
from tools.experiments import run_level_matrix as matrix


def test_each_command_resolves_one_frozen_cell(tmp_path):
    binary = tmp_path / "sim"
    binary.write_text("#!/bin/sh\nexit 0\n")
    binary.chmod(0o755)
    for cell in probe.cells():
        command = probe.matrix_command(cell, tmp_path / cell["condition"], binary, "mantle")
        parser = matrix.build_arg_parser()
        args = parser.parse_args(command[2:])
        matrix.check_args(parser, args)
        assert args.conditions == cell["condition"]
        assert args.llm_request_allowance_usd == 5
        assert args.max_attempts == args.llm_workers == 1
        assert args.llm_max_steps == 4000
        assert args.llm_context_budget == 120000
        assert args.max_spend_usd == float(probe.CEILING_USD)
        assert args.llm_conversation_mode == "stateless"
        assert args.llm_reasoning_replay == "by_id"


@pytest.mark.parametrize("failure", ["runner", "accounting", "interrupt"])
def test_first_failure_prevents_next_launch_and_keeps_record(tmp_path, failure):
    binary = tmp_path / "sim"
    binary.write_bytes(b"free fixture")
    calls = []
    def run(command, log, env):
        calls.append(command)
        log.write_text("attempt retained")
        if failure == "runner":
            raise ValueError("child failed")
        if failure == "interrupt":
            raise KeyboardInterrupt()
    def reject(*args):
        raise ValueError("source accounting failed")
    out = tmp_path / "probe"
    with pytest.raises(KeyboardInterrupt if failure == "interrupt" else ValueError):
        probe.execute(out, binary, "fake", run=run, validate=reject)
    assert len(calls) == 1
    report = json.loads((out / "report.json").read_text())
    assert report["status"] == "stopped"
    assert len(report["cells"]) == 1
    assert report["cells"][0]["status"] == "failed"
    assert not report["model_confirmation_admitted"]
    with pytest.raises(FileExistsError):
        probe.execute(out, binary, "fake", run=run, validate=reject)
    assert len(calls) == 1


def test_hosted_execution_needs_existing_approval_record_before_any_launch(tmp_path):
    with pytest.raises(ValueError, match="recorded owner approval"):
        probe.execute(tmp_path / "out", tmp_path / "sim", "mantle")
    assert not (tmp_path / "out").exists()


def test_approval_is_preserved_in_batch_before_first_child(tmp_path):
    approval = tmp_path / "approval.md"
    approval.write_text("Free fixture only. This is not real owner authorization.")
    binary = tmp_path / "sim"
    binary.write_bytes(b"fixture")
    out = tmp_path / "out"
    def run(*args):
        assert approval.read_text() in (out / "README.md").read_text()
    result = probe.execute(out, binary, "mantle", approval_record=approval,
                           run=run, validate=lambda *args: dict(source_only=True))
    assert result["status"] == "passed"


def test_default_only_prints_plans(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(probe, "execute", lambda *a, **k: pytest.fail("default launched a provider"))
    assert probe.main(["--out-dir", str(tmp_path), "--sim-binary", str(tmp_path / "sim"),
                       "--provider", "mantle"]) == 0
    plan = json.loads(capsys.readouterr().out)
    assert len(plan["commands"]) == 4
    assert all(command[-1] == "--plan-only" for command in plan["commands"])


def test_saved_clock_pass_does_not_override_discontinuous_carry_or_false_totals():
    from copy import deepcopy
    rows = [dict(agent_id=0, clock_billed=True, latency_advanced_ticks=1,
                 clock_input=dict(rate_hz=8, carry_before=0, carry_after=.25)),
            dict(agent_id=1, clock_billed=True, latency_advanced_ticks=1,
                 clock_input=dict(rate_hz=8, carry_before=.25, carry_after=.5))]
    result = dict(latency_replay_total_ticks=2, clock_diagnostics=dict(charges_match=True,
        precise_inputs_match=True, reported_ticks_by_agent={"-1": 2}, recorded_ticks_by_agent={"-1": 2}))
    probe.validate_clock_schedule(rows, result, "centralized")
    damaged = deepcopy(rows)
    damaged[1]["clock_input"]["carry_before"] = 0
    with pytest.raises(ValueError, match="carry"):
        probe.validate_clock_schedule(damaged, result, "centralized")
    damaged = deepcopy(result)
    damaged["latency_replay_total_ticks"] = 1
    with pytest.raises(ValueError, match="totals"):
        probe.validate_clock_schedule(rows, damaged, "centralized")
