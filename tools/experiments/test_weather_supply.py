"""Matched worlds, finite gates and real public-input weather routing."""
import copy
import hashlib
import json
from pathlib import Path
import tomllib

import pytest
from openreward import sim_manager
from tools.experiments import run_weather_supply as weather


def _rows(effect_ticks=1800):
    rows=[]
    for cell in weather.planned_cells():
        ticks=weather.HORIZON-(effect_ticks if cell['policy']=='surface-static' and cell['world']=='on' else 0)
        rows.append(dict(**cell,survival_ticks=ticks,survival_fraction=ticks/weather.HORIZON,
            outcome='win' if ticks==weather.HORIZON else 'loss',censored=False,replay_passed=True,
            model_calls=0,cost_usd=0,tokens_are_synthetic=True))
    return rows


def test_frozen_weather_design_and_only_weather_differs_between_worlds():
    cells=weather.planned_cells()
    assert len(cells)==240
    assert {r['seed'] for r in cells}==set(range(1001,1031))
    assert all(r['sampler_seed']==r['seed']+4000 and r['world_details'] is True and r['rate']==8 for r in cells)
    assert {r['seed'] for r in weather.planned_cells('easier')}==set(range(1101,1131))
    assert {r['seed'] for r in weather.planned_cells('current')}==set(range(1201,1231))
    assert all(r['config'].startswith('weather_supply_level0_') for r in weather.planned_cells('current'))
    assert len(weather.planned_cells(rehearsal=True))==8
    for profile,base in [('econ','econ_m133_b50_1x'),('level0','level0_1x')]:
        read=lambda name:tomllib.loads((weather.ROOT/'episodes'/(name+'.toml')).read_text())
        off,on=read(f'weather_supply_{profile}_off'),read(f'weather_supply_{profile}_on')
        event=on.pop('weather')
        assert on==off
        assert event=={'events':[dict(start_tick=1,end_tick=12000,route_ids=[3],travel_speed_multiplier=.03)]}
        assert off['map']['routes'].pop()==dict(route_id=7,zone_a=0,zone_b=4,initial_traversable=True,
                                                base_traversal_cost=1.,initial_terrain='frozen')
        assert off==read(base)
    command=weather.reference.command(cells[0],Path('/tmp/development-cell'),Path('/tmp/pool.json'))
    assert command[command.index('--provider')+1]=='fake' and command.count('--world-details')==1


def test_current_screen_rejects_the_wrong_timing_source_simulator(tmp_path):
    current=tmp_path/'current';current.write_bytes(b'current simulator')
    historical=tmp_path/'historical';historical.write_bytes(b'historical simulator')
    out=tmp_path/'run';out.mkdir()
    (out/'declaration.json').write_text(json.dumps(dict(
        binary_sha256=weather.reference.sha(current),
        source_binary_sha256=weather.reference.sha(historical))))
    with pytest.raises(ValueError,match='timing-source simulator differs'):
        weather.check(out,current)


def test_tick_contrast_passes_at_exact_minimum_and_does_not_admit_models():
    report=weather.summarize(_rows())
    assert report['all_reference_gates_passed'] and not report['model_confirmation_admitted']
    assert report['model_calls']==report['cost_usd']==0
    assert all(g['paired_mean_ticks']==1800 and g['paired_mean']==.1
               and g['paired_interval_95'] is None for g in report['groups'])
    assert not weather.summarize(_rows(900))['all_reference_gates_passed']


@pytest.mark.parametrize('field,value',[('rate',16),('sampler_seed',999),('world_details',False),
                                       ('cost_usd',1),('tokens_are_synthetic',False)])
def test_weather_rows_cannot_change_inputs_or_cost_labels(field,value):
    rows=_rows();rows[0][field]=value
    with pytest.raises(ValueError):weather.summarize(rows)


