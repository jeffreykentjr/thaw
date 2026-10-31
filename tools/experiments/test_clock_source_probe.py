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
@pytest.mark.parametrize("profile", [probe.LEGACY,probe.SOL_COVERAGE])
def test_first_failure_prevents_next_launch_and_keeps_record(tmp_path, failure, profile):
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
        probe.execute(out, binary, "fake", run=run, validate=reject, plan=profile)
    assert len(calls) == 1
    report = json.loads((out / "report.json").read_text())
    assert report["status"] == "stopped"
    assert len(report["cells"]) == 1
    assert report["cells"][0]["status"] == "failed"
    assert not report["model_confirmation_admitted"]
    with pytest.raises(FileExistsError):
        probe.execute(out, binary, "fake", run=run, validate=reject, plan=profile)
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


def test_sol_follow_up_plans_only_unlaunched_cells_within_existing_grant(tmp_path, monkeypatch, capsys):
    binary = tmp_path/"sim"
    binary.write_text("#!/bin/sh\nexit 0\n")
    binary.chmod(0o755)
    monkeypatch.setattr(probe,"execute",lambda *a,**k:pytest.fail("dry run launched provider"))
    probe.main(["--out-dir",str(tmp_path),"--sim-binary",str(tmp_path/"sim"),
                "--provider","mantle","--profile","sol-coverage"])
    commands = json.loads(capsys.readouterr().out)["commands"]
    assert len(commands) == 2
    holds = 0
    for command in commands:
        parser = matrix.build_arg_parser(); args = parser.parse_args(command[2:])
        matrix.check_args(parser,args)
        assert args.llm_controllers == ("solm",)
        assert args.seeds == "8004"
        assert args.max_attempts == 1
        assert args.llm_request_allowance_usd == 15
        assert args.llm_settle_request_usage and args.llm_capture_sdk_requests
        assert args.max_spend_usd == float(probe.CONTEXT_REPAIR.ceiling_usd)
        holds += 15*(2 if args.llm_architectures == ("per-agent",) else 1)
    assert holds == 45 < 96.1606366865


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


def test_context_profile_binds_the_plan_and_applies_cost_multiplier_once(tmp_path):
    from dataclasses import asdict
    binary = tmp_path / "sim"
    binary.write_bytes(b"free fixture")
    for cell in probe.cells():
        command = probe.matrix_command(cell, tmp_path, binary, "mantle", probe.CONTEXT)
        args = matrix.build_arg_parser().parse_args(command[2:])
        assert args.episode_cost_estimate_usd == 15
        assert args.llm_request_allowance_usd == 15
        assert args.max_spend_usd == 120.994841685
        assert args.seeds == "8002"
        assert args.llm_settle_request_usage and args.llm_capture_sdk_requests
        # Existing cheap sources in the shared ledger must not replace the
        # full conversation-sized reservation needed for unknown usage.
        args._measured_costs = {cell["condition"]: .01}
        actual_cell = dict(cell, stratum="llm", config="econ_m133_b50_1x")
        assert matrix.episode_cost_floor(args, cell["condition"], actual_cell) == (
            15 if cell["architecture"] == "centralized" else 30)
    path = tmp_path / "source_plan.json"
    path.write_text(json.dumps(asdict(probe.CONTEXT)))
    assert probe.load_source_plan(tmp_path) == probe.CONTEXT
    broken = asdict(probe.CONTEXT)
    broken["allowance_usd"] = 100
    path.write_text(json.dumps(broken))
    with pytest.raises(ValueError, match="declared profile"):
        probe.load_source_plan(tmp_path)


