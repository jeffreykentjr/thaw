"""The give_raw and publish_route model tools: offered only when the episode
enables the mechanic, charged as commands, and played end to end by the fake
provider (no model is called)."""
from __future__ import annotations

import contextlib
import io
import json
import os
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest import mock

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'tools/baselines'), str(ROOT)]
import llm_agent
from fake_responses_client import (PolicyResult, function_call_item,
    is_summary_request, last_function_call_output, summary_result)
from openreward import sim_manager
from tools.seat import replay_session

ROUTES = {'ttl_ticks': 12, 'max_entries': 2}


def _by_name(tools):
    return {t['function']['name']: t['function'] for t in tools}


@pytest.mark.parametrize('scientist', [None, 1])
def test_handoff_and_route_tools_are_opt_in_and_scientist_scoped(scientist):
    kwargs = dict(synchronous=True, sync_tool_mode='nonblocking',
                  controlled_agent_id=scientist)
    default = llm_agent.build_tools(2, **kwargs)
    assert not {'give_raw', 'publish_route'} & _by_name(default).keys()
    handoff = _by_name(llm_agent.build_tools(2, direct_raw_handoff=True, **kwargs))
    assert 'give_raw' in handoff and 'publish_route' not in handoff
    routes = _by_name(llm_agent.build_tools(2, shared_routes=ROUTES, **kwargs))
    assert 'publish_route' in routes and 'give_raw' not in routes
    assert '12 ticks' in routes['publish_route']['description']
    assert 'at most 2 routes' in routes['publish_route']['description']
    both = _by_name(llm_agent.build_tools(
        2, direct_raw_handoff=True, shared_routes=ROUTES, **kwargs))
    for name, fields in (('give_raw', {'target', 'slot'}), ('publish_route', {'route_id'})):
        properties = both[name]['parameters']['properties']
        assert fields <= properties.keys()
        assert ('agent_id' in properties) is (scientist is None)
        assert name in llm_agent.COMMAND_TOOLS
        assert name in llm_agent._OBSERVATION_TOOLS
        assert name in llm_agent._DISPATCH and name in llm_agent._COMMAND_PARAM_MODELS
    # A dispatch replaces the current action; a route report does not.
    assert 'give_raw' in llm_agent._DISPATCH_ACTION_TOOLS
    assert 'publish_route' not in llm_agent._DISPATCH_ACTION_TOOLS
    assert llm_agent.build_tools(2, **kwargs) == default


def _loop(name, offers):
    loop = object.__new__(llm_agent.AgentLoop)
    bridge = SimpleNamespace(get_latest_observation=lambda agent_id: {
        'available_actions': offers})
    loop.ep = SimpleNamespace(assigned_latency_ticks=12, env=SimpleNamespace(
        _agent_count=2, episode_info={}, bridge=bridge))
    loop.agent_id = 1
    loop.active_tool_names = {name}
    return loop


def _call(name, arguments):
    return SimpleNamespace(function=SimpleNamespace(
        name=name, arguments=json.dumps(arguments)))


def test_assigned_clock_charges_the_two_commands_only_when_they_can_be_sent():
    give = _loop('give_raw', {})
    assert give.assigned_charge(_call('give_raw', {'target': 0, 'slot': 0})) == 12
    assert give.assigned_charge(_call('give_raw', {})) == 0
    give.active_tool_names = set()
    assert give.assigned_charge(_call('give_raw', {'target': 0, 'slot': 0})) == 0

    publish = _loop('publish_route', {'can_publish_route': [1]})
    assert publish.assigned_charge(_call('publish_route', {'route_id': 1})) == 12
    # A route that is not offered is refused before it is sent.
    assert publish.assigned_charge(_call('publish_route', {'route_id': 0})) == 0
    assert publish.assigned_charge(_call('publish_route', {})) == 0


class HandoffPolicy:
    """Scientist 0 gathers and gives; scientist 1 processes and deposits."""
    def __init__(self):
        self.stage = {0: 0, 1: 0}
        self.calls = 0

    def __call__(self, kwargs, call_index):
        if is_summary_request(kwargs):
            return summary_result()
        tools = {t['name']: t for t in kwargs['tools']}
        assert 'give_raw' in tools and 'publish_route' not in tools
        obs = last_function_call_output(kwargs)
        name, args = 'observe', {}
        if isinstance(obs, dict) and isinstance(obs.get('agent'), dict):
            actor = obs['agent']['id']
            offers = obs['available_actions']
            plan = ['gather', 'give_raw'] if actor == 0 else ['process', 'deposit']
            if self.stage[actor] < len(plan):
                wanted = plan[self.stage[actor]]
                if wanted == 'gather' and offers['can_gather']:
                    name, args = wanted, dict(resource_node=offers['can_gather'][0]['node_id'])
                elif wanted == 'give_raw' and offers.get('can_give_raw'):
                    offer = offers['can_give_raw'][0]
                    name, args = wanted, dict(
                        target=offer['agent_id'], slot=offer['raw_inventory_slots'][0])
                elif wanted == 'process' and any(
                        s['processable_inventory_slots'] for s in offers['can_process']):
                    station = next(s for s in offers['can_process']
                                   if s['processable_inventory_slots'])
                    name, args = wanted, dict(
                        station=station['station_id'],
                        input_slot=station['processable_inventory_slots'][0])
                elif wanted == 'deposit' and offers['can_deposit']:
                    offer = offers['can_deposit'][0]
                    if offer['depositable_inventory_slots']:
                        name, args = wanted, dict(
                            target=offer['target_id'],
                            slot=offer['depositable_inventory_slots'][0])
                if name == wanted:
                    self.stage[actor] += 1
        self.calls += 1
        return PolicyResult(output=[function_call_item(f'handoff-{self.calls}', name, args)])