def test_weather_gate_requires_every_cell_and_holding_with_completion():
    rows=_rows()
    with pytest.raises(ValueError):weather.summarize(rows[:-1])
    with pytest.raises(ValueError):weather.summarize(rows+[rows[0]])
    rows=_rows(18000)
    for row in rows:
        if row['policy']=='surface-static' and row['world']=='off':
            row.update(survival_ticks=15000,survival_fraction=15000/weather.HORIZON,outcome='loss')
    assert not weather.summarize(rows)['all_reference_gates_passed']
    rows=_rows(18000)
    for row in rows:
        if row['policy']=='surface-weather' and row['world']=='on':
            row.update(survival_ticks=16200,survival_fraction=.9,outcome='loss')
    report=weather.summarize(rows)
    assert all(not g['holding']['competent_on'] for g in report['groups'])
    assert not report['all_reference_gates_passed']


def test_weather_caps_are_lower_bounds_and_instrument_errors_have_no_groups():
    rows=_rows();rows[0].update(outcome='max_steps_reached',censored=True,survival_ticks=100,
                               survival_fraction=100/weather.HORIZON)
    report=weather.summarize(rows)
    assert not report['all_reference_gates_passed']
    capped=next(g for g in report['groups'] if not g['complete_uncensored'])
    assert capped['paired_mean'] is capped['paired_mean_ticks'] is capped['paired_interval_95'] is None
    rows[0]['error']='instrument failure'
    report=weather.summarize(rows)
    assert report['status']=='incomplete' and report['groups']==[]


def test_only_one_bound_holding_failure_can_open_the_preset_repeat(tmp_path,monkeypatch):
    initial=tmp_path/'initial';initial.mkdir()
    pools={'source':'fixed'}
    declaration=dict(design='initial',rehearsal=False,source_pools=pools)
    (initial/'declaration.json').write_text(json.dumps(declaration))
    (initial/'report.json').write_text(json.dumps({'unchanged':'report'}))
    record=dict(directory=str(initial),report_sha256=weather.reference.sha(initial/'report.json'))
    result=dict(status='reference_screen_complete',all_reference_gates_passed=False,
                groups=[dict(required_holding=False,complete_uncensored=True),
                        dict(required_holding=True,complete_uncensored=True)])
    monkeypatch.setattr(weather,'check',lambda *args:result)
    weather.validate_initial(record,Path('fixture-binary'),pools)
    result['groups'][0]['required_holding']=True
    with pytest.raises(ValueError,match='holding fails'):weather.validate_initial(record,Path('binary'),pools)
    result['groups'][0]['required_holding']=False
    for field,value in [('status','incomplete'),('all_reference_gates_passed',True)]:
        changed=copy.deepcopy(result);changed[field]=value
        monkeypatch.setattr(weather,'check',lambda *args:changed)
        with pytest.raises(ValueError):weather.validate_initial(record,Path('binary'),pools)
    monkeypatch.setattr(weather,'check',lambda *args:result)
    for flag in (False,None,1):
        capped=copy.deepcopy(result);capped['groups'][0]['complete_uncensored']=flag
        monkeypatch.setattr(weather,'check',lambda *args:capped)
        with pytest.raises(ValueError,match='uncensored'):weather.validate_initial(record,Path('binary'),pools)
    missing=copy.deepcopy(result);missing['groups'][0].pop('complete_uncensored')
    monkeypatch.setattr(weather,'check',lambda *args:missing)
    with pytest.raises(ValueError,match='uncensored'):weather.validate_initial(record,Path('binary'),pools)
    rows=_rows()
    for row in rows:
        if row['policy']=='surface-weather' and row['world']=='on':
            row.update(outcome='max_steps_reached',censored=True,survival_ticks=100,
                       survival_fraction=100/weather.HORIZON)
    capped_report=weather.summarize(rows)
    monkeypatch.setattr(weather,'check',lambda *args:capped_report)
    with pytest.raises(ValueError,match='uncensored'):weather.validate_initial(record,Path('binary'),pools)
    monkeypatch.setattr(weather,'check',lambda *args:result)
    with pytest.raises(ValueError,match='identity'):weather.validate_initial(record,Path('binary'),{'source':'replaced'})
    for field,value in [('design','easier'),('rehearsal',True)]:
        changed={**declaration,field:value};(initial/'declaration.json').write_text(json.dumps(changed))
        with pytest.raises(ValueError):weather.validate_initial(record,Path('binary'),pools)
    (initial/'declaration.json').write_text(json.dumps(declaration))
    (initial/'report.json').write_text('changed')
    with pytest.raises(ValueError,match='identity'):weather.validate_initial(record,Path('binary'),pools)


