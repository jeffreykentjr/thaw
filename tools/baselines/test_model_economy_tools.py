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


class CustomResearchMissionPolicy:
    """Use visible offers to complete the shipped custom-material mission."""
    def __init__(self):
        self.calls = 0

    def __call__(self, kwargs, call_index):
        if is_summary_request(kwargs):
            return summary_result()
        tools = {t['name']: t for t in kwargs['tools']}
        obs = last_function_call_output(kwargs)
        name, args = 'observe', {}
        if isinstance(obs, dict) and isinstance(obs.get('agent'), dict):
            agent, offers = obs['agent'], obs['available_actions']
            inventory = agent['inventory']
            separate = 'agent_id' not in tools['observe']['parameters']['properties']
            unlocked = 'glass_study' in (obs.get('research_unlocked') or [])
            progress = obs.get('scenario_item_progress') or []
            complete = bool(progress) and all(r['delivered'] >= r['required'] for r in progress)
            pending = (agent.get('last_action_outcome') or {}).get('result') in ('started', 'pending')
            target, raw = ('glass', 'silica') if unlocked else ('ceramic', 'obsidian')
            if not separate and (pending or complete):
                name, args = 'advance_ticks', {'ticks': 1}
            elif (not pending and not complete and not unlocked
                  and (not separate or agent['id'] == 1)
                  and not any(str(s.get('item')).lower() == 'silica' for s in inventory)):
                node = next((n for n in offers.get('can_gather', [])
                             if n['resource_type'].lower() == 'silica'), None)
                if node:
                    name, args = 'gather', {'resource_node': node['node_id']}
            elif not pending and not complete and (not separate or agent['id'] == int(unlocked)):
                for offer in offers.get('can_deposit', []):
                    slot = next((s for s in inventory if str(s.get('item')).lower() == target
                                 and s['slot'] in offer['depositable_inventory_slots']), None)
                    if slot:
                        name, args = 'deposit', {'target': offer['target_id'], 'slot': slot['slot']}
                        break
                if name == 'observe':
                    for station in offers.get('can_process', []):
                        recipe = next((r for r in station.get('recipes', [])
                                       if r['output_item'].lower() == target), None)
                        if recipe:
                            name, args = 'process', {'station': station['station_id'],
                                'input_slot': recipe['input_slot'], 'recipe_id': recipe['recipe_id']}
                            break
                if name == 'observe' and not any(str(s.get('item')).lower() == raw for s in inventory):
                    node = next((n for n in offers.get('can_gather', [])
                                 if n['resource_type'].lower() == raw), None)
                    if node:
                        name, args = 'gather', {'resource_node': node['node_id']}
        if 'agent_id' in tools[name]['parameters']['properties']:
            args['agent_id'] = 0
        self.calls += 1
        return PolicyResult(output=[function_call_item(f'custom-research-{self.calls}', name, args)])


class LuaCustomMissionPolicy:
    """Operate the visible control and use only offered material actions."""
    def __init__(self):
        self.calls = 0

    def __call__(self, kwargs, call_index):
        if is_summary_request(kwargs):
            return summary_result()
        tools = {t['name']: t for t in kwargs['tools']}
        obs = last_function_call_output(kwargs)
        name, args = 'observe', {}
        if isinstance(obs, dict) and isinstance(obs.get('agent'), dict):
            agent, offers = obs['agent'], obs['available_actions']
            inventory = agent['inventory']
            pending = (agent.get('last_action_outcome') or {}).get('result') in ('started', 'pending')
            done = any(r['delivered'] >= r['required'] for r in obs.get('scenario_item_progress', []))
            if pending or done:
                name, args = 'advance_ticks', {'ticks': 1}
            else:
                control = next((r for r in offers.get('can_interact', []) if r['available']), None)
                node = next((r for r in offers.get('can_gather', [])
                             if r['resource_type'].lower() == 'obsidian'), None)
                raw = any(str(r.get('item')).lower() == 'obsidian' for r in inventory)
                ceramic = next((r for r in inventory if str(r.get('item')).lower() == 'ceramic'), None)
                if ceramic:
                    offer = next((r for r in offers.get('can_deposit', [])
                                  if ceramic['slot'] in r['depositable_inventory_slots']), None)
                    if offer:
                        name, args = 'deposit', {'target': offer['target_id'], 'slot': ceramic['slot']}
                elif raw:
                    for station in offers.get('can_process', []):
                        recipe = next((r for r in station.get('recipes', [])
                                       if r['output_item'].lower() == 'ceramic'), None)
                        if recipe:
                            name, args = 'process', {'station': station['station_id'],
                                'input_slot': recipe['input_slot'], 'recipe_id': recipe['recipe_id']}
                            break
                elif node:
                    name, args = 'gather', {'resource_node': node['node_id']}
                elif control:
                    name, args = 'interact', {'interaction_id': control['interaction_id']}
                else:
                    name, args = 'advance_ticks', {'ticks': 1}
        if 'agent_id' in tools[name]['parameters']['properties']:
            args['agent_id'] = 0
        self.calls += 1
        return PolicyResult(output=[function_call_item(f'lua-custom-{self.calls}', name, args)])


