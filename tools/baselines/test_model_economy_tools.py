"""Optional model storage/recipe calls must dispatch, charge and replay."""
from __future__ import annotations

import contextlib
import io
import json
import os
import shlex
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest import mock

import pytest
import toml

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'tools/baselines'), str(ROOT)]
import llm_agent
from fake_responses_client import (PolicyResult, function_call_item,
    is_summary_request, last_function_call_output, summary_result)
from openreward import sim_manager
from tools.seat import replay_session


@pytest.mark.parametrize('scientist', [None, 1])
def test_storage_recipe_schema_is_opt_in_and_scientist_scoped(scientist):
    kwargs = dict(synchronous=True, sync_tool_mode='nonblocking',
                  controlled_agent_id=scientist)
    default = llm_agent.build_tools(2, **kwargs)
    enabled = llm_agent.build_tools(2, economy=True, **kwargs)
    by_name = lambda tools: {t['function']['name']: t['function'] for t in tools}
    old, new = by_name(default), by_name(enabled)
    assert not {'store_raw', 'take_raw'} & old.keys()
    assert 'recipe_id' not in old['process']['parameters']['properties']
    assert {'store_raw', 'take_raw'} <= new.keys()
    assert 'recipe_id' in new['process']['parameters']['properties']
    assert 'recipe_id' not in new['process']['parameters']['required']
    for name in ('store_raw', 'take_raw', 'process'):
        assert ('agent_id' in new[name]['parameters']['properties']) is (scientist is None)
        assert name in llm_agent.COMMAND_TOOLS
        assert name in llm_agent._OBSERVATION_TOOLS
    assert 'additional_inputs' in new['process']['description']
    assert llm_agent.build_tools(2, **kwargs) == default


@pytest.mark.parametrize('name,arguments', [
    ('store_raw', {'slot': 0}),
    ('take_raw', {'cache_slot': 0}),
    ('process', {'input_slot': 0, 'station': 0, 'recipe_id': 'offered-recipe'}),
])
def test_assigned_clock_charges_enabled_typed_economy_commands(name, arguments):
    loop = object.__new__(llm_agent.AgentLoop)
    loop.ep = SimpleNamespace(assigned_latency_ticks=12,
        env=SimpleNamespace(_agent_count=2, episode_info={}))
    loop.agent_id = 1
    loop.active_tool_names = {name}
    call = SimpleNamespace(function=SimpleNamespace(name=name, arguments=json.dumps(arguments)))
    assert loop.assigned_charge(call) == 12
    loop.active_tool_names = set()
    assert loop.assigned_charge(call) == 0
    loop.active_tool_names = {name}
    call.function.arguments = '{}'
    assert loop.assigned_charge(call) == 0


class PublicEconomyPolicy:
    """Finite public command sequence; observations are never retained."""
    def __init__(self):
        self.stage = 0
        self.calls = 0

    def __call__(self, kwargs, call_index):
        if is_summary_request(kwargs):
            return summary_result()
        tools = {t['name']: t for t in kwargs['tools']}
        assert {'store_raw', 'take_raw'} <= tools.keys()
        obs = last_function_call_output(kwargs)
        name, args = 'observe', {}
        if isinstance(obs, dict) and isinstance(obs.get('agent'), dict):
            actor = obs['agent']['id']
            separate = 'agent_id' not in tools['observe']['parameters']['properties']
            plan = (['gather', 'store_raw'] if actor == 0 else ['take_raw', 'process', 'deposit']) if separate else [
                'gather', 'store_raw', 'take_raw', 'process', 'deposit']
            if self.stage < len(plan):
                wanted = plan[self.stage]
                offers = obs['available_actions']
                if wanted == 'gather':
                    node = next((n for n in offers['can_gather'] if n['resource_type'] == 'GeothermalOre'), None)
                    if node:
                        name, args = wanted, dict(resource_node=node['node_id'])
                elif wanted == 'store_raw' and offers.get('can_store_raw'):
                    name, args = wanted, dict(slot=offers['can_store_raw'][0])
                elif wanted == 'take_raw' and offers.get('can_take_raw'):
                    name, args = wanted, dict(cache_slot=offers['can_take_raw'][0])
                elif wanted == 'process':
                    for station in offers['can_process']:
                        recipe = next((r for r in station.get('recipes', [])
                                       if r['recipe_id'] == 'geothermal_ore_to_fuel_rod'), None)
                        if recipe:
                            name, args = wanted, dict(station=station['station_id'],
                                input_slot=recipe['input_slot'], recipe_id=recipe['recipe_id'])
                            break
                elif wanted == 'deposit' and offers['can_deposit']:
                    offer = offers['can_deposit'][0]
                    slots = offer['depositable_inventory_slots']
                    if slots:
                        name, args = wanted, dict(target=offer['target_id'], slot=slots[0])
                if name == wanted:
                    self.stage += 1
        if 'agent_id' in tools[name]['parameters']['properties']:
            args['agent_id'] = 0
        self.calls += 1
        return PolicyResult(output=[function_call_item(f'economy-{self.calls}', name, args)])


