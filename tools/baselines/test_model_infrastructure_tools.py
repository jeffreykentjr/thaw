"""Model-only construction and repair through actual public tool requests."""
from __future__ import annotations

import contextlib
import io
import json
import os
from pathlib import Path
import sys
from unittest import mock

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/'tools/baselines'),str(ROOT)]
import llm_agent
from fake_responses_client import (PolicyResult,function_call_item,is_summary_request,
                                   last_function_call_output,summary_result)
from openreward import sim_manager
from tools.seat import replay_session


def test_infrastructure_tools_are_opt_in_and_scientist_scoped():
    for scientist in (None,1):
        kwargs=dict(synchronous=True,sync_tool_mode='nonblocking',controlled_agent_id=scientist)
        before=llm_agent.build_tools(3,**kwargs)
        after=llm_agent.build_tools(3,infrastructure=True,**kwargs)
        by_name=lambda tools:{t['function']['name']:t['function'] for t in tools}
        old,new=by_name(before),by_name(after)
        assert not {'build','repair','maintain'} & old.keys()
        assert {'build','repair','maintain'} <= new.keys()
        assert 'building_material' not in old['process']['parameters']['properties']
        assert new['process']['parameters']['properties']['building_material']['type']=='boolean'
        for name in ('build','repair','maintain','process'):
            assert ('agent_id' in new[name]['parameters']['properties']) is (scientist is None)


def test_missing_world_details_rejects_before_provider_or_sim(monkeypatch):
    with mock.patch.object(sys,'argv',['llm_agent.py','--provider','fake','--infrastructure-tools']),\
            mock.patch.object(llm_agent,'run_agent',side_effect=AssertionError('run started')):
        with pytest.raises(SystemExit) as error:llm_agent.main()
    assert error.value.code==2


def test_world_geometry_requires_world_details_before_provider_or_sim():
    with mock.patch.object(sys, 'argv', ['llm_agent.py', '--provider', 'fake', '--world-geometry']), \
            mock.patch.object(llm_agent, 'run_agent', side_effect=AssertionError('run started')):
        with pytest.raises(SystemExit) as error:
            llm_agent.main()
    assert error.value.code == 2


def test_quake_repair_policy_uses_visible_health_and_assigns_one_builder():
    from quake_repair_policy import QuakeRepairPolicy

    def request(seat, health):
        view = dict(agent=dict(id=seat, zone=1, inventory=[]),
                    available_actions=dict(can_repair=[dict(structure_id=4)]),
                    scenario_structure_progress=[dict(built=True)],
                    scenario_structure_health_progress=[dict(health_fraction=health, required_fraction=.8)])
        return dict(input=[dict(type='function_call_output', output=json.dumps(view))])

    aware = QuakeRepairPolicy(0, repair=True)
    assert aware.decide(request(0, .65)) == ('repair', {'target': 4})
    assert aware.decide(request(0, .9)) == ('observe', {})
    assert QuakeRepairPolicy(0, repair=False).decide(request(0, .65)) == ('observe', {})
    assert QuakeRepairPolicy(1, repair=True).decide(request(1, .65)) == ('observe', {})
    with pytest.raises(ValueError, match='another scientist'):
        aware.decide(request(1, .65))


def test_quake_repair_worlds_differ_only_in_the_scheduled_quake():
    import tomllib
    with (ROOT / 'episodes/quake_repair_screen_on_dev.toml').open('rb') as source:
        quake = tomllib.load(source)
    with (ROOT / 'episodes/quake_repair_screen_off_dev.toml').open('rb') as source:
        quiet = tomllib.load(source)
    disaster = quake.pop('disasters')
    assert len(disaster) == 1 and disaster[0]['trigger']['tick'] == 570
    assert quake == quiet


@pytest.mark.parametrize('flags', [[], ['--infrastructure-tools'], ['--world-details']])
def test_quake_repair_reference_requires_the_public_tool_surface(flags):
    argv = ['llm_agent.py', '--provider', 'fake', '--architecture', 'per-agent',
            '--fake-policy', 'quake-repair-aware', *flags]
    with mock.patch.object(sys, 'argv', argv), \
            mock.patch.object(llm_agent, 'run_agent', side_effect=AssertionError('run started')):
        with pytest.raises(SystemExit) as error:
            llm_agent.main()
    assert error.value.code == 2


class PublicBuilder:
    """Development witness with no simulator handle or persistent world state."""
    def __init__(self):self.turns=0

    def choose(self,kwargs):
        obs=last_function_call_output(kwargs)
        if not isinstance(obs,dict) or not isinstance(obs.get('agent'),dict):return 'observe',{}
        agent=obs['agent'];offers=obs['available_actions'];outcome=agent.get('last_action_outcome') or {}
        if ((agent.get('location') or {}).get('kind')=='on_route'
                or outcome.get('result') in ('started','pending')
                and (outcome.get('action_executed') or {}).get('action_type') in ('gather','process','build','repair','maintain','maintenance')):
            return 'observe',{}
        material=next((slot for slot in agent['inventory'] if slot['item']=='BuildingMaterial'),None)
        if material and offers.get('can_maintain'):
            return 'maintain',dict(subsystem=offers['can_maintain'][0].casefold())
        goals=obs.get('scenario_structure_progress') or []
        goal=goals[0] if goals else None
        if goal and goal['built']:
            repairs=offers.get('can_repair') or []
            return ('repair',dict(target=repairs[0]['structure_id'])) if repairs else ('observe',{})
        if material:
            if goal is None:return 'observe',{}
            if agent['zone']!=goal['zone_id']:return 'move_to',dict(target_zone=goal['zone_id'])
            build=offers.get('can_build') or {}
            choice=next((c for c in build.get('buildable') or [] if c['structure_type']==goal['structure'] and c['can_afford']),None)
            assert choice and build.get('position'),'construction needs the current offered position and materials'
            return 'build',dict(structure_type=goal['structure'],**build['position'])
        processors=offers.get('can_process') or []
        if processors:
            slot=processors[0]['processable_inventory_slots'][0]
            return 'process',dict(input_slot=slot,station=processors[0]['station_id'],building_material=True)
        gather=offers.get('can_gather') or []
        return ('gather',dict(resource_node=gather[0]['node_id'])) if gather else ('observe',{})

    def __call__(self,kwargs,call_index):
        if is_summary_request(kwargs):return summary_result()
        name,args=self.choose(kwargs)
        tools={t['name']:t for t in kwargs['tools']}
        assert {'build','repair','maintain'} <= tools.keys()
        if 'agent_id' in tools[name]['parameters']['properties']:args['agent_id']=0
        self.turns+=1
        return PolicyResult(output=[function_call_item(f'infrastructure-{self.turns}',name,args)])


