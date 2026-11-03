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


def _holding_rows():
    from tools.experiments import run_observation_holding as holding
    return [dict(**c,model_calls=0,cost_usd=0,tokens_are_synthetic=True,replay_passed=True,
                 censored=False,outcome='win' if c['policy']=='surface-feedback' else 'loss',
                 survival_fraction=1. if c['policy']=='surface-feedback' else .7)
            for c in holding.planned_cells()]


def test_observation_holding_freezes_matched_fresh_seeds_and_never_admits_models():
    from tools.experiments import run_observation_holding as holding
    cells=holding.planned_cells()
    assert len(cells)==120 and {c['architecture'] for c in cells}=={'per-agent'}
    assert {c['seed'] for c in cells}==set(range(701,731))
    assert {c['sampler_seed'] for c in cells}==set(range(2701,2731))
    for cell in cells:
        command=observed.command(cell,Path('/unused'),Path('/unused/pool.json'))
        assert command[command.index('--provider')+1]=='fake'
        assert command[command.index('--fake-policy')+1]==cell['policy']
        assert command[command.index('--max-steps')+1]=='20000'
    report=holding.summarize(_holding_rows())
    assert report['all_reference_gates_passed']
    assert report['model_confirmation_admitted'] is False
    assert all(g['paired_interval_95'] is None for g in report['groups'])
    redesign=holding.planned_cells('easier')
    assert len(redesign)==120 and {c['config'] for c in redesign}=={'level0_1x'}
    assert {c['seed'] for c in redesign}.isdisjoint(c['seed'] for c in cells)


@pytest.mark.parametrize('field,value',[('config','level0_1x'),('rate',16),('sampler_seed',1),
    ('max_steps',1),('model_calls',True),('cost_usd',1),('replay_passed',False),('survival_fraction',float('nan'))])
def test_observation_holding_rejects_mismatched_or_unverified_cells(field,value):
    from tools.experiments import run_observation_holding as holding
    rows=_holding_rows();rows[0][field]=value
    with pytest.raises(ValueError):holding.summarize(rows)


def test_observation_holding_retains_failures_and_gates_small_effect_or_censoring():
    from tools.experiments import run_observation_holding as holding
    rows=_holding_rows()
    for corrupted in (rows[:-1],rows+[rows[0]]):
        with pytest.raises(ValueError):holding.summarize(corrupted)
    rows[0]['error']='tool failure'
    incomplete=holding.summarize(rows)
    assert incomplete['status']=='incomplete' and incomplete['groups']==[]
    rows=_holding_rows()
    for row in rows:
        if row['policy']=='surface-rotation':row['survival_fraction']=.99
    assert not holding.summarize(rows)['all_reference_gates_passed']
    rows=_holding_rows();rows[0].update(censored=True,outcome='action_budget_exhausted',survival_fraction=.9)
    report=holding.summarize(rows)
    assert not report['all_reference_gates_passed'] and report['model_confirmation_admitted'] is False


def test_observation_holding_rehearsal_cannot_pass_a_reference_gate():
    from tools.experiments import run_observation_holding as holding
    rows=[dict(**c,model_calls=0,cost_usd=0,tokens_are_synthetic=True,replay_passed=True,
               censored=True,outcome='max_steps_reached',survival_fraction=.01)
          for c in holding.planned_cells(rehearsal=True)]
    report=holding.summarize(rows,rehearsal=True)
    assert report['status']=='rehearsal_complete' and not report['all_reference_gates_passed']
    assert all(g['status']=='rehearsal_only' for g in report['groups'])