class CustomRecipePolicy:
    """Make the goal's custom good using only the latest offered recipe."""
    def __init__(self):
        self.calls = 0

    def __call__(self, kwargs, call_index):
        if is_summary_request(kwargs):
            return summary_result()
        obs = last_function_call_output(kwargs)
        name, args = 'observe', {}
        if isinstance(obs, dict) and isinstance(obs.get('agent'), dict):
            agent = obs['agent']
            pending = (agent.get('last_action_outcome') or {}).get('result') in ('started', 'pending')
            if agent['id'] == 0 and not pending:
                offers = obs['available_actions']
                item = obs['scenario_item_progress'][0]['item']
                recipe = next(((s, r) for s in offers['can_process'] for r in s['recipes']
                               if r['output_item'].casefold() == item.casefold()), None)
                if recipe:
                    station, row = recipe
                    name, args = 'process', dict(station=station['station_id'],
                        input_slot=row['input_slot'], recipe_id=row['recipe_id'])
                elif offers['can_gather']:
                    name, args = 'gather', dict(resource_node=offers['can_gather'][0]['node_id'])
        tools = {t['name']: t for t in kwargs['tools']}
        if 'agent_id' in tools[name]['parameters']['properties']:
            args['agent_id'] = 0
        self.calls += 1
        return PolicyResult(output=[function_call_item(f'custom-{self.calls}', name, args)])


@pytest.mark.parametrize('architecture', ['centralized', 'per-agent'])
@pytest.mark.parametrize('with_lua', [False, True])
def test_custom_recipe_recording_replays_without_original_registry(tmp_path, architecture, with_lua, monkeypatch):
    try:
        binary = sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip('build a matching simulator first')
    registry = tmp_path / 'custom rules.toml'
    text = (ROOT / 'thaw-sim/content/registry_custom_materials.toml').read_text()
    text = text.replace('yield_factor = 0.6', 'yield_factor = 0.8')
    registry.write_text(text)
    flag = (f'--content-registry={shlex.quote(str(registry))}' if architecture == 'per-agent'
            else f'--content-registry {shlex.quote(str(registry))}')
    lua = tmp_path / 'local mechanic.lua'
    if with_lua:
        lua.write_text('function tick(tick, nodes, state) return {}, state or {} end\n')
        flag += f' --lua-mod {shlex.quote(str(lua))}'
    monkeypatch.setenv('THAW_SIM_EXTRA_ARGS', flag)
    pool = tmp_path / 'pool.json'
    values = [125.0]
    pool.write_text(json.dumps(dict(schema_version=1, kind=llm_agent.INJECTED_LATENCY_KIND,
        model='openai.gpt-5.6-fake', source_run='synthetic short interface fixture',
        source_condition_id='synthetic', n=1, values_ms=values,
        values_sha256=llm_agent.injected_values_sha256(values))))
    trace, metrics, log = [tmp_path / n for n in ('trace.jsonl', 'metrics.bin', 'runner.log')]
    base = llm_agent.FakeResponsesClient

    class Client(base):
        def __init__(self, policy, *args, **kwargs):
            super().__init__(CustomRecipePolicy(), *args, **kwargs)

    argv = ['llm_agent.py', '--provider', 'fake', '--model', 'openai.gpt-5.6-fake',
        '--config', 'custom_material_research_dev', '--seed', '42', '--architecture', architecture,
        '--synchronous', '--no-realtime', '--sync-tool-mode', 'nonblocking',
        '--economy-tools', '--world-details', '--latency-replay-rate', '8',
        '--injected-latency-file', str(pool), '--max-steps', '6' if architecture == 'centralized' else '12',
        '--max-steps-scope', 'team', '--final-snapshot', 'on', '--step-log', str(trace)]
    output = io.StringIO()
    with mock.patch.object(llm_agent, 'FakeResponsesClient', Client), \
            mock.patch.object(sys, 'argv', argv), \
            mock.patch.dict(os.environ, THAW_METRICS_PATH=str(metrics)), \
            contextlib.redirect_stdout(output):
        llm_agent.main()
    log.write_text(output.getvalue())
    rows = [json.loads(line) for line in trace.read_text().splitlines()]
    assert rows[0]['content_registry'] == text
    assert ('lua_mod' in rows[0]) is with_lua
    assert replay_session.read_result(log)['outcome'] == 'max_steps_reached'
    assert any(slot['item'] == 'ceramic' and slot['quantity'] == 4
               for row in rows if row.get('tool_result_content')
               for slot in json.loads(row['tool_result_content']).get('agent', {}).get('inventory', []))
    assert all(row['action_valid'] for row in rows if row.get('dispatched'))
    registry.unlink()
    if with_lua:
        assert rows[0]['lua_mod'] == lua.read_text()
        lua.unlink()
    monkeypatch.setenv('THAW_SIM_EXTRA_ARGS',
                      '--content-registry=/does/not/exist.toml --lua-mod=/also/missing.lua')
    report = replay_session.replay_session(
        replay_session.load_session(trace, result=log, metrics=metrics), sim_binary=binary)
    assert report['passed'], report
    assert {'snapshot', 'metrics'} <= set(report['references'])
    assert report['end']['tick'] < 20
    session = replay_session.load_session(trace, result=log, metrics=metrics)
    session.header['content_registry'] = text.replace('yield_factor = 0.8', 'yield_factor = 0.6')
    changed = replay_session.replay_session(session, sim_binary=binary)
    assert not changed['passed'] and 'snapshot' in changed['failed_checks'], changed