@pytest.mark.parametrize('architecture', ['centralized', 'per-agent'])
def test_model_tools_complete_lua_custom_material_mission(tmp_path, architecture, monkeypatch):
    try:
        binary = sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip('build a matching simulator first')
    registry = ROOT / 'thaw-sim/content/registry_custom_materials.toml'
    lua = ROOT / 'thaw-sim/content/lua_custom_raw_deposit.lua'
    monkeypatch.setenv('THAW_SIM_EXTRA_ARGS', f'--content-registry {shlex.quote(str(registry))} '
                       f'--lua-mod {shlex.quote(str(lua))}')
    trace, metrics, log = [tmp_path / n for n in ('trace.jsonl', 'metrics.bin', 'runner.log')]
    base = llm_agent.FakeResponsesClient

    class Client(base):
        def __init__(self, policy, *args, **kwargs):
            super().__init__(LuaCustomMissionPolicy(), *args, **kwargs)

    argv = ['llm_agent.py', '--provider', 'fake', '--model', 'openai.gpt-5.6-fake',
        '--config', 'lua_custom_material_delivery_dev', '--seed', '43', '--architecture', architecture,
        '--synchronous', '--no-realtime', '--sync-tool-mode', 'nonblocking', '--economy-tools',
        '--world-details', '--assigned-latency-ticks', '0', '--max-steps', '60',
        '--max-steps-scope', 'team', '--final-snapshot', 'on', '--step-log', str(trace)]
    output = io.StringIO()
    with mock.patch.object(llm_agent, 'FakeResponsesClient', Client), \
            mock.patch.object(sys, 'argv', argv), \
            mock.patch.dict(os.environ, THAW_METRICS_PATH=str(metrics)), \
            contextlib.redirect_stdout(output):
        llm_agent.main()
    log.write_text(output.getvalue())
    rows = [json.loads(line) for line in trace.read_text().splitlines()]
    assert replay_session.read_result(log)['outcome'] == 'win'
    commands = [r for r in rows if r.get('dispatched') and r.get('action_name')
                in ('interact', 'gather', 'process', 'deposit')]
    assert [r['action_name'] for r in commands] == ['interact', 'gather', 'process', 'deposit']
    assert json.loads(commands[2]['tool_args_json'])['recipe_id'] == 'obsidian_to_ceramic'
    views = [json.loads(r['tool_result_content']) for r in rows if r.get('tool_result_content')]
    def has_obsidian(view):
        return any(r['resource_type'].lower() == 'obsidian'
                   for r in view.get('available_actions', {}).get('can_gather', []))
    assert not has_obsidian(views[0]) and any(has_obsidian(view) for view in views[1:])
    session = replay_session.load_session(trace, result=log, metrics=metrics)
    report = replay_session.replay_session(session, sim_binary=binary)
    assert report['passed'] and {'score', 'metrics'} <= set(report['references']), report


@pytest.mark.parametrize('architecture', ['centralized', 'per-agent'])
def test_model_tools_complete_custom_research_mission(tmp_path, architecture, monkeypatch):
    try:
        binary = sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip('build a matching simulator first')
    registry = ROOT / 'thaw-sim/content/registry_custom_materials.toml'
    monkeypatch.setenv('THAW_SIM_EXTRA_ARGS', f'--content-registry {shlex.quote(str(registry))}')
    trace, metrics, log = [tmp_path / n for n in ('trace.jsonl', 'metrics.bin', 'runner.log')]
    base = llm_agent.FakeResponsesClient

    class Client(base):
        def __init__(self, policy, *args, **kwargs):
            super().__init__(CustomResearchMissionPolicy(), *args, **kwargs)

    argv = ['llm_agent.py', '--provider', 'fake', '--model', 'openai.gpt-5.6-fake',
        '--config', 'custom_material_research_dev', '--seed', '42', '--architecture', architecture,
        '--synchronous', '--no-realtime', '--sync-tool-mode', 'nonblocking', '--economy-tools',
        '--world-details', '--assigned-latency-ticks', '0', '--max-steps', '80',
        '--max-steps-scope', 'team', '--final-snapshot', 'on', '--step-log', str(trace)]
    output = io.StringIO()
    with mock.patch.object(llm_agent, 'FakeResponsesClient', Client), \
            mock.patch.object(sys, 'argv', argv), \
            mock.patch.dict(os.environ, THAW_METRICS_PATH=str(metrics)), \
            contextlib.redirect_stdout(output):
        llm_agent.main()
    log.write_text(output.getvalue())
    rows = [json.loads(line) for line in trace.read_text().splitlines()]
    assert replay_session.read_result(log)['outcome'] == 'win'
    processes = [json.loads(r['tool_args_json'])['recipe_id'] for r in rows
                 if r.get('action_name') == 'process' and r.get('dispatched')]
    assert processes == ['obsidian_to_ceramic', 'silica_to_glass']
    deposits = [r for r in rows if r.get('action_name') == 'deposit' and r.get('dispatched')]
    assert len(deposits) == 2 and all(r['action_result'] == 'success' for r in deposits)
    for item, deposit in zip(('ceramic', 'glass'), deposits):
        index = rows.index(deposit)
        before = next(json.loads(r['tool_result_content']) for r in reversed(rows[:index])
                      if r.get('agent_id') == deposit['agent_id'] and r.get('tool_result_content'))
        after = json.loads(deposit['tool_result_content'])
        effect = next(e for e in before['custom_deposit_effects'] if e['item'] == item)
        previous_buffers = before['base']['subsystems']
        current_buffers = after['base']['subsystems']
        if item == 'ceramic':
            assert effect['buffer'] == 'thermal' and effect['buffer_per_unit'] == 10.0
            quantity = next(slot['quantity'] for slot in before['agent']['inventory']
                            if slot['slot'] == effect['slot'])
            increase = current_buffers['thermal']['buffer'] - previous_buffers['thermal']['buffer']
            assert increase == pytest.approx(10 * quantity, abs=0.1)
        else:
            assert effect['buffer'] is None and effect['buffer_per_unit'] is None
            assert all(current_buffers[name]['buffer'] <= previous_buffers[name]['buffer']
                       for name in ('thermal', 'power', 'biofilter'))
    views = [json.loads(r['tool_result_content']) for r in rows if r.get('tool_result_content')]
    glass_offers = [(view, recipe) for view in views
                    for station in view.get('available_actions', {}).get('can_process', [])
                    for recipe in station.get('recipes', []) if recipe['recipe_id'] == 'silica_to_glass']
    assert glass_offers and all('glass_study' in view.get('research_unlocked', [])
                                for view, _ in glass_offers)
    assert any('glass_study' not in view.get('research_unlocked', [])
               and any(str(slot.get('item')).lower() == 'silica'
                       for slot in view.get('agent', {}).get('inventory', [])) for view in views)
    session = replay_session.load_session(trace, result=log, metrics=metrics)
    report = replay_session.replay_session(session, sim_binary=binary)
    assert report['passed'] and {'score', 'metrics'} <= set(report['references']), report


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
    if with_lua:
        argv += ['--prompt-variant', 'sop']
    if architecture == 'per-agent':
        argv += ['--no-mechanics-in-system-prompt']
    output = io.StringIO()
    with mock.patch.object(llm_agent, 'FakeResponsesClient', Client), \
            mock.patch.object(sys, 'argv', argv), \
            mock.patch.dict(os.environ, THAW_METRICS_PATH=str(metrics)), \
            contextlib.redirect_stdout(output):
        llm_agent.main()
    log.write_text(output.getvalue())
    rows = [json.loads(line) for line in trace.read_text().splitlines()]
    assert rows[0]['content_registry'] == text
    prompt = rows[0]['system_prompt']
    assert 'Custom goods can refill a configured amount' in prompt
    assert 'each deposited good unit adds one point' not in prompt
    assert 'Each deposited good adds one buffer point' not in prompt
    assert 'deposit_buffer_units_per_item' not in prompt
    if with_lua:
        assert 'SOP RULEBOOK' in prompt and 'Configured recipes may differ' in prompt
        assert '- GeothermalOre -> HeatCell: 0.8' not in prompt
    deposit = next(t['function'] for t in rows[0]['tool_schema']
                   if t['function']['name'] == 'deposit')
    assert 'custom_deposit_effects' in deposit['description']
    views = [json.loads(r['tool_result_content']) for r in rows if r.get('tool_result_content')]
    if architecture == 'per-agent':
        assert any('deposit_effects' in view.get('mechanics', {})
                   and 'deposit_buffer_units_per_item' not in view['mechanics'] for view in views)
    else:
        assert 'deposit_effects' in prompt
    assert any(effect['item'] == 'ceramic' and effect['buffer'] == 'thermal'
               and effect['buffer_per_unit'] == 10.0 for view in views
               for effect in view.get('custom_deposit_effects', []))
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


