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