@pytest.mark.parametrize('architecture', ['centralized', 'per-agent'])
def test_actual_public_storage_recipe_calls_charge_and_replay(tmp_path, architecture):
    try:
        binary = sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip('build a matching simulator first')
    from tools import e1_shared_cache_handoff as handoff

    config = handoff.build_episode(handoff.load_fixture())
    config['max_ticks'] = 80
    config['params']['geothermal_fuel_recipe'] = True
    episode = tmp_path / 'economy.toml'
    episode.write_text(toml.dumps(config))
    pool = tmp_path / 'latency.json'
    values = [250.0]
    pool.write_text(json.dumps(dict(schema_version=1, kind=llm_agent.INJECTED_LATENCY_KIND,
        model='openai.gpt-5.6-fake', source_run='synthetic short interface fixture',
        source_condition_id='synthetic', n=1, values_ms=values,
        values_sha256=llm_agent.injected_values_sha256(values))))
    trace, metrics, log = [tmp_path / n for n in ('trace.jsonl', 'metrics.bin', 'runner.log')]
    base = llm_agent.FakeResponsesClient

    class Client(base):
        def __init__(self, policy, *args, **kwargs):
            super().__init__(PublicEconomyPolicy(), *args, **kwargs)

    argv = ['llm_agent.py', '--provider', 'fake', '--model', 'openai.gpt-5.6-fake',
        '--config', str(episode), '--seed', '9001', '--architecture', architecture,
        '--synchronous', '--no-realtime', '--sync-tool-mode', 'nonblocking',
        '--economy-tools', '--latency-replay-rate', '8',
        '--injected-latency-file', str(pool), '--max-steps', '32',
        '--max-steps-scope', 'team', '--final-snapshot', 'on', '--step-log', str(trace)]
    output = io.StringIO()
    with mock.patch.object(llm_agent, 'FakeResponsesClient', Client), \
            mock.patch.object(sys, 'argv', argv), \
            mock.patch.dict(os.environ, THAW_METRICS_PATH=str(metrics)), \
            contextlib.redirect_stdout(output):
        llm_agent.main()
    log.write_text(output.getvalue())
    rows = [json.loads(line) for line in trace.read_text().splitlines()]
    assert rows[0]['economy_tools'] is True
    assert 'STORAGE AND RECIPE TOOLS' in rows[0]['system_prompt']
    commands = [r for r in rows if r.get('dispatched') and r.get('action_name') in llm_agent.COMMAND_TOOLS]
    assert {'store_raw', 'take_raw', 'process', 'deposit'} <= {r['action_name'] for r in commands}
    assert all(r['action_valid'] for r in commands)
    assert all(r.get('latency_advanced_ticks') == 2 for r in commands)
    if architecture == 'per-agent':
        assert {r['agent_id'] for r in commands if r['action_name'] == 'store_raw'} == {0}
        assert {r['agent_id'] for r in commands if r['action_name'] == 'take_raw'} == {1}
    assert any(r['action_name'] == 'process' and json.loads(r['tool_args_json']).get('recipe_id')
               == 'geothermal_ore_to_fuel_rod' for r in commands)
    assert any(slot['item'] == 'FuelRod' and slot['quantity'] > 0
               for r in rows if r.get('tool_result_content')
               for slot in json.loads(r['tool_result_content']).get('agent', {}).get('inventory', []))
    session = replay_session.load_session(trace, result=log, metrics=metrics)
    replay = replay_session.replay_session(session, sim_binary=binary)
    assert replay['passed'], replay
    assert {'metrics', 'snapshot'} <= set(replay['references'])
    assert replay['seat_commands'] == 0
    from tools.experiments import behavior_metrics, episode_metrics, run_observed_latency_reference
    header, steps = behavior_metrics.read_trace(trace)
    features, _ = behavior_metrics.trace_features(header, steps, None)
    assert features['dispatch_rows_trace'] == len(commands)
    assert features['dispatch_turns_trace'] == len(commands)
    assert episode_metrics.summarize_episode(trace, metrics)['dispatch_turns'] == len(commands)
    assert run_observed_latency_reference.cadence(rows, 80)['team']['commands'] == len(commands)