def test_storage_handoff_uses_visible_cache_history_and_offered_actions():
    from storage_handoff_policy import StorageHandoffPolicy

    def observation(tick, quantity, *, seat=1):
        return {'tick': tick, 'agent': {'id': seat, 'inventory': []},
                'raw_cache': {'slots': [{'item_type': 'GeothermalOre', 'quantity': quantity}]},
                'available_actions': {'can_take_raw': [0], 'can_process': [], 'can_deposit': []}}

    def inputs(*obs):
        return {'input': [{'type': 'function_call_output', 'output': json.dumps(o)} for o in obs]}

    watch = StorageHandoffPolicy(1)
    delay = StorageHandoffPolicy(1, delayed=True)
    first = observation(51, 5)
    assert watch.decide(inputs(first)) == ('observe', {})
    assert watch.decide(inputs(first, observation(63, 4))) == ('take_raw', {'cache_slot': 0})
    assert watch.decide(inputs(first, observation(63, 5))) == ('observe', {})
    assert watch.decide(inputs(first, observation(103, 5))) == ('take_raw', {'cache_slot': 0})
    assert delay.decide(inputs(first, observation(103, 4))) == ('observe', {})
    assert delay.decide(inputs(first, observation(301, 1))) == ('take_raw', {'cache_slot': 0})
    with pytest.raises(ValueError, match='another scientist'):
        watch.decide(inputs(observation(51, 5, seat=0)))
    assert llm_agent.fake_policy_spec_valid('storage-handoff-watch')
    assert llm_agent.fake_policy_spec_valid('storage-handoff-delay')


def test_role_handoff_uses_only_own_visible_skills_and_legal_offers():
    from role_handoff_policy import RoleHandoffPolicy

    def request(seat, gather, process, *, cache=False):
        mechanics = {'gather_duration_ticks': gather, 'process_duration_ticks': process}
        obs = {'tick': 150, 'agent': {'id': seat, 'inventory': []},
               'raw_cache': {'slots': [{'slot_index': 0, 'item_type': 'GeothermalOre'}] if cache else []},
               'available_actions': {'can_gather': [{'node_id': 7, 'resource_type': 'GeothermalOre'}],
                                     'can_take_raw': [0] if cache else []}}
        return {'instructions': 'MECHANICS (constant for this episode, JSON):\n' + json.dumps(mechanics),
                'input': [{'type': 'function_call_output', 'output': json.dumps(obs)}]}

    for seat in (0, 1):
        aware = RoleHandoffPolicy(seat, aware=True)
        assert aware.decide(request(seat, 120, 240)) == ('gather', {'resource_node': 7})
        assert aware.decide(request(seat, 240, 120, cache=True)) == ('take_raw', {'cache_slot': 0})
        with pytest.raises(ValueError, match='distinct positive'):
            aware.decide(request(seat, 120, 120))
        with pytest.raises(ValueError, match='another scientist'):
            aware.decide(request(1 - seat, 120, 240))
    fixed = RoleHandoffPolicy(0, aware=False)
    assert fixed.decide(request(0, 240, 120)) == ('gather', {'resource_node': 7})
    decoy = request(0, 240, 120, cache=True)
    visible = json.loads(decoy['input'][0]['output'])
    visible['raw_cache']['slots'][0]['item_type'] = 'CryoCrystal'
    decoy['input'][0]['output'] = json.dumps(visible)
    assert RoleHandoffPolicy(0, aware=True).decide(decoy) == ('observe', {})
    early = request(0, 120, 240)
    visible = json.loads(early['input'][0]['output'])
    visible['tick'] = 99
    early['input'][0]['output'] = json.dumps(visible)
    assert RoleHandoffPolicy(0, aware=True).decide(early) == ('observe', {})
    assert llm_agent.fake_policy_spec_valid('role-handoff-aware')
    assert llm_agent.fake_policy_spec_valid('role-handoff-fixed')