@pytest.mark.parametrize('policy,world',[(p,w) for p in weather.POLICIES for w in weather.WORLDS])
def test_actual_weather_input_precedes_hop_and_capped_snapshot_replays(tmp_path,policy,world):
    try:binary=Path(sim_manager._find_thaw_sim_binary())
    except FileNotFoundError:pytest.skip('build matching simulator first')
    cell=next(c for c in weather.planned_cells(rehearsal=True) if c['policy']==policy and c['world']==world)
    cell['max_steps']=8  # Development fixture, not the declared rehearsal.
    values=[5000.]
    pool=dict(kind='injected_latency_draws',model=cell['model'],source_architecture='per-agent',n=1,
              values_ms=values,values_sha256=hashlib.sha256(json.dumps(values,separators=(',',':')).encode()).hexdigest())
    source=tmp_path/'sources';source.mkdir()
    pool_path=source/(cell['condition']+'.json');pool_path.write_text(json.dumps(pool))
    row=weather.run_cell(cell,tmp_path,binary)
    assert 'error' not in row,row
    assert row['censored'] and row['replay_passed']
    departure=row['first_power_departure']
    assert departure['target_zone']==(4 if policy=='surface-weather' and world=='on' else 3)
    assert departure['visible_speed']==(.03 if world=='on' else 1.)
    assert departure['observation_tick']<=departure['command_tick']
    directory=tmp_path/row['artifact_directory']
    assert weather.inspect(directory,cell,pool_path)['first_power_departure']==departure
    trace=directory/'trace.jsonl';records=[json.loads(s) for s in trace.read_text().splitlines()]
    assert records[0]['world_details'] is True and records[0]['reference_policy']==policy
    assert all(not r.get('observation_truncated') for r in records[1:])
    changed=copy.deepcopy(records);changed[0].pop('world_details')
    with pytest.raises(ValueError,match='interface'):
        weather.holding.validate_visible_decisions(changed,cell)