def _run(tmp_path,architecture,config,*,max_steps=700):
    try:binary=sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:pytest.skip('simulator not built')
    pool=tmp_path/'pool.json';values=[250.0]
    pool.write_text(json.dumps(dict(schema_version=1,kind=llm_agent.INJECTED_LATENCY_KIND,
        model='openai.gpt-5.6-fake',source_run='synthetic interface fixture',source_condition_id='synthetic',
        n=1,values_ms=values,values_sha256=llm_agent.injected_values_sha256(values))))
    trace=tmp_path/'trace.jsonl';metrics=tmp_path/'metrics.bin';log=tmp_path/'runner.log'
    base=llm_agent.FakeResponsesClient
    class Client(base):
        def __init__(self,policy,*args,**kwargs):
            super().__init__(PublicBuilder(),*args,**kwargs)
    argv=['llm_agent.py','--provider','fake','--model','openai.gpt-5.6-fake',
        '--config',config,'--seed','9001','--architecture',architecture,
        '--synchronous','--no-realtime','--sync-tool-mode','nonblocking',
        '--infrastructure-tools','--world-details','--max-steps',str(max_steps),'--max-steps-scope','team',
        '--mantle-conversation-mode','stateless','--mantle-cache-mode','explicit',
        '--latency-replay-rate','8','--injected-latency-file',str(pool),'--injected-latency-seed','19001',
        '--fake-latency-ms','0','--step-log',str(trace),'--run-id','infrastructure-development',
        '--final-snapshot','on','--wall-timeout','120']
    output=io.StringIO()
    with mock.patch.dict(os.environ,THAW_METRICS_PATH=str(metrics)),\
            mock.patch.object(llm_agent,'FakeResponsesClient',Client),\
            mock.patch.object(sys,'argv',argv),contextlib.redirect_stdout(output):
        llm_agent.main()
    log.write_text(output.getvalue())
    result=replay_session.read_result(log)
    assert result,output.getvalue()[-3000:]
    rows=[json.loads(l) for l in trace.read_text().splitlines()]
    session=replay_session.load_session(trace,result=log,metrics=metrics)
    report=replay_session.replay_session(session,sim_binary=binary)
    assert report['passed'],report
    assert report['seat_commands']==0
    return result,rows,report


@pytest.mark.local_validation
@pytest.mark.parametrize('architecture',['centralized','per-agent'])
@pytest.mark.parametrize('config',['build_relay_dev','quake_repair_dev'])
def test_model_only_public_build_and_repair_completes_and_replays(tmp_path,architecture,config):
    result,rows,report=_run(tmp_path,architecture,config)
    assert result['outcome']=='win',result
    header=rows[0];steps=rows[1:]
    assert header['world_details'] is header['infrastructure_tools'] is True
    assert 'Complete the listed scenario criteria' in header['system_prompt']
    assert 'Win by surviving' not in header['system_prompt']
    assert any(r.get('action_name')=='process' and json.loads(r['tool_args_json']).get('building_material') is True for r in steps)
    assert any(r.get('action_name')=='build' and r.get('dispatched') for r in steps)
    if config=='quake_repair_dev':
        assert any(r.get('action_name')=='repair' and r.get('dispatched') for r in steps)
    assert all(r.get('action_valid') for r in steps if r.get('dispatched'))


def test_model_only_maintenance_dispatch_and_capped_snapshot_replay(tmp_path):
    import toml

    config=toml.load(ROOT/'episodes/build_relay_dev.toml')
    config['mode']='endurance';config.pop('scenario')
    config['outpost']['thermal']['initial_buffer']=0.0
    config['outpost']['maintenance_enabled']=True
    path=tmp_path/'maintenance.toml';path.write_text(toml.dumps(config))
    result,rows,report=_run(tmp_path,'per-agent',str(path),max_steps=25)
    assert result['outcome']=='max_steps_reached'
    assert report['end']['kind']=='stopped' and 'snapshot' in report['references']
    calls=[r for r in rows[1:] if r.get('action_name')=='maintain' and r.get('dispatched')]
    assert calls and all(r['action_valid'] for r in calls)
    receipts=[json.loads(r['tool_result_content'])['agent'].get('last_action_outcome') or {}
              for r in rows[1:] if r.get('tool_result_content')]
    assert any(r.get('result')=='success' and (r.get('action_executed') or {}).get('action_type')=='maintenance'
               for r in receipts)