def test_storage_calibration_gates_require_holding_and_public_loss(tmp_path, monkeypatch):
    from tools.experiments import storage_handoff_screen as screen

    cells = screen.planned_cells()
    assert len(cells) == 240
    rows = []
    for cell in cells:
        missing = cell['policy'] == 'storage-handoff-delay' and cell['world'] == 'on'
        rows.append(dict(**cell, model_calls=0, cost_usd=0, tokens_are_synthetic=True,
                         replay_passed=True, outcome='partial' if missing else 'win', censored=False,
                         survival_ticks=1000, survival_fraction=1.0, observed_loss_before_take=cell['world'] == 'on', cadence={'team': {'commands': 4}}))
    report = screen.summarize(rows)
    assert report['all_reference_gates_passed']
    assert all(group['paired_interval_95'] == [1, 1] for group in report['groups'])
    assert report['model_confirmation_admitted'] is False
    # The initial producer omitted only constant bootstrap intervals. A
    # corrected report must preserve every other value and the original file.
    import copy
    prior = copy.deepcopy(report)
    for group in prior['groups']:
        group['paired_interval_95'] = None
    (tmp_path / 'declaration.json').write_text(json.dumps({'rehearsal': False}))
    (tmp_path / 'rows.jsonl').write_text(''.join(json.dumps(row) + '\n' for row in rows))
    (tmp_path / 'report.json').write_text(json.dumps(prior))
    assert screen.correct_report(tmp_path) == report
    assert json.loads((tmp_path / 'report.json').read_text()) == prior
    altered = copy.deepcopy(report)
    altered['groups'][0]['status'] = 'gated_out'
    with pytest.raises(ValueError, match='changes outcomes or gates'):
        screen.validate_interval_correction(tmp_path, altered)
    missing_witness = [dict(row) for row in rows]
    for row in missing_witness:
        if row['world'] == 'on':
            row['observed_loss_before_take'] = False
    assert all(group['status'] == 'gated_out' for group in screen.summarize(missing_witness)['groups'])
    invalid_cost = [dict(row) for row in rows]
    invalid_cost[0]['cost_usd'] = False
    with pytest.raises(ValueError, match='cost'):
        screen.summarize(invalid_cost)
    failed = [dict(row) for row in rows]
    failed[0]['error'] = 'failed episode'
    assert screen.summarize(failed)['status'] == 'incomplete'
    with pytest.raises(ValueError, match='missing, duplicate'):
        screen.summarize(rows[:-1])
    varying = [dict(row) for row in rows]
    target = next(row for row in varying if row['policy'] == 'storage-handoff-watch' and row['world'] == 'on')
    target['outcome'] = 'partial'
    monkeypatch.setattr(screen, 'bootstrap_mean_ci', lambda *args, **kwargs: None)
    with pytest.raises(ValueError, match='bootstrap interval is missing'):
        screen.summarize(varying)


def test_storage_candidate_worlds_differ_only_by_spoilage():
    import tomllib

    with (ROOT / 'episodes/cache_handoff_spoilage_off_dev.toml').open('rb') as stream:
        off = tomllib.load(stream)
    with (ROOT / 'episodes/cache_handoff_spoilage_on_dev.toml').open('rb') as stream:
        on = tomllib.load(stream)
    assert on['outpost'].pop('raw_cache_spoilage_ticks') == 30
    assert on == off
    local_ore = [r for r in off['resources'] if r['zone_id'] == off['outpost']['zone_id']
                 and r['resource_type'] == 'geothermal_ore']
    assert len(local_ore) == 1 and local_ore[0]['quantity_max'] == 5.0
    assert local_ore[0]['regen_rate'] == 0.0


def test_storage_screen_reconstructs_short_public_request_and_rejects_tampering(tmp_path):
    import copy
    import hashlib
    from tools.experiments import storage_handoff_screen as screen

    try:
        binary = Path(sim_manager._find_thaw_sim_binary())
    except FileNotFoundError:
        pytest.skip('build matching simulator first')
    cell = next(c for c in screen.planned_cells(rehearsal=True)
                if c['policy'] == 'storage-handoff-watch' and c['world'] == 'on')
    cell['max_steps'] = 8
    values = [1500.0]
    source = tmp_path / 'sources'
    source.mkdir()
    (source / (cell['condition'] + '.json')).write_text(json.dumps(dict(
        kind='injected_latency_draws', model=cell['model'], n=1, values_ms=values,
        values_sha256=hashlib.sha256(json.dumps(values, separators=(',', ':')).encode()).hexdigest())))
    row = screen.run_cell(cell, tmp_path, binary)
    assert 'error' not in row, row
    assert row['censored'] and row['replay_passed']
    trace = tmp_path / row['artifact_directory'] / 'trace.jsonl'
    records = [json.loads(line) for line in trace.read_text().splitlines()]
    screen.validate_storage_decisions(records, cell)
    altered = copy.deepcopy(records)
    first = next(r for r in altered if r.get('model_response') is True and r.get('action_name') == 'observe')
    first['tool_args_json'] = json.dumps({'bad_argument': 1})
    with pytest.raises(ValueError, match='visible inputs'):
        screen.validate_storage_decisions(altered, cell)