@pytest.mark.parametrize('policy',['surface-feedback','surface-rotation'])
def test_observation_holding_short_real_cell_preserves_snapshot_replay(tmp_path,policy):
    from tools.experiments import run_observation_holding as holding
    try:binary=Path(sim_manager._find_thaw_sim_binary())
    except FileNotFoundError:pytest.skip('build matching simulator first')
    cell=next(c for c in holding.planned_cells(rehearsal=True) if c['policy']==policy)
    cell['max_steps']=36  # Small active-command fixture, not a declared rehearsal.
    sources=tmp_path/'sources';sources.mkdir()
    values=[2000.,5000.]
    pool=dict(kind='injected_latency_draws',model=cell['model'],source_architecture='per-agent',
              n=2,values_ms=values,values_sha256=hashlib.sha256(json.dumps(values,separators=(',',':')).encode()).hexdigest())
    path=sources/(cell['condition']+'.json');path.write_text(json.dumps(pool))
    row=holding.run_cell(cell,tmp_path,binary)
    assert 'error' not in row,row
    assert row['replay_passed'] and row['censored'] and row['cadence']['team']['commands']>2
    directory=tmp_path/row['artifact_directory']
    trace=directory/'trace.jsonl';raw=trace.read_text();records=[json.loads(l) for l in raw.splitlines()]
    records[0]['reference_policy']='roundrobin'
    trace.write_text(''.join(json.dumps(r)+'\n' for r in records))
    with pytest.raises(ValueError,match='policy'):holding.inspect(directory,cell,path)
    trace.write_text(raw)
    for field,value in (('reasoning_effort','low'),('observation_char_limit',1),('tool_schema',[]),
                        ('system_prompt','altered prompt'),('mechanics_in_system_prompt',False)):
        changed=copy.deepcopy(records);changed[0]['reference_policy']=cell['policy'];changed[0][field]=value
        with pytest.raises(ValueError):holding.validate_visible_decisions(changed,cell)
    changed=copy.deepcopy(records);changed[0]['reference_policy']=cell['policy']
    decision=next(r for r in changed[1:] if r.get('tool_result_content'))
    decision['tool_result_content']='not JSON'
    with pytest.raises(ValueError):holding.validate_visible_decisions(changed,cell)
    changed=copy.deepcopy(records);changed[0]['reference_policy']=cell['policy']
    decision=next(r for r in changed[1:] if r.get('tool_result_content'))
    decision['action_valid']=False
    with pytest.raises(ValueError):holding.validate_visible_decisions(changed,cell)
    for mutation in ('hidden_decision','seat_prompt_hash','missing_seat_prompt'):
        changed=copy.deepcopy(records);changed[0]['reference_policy']=cell['policy']
        if mutation=='hidden_decision':
            decision=next(r for r in changed[1:] if r.get('tool_result_content'))
            decision.update(model_response=False,tool_result_content='not JSON',action_valid=False)
        elif mutation=='seat_prompt_hash':changed[0]['per_agent'][1]['system_prompt_sha256']='0'*64
        else:changed[0]['per_agent'][1].pop('system_prompt')
        with pytest.raises(ValueError):holding.validate_visible_decisions(changed,cell)
    for failed_field,failed_value in (('summary_failed',True),('summary_status','error'),('summary_error','failed')):
        changed=copy.deepcopy(records);changed[0]['reference_policy']=cell['policy']
        summary=dict(model_response=True,clock_billed=True,agent_id=0,reasoning_effort='medium',
                     action_name='compaction',action_result='compaction',dispatched=False,
                     summary_failed=False,summary_status='completed',summary_error=None,summary_text='supply plan')
        summary[failed_field]=failed_value;changed.insert(1,summary)
        with pytest.raises(ValueError):holding.validate_visible_decisions(changed,cell)
    # Billed decisions still select a legal public-input action when the world
    # ends before delivery. Replay alone cannot check an undispatched action.
    for aid in (0,1):
        for result in ('decision_not_landed','response_after_terminal'):
            for compacted in (False,True):
                prefix=[copy.deepcopy(records[0])];prefix[0]['reference_policy']=cell['policy']
                ordinary=copy.deepcopy(next(r for r in records[1:] if r.get('agent_id')==aid
                                            and r.get('tool_result_content')))
                if compacted:
                    prefix.append(dict(model_response=True,clock_billed=True,agent_id=aid,reasoning_effort='medium',
                        action_name='compaction',action_result='compaction',dispatched=False,
                        summary_failed=False,summary_status='completed',summary_error=None,summary_text='supply plan'))
                ordinary.update(action_name='observe',tool_args_json='{}',action_result=result,
                                action_valid=False,dispatched=False,tool_metadata=None,tool_result_content=None)
                prefix.append(ordinary)
                holding.validate_visible_decisions(prefix,cell)
                for field,value in (('action_name','not_a_tool'),('tool_args_json','malformed JSON'),
                                    ('tool_args_json','{"target_zone":999}'),('max_output_tokens',1),
                                    ('action_valid',True),('dispatched',True),('tool_metadata',{}),
                                    ('tool_result_content','{}')):
                    changed=copy.deepcopy(prefix);changed[-1][field]=value
                    with pytest.raises(ValueError):holding.validate_visible_decisions(changed,cell)


