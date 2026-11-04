"""Flooded routes change a supply decision on the public headless interface."""
from pathlib import Path

import pytest
import toml

from openreward import sim_manager
from openreward.python_api import ThawMultiSeat

ROOT = Path(__file__).resolve().parents[2]
EPISODE = ROOT / 'episodes/flood_route_supply_dev.toml'


def no_flood(tmp_path):
    config = toml.load(EPISODE)
    config['disasters'] = []
    path = tmp_path / 'no_flood.toml'
    path.write_text(toml.dumps(config))
    return path


def require_sim():
    try:
        sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip('build a matching thaw-sim binary first')


def test_flood_closes_only_the_preferred_visible_route(tmp_path):
    require_sim()
    control = no_flood(tmp_path)
    for path, expected in ((EPISODE, False), (control, True)):
        with ThawMultiSeat() as env:
            state = env.reset(str(path), seed=42)
            initial = {row['route_id']: row['traversable'] for row in
                       state.observations[0]['visible_routes']}
            assert initial == {0: True, 1: True}
            while state.tick < 121:
                state = env.step()
            routes = {row['route_id']: row for row in state.observations[0]['visible_routes']}
            assert routes[0]['traversable'] is expected
            assert routes[1]['traversable'] is True
            if not expected:
                assert routes[0]['terrain'] == 'flooded'


@pytest.mark.local_validation
@pytest.mark.parametrize('seed', (42, 43))
def test_route_aware_supply_beats_a_fixed_route_only_during_flood(tmp_path, seed):
    require_sim()
    control = no_flood(tmp_path)

    def play(path, aware, replay_commands=None):
        commands, outcomes, choices = [], [], []
        stage, target = 'wait', None
        with ThawMultiSeat() as env:
            state = env.reset(str(path), seed=seed)
            first = state.observations[0]
            while not state.terminated:
                obs = state.observations[0]
                own, offers = obs['self_state'], obs['available_actions']
                zone, command = own['current_zone'], None
                if stage == 'wait' and state.tick >= 140:
                    routes = {row['route_id']: row['traversable'] for row in obs['visible_routes']}
                    target = 1 if not aware or routes[0] else 2
                    command = {'Move': {'target': {'x': 20.0 if target == 1 else -20.0, 'y': 0.0}}}
                    choices.append(target)
                    stage = 'outbound'
                elif stage == 'outbound' and zone == target and offers['can_gather']:
                    command = {'Gather': {'resource_node': offers['can_gather'][0]['node_id']}}
                    stage = 'gather'
                elif stage == 'gather' and any(slot['item_type'] == 'GeothermalOre' for slot in own['inventory']):
                    command = {'Move': {'target': {'x': 0.0, 'y': 0.0}}}
                    stage = 'return'
                elif stage == 'return' and zone == 0 and offers['can_process']:
                    command = {'Process': {'station': 0, 'input_slot': 0}}
                    stage = 'process'
                elif stage == 'process' and offers['can_deposit']:
                    command = {'Deposit': {'target': 0, 'slot': 0}}
                    stage = 'done'
                if replay_commands is not None:
                    assert command == replay_commands[len(commands)]
                commands.append(command)
                state = env.step({0: command} if command else {})
                if command is not None:
                    outcomes.append(state.observations[0]['last_action_outcome']['result'])
            return {'initial': first, 'commands': commands, 'outcomes': outcomes,
                    'choices': choices, 'outcome': state.result['outcome'],
                    'criteria': state.result['scenario_results']}

    results = {}
    for world, path in (('flood', EPISODE), ('control', control)):
        for aware in (True, False):
            result = play(path, aware)
            assert result == play(path, aware, result['commands'])
            results[world, aware] = result
    assert all(result['initial'] == results['control', True]['initial'] for result in results.values())
    assert results['flood', True]['outcome'] == 'win'
    assert results['flood', True]['choices'] == [2]
    assert results['flood', False]['outcome'] == 'partial'
    assert results['flood', False]['choices'] == [1]
    assert results['flood', False]['outcomes'] == ['failed_precondition']
    assert all(results['control', aware]['outcome'] == 'win' for aware in (True, False))
    assert all(results['control', aware]['choices'] == [1] for aware in (True, False))