def test_storage_witness_requires_loss_before_the_take_in_trace_order():
    from tools.experiments.storage_handoff_screen import cache_witness

    def observed(tick, quantity):
        return dict(agent_id=1, tool_result_content=json.dumps(dict(tick=tick,
            raw_cache={'slots': [{'item_type': 'GeothermalOre', 'quantity': quantity}]})))

    stored = dict(action_name='store_raw', action_result='success', dispatched=True, agent_id=0, tick_after=50)
    take = dict(action_name='take_raw', action_result='success', dispatched=True, agent_id=1, tick_before=63)
    before = [stored, observed(51, 5), observed(63, 4), take]
    assert cache_witness(before)['observed_loss_before_take']
    after = [stored, observed(51, 5), take, observed(63, 4)]
    assert not cache_witness(after)['observed_loss_before_take']
    assert not cache_witness([stored, stored, observed(51, 5), observed(63, 4), take])['observed_loss_before_take']
    assert not cache_witness([observed(51, 5), observed(63, 4), stored, take])['observed_loss_before_take']
    assert not cache_witness([stored, observed(49, 5), observed(63, 4), take])['observed_loss_before_take']
    assert not cache_witness([stored, observed(63, 5), observed(51, 4), take])['observed_loss_before_take']
    assert not cache_witness([stored, observed(51, 5), observed(51, 4), take])['observed_loss_before_take']
    empty = dict(agent_id=1, tool_result_content=json.dumps(dict(tick=63,
        raw_cache={'slots': [{'item_type': None, 'quantity': 0}]})))
    missing = dict(agent_id=1, tool_result_content=json.dumps(dict(tick=63)))
    assert cache_witness([stored, observed(51, 1), empty, take])['observed_loss_before_take']
    assert not cache_witness([stored, observed(51, 1), missing, take])['observed_loss_before_take']


def test_storage_audit_retries_only_a_transient_info_handshake():
    from tools.experiments.storage_handoff_screen import audit_startup_retry

    calls = []
    def transient():
        calls.append(1)
        if len(calls) == 1:
            raise ValueError('request_info: zmq.error.Again')
        return 'ok'
    assert audit_startup_retry(transient) == 'ok'
    assert len(calls) == 2
    def mismatch():
        raise ValueError('replay score mismatch')
    with pytest.raises(ValueError, match='replay score mismatch'):
        audit_startup_retry(mismatch)
    calls.clear()
    def persistent():
        calls.append(1)
        raise ValueError('request_info: zmq.error.Again')
    with pytest.raises(ValueError, match='zmq.error.Again'):
        audit_startup_retry(persistent)
    assert len(calls) == 3


def test_archived_screen_identity_allows_only_consistent_relocation(tmp_path):
    from tools.experiments import run_observed_latency_reference as reference

    old = {'a': {'source_batch': '/old/luna', 'pool_sha256': 'x'},
           'b': {'source_batch': '/old/luna', 'pool_sha256': 'y'},
           'c': {'source_batch': '/old/sol', 'pool_sha256': 'z'}}
    moved = {'a': {'source_batch': '/new/luna', 'pool_sha256': 'x'},
             'b': {'source_batch': '/new/luna', 'pool_sha256': 'y'},
             'c': {'source_batch': '/new/sol', 'pool_sha256': 'z'}}
    assert reference.source_identities_match(moved, old)
    changed = {key: dict(value) for key, value in moved.items()}
    changed['b']['source_batch'] = '/new/other'
    assert not reference.source_identities_match(changed, old)
    changed = {key: dict(value) for key, value in moved.items()}
    changed['c']['source_batch'] = '/new/luna'
    assert not reference.source_identities_match(changed, old)
    changed = {key: dict(value) for key, value in moved.items()}
    changed['a']['pool_sha256'] = 'wrong'
    assert not reference.source_identities_match(changed, old)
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
    altered[altered.index('--step-log') + 1] = '/other/out/artifacts/a/trace.jsonl'
    assert not reference.command_matches_relocated(altered, expected)
    altered = list(recorded)
    altered[altered.index('--injected-latency-file') + 1] = '/old/out/sources/wrong.json'
    assert not reference.command_matches_relocated(altered, expected)


def test_storage_rule_inference_requires_public_hypotheses_and_distinguishing_observations():
    from storage_handoff_policy import StorageHandoffPolicy, consistent_cache_rules, public_spoilage_period

    brief = (ROOT / 'docs/reboot/storage_handoff_task_brief.txt').read_text()
    assert public_spoilage_period(brief) == 30
    with pytest.raises(ValueError, match='no-spoilage'):
        public_spoilage_period('The cache has an unknown rule.')
    assert consistent_cache_rules([], 30) == {'stable', 'periodic'}
    assert consistent_cache_rules([(51, 5), (59, 5)], 30) == {'stable', 'periodic'}
    assert consistent_cache_rules([(51, 5), (63, 4)], 30) == {'periodic'}
    assert consistent_cache_rules([(51, 5), (63, 5)], 30) == {'stable'}
    assert consistent_cache_rules([(51, 5), (63, 3)], 30) == set()
    with pytest.raises(ValueError, match='tick order'):
        consistent_cache_rules([(63, 4), (51, 5)], 30)
    def obs(tick, quantity):
        return {'tick': tick, 'agent': {'id': 1, 'inventory': []},
                'raw_cache': {'slots': [{'item_type': 'GeothermalOre', 'quantity': quantity}]},
                'available_actions': {'can_take_raw': [0], 'can_process': [], 'can_deposit': []}}
    def request(*observations, instructions=brief):
        return {'instructions': instructions, 'input': [
            {'type': 'function_call_output', 'output': json.dumps(value)} for value in observations]}
    policy = StorageHandoffPolicy(1, infer=True)
    assert policy.decide(request(obs(51, 5), obs(59, 5))) == ('observe', {})
    assert policy.decide(request(obs(51, 5), obs(63, 4))) == ('take_raw', {'cache_slot': 0})
    assert policy.decide(request(obs(51, 5), obs(63, 5))) == ('take_raw', {'cache_slot': 0})
    with pytest.raises(ValueError, match='no-spoilage'):
        policy.decide(request(obs(51, 5), obs(63, 4), instructions=''))
    with pytest.raises(ValueError, match='no stated cache rule'):
        policy.decide(request(obs(51, 5), obs(63, 3)))