@pytest.mark.parametrize('policy', ['surface-commander-weather', 'surface-commander-static'])
def test_commander_weather_reconstructs_public_decisions_and_rejects_tampering(tmp_path, policy):
    from tools.experiments import commander_weather_bridge as bridge
    from tools.experiments import run_observed_latency_reference as reference

    try:
        binary = Path(sim_manager._find_thaw_sim_binary())
    except FileNotFoundError:
        pytest.skip('build matching simulator first')
    cell = next(c for c in reference.cells() if c['architecture'] == 'centralized')
    cell.update(config='weather_supply_level0_on', policy=policy, world_details=True,
                rate=8, seed=9001, sampler_seed=13001, max_steps=8)
    values = [5000.0]
    pool = dict(kind='injected_latency_draws', model=cell['model'], source_architecture='centralized',
                n=1, values_ms=values, values_sha256=hashlib.sha256(
                    json.dumps(values, separators=(',', ':')).encode()).hexdigest())
    sources = tmp_path / 'sources'
    sources.mkdir()
    (sources / (cell['condition'] + '.json')).write_text(json.dumps(pool))
    row = reference.run_cell(cell, tmp_path, binary)
    assert 'error' not in row, row
    assert row['censored'] and row['replay_passed']
    trace = tmp_path / row['artifact_directory'] / 'trace.jsonl'
    records = [json.loads(line) for line in trace.read_text().splitlines()]
    bridge.validate_commander_decisions(records, cell)
    altered = copy.deepcopy(records)
    first = next(r for r in altered if r.get('model_response') is True and r.get('action_name') == 'observe')
    first['tool_args_json'] = json.dumps({'agent_id': 1})
    with pytest.raises(ValueError, match='visible inputs'):
        bridge.validate_commander_decisions(altered, cell)
    # A combined request can produce a summary that reaches the terminal
    # tick and an already-returned, uncharged response. It must not dispatch.
    terminal_response = copy.deepcopy(next(r for r in records if r.get('model_response') is True))
    terminal_response.update(tick_before=100, tick_after=100, agent_id=-1,
        action_name='observe', tool_args_json=json.dumps({'agent_id': 0}),
        action_valid=False, action_result='response_after_terminal', clock_billed=False,
        clock_input=None, latency_advanced_ticks=0, dispatched=False,
        tool_metadata=None, tool_result_content=None)
    summary = dict(model_response=True, clock_billed=True, action_name='compaction',
        action_result='compaction', dispatched=False, summary_failed=False,
        summary_status='completed', summary_error=None, summary_text='summary',
        reasoning_effort='medium', tick_after=100, clock_input={'terminal_clipped': True})
    terminal = dict(model_response=False, clock_billed=False, action_name='terminal_state',
                    tick_after=100, dispatched=False)
    after_summary = [records[0], summary, terminal_response, terminal]
    bridge.validate_commander_decisions(after_summary, cell)
    invalid = copy.deepcopy(after_summary)
    invalid[1]['clock_input']['terminal_clipped'] = False
    with pytest.raises(ValueError, match='billed windows'):
        bridge.validate_commander_decisions(invalid, cell)
    invalid = copy.deepcopy(after_summary)
    invalid[2]['dispatched'] = True
    with pytest.raises(ValueError, match='undelivered'):
        bridge.validate_commander_decisions(invalid, cell)
    altered = copy.deepcopy(records)
    altered[0]['system_prompt'] += ' changed'
    with pytest.raises(ValueError, match='interface'):
        bridge.validate_commander_decisions(altered, cell)


def test_commander_bridge_gates_fail_closed(tmp_path, monkeypatch):
    from tools.experiments import commander_weather_bridge as bridge

    cells = bridge.planned_cells()
    assert len(cells) == 720
    rows = []
    for cell in cells:
        aware = cell['policy'] in ('surface-weather', 'surface-commander-weather')
        ticks = 5066 if cell['world'] == 'on' and not aware else 18000
        rows.append(dict(**cell, model_calls=0, cost_usd=0, tokens_are_synthetic=True,
                         replay_passed=True, survival_ticks=ticks, survival_fraction=ticks / 18000,
                         outcome='win' if ticks == 18000 else 'loss', censored=False,
                         cadence={'team': {'commands': 1}}))
    report = bridge.summarize(rows)
    assert report['all_reference_gates_passed']
    assert not report['model_confirmation_admitted']
    assert all(group['paired_interval_95_ticks'] == [12934, 12934] for group in report['groups'])
    import copy
    original = copy.deepcopy(report)
    for group in original['groups']:
        group['paired_interval_95_ticks'] = None
    (tmp_path / 'declaration.json').write_text(json.dumps({'rehearsal': False}))
    repaired = tmp_path / 'repaired'
    repaired.mkdir()
    (repaired / 'rows.jsonl').write_text(''.join(json.dumps(row) + '\n' for row in rows))
    (repaired / 'report.json').write_text(json.dumps(original))
    assert bridge.correct_report(tmp_path) == report
    altered = copy.deepcopy(report)
    altered['groups'][0]['status'] = 'gated_out'
    with pytest.raises(ValueError, match='changes outcomes or gates'):
        bridge.validate_interval_correction(repaired, altered)
    failed = [dict(row) for row in rows]
    for row in failed:
        if row['world'] == 'on' and row['policy'] in ('surface-weather', 'surface-commander-weather'):
            row.update(survival_ticks=5066, survival_fraction=5066 / 18000, outcome='loss')
    assert not bridge.summarize(failed)['all_reference_gates_passed']
    assert all(group['status'] == 'gated_out' for group in bridge.summarize(failed)['groups'])
    invalid = [dict(row) for row in rows]
    invalid[0]['error'] = 'failed episode'
    assert bridge.summarize(invalid)['status'] == 'incomplete'
    with pytest.raises(ValueError, match='missing, duplicate'):
        bridge.summarize(rows[:-1])
    varying = [dict(row) for row in rows]
    target = next(row for row in varying if row['world'] == 'on'
                  and row['policy'] in ('surface-weather', 'surface-commander-weather'))
    target.update(survival_ticks=17000, survival_fraction=17000 / 18000, outcome='loss')
    monkeypatch.setattr(bridge, 'bootstrap_mean_ci', lambda *args, **kwargs: None)
    with pytest.raises(ValueError, match='bootstrap interval is missing'):
        bridge.summarize(varying)