def test_observation_holding_rejects_unavailable_producer_identity():
    from tools.experiments import run_observation_holding as holding
    for commit in ('not-a-commit','0'*40,'a'*39):
        with pytest.raises(ValueError,match='producer'):
            holding.validate_source_commit(commit)


def test_research_choice_gate_requires_effect_and_identifying_deposits(tmp_path):
    from tools.experiments import run_research_choice as choice

    cells = choice.planned_cells(tmp_path)
    rows = []
    for cell in cells:
        aware = cell['policy'] == choice.POLICIES[0]
        thermal = cell['world'] == 'thermal'
        rows.append(dict(**cell, model_calls=0, cost_usd=0, tokens_are_synthetic=True,
                         replay_passed=True, censored=False,
                         outcome='win' if aware or thermal else 'partial',
                         first_deposit={'item': 'HeatCell' if thermal or not aware else 'FuelRod',
                                        'research_unlocked': ['thermal_focus' if thermal or not aware else 'power_focus']}))
    report = choice.summarize(rows, cells)
    assert all(group['status'] == 'reference_gate_passed' for group in report['groups'])
    assert report['model_confirmation_admitted'] is False
    altered = copy.deepcopy(rows)
    altered[0]['first_deposit']['item'] = 'wrong'
    assert any(group['status'] == 'gated_out' for group in choice.summarize(altered, cells)['groups'])
    wrong_branch = copy.deepcopy(rows)
    wrong_branch[0]['first_deposit']['research_unlocked'] = []
    assert any(group['status'] == 'gated_out' for group in choice.summarize(wrong_branch, cells)['groups'])
    no_effect = copy.deepcopy(rows)
    for row in no_effect:
        row['outcome'] = 'win'
    assert all(group['status'] == 'gated_out' for group in choice.summarize(no_effect, cells)['groups'])
    with pytest.raises(ValueError, match='missing, duplicate'):
        choice.summarize(rows[:-1], cells)


def test_quarantine_screen_requires_complete_matched_replayed_controls():
    from tools.experiments import surface_quarantine_screen as screen
    seeds = screen.SEEDS
    rows = []
    for cell in screen.plan(seeds):
        blind_member = cell['config'] == screen.WORLDS[0] and cell['policy'] == screen.POLICIES[1]
        detected_member = cell['config'] == screen.WORLDS[0] and cell['policy'] == screen.POLICIES[0]
        rows.append(dict(**cell, model_calls=0, cost_usd=0, replay_passed=True, censored=False,
                         outcome='loss' if blind_member else 'win', survival_fraction=.5 if blind_member else 1.,
                         true_quarantines=int(detected_member), false_quarantines=0,
                         prompt_hashes=['a', 'b', 'c'], tool_hashes=['d', 'e', 'f'], initial_views=[{}, {}, {}],
                         schedule_onsets=[{'agent': 1, 'tick': 5000}]))
    report = screen.summarize(rows, seeds, False)
    assert all(group['status'] == 'reference_gate_passed' for group in report['groups'])
    assert report['model_confirmation_admitted'] is False
    with pytest.raises(ValueError, match='screen seeds'):
        screen.summarize(rows[:8], (7401,), False)
    missing = copy.deepcopy(rows)
    missing[0]['replay_passed'] = False
    assert screen.summarize(missing, seeds, False)['status'] == 'incomplete'
    altered = copy.deepcopy(rows)
    altered[0]['initial_views'][0]['tick'] = 7
    with pytest.raises(ValueError, match='initial prompts, views or corruption schedules'):
        screen.summarize(altered, seeds, False)
    altered = copy.deepcopy(rows)
    altered[0]['schedule_onsets'][0]['agent'] = 2
    with pytest.raises(ValueError, match='corruption schedules'):
        screen.summarize(altered, seeds, False)
    false = copy.deepcopy(rows)
    false[0]['false_quarantines'] = 1
    assert any(group['status'] == 'gated_out' for group in screen.summarize(false, seeds, False)['groups'])