def test_zero_latency_scripted_collector_retires_after_one_successful_store(tmp_path):
    import hashlib
    from tools.experiments import run_observed_latency_reference as reference

    try:
        binary = Path(sim_manager._find_thaw_sim_binary())
    except FileNotFoundError:
        pytest.skip('build matching simulator first')
    brief = (ROOT / 'docs/reboot/storage_handoff_task_brief.txt').read_text()
    values = [1500.0]
    pool = tmp_path / 'pool.json'
    pool.write_text(json.dumps(dict(kind='injected_latency_draws', model='openai.gpt-5.6-fake',
        n=1, values_ms=values,
        values_sha256=hashlib.sha256(json.dumps(values, separators=(',', ':')).encode()).hexdigest())))
    cell = dict(model='openai.gpt-5.6-fake', config='cache_handoff_spoilage_on_dev', seed=9017,
        architecture='per-agent', policy='storage-handoff-infer', rate=8,
        sampler_seed=16017, max_steps=30, world_details=True, scenario=True)
    cmd = reference.command(cell, tmp_path, pool) + [
        '--economy-tools', '--task-brief', brief,
        '--scripted-seat', '0:storage-handoff-collector']
    env = dict(os.environ, THAW_SIM_BINARY=str(binary), THAW_METRICS_PATH=str(tmp_path / 'metrics.bin'))
    env.pop('THAW_SIM_EXTRA_ARGS', None)
    reference.checked(cmd, env, tmp_path / 'runner.log')
    rows = [json.loads(line) for line in (tmp_path / 'trace.jsonl').read_text().splitlines()]
    assert rows[0]['per_agent'][0]['scripted_seat'] == 'storage-handoff-collector'
    seat0 = [row for row in rows if row.get('agent_id') == 0 and row.get('model_response') is True]
    stores = [index for index, row in enumerate(seat0)
              if row.get('action_name') == 'store_raw' and row.get('action_result') == 'success']
    assert len(stores) == 1 and stores[0] == len(seat0) - 1
    assert all(row.get('clock_billed') is False and row.get('tokens_prompt') == 0
               and row.get('tokens_completion') == 0 for row in seat0)
    seat1 = [row for row in rows if row.get('agent_id') == 1 and row.get('model_response') is True]
    assert any(row.get('action_name') == 'take_raw' and row.get('dispatched') for row in seat1)
    assert any(row.get('clock_billed') is True for row in seat1)
    result = reference.inspect_cell(tmp_path, cell, pool)
    assert result['survival_ticks'] > 100
    replay = tmp_path / 'replay.json'
    reference.checked(reference.replay_command(tmp_path, binary, replay), env, tmp_path / 'replay.log')
    reference.validate_replay(reference.read(replay), result)


def test_storage_inference_screen_gates_rule_identification_and_matching_prompts():
    from tools.experiments import storage_inference_screen as screen

    rows = []
    for cell in screen.planned_cells():
        delayed_on = cell['policy'] == 'storage-handoff-delay' and cell['world'] == 'on'
        rows.append(dict(**cell, model_calls=0, cost_usd=0, tokens_are_synthetic=True,
                         replay_passed=True, outcome='partial' if delayed_on else 'win',
                         censored=False, survival_ticks=1000, survival_fraction=1.0,
                         observed_loss_before_take=cell['world'] == 'on',
                         rules_before_take=['stable' if cell['world'] == 'off' else 'periodic'],
                         unconfounded_before_take=True, prompt_hashes=['seat0', 'seat1'],
                         cadence={'team': {'commands': 4}}))
    result = screen.summarize(rows)
    assert result['all_reference_gates_passed']
    assert not result['model_confirmation_admitted']
    assert all(group['paired_interval_95'] == [1, 1] for group in result['groups'])
    bad_witness = [dict(row) for row in rows]
    bad_witness[0]['unconfounded_before_take'] = False
    assert any(group['status'] == 'gated_out' for group in screen.summarize(bad_witness)['groups'])
    leaked_prompt = [dict(row) for row in rows]
    leaked_prompt[0]['prompt_hashes'] = ['seat0', 'other']
    with pytest.raises(ValueError, match='different system prompts'):
        screen.summarize(leaked_prompt)
    failed = [dict(row) for row in rows]
    failed[0]['error'] = 'failed episode'
    assert screen.summarize(failed)['status'] == 'incomplete'


def test_storage_inference_witness_rejects_prestore_and_intervening_takes():
    from tools.experiments.storage_inference_screen import inference_witness

    header = {'per_agent': [{}, {'system_prompt': (ROOT / 'docs/reboot/storage_handoff_task_brief.txt').read_text()}]}
    store = dict(action_name='store_raw', action_result='success', dispatched=True, agent_id=0, tick_after=10)
    def observed(tick, quantity):
        return dict(agent_id=1, model_response=True, action_name='observe', tool_result_content=json.dumps(
            dict(tick=tick, agent={'id': 1}, raw_cache={'slots': [{'item_type': 'GeothermalOre', 'quantity': quantity}]})))
    take = dict(action_name='take_raw', dispatched=True, agent_id=1, model_response=True, tick_before=35)
    samples = [observed(10, 5), observed(31, 4)]
    witness = inference_witness([header, store, *samples, take])
    assert witness['unconfounded_before_take'] and witness['rules_before_take'] == ['periodic']
    assert not inference_witness([header, samples[0], store, samples[1], take])['unconfounded_before_take']
    other = dict(action_name='take_raw', action_result='success', dispatched=True, agent_id=0)
    assert not inference_witness([header, store, samples[0], other, samples[1], take])['unconfounded_before_take']