def test_audit_retries_only_initial_info_timeout(monkeypatch, tmp_path):
    from tools.experiments import commander_weather_bridge as bridge

    calls = []
    def transient(*args):
        calls.append(args)
        if len(calls) == 1:
            raise ValueError('free reference command failed: request_info: zmq.error.Again')
        return 'ok'
    monkeypatch.setattr(bridge.reference, 'checked', transient)
    assert bridge.replay_for_audit(['command'], {}, tmp_path / 'log') == 'ok'
    assert len(calls) == 2
    def mismatch(*args):
        raise ValueError('replay mismatch: score')
    monkeypatch.setattr(bridge.reference, 'checked', mismatch)
    with pytest.raises(ValueError, match='replay mismatch'):
        bridge.replay_for_audit(['command'], {}, tmp_path / 'log')
    calls.clear()
    def persistent(*args):
        calls.append(args)
        raise ValueError('request_info: zmq.error.Again')
    monkeypatch.setattr(bridge.reference, 'checked', persistent)
    with pytest.raises(ValueError, match='zmq.error.Again'):
        bridge.replay_for_audit(['command'], {}, tmp_path / 'log')
    assert len(calls) == 3


def test_weather_archive_relocation_preserves_sources_and_command_arguments(tmp_path):
    from tools.experiments import run_observed_latency_reference as reference

    recorded_sources = {'a': {'source_batch': '/old/a', 'pool_sha256': '1'},
                        'b': {'source_batch': '/old/a', 'pool_sha256': '2'},
                        'c': {'source_batch': '/old/c', 'pool_sha256': '3'}}
    moved = {'a': {'source_batch': '/new/a', 'pool_sha256': '1'},
             'b': {'source_batch': '/new/a', 'pool_sha256': '2'},
             'c': {'source_batch': '/new/c', 'pool_sha256': '3'}}
    assert reference.source_identities_match(moved, recorded_sources)
    changed = copy.deepcopy(moved)
    changed['b']['source_batch'] = '/new/wrong'
    assert not reference.source_identities_match(changed, recorded_sources)
    changed = copy.deepcopy(moved)
    changed['c']['pool_sha256'] = 'wrong'
    assert not reference.source_identities_match(changed, recorded_sources)
    cell = dict(model='fake', config='level0_1x', seed=1, architecture='per-agent',
                rate=8, sampler_seed=7001, policy='heuristic', max_steps=8)
    expected = reference.command(cell, tmp_path / 'new/artifacts/a', tmp_path / 'new/sources/pool.json')
    recorded = list(expected)
    recorded[0] = '/old/checkout/.venv/bin/python'
    recorded[1] = '/old/checkout/tools/baselines/llm_agent.py'
    recorded[recorded.index('--injected-latency-file') + 1] = '/old/out/sources/pool.json'
    recorded[recorded.index('--step-log') + 1] = '/old/out/artifacts/a/trace.jsonl'
    assert reference.command_matches_relocated(recorded, expected)
    altered = list(recorded)
    altered[altered.index('--seed') + 1] = '2'
    assert not reference.command_matches_relocated(altered, expected)
    altered = list(recorded)
    altered[altered.index('--step-log') + 1] = '/different/out/artifacts/a/trace.jsonl'
    assert not reference.command_matches_relocated(altered, expected)