class RouteReportPolicy:
    """Scientist 0 walks to the basin and reports the ridge route; scientist 1
    stays at the station and keeps looking."""
    def __init__(self):
        self.stage = 0
        self.calls = 0

    def __call__(self, kwargs, call_index):
        if is_summary_request(kwargs):
            return summary_result()
        tools = {t['name']: t for t in kwargs['tools']}
        assert 'publish_route' in tools and 'give_raw' not in tools
        obs = last_function_call_output(kwargs)
        name, args = 'observe', {}
        if isinstance(obs, dict) and isinstance(obs.get('agent'), dict) \
                and obs['agent']['id'] == 0:
            offered = obs['available_actions'].get('can_publish_route') or []
            if self.stage == 0:
                name, args, self.stage = 'move_to', dict(target_zone=1), 1
            elif self.stage == 1 and 1 in offered:
                name, args, self.stage = 'publish_route', dict(route_id=1), 2
        self.calls += 1
        return PolicyResult(output=[function_call_item(f'route-{self.calls}', name, args)])


def _run(tmp_path, config, seed, policy, max_steps):
    try:
        sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip('build a matching simulator first')
    trace, metrics, log = [tmp_path / n for n in ('trace.jsonl', 'metrics.bin', 'runner.log')]
    base = llm_agent.FakeResponsesClient

    class Client(base):
        def __init__(self, _policy, *args, **kwargs):
            super().__init__(policy, *args, **kwargs)

    argv = ['llm_agent.py', '--provider', 'fake', '--model', 'openai.gpt-5.6-fake',
        '--config', config, '--seed', str(seed), '--architecture', 'per-agent',
        '--synchronous', '--no-realtime', '--sync-tool-mode', 'nonblocking',
        '--assigned-latency-ticks', '0', '--max-steps', str(max_steps),
        '--max-steps-scope', 'team', '--final-snapshot', 'on', '--step-log', str(trace)]
    output = io.StringIO()
    with mock.patch.object(llm_agent, 'FakeResponsesClient', Client), \
            mock.patch.object(sys, 'argv', argv), \
            mock.patch.dict(os.environ, THAW_METRICS_PATH=str(metrics)), \
            contextlib.redirect_stdout(output):
        llm_agent.main()
    log.write_text(output.getvalue())
    return [json.loads(line) for line in trace.read_text().splitlines()], log


def test_fake_provider_hands_raw_cargo_to_the_processor_and_wins(tmp_path):
    rows, log = _run(tmp_path, 'direct_raw_handoff_dev', 51, HandoffPolicy(), 60)
    commands = [r for r in rows if r.get('dispatched') and r.get('action_name')
                in ('gather', 'give_raw', 'process', 'deposit')]
    assert [(r['action_name'], r['agent_id']) for r in commands] == [
        ('gather', 0), ('give_raw', 0), ('process', 1), ('deposit', 1)]
    give = commands[1]
    assert give['action_result'] == 'success'
    assert json.loads(give['tool_args_json']) == {'target': 1, 'slot': 0}
    assert replay_session.read_result(log)['outcome'] == 'win'


def test_fake_provider_publishes_a_route_its_teammate_then_reads(tmp_path):
    rows, _ = _run(tmp_path, 'shared_route_report_dev', 52, RouteReportPolicy(), 30)
    published = [r for r in rows if r.get('action_name') == 'publish_route']
    assert len(published) == 1 and published[0]['agent_id'] == 0
    assert published[0]['action_result'] == 'success'
    views = [json.loads(r['tool_result_content']) for r in rows
             if r.get('agent_id') == 1 and r.get('tool_result_content')]
    reports = [view['shared_routes'] for view in views if view.get('shared_routes')]
    assert reports, 'the teammate never saw the route board'
    assert reports[0][0]['owner'] == 0
    assert reports[0][0]['route']['route_id'] == 1
    assert reports[0][0]['route']['traversable'] is False
    # The teammate stayed where the ridge route is out of sight.
    assert all(1 not in view['available_actions'].get('can_publish_route', [])
               for view in views)