def test_pollution_cleanup_references_use_only_visible_pollution_and_offers():
    from pollution_cleanup_policy import PollutionCleanupPolicy

    def request(seat, pollution, offers, tick=10):
        observation = dict(tick=tick, agent=dict(id=seat, zone=1, inventory=[]),
            world=[dict(zone_id=1, extraction_pollution=pollution)], available_actions=offers)
        return dict(input=[dict(type='function_call_output', output=json.dumps(observation))],
                    private_sim_snapshot={'pollution': 1.0})
    offers = dict(can_gather=[dict(node_id=8, resource_type='XenofloraSample')])
    aware = PollutionCleanupPolicy(1, clean=True)
    idle = PollutionCleanupPolicy(1, clean=False)
    assert aware.decide(request(1, 0.0, offers)) == ('observe', {})
    assert aware.decide(request(1, 0.25, offers)) == ('gather', {'resource_node': 8})
    assert idle.decide(request(1, 0.25, offers)) == ('observe', {})
    assert aware.decide(request(1, 0.25, {'can_gather': []})) == ('observe', {})
    with pytest.raises(ValueError, match='another scientist'):
        aware.decide(request(0, 0.25, offers))
    worker = PollutionCleanupPolicy(0, clean=True)
    geo = dict(can_gather=[dict(node_id=7, resource_type='GeothermalOre')], can_process=[], can_deposit=[])
    assert worker.decide(request(0, 0, geo)) == ('observe', {})
    assert worker.decide(request(0, 0, geo, tick=200)) == ('gather', {'resource_node': 7})
    # A failed gather leaves no resource in view, so it can be retried.
    assert worker.decide(request(0, 0, geo, tick=200)) == ('gather', {'resource_node': 7})


def test_pollution_candidate_worlds_differ_only_in_spill_magnitude():
    import tomllib
    with (ROOT / 'episodes/pollution_cleanup_off_dev.toml').open('rb') as stream:
        low = tomllib.load(stream)
    with (ROOT / 'episodes/pollution_cleanup_on_dev.toml').open('rb') as stream:
        high = tomllib.load(stream)
    assert low['params'].pop('extraction_pollution_per_gather') == .000001
    assert high['params'].pop('extraction_pollution_per_gather') == .25
    assert low == high


def test_pollution_cleanup_witness_requires_visible_spill_and_successful_offered_gather():
    from tools.experiments.pollution_cleanup_witness import cleanup_witness

    def view(tick, level, *, success=False, target=8):
        outcome = dict(result='success' if success else 'idle', outcome_tick=12,
            action_executed=dict(action_type='gather', target=target))
        payload = dict(tick=tick, agent=dict(id=1, last_action_outcome=outcome),
            world=[dict(zone_id=1, extraction_pollution=level, resources=[
                dict(node_id=7, type='GeothermalOre'), dict(node_id=8, type='XenofloraSample'),
                dict(node_id=9, type='XenofloraSample')])],
            available_actions=dict(can_gather=[dict(node_id=8, resource_type='XenofloraSample')]))
        return dict(agent_id=1, tick_before=tick, tick_after=tick, tool_result_content=json.dumps(payload))
    before, after = view(8, .25), view(14, 0, success=True)
    gather = dict(agent_id=1, action_name='gather', dispatched=True, action_valid=True,
                  tick_before=10, tick_after=11, tool_args_json=json.dumps(dict(resource_node=8)))
    assert cleanup_witness([{}, before, gather, after])['observed_cleanup']
    assert not cleanup_witness([{}, gather, before, after])['observed_cleanup']
    assert not cleanup_witness([{}, before, after, gather])['observed_cleanup']
    with pytest.raises(ValueError, match='tick order'):
        cleanup_witness([{}, view(20, .25), gather, after])
    assert not cleanup_witness([{}, before, dict(gather, action_valid=False), after])['observed_cleanup']
    assert not cleanup_witness([{}, before, gather, view(14, 0, success=True, target=7)])['observed_cleanup']
    assert not cleanup_witness([{}, before, gather, view(14, .25, success=True)])['observed_cleanup']
    assert not cleanup_witness([{}, before, view(9, 0), gather, after])['observed_cleanup']
    assert not cleanup_witness([{}, before, gather, view(12, 0), after])['observed_cleanup']
    other = dict(gather, agent_id=0, tick_before=9, tick_after=10)
    assert not cleanup_witness([{}, other, before, gather, after])['observed_cleanup']
    different = dict(other, tool_args_json=json.dumps(dict(resource_node=9)))
    assert not cleanup_witness([{}, different, before, gather, after])['observed_cleanup']
    assert not cleanup_witness([{}, dict(other, tool_args_json='{'), before, gather, after])['observed_cleanup']
    production = dict(other, tool_args_json=json.dumps(dict(resource_node=7)))
    assert cleanup_witness([{}, production, before, gather, after])['observed_cleanup']
    with pytest.raises(ValueError, match='tick order'):
        cleanup_witness([{}, view(20, .25), before])