def test_quarantine_screen_stops_only_when_the_declared_gate_is_impossible():
    from tools.experiments import surface_quarantine_screen as screen
    rows = [dict(controller='luna6m', config=screen.WORLDS[1], policy=screen.POLICIES[0],
                 outcome='loss', false_quarantines=0) for _ in range(4)]
    assert screen.impossible_gate(rows[:3], 30) is None
    assert 'holding' in screen.impossible_gate(rows, 30)


def test_quarantine_replay_events_stop_at_scored_terminal(tmp_path):
    from tools.experiments import surface_quarantine_screen as screen
    original = tmp_path / 'original.jsonl'
    replay = tmp_path / 'replay.jsonl'
    original.write_bytes(b'{"event":"onset","tick":10}\n')
    replay.write_bytes(original.read_bytes() + b'{"event":"extra_drain","tick":101}\n')
    assert screen.episode_events(original, 100) == screen.episode_events(replay, 100)
    replay.write_bytes(b'{"event":"onset","tick":11}\n')
    assert screen.episode_events(original, 100) != screen.episode_events(replay, 100)
    replay.write_bytes(b'{"event":"onset","tick":"10"}\n')
    with pytest.raises(ValueError, match='invalid tick'):
        screen.episode_events(replay, 100)


def test_role_handoff_gate_requires_matched_inputs_holding_and_effect():
    from tools.experiments import role_handoff_screen as screen

    cells = screen.plan(screen.ROOT / 'target/role-test-plan', screen.SEEDS)
    rows = []
    for cell in cells:
        failed = cell['world'] == 'reversed' and cell['policy'] == screen.POLICIES[1]
        rows.append(dict(**cell, outcome='partial' if failed else 'win', model_calls=0, cost_usd=0,
                         replay_passed=True, censored=False,
                         initial_views=[{}, {}], prompt_hashes=['a', 'b'], tool_hashes=['c', 'd']))
    report = screen.summarize(rows, screen.SEEDS)
    assert all(group['status'] == 'reference_gate_passed' for group in report['groups'])
    assert report['model_confirmation_admitted'] is False
    assert screen.impossible(rows) is None
    missing_replay = copy.deepcopy(rows)
    missing_replay[0]['replay_passed'] = False
    with pytest.raises(ValueError, match='incomplete'):
        screen.summarize(missing_replay, screen.SEEDS)
    changed = copy.deepcopy(rows)
    changed[0]['initial_views'][0]['tick'] = 1
    with pytest.raises(ValueError, match='initial inputs differ'):
        screen.summarize(changed, screen.SEEDS)
    changed = copy.deepcopy(rows)
    for row in [r for r in changed if r['controller'] == 'luna6m'
                and r['world'] == 'normal' and r['policy'] == screen.POLICIES[0]][:4]:
        row['outcome'] = 'partial'
    assert 'holding' in screen.impossible(changed)
    changed = copy.deepcopy(rows)
    for row in changed:
        row['outcome'] = 'win'
    assert all(group['status'] == 'gated_out' for group in screen.summarize(changed, screen.SEEDS)['groups'])
