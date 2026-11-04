"""Reproduce the occupied-route closure limitation without changing the episode."""
from pathlib import Path
import tempfile
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
import toml  # noqa: E402
from openreward.python_api import ThawMultiSeat  # noqa: E402


def main():
    config = toml.load(ROOT / 'episodes/flood_recovery_supply_dev.toml')
    config['disasters'][0]['trigger']['tick'] = 5
    config['disasters'][0]['effect']['routes'] = [0]
    config['disasters'][0]['effect']['duration_ticks'] = 40
    with tempfile.TemporaryDirectory(prefix='thaw-occupied-route-') as temp:
        path = Path(temp) / 'occupied.toml'
        path.write_text(toml.dumps(config))
        with ThawMultiSeat() as env:
            state = env.reset(str(path), seed=42)
            state = env.step({0: {'Move': {'target': {'x': 20.0, 'y': 0.0}}}})
            while state.tick < 6:
                state = env.step()
            first = state.observations[0]
            location = first['self_state']['location']
            assert location['kind'] == 'on_route' and location['route_id'] == 0
            assert first['last_action_outcome']['result'] == 'failed_precondition'
            state = env.step({0: {'Move': {'target': {'x': 0.0, 'y': 0.0}}}})
            blocked = state.observations[0]
            assert blocked['self_state']['location'] == location
            assert blocked['last_action_outcome']['result'] == 'failed_precondition'
            while state.tick < 46:
                state = env.step()
            state = env.step({0: {'Move': {'target': {'x': 0.0, 'y': 0.0}}}})
            reopened = state.observations[0]
            assert reopened['self_state']['location']['progress'] > location['progress']
            print('Closed route: return refused at progress', location['progress'])
            print('After reopening: return command advanced toward the original endpoint')


if __name__ == '__main__':
    main()