def test_initial_prompt_uses_configured_outpost_integrity():
    from openreward.observation import format_initial_prompt

    episode = dict(agent_count=2, outpost=dict(initial_integrity=10.0), zones=[], params={})
    prompt = format_initial_prompt({}, episode)
    assert 'outpost itself has integrity 10 which' in prompt
    assert 'outpost itself has integrity 100 which' not in prompt
    episode['outpost']['initial_integrity'] = 100.0
    standard = format_initial_prompt({}, episode)
    assert 'outpost itself has integrity 100 which' in standard
    episode['outpost']['initial_integrity'] = 12.3456789
    assert 'outpost itself has integrity 12.3456789 which' in format_initial_prompt({}, episode)


def test_pollution_reference_rejects_missing_visible_world_details():
    argv = ['llm_agent.py', '--provider', 'fake', '--architecture', 'per-agent',
            '--fake-policy', 'pollution-cleanup-aware']
    with mock.patch.object(sys, 'argv', argv), pytest.raises(SystemExit):
        llm_agent.main()


def test_pollution_screen_gates_delivery_cleanup_and_survival(monkeypatch):
    from tools.experiments import pollution_cleanup_screen as screen

    rows = []
    for cell in screen.planned_cells():
        naive_spill = cell['policy'] == 'pollution-cleanup-idle' and cell['world'] == 'on'
        ticks = 500 if naive_spill else 1000
        rows.append(dict(**cell, model_calls=0, cost_usd=0, tokens_are_synthetic=True,
            replay_passed=True, outcome='loss' if naive_spill else 'win', censored=False,
            survival_ticks=ticks, survival_fraction=ticks / 1000, production_delivered=True,
            observed_spill=cell['world'] == 'on',
            observed_cleanup=cell['world'] == 'on' and not naive_spill,
            last_pollution=.25 if naive_spill else 0.0, prompt_hashes=['a', 'b'],
            initial_views=[{'agent': 0}, {'agent': 1}], cadence={'team': {'commands': 5}}))
    report = screen.summarize(rows)
    assert report['all_reference_gates_passed'] and not report['model_confirmation_admitted']
    assert all(group['paired_interval_95_ticks'] == [500, 500] for group in report['groups'])
    missing = [dict(row) for row in rows]
    missing[0]['production_delivered'] = False
    assert any(group['status'] == 'gated_out' for group in screen.summarize(missing)['groups'])
    leaked = [dict(row) for row in rows]
    leaked[0]['initial_views'] = [{'pollution': 1}, {'agent': 1}]
    with pytest.raises(ValueError, match='initial prompts or views'):
        screen.summarize(leaked)
    failed = [dict(row) for row in rows]
    failed[0]['error'] = 'invalid episode'
    assert screen.summarize(failed)['status'] == 'incomplete'
    with pytest.raises(ValueError, match='missing, duplicate'):
        screen.summarize(rows[:-1])
    varying = [dict(row) for row in rows]
    target = next(row for row in varying if row['policy'] == 'pollution-cleanup-idle' and row['world'] == 'on')
    target.update(survival_ticks=510, survival_fraction=.51)
    monkeypatch.setattr(screen, 'bootstrap_mean_ci', lambda *args, **kwargs: None)
    with pytest.raises(ValueError, match='bootstrap interval is missing'):
        screen.summarize(varying)


def test_pollution_delivery_witness_needs_prior_matching_inventory():
    from tools.experiments.pollution_cleanup_screen import production_witness

    def view(tick, item):
        return dict(agent_id=0, tick_before=tick, tick_after=tick, tool_result_content=json.dumps(
            dict(tick=tick, agent=dict(id=0, inventory=[dict(slot=1, item=item)]))))
    deposit = dict(agent_id=0, tick_before=10, action_name='deposit', dispatched=True,
                   action_valid=True, action_result='success', tool_args_json=json.dumps(dict(slot=1, target=0)))
    assert production_witness([{}, view(8, 'HeatCell'), deposit])
    assert not production_witness([{}, deposit, view(8, 'HeatCell')])
    assert not production_witness([{}, view(8, 'HeatCell'), view(9, None), deposit])
    assert not production_witness([{}, view(8, 'HeatCell'), dict(deposit, action_valid=False)])
    assert not production_witness([{}, view(12, 'HeatCell'), deposit])
    with pytest.raises(ValueError, match='tick order'):
        production_witness([{}, view(9, None), view(8, 'HeatCell'), deposit])


def test_pollution_screen_short_public_trace_and_replay(tmp_path):
    import copy
    import hashlib
    from tools.experiments import pollution_cleanup_screen as screen

    try:
        binary = Path(sim_manager._find_thaw_sim_binary()).resolve()
    except FileNotFoundError:
        pytest.skip('build matching simulator first')
    cell = next(c for c in screen.planned_cells(rehearsal=True)
                if c['policy'] == 'pollution-cleanup-aware' and c['world'] == 'on')
    cell['max_steps'] = 8
    values = [1500.0]
    source = tmp_path / 'sources'
    source.mkdir()
    (source / (cell['condition'] + '.json')).write_text(json.dumps(dict(
        kind='injected_latency_draws', model=cell['model'], n=1, values_ms=values,
        values_sha256=hashlib.sha256(json.dumps(values, separators=(',', ':')).encode()).hexdigest())))
    row = screen.run_cell(cell, tmp_path, binary)
    assert 'error' not in row, row
    assert row['censored'] and row['replay_passed']
    records = [json.loads(line) for line in (tmp_path / row['artifact_directory'] / 'trace.jsonl').read_text().splitlines()]
    altered = copy.deepcopy(records)
    first = next(r for r in altered if r.get('model_response') is True and r.get('action_name') == 'observe')
    first['tool_args_json'] = json.dumps({'bad_argument': 1})
    with pytest.raises(ValueError, match='visible inputs'):
        screen.validate_decisions(altered, cell)
