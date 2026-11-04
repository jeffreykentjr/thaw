"""The colony mission wins through offered human tools and observed ecology."""

from pathlib import Path

import pytest

from openreward import sim_manager
from openreward.live_record import replay
from openreward.live_session import LiveSession
from tools.worlds.policy import decide

ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.local_validation
def test_one_scientist_wins_beside_two_feeding_species_and_replays(tmp_path):
    try:
        sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip("build a matching thaw-sim binary first")
    record = tmp_path / "colony.jsonl"
    species, births, fed = set(), False, False
    game = LiveSession({"player": [0]})
    try:
        game.reset(str(ROOT / "episodes/play/living_colony.toml"), 1209, now=0., record=record)
        for index in range(1, 2401):
            frame = game.observe("player")
            observation = frame["observations"][0]
            species.update(f["fauna_type"] for f in observation["visible_fauna"])
            events = {e["event_type"] for e in observation["events"]}
            fed |= "forager_fed" in events
            births |= "forager_born" in events
            if frame["terminated"]:
                break
            call = decide("living_colony", frame, game.episode_info)
            if call:
                game.submit("player", 0, *call, str(index))
            game.pump(now=index / 30. + .00001, max_ticks=1)
        final = game.observe("player")
        assert final["terminated"] and final["result"]["outcome"] == "win"
        assert species == {"trellis_grazer", "ore_mite"}
        assert fed and births
    finally:
        game.close()
    checked = replay(record)
    assert checked["outcome"] == "win" and checked["replay"] == "passed"


def test_waiting_consumes_the_groves_finite_supply():
    try:
        sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip("build a matching thaw-sim binary first")
    game = LiveSession({"player": [0]})
    try:
        game.reset(str(ROOT / "episodes/play/living_colony.toml"), 1209, now=0.)
        for index in range(1, 901):
            game.pump(now=index / 30. + .00001, max_ticks=1)
            if index % 30 == 0:
                observation = game.observe("player")["observations"][0]
                flora = next(n for n in observation["visible_resources"]
                             if n["resource_type"] == "XenofloraSample")
                if flora["estimated_quantity"] == 0.0:
                    break
        observation = game.observe("player")["observations"][0]
        flora = next(n for n in observation["visible_resources"]
                     if n["resource_type"] == "XenofloraSample")
        assert flora["estimated_quantity"] == 0.0
        assert sum(f["fauna_type"] == "trellis_grazer"
                   for f in observation["visible_fauna"]) == 3
        assert not any(g["delivered"] for g in observation["scenario_item_progress"])
    finally:
        game.close()