@pytest.mark.parametrize('name,arguments,preflight', [
    ('store_raw', {'agent_id': 999, 'slot': 0}, True),
    ('take_raw', {'agent_id': 999, 'cache_slot': 0}, True),
    ('take_raw', {'agent_id': 0, 'cache_slot': 0}, False),
])
def test_storage_refusals_keep_errors_distinct_from_simulator_rejections(
        tmp_path, name, arguments, preflight):
    try:
        binary = sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip('build a matching simulator first')
    from tools import e1_shared_cache_handoff as handoff

    config = handoff.build_episode(handoff.load_fixture())
    config['max_ticks'] = 40
    episode = tmp_path / 'refusal.toml'
    episode.write_text(toml.dumps(config))
    trace, metrics, log = [tmp_path / n for n in ('trace.jsonl', 'metrics.bin', 'runner.log')]

    class Policy:
        def __init__(self):
            self.calls = 0

        def __call__(self, kwargs, call_index):
            if is_summary_request(kwargs):
                return summary_result()
            self.calls += 1
            tool, args = (name, arguments) if self.calls == 2 else ('observe', {'agent_id': 0})
            return PolicyResult(output=[function_call_item(str(self.calls), tool, args)])

    base = llm_agent.FakeResponsesClient

    class Client(base):
        def __init__(self, policy, *args, **kwargs):
            super().__init__(Policy(), *args, **kwargs)

    argv = ['llm_agent.py', '--provider', 'fake', '--model', 'openai.gpt-5.6-fake',
        '--config', str(episode), '--seed', '9001', '--architecture', 'centralized',
        '--synchronous', '--no-realtime', '--sync-tool-mode', 'nonblocking',
        '--economy-tools', '--assigned-latency-ticks', '2', '--max-steps', '4',
        '--final-snapshot', 'on', '--step-log', str(trace)]
    output = io.StringIO()
    with mock.patch.object(llm_agent, 'FakeResponsesClient', Client), \
            mock.patch.object(sys, 'argv', argv), \
            mock.patch.dict(os.environ, THAW_METRICS_PATH=str(metrics)), \
            contextlib.redirect_stdout(output):
        llm_agent.main()
    log.write_text(output.getvalue())
    rows = [json.loads(line) for line in trace.read_text().splitlines()]
    row = next(r for r in rows if r.get('action_name') == name)
    assert row['action_valid'] is False
    assert row['dispatched'] is (not preflight)
    assert row['assigned_charge_ticks'] == (0 if preflight else 2)
    content = json.loads(row['tool_result_content'])
    if preflight:
        assert row['action_result'] == 'tool_error'
        assert content['error'] == 'agent_id_out_of_range'
        assert '999' in content['message']
        assert 'agent' not in content and 'tick' not in content
        assert 'tick_before' not in row['tool_metadata'] and 'tick_after' not in row['tool_metadata']
    else:
        assert row['action_result'] == 'failed_precondition'
        assert content['agent']['id'] == 0
    session = replay_session.load_session(trace, result=log, metrics=metrics)
    replay = replay_session.replay_session(session, sim_binary=binary)
    assert replay['passed'], replay
    assert {'metrics', 'snapshot'} <= set(replay['references'])
    from tools.experiments import behavior_metrics, run_observed_latency_reference
    header, steps = behavior_metrics.read_trace(trace)
    analyzed, _ = behavior_metrics.dispatch_features_trace(steps, None, header=header)
    assert analyzed['dispatch_rows'] == (0 if preflight else 1)
    assert run_observed_latency_reference.cadence(rows, 40)['team']['commands'] == (0 if preflight else 1)