def _receipts(encrypted=False):
    from copy import deepcopy
    from types import SimpleNamespace
    from tools.baselines.llm_providers import MantleProvider
    calls = []
    def respond(**kwargs):
        calls.append(deepcopy(kwargs))
        output = ([dict(id=f"reasoning-{len(calls)}", type="reasoning", summary=[], content=[],
                        encrypted_content=f"opaque-{len(calls)}")] if encrypted else [])
        return SimpleNamespace(id=f"response-{len(calls)}", model="openai.gpt-6-sol",
            status="completed", output_text="summary", output=output, incomplete_details=None,
            usage=SimpleNamespace(input_tokens=20, output_tokens=10))
    client = SimpleNamespace(responses=SimpleNamespace(create=respond))
    p = MantleProvider(model="openai.gpt-6-sol", profile="unused", client_factory=lambda: client,
        conversation_mode="stateless", reasoning_replay="by_id", cache_mode="off",
        context_budget_tokens=9000, max_output_tokens=100, request_allowance_usd=1,
        settle_request_usage=True, capture_sdk_requests=True)
    first = p.complete([dict(role="user", content="start")], [])
    normal = p.complete([dict(role="user", content="another")], []) if encrypted else None
    p._compact_next = True
    second = p.complete([dict(role="user", content="next")], [])
    rows = []
    receipts = [(first.request_meta, "", "observe")]
    if normal is not None:
        receipts.append((normal.request_meta, "", "observe"))
    receipts += [(second.request_meta, "summary_", "compaction"), (second.request_meta, "", "observe")]
    for meta, prefix, action in receipts:
        row = {key: meta[prefix+key] for key in ("sdk_request", "sdk_response", "sdk_request_issued",
                                                "sdk_request_timing", "request_allowance")}
        row.update(model_response=True, agent_id=0, provider_response_id=row["sdk_response"]["id"],
            tokens_prompt=20, tokens_completion=10, tokens_cached=0, tokens_cache_write=0,
            reasoning_tokens=0, action_name=action, clock_input=dict(measured_ms=1000))
        if action == "compaction":
            row["compaction_wall_ns"] = meta["compaction_wall_ns"]
            row["clock_input"]["measured_ms"] = meta["compaction_wall_ns"] / 1e6
        rows.append(row)
    return rows, {"-1": p.request_allowance.snapshot()}


def test_captured_receipts_independently_reconstruct_summary_and_normal_holds():
    rows, allowances = _receipts()
    probe.validate_sdk_receipts(rows, allowances, "openai.gpt-6-sol", "centralized", 1)


@pytest.mark.parametrize("damage", ["body", "usage", "response_id", "summary_ns", "refund", "remaining_hold"])
def test_receipt_corruption_rejects_a_saved_accounting_pass(damage):
    rows, allowances = _receipts()
    if damage == "body": rows[0]["sdk_request"]["input"][0]["content"] += "changed"
    elif damage == "usage": rows[0]["sdk_response"]["usage"]["input_tokens"] += 1
    elif damage == "response_id": rows[1]["provider_response_id"] = rows[2]["provider_response_id"]
    elif damage == "summary_ns": rows[1]["compaction_wall_ns"] += 1
    elif damage == "refund": rows[0]["request_allowance"]["settled_request_cost_usd"] = 0
    else: allowances["-1"]["outstanding_reserved_upper_usd"] = .5
    with pytest.raises(ValueError):
        probe.validate_sdk_receipts(rows, allowances, "openai.gpt-6-sol", "centralized", 1)


@pytest.mark.parametrize("damage", [None, "missing", "duplicate", "later_response"])
def test_exhausted_receipt_requires_one_unissued_candidate_and_no_later_call(damage):
    from copy import deepcopy
    rows, allowances = _receipts()
    allowances["-1"]["halted"] = probe.EXHAUSTED
    refusal = dict(agent_id=0, model_response=False, request_allowance_error=probe.EXHAUSTED,
        sdk_request_issued=False, sdk_request=dict(model="openai.gpt-6-sol", max_output_tokens=100,
            input=[dict(role="user", content="x" * 500000)]))
    if damage != "missing": rows.append(refusal)
    if damage == "duplicate": rows.append(deepcopy(refusal))
    elif damage == "later_response": rows.append(deepcopy(rows[0]))
    if damage is None:
        probe.validate_sdk_receipts(rows, allowances, "openai.gpt-6-sol", "centralized", 1)
    else:
        with pytest.raises(ValueError):
            probe.validate_sdk_receipts(rows, allowances, "openai.gpt-6-sol", "centralized", 1)



def test_receipts_bind_encrypted_fields_to_verified_outputs_even_at_same_length():
    rows, allowances = _receipts(encrypted=True)
    probe.validate_sdk_receipts(rows, allowances, "openai.gpt-6-sol", "centralized", 1)
    item = next(x for x in rows[1]["sdk_request"]["input"] if x.get("type") == "reasoning")
    item["encrypted_content"] = "altered1"
    assert len(item["encrypted_content"]) == len("opaque-1")
    with pytest.raises(ValueError, match="encrypted reasoning differs"):
        probe.validate_sdk_receipts(rows, allowances, "openai.gpt-6-sol", "centralized", 1)