@pytest.mark.local_validation
@pytest.mark.parametrize('seed', (42, 43))
def test_seed_carrier_enables_isolated_supply_and_replays(tmp_path, seed):
    """A visible carrier replenishes the only reachable site for a real delivery."""
    import toml
    from openreward.python_api import ThawMultiSeat

    try:
        sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip('build a matching thaw-sim binary first')

    mission = ROOT / 'episodes/seed_carrier_supply_dev.toml'
    control = toml.load(mission)
    control['fauna']['schedule'] = []
    control_path = tmp_path / 'no_carrier.toml'
    control_path.write_text(toml.dumps(control))

    def play(path, replay_commands=None, *, passive=False, abandon=False):
        commands, events, gather_ticks = [], set(), []
        stage = 0
        with ThawMultiSeat() as env:
            state = env.reset(str(path), seed=seed)
            initial = state.observations[0]
            assert initial['available_actions']['can_gather'] == []
            while not state.terminated:
                obs = state.observations[0]
                events.update(event['event_type'] for event in obs['events'])
                offers = obs['available_actions']
                command = None
                if passive:
                    pass
                elif state.tick == 1:
                    command = {'Move': {'target': {'x': 0.0, 'y': 0.0}}}
                elif abandon:
                    pass
                elif stage == 0 and offers['can_gather']:
                    target = offers['can_gather'][0]
                    assert target['position'] == {'x': 18.0, 'y': 0.0}
                    command = {'Gather': {'resource_node': target['node_id']}}
                    gather_ticks.append(state.tick)
                    stage = 1
                elif stage == 1 and offers['can_process']:
                    command = {'Process': {'input_slot': 0, 'station': 0}}
                    stage = 2
                elif stage == 2 and offers['can_deposit']:
                    command = {'Deposit': {'slot': 0, 'target': 0}}
                    stage = 3
                if replay_commands is not None:
                    assert command == replay_commands[len(commands)]
                commands.append(command)
                state = env.step({0: command} if command else {})
                if state.tick == 2 and not passive:
                    outcome = state.observations[0]['last_action_outcome']
                    assert outcome['result'] == 'failed_precondition'
                    assert 'no traversable path' in outcome['detail']
            return {
                'commands': commands, 'events': events, 'gather_ticks': gather_ticks,
                'outcome': state.result['outcome'], 'criteria': state.result['scenario_results'],
                'tick': state.tick, 'stage': stage,
            }

    carrier = play(mission)
    no_carrier = play(control_path)
    passive = play(mission, passive=True)
    impatient = play(mission, abandon=True)
    assert carrier['outcome'] == 'win' and carrier['criteria'][0]['met'] is True
    assert carrier['stage'] == 3 and carrier['gather_ticks'][0] >= 122
    assert 'seed_carrier_dispersed' in carrier['events']
    assert no_carrier['outcome'] == 'partial' and no_carrier['criteria'][0]['met'] is False
    assert no_carrier['stage'] == 0 and 'seed_carrier_dispersed' not in no_carrier['events']
    assert passive['outcome'] == 'partial' and passive['criteria'][0]['met'] is False
    assert passive['stage'] == 0 and all(command is None for command in passive['commands'])
    assert impatient['outcome'] == 'partial' and impatient['criteria'][0]['met'] is False
    assert impatient['stage'] == 0 and 'seed_carrier_dispersed' in impatient['events']
    assert carrier == play(mission, carrier['commands'])
    assert no_carrier == play(control_path, no_carrier['commands'])
    assert passive == play(mission, passive['commands'], passive=True)
    assert impatient == play(mission, impatient['commands'], abandon=True)


def test_seed_carrier_supply_shows_replenishment_in_the_reachable_patch(tmp_path):
    import toml
    from openreward.python_api import ThawMultiSeat

    try:
        sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip('build a matching thaw-sim binary first')
    mission = ROOT / 'episodes/seed_carrier_supply_dev.toml'
    control = toml.load(mission)
    control['fauna']['schedule'] = []
    control_path = tmp_path / 'no_carrier.toml'
    control_path.write_text(toml.dumps(control))
    for path, expected in ((mission, True), (control_path, False)):
        with ThawMultiSeat() as env:
            state = env.reset(str(path), seed=42)
            assert state.observations[0]['available_actions']['can_gather'] == []
            while state.tick < 122:
                state = env.step()
            offers = state.observations[0]['available_actions']['can_gather']
            assert bool(offers) is expected
            if expected:
                assert offers[0]['position'] == {'x': 18.0, 'y': 0.0}


def test_forager_consumes_carrier_stock_in_the_reachable_patch(tmp_path):
    import toml
    from openreward.python_api import ThawMultiSeat

    try:
        sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip('build a matching thaw-sim binary first')
    mission = ROOT / 'episodes/forager_carrier_supply_dev.toml'
    control = toml.load(mission)
    control['fauna']['schedule'] = [entry for entry in control['fauna']['schedule']
                                   if entry['kind'] != 'forager']
    control_path = tmp_path / 'no_forager.toml'
    control_path.write_text(toml.dumps(control))
    quantities = []
    for path in (mission, control_path):
        with ThawMultiSeat() as env:
            state = env.reset(str(path), seed=42)
            while state.tick < 140:
                state = env.step()
            obs = state.observations[0]
            patch = next(row for row in obs['visible_resources'] if row['zone_id'] == 1)
            quantities.append(patch['estimated_quantity'])
    assert quantities[0] < quantities[1] - 0.05
