"""Exercise recovery from an unreachable waypoint through the public API."""
from pathlib import Path

import pytest
import toml

from openreward import sim_manager
from openreward.python_api import ThawMultiSeat

ROOT = Path(__file__).resolve().parents[2]
EPISODE = ROOT / 'episodes/flood_recovery_supply_dev.toml'


def no_flood(tmp_path):
    config = toml.load(EPISODE)
    config['disasters'] = []
    path = tmp_path / 'no_flood.toml'
    path.write_text(toml.dumps(config))
    return path


def move(x, y):
    return {'Move': {'target': {'x': x, 'y': y}}}


def require_sim():
    try:
        sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip('build a matching thaw-sim binary first')


def test_blocked_waypoint_reports_failure_and_same_source_remains_reachable(tmp_path):
    require_sim()
    for path, blocked in ((EPISODE, True), (no_flood(tmp_path), False)):
        with ThawMultiSeat() as env:
            state = env.reset(str(path), seed=42)
            state = env.step({0: move(20.0, 0.0)})
            while state.tick < 140:
                state = env.step()
            obs = state.observations[0]
            assert obs['self_state']['current_zone'] == 4
            routes = {row['route_id']: row['traversable'] for row in obs['visible_routes']}
            assert routes == {0: True, 1: not blocked, 2: not blocked, 3: True, 4: True}
            state = env.step({0: move(40.0, 0.0)})
            outcome = state.observations[0]['last_action_outcome']
            assert (outcome['result'] == 'failed_precondition') is blocked
            if blocked:
                state = env.step({0: move(40.0, 20.0)})
                assert state.observations[0]['last_action_outcome']['result'] == 'pending'
                for _ in range(30):
                    state = env.step()
                assert state.observations[0]['self_state']['current_zone'] == 3


@pytest.mark.local_validation
@pytest.mark.parametrize('seed', (42, 43))
def test_recovery_completes_original_supply_mission(tmp_path, seed):
    require_sim()
    control = no_flood(tmp_path)

    def play(path, policy):
        stage = 'start'
        with ThawMultiSeat() as env:
            state = env.reset(str(path), seed=seed)
            while not state.terminated:
                obs = state.observations[0]
                own, offers = obs['self_state'], obs['available_actions']
                zone = own['current_zone']
                outcome = obs['last_action_outcome']['result']
                command = None
                if policy == 'naive':
                    pass
                elif stage == 'start':
                    command, stage = move(20.0, 0.0), 'junction'
                elif stage == 'junction' and zone == 4 and state.tick >= 140:
                    command, stage = move(40.0, 0.0), 'waypoint'
                elif stage == 'waypoint' and zone == 4 and outcome == 'failed_precondition':
                    if policy == 'aware':
                        command, stage = move(40.0, 20.0), 'source'
                elif stage == 'waypoint' and zone == 1:
                    command, stage = move(40.0, 20.0), 'source'
                elif stage == 'source' and zone == 3 and offers['can_gather']:
                    command = {'Gather': {'resource_node': offers['can_gather'][0]['node_id']}}
                    stage = 'gather'
                elif stage == 'gather' and any(slot['item_type'] == 'GeothermalOre' for slot in own['inventory']):
                    command, stage = move(0.0, 0.0), 'return'
                elif stage == 'return' and zone == 0 and offers['can_process']:
                    command, stage = {'Process': {'station': 0, 'input_slot': 0}}, 'process'
                elif stage == 'process' and offers['can_deposit']:
                    command, stage = {'Deposit': {'target': 0, 'slot': 0}}, 'done'
                state = env.step({0: command} if command else {})
            return state.result['outcome']

    for path, flood in ((EPISODE, True), (control, False)):
        assert play(path, 'aware') == 'win'
        assert play(path, 'fixed') == ('partial' if flood else 'win')
        assert play(path, 'naive') == 'partial'
