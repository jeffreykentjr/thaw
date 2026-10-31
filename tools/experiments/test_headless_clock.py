"""The free check must run the real simulator and verify every replay."""

import pytest
import json
import hashlib
import copy
from pathlib import Path
from dataclasses import asdict

from openreward import sim_manager
from tools.experiments.check_headless_clock import check
from tools.experiments import run_observed_latency_reference as observed


def test_both_architectures_and_clock_arms_replay_exactly(tmp_path):
    try:
        binary = sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip("build a matching simulator first")
    from pathlib import Path
    report = check(tmp_path / "clock", Path(binary), steps=8, latency_ms=20)
    assert len(report["cases"]) == 4
    assert {(row["architecture"], row["clock"]) for row in report["cases"]} == {
        (architecture, clock) for architecture in ("centralized", "per-agent")
        for clock in ("measured", "sampled")}
    assert report["cost_usd"] == 0
    assert all(row["diagnostics"]["precise_inputs_match"] for row in report["cases"])
    with pytest.raises(FileExistsError):
        check(tmp_path / "clock", Path(binary), steps=8, latency_ms=20)


def test_observed_reference_plans_no_paid_requests(tmp_path):
    planned = observed.planned_cells()
    assert len(planned) == 72
    for cell in planned:
        command = observed.command(cell,tmp_path,tmp_path/"pool.json")
        assert command[command.index("--provider")+1] == "fake"
        assert cell["sampler_seed"] != cell["seed"]
        assert cell["sampler_seed"] != 8003


@pytest.mark.parametrize("change", [{"model_response":False},{"model_response":1},
    {"provider":"fake"},{"sdk_request_issued":False},{"clock_billed":False}])
def test_source_window_cannot_skip_hosted_response_receipts(change):
    row=dict(model_response=True,clock_billed=True,provider="mantle",sdk_request_issued=True)
    with pytest.raises(ValueError,match="successful hosted response"):
        observed.source_responses([{**row,**change}])


@pytest.mark.parametrize("change", [{"survival_ticks":1},{"outcome":"win"},{"censored":False}])
def test_source_prefix_cannot_be_relabelled_as_a_different_result(change):
    result=dict(outcome="seat_model_budget_exhausted",survival_ticks=8504)
    summary=dict(**result,censored=True)
    with pytest.raises(ValueError,match="prefix tick differs"):
        observed.source_outcome({**summary,**change},result)


def test_source_action_cap_keeps_existing_runner_normalization():
    result=dict(outcome="max_steps_reached",survival_ticks=93)
    summary=dict(outcome="action_budget_exhausted",survival_ticks=93,censored=True)
    assert observed.source_outcome(summary,result)["censored"] is True


def test_observed_reference_rejects_source_labels_without_raw_hosted_evidence(tmp_path):
    from tools.experiments import clock_source_probe as probe
    source=tmp_path/"source";source.mkdir()
    binary=tmp_path/"sim";binary.write_bytes(b"fixture binary")
    (source/"source_plan.json").write_text(json.dumps(asdict(probe.SOL_COVERAGE)))
    entries=[]
    for cell in probe.source_cells(probe.SOL_COVERAGE):
        directory=source/cell["condition"];directory.mkdir()
        pool=dict(model=cell["model"],source_architecture=cell["architecture"],seeds=[8004],source_run_git_sha="0"*40)
        path=directory/"latency_pool.json";path.write_text(json.dumps(pool))
        (directory/"manifest.json").write_text(json.dumps(dict(git=dict(commit="0"*40),
            runtime=dict(simulator_sha256=observed.sha(binary)),llm_instrument=dict(provider="fake"))))
        entries.append(dict(condition=cell["condition"],status="passed",
                            readout=dict(pool_sha256=observed.sha(path))))
    (source/"report.json").write_text(json.dumps(dict(provider="mantle",status="passed",cells=entries,
        model_confirmation_admitted=False,simulator_sha256=observed.sha(binary))))
    with pytest.raises(ValueError,match="source"):
        observed.prepare_sources([source],tmp_path/"output",binary)


@pytest.mark.parametrize("architecture", ["centralized","per-agent"])
def test_observed_reference_records_draws_and_replays_active_commands(tmp_path, monkeypatch, architecture):
    try:
        binary = Path(sim_manager._find_thaw_sim_binary())
    except FileNotFoundError:
        pytest.skip("build a matching simulator first")
    cell = next(c for c in observed.planned_cells() if c["architecture"] == architecture)
    sources = tmp_path/"sources";sources.mkdir()
    pool = dict(kind="injected_latency_draws",model=cell["model"],source_architecture=architecture,
                n=2,values_ms=[500.,1250.],values_sha256=hashlib.sha256(
                    json.dumps([500.,1250.],separators=(",",":")).encode()).hexdigest())
    (sources/(cell["condition"]+".json")).write_text(json.dumps(pool))
    monkeypatch.setattr(observed,"MAX_STEPS",12)
    row = observed.run_cell(cell,tmp_path,binary)
    assert "error" not in row, row
    assert row["replay_passed"] and row["censored"]
    assert row["billed_windows"] >= 12
    assert row["cadence"]["team"]["commands"] >= 2
    directory=tmp_path/row["artifact_directory"]
    records = [json.loads(l) for l in (directory/"trace.jsonl").read_text().splitlines()]
    for key,value in (("context_budget_tokens",999),("dispatch_mode","blocking")):
        changed = copy.deepcopy(records);changed[0][key]=value
        with pytest.raises(ValueError):
            observed.validate_draws(changed,cell,pool)
    saved = json.loads((directory/"replay.json").read_text())
    for changed in ({**saved,"passed":False},{**saved,"references":["metrics"]}):
        with pytest.raises(ValueError):
            observed.validate_replay(changed,row)
    for changed in ({**row,"survival_ticks":18000},{**row,"censored":False,"outcome":"loss"}):
        with pytest.raises(ValueError):
            observed.validate_replay(saved,changed)
    log=directory/"runner.log";original=log.read_text()
    for field,value in (("survival_ticks",18000),("outcome","loss"),("final_snapshot",None),
                        ("architecture","wrong")):
        lines=[]
        for line in original.splitlines():
            if line.startswith("RESULT_JSON: "):
                result=json.loads(line.removeprefix("RESULT_JSON: "));result[field]=value
                line="RESULT_JSON: "+json.dumps(result)
            lines.append(line)
        log.write_text("\n".join(lines)+"\n")
        try:
            with pytest.raises(ValueError):
                observed.inspect_cell(directory,cell,sources/(cell["condition"]+".json"))
        finally:
            log.write_text(original)
    billed=next(r for r in records if r.get("clock_billed") is True)
    billed["clock_input"]["applied_ms"] += .001
    with pytest.raises(ValueError):
        observed.validate_draws(records,cell,pool)
