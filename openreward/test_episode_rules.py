"""The rules a running episode serves: its own actions, mechanics and goals.

The sim answers a `rules` request from the resolved config of the episode it
runs, and `get_rules` passes that answer on. An episode with an opt-in
mechanic reports it, an action the episode does not accept is not listed, and
nothing the scientists must not know (a schedule, a seed) is in the answer.
"""

from __future__ import annotations

import asyncio
import contextlib
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from openreward import sim_manager  # noqa: E402
from openreward.server import (  # noqa: E402
    GatherParams, GetRulesParams, GiveRawParams, PublishRouteParams,
    ThawEnvironment, WaitForParams,
)
from openreward.sim_manager import SimManager  # noqa: E402
from openreward.zmq_bridge import ZmqBridge  # noqa: E402

CORE = {"noop", "move", "gather", "process", "deposit", "build", "repair",
        "repel", "send_message"}
OPT_IN = {"quarantine", "set_team_marker", "claim_team_task", "release_team_task",
          "store_raw", "take_raw", "maintenance", "publish_route", "give_raw",
          "interact"}


@pytest.fixture(autouse=True)
def _needs_a_sim():
    try:
        sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip("build a matching thaw-sim binary first")


@contextlib.contextmanager
def _sim_rules(config: str):
    """The raw `rules` answer of a sim running `config`."""
    sim = SimManager(config, realtime=False, synchronous=True, seed=7)
    bridge = None
    try:
        sim.start()
        bridge = ZmqBridge(sim.ports)
        bridge.register_all(sim.agent_count)
        yield json.loads(bridge.request_rules())
    finally:
        if bridge is not None:
            bridge.close()
        sim.stop()


def test_a_plain_episode_lists_the_core_actions_only():
    with _sim_rules("route_phased") as rules:
        assert rules["status"] == "ok"
        assert set(rules["actions"]) == CORE
        assert rules["mechanics"] == {}
        assert rules["game_mode"]["mode"] == "endurance"
        # The episode's own numbers, beside the prose.
        gather = rules["actions"]["gather"]
        assert gather["description"]
        assert gather["parameters"]["gather_duration"] == 15
        assert rules["subsystems"]["parameters"]["outpost"]["power"]["drain_rate"] > 0


def test_a_weather_episode_reports_weather_and_no_action_it_lacks():
    with _sim_rules("cold_snap_dev") as rules:
        assert rules["status"] == "ok"
        weather = rules["mechanics"]["weather"]
        assert weather["description"]
        assert weather["parameters"]["effects"]
        # The episode enables none of the opt-in actions.
        assert not OPT_IN & set(rules["actions"])
        # The schedule itself stays out of the rules.
        text = json.dumps(rules)
        assert "start_tick" not in text and "end_tick" not in text


def test_opt_in_actions_appear_only_where_their_mechanic_is_on():
    with _sim_rules("direct_raw_handoff_dev") as rules:
        assert set(rules["actions"]) == CORE | {"give_raw"}
        assert "direct_raw_handoff" in rules["mechanics"]
        assert "scientist_skills" in rules["mechanics"]
        assert rules["game_mode"]["mode"] == "scenario"
        assert rules["game_mode"]["scenario_criteria"][0]["type"] == "deliver_item_quantity"
    with _sim_rules("shared_route_report_dev") as rules:
        assert set(rules["actions"]) == CORE | {"publish_route"}
        assert rules["mechanics"]["shared_routes"]["parameters"] == {
            "ttl_ticks": 12, "max_entries": 2}
        assert rules["actions"]["publish_route"]["parameters"]["ttl_ticks"] == 12


def test_a_corruption_episode_reports_the_program_and_hides_the_schedule():
    with _sim_rules("corrm3_1x") as member, _sim_rules("corrm3null_1x") as twin:
        assert "quarantine" in member["actions"]
        program = member["mechanics"]["corruption_scheduled_program"]
        assert program["parameters"]["mimic_ticks"] > 0
        assert "quarantine_duration_ticks" in program["parameters"]
        # A member and its null twin answer the same.
        assert member == twin
        text = json.dumps(member)
        for hidden in ("dry_run", "schedule_draw", '"window"', '"seed"'):
            assert hidden not in text


def test_the_rules_do_not_depend_on_where_the_sim_was_started(tmp_path, monkeypatch):
    with _sim_rules("route_phased") as from_root:
        pass
    # A directory with no thaw-rules.json, as a released binary would have.
    monkeypatch.chdir(tmp_path)
    with _sim_rules(str(ROOT / "episodes" / "route_phased.toml")) as elsewhere:
        assert elsewhere["status"] == "ok"
        assert elsewhere == from_root


def test_a_scheduled_leviathan_reports_the_stay_the_prompt_states():
    from openreward.fauna_text import fauna_settings
    import tomllib

    name = "repel_coordination_3_dev"
    parsed = tomllib.loads((ROOT / "episodes" / f"{name}.toml").read_text())
    assert parsed["fauna"]["leviathan_departure_ticks"] == 300
    with _sim_rules(name) as rules:
        fauna = rules["mechanics"]["fauna"]
        assert fauna["parameters"]["leviathan_departure_ticks"] == [700]
        assert tuple(fauna["parameters"]["leviathan_departure_ticks"]) == (
            fauna_settings(parsed).departure_ticks)


def test_fog_colonies_and_foragers_are_in_the_rules():
    with _sim_rules("fog_r60_1x") as rules:
        fog = rules["mechanics"]["restricted_perception"]
        assert fog["description"]
        assert fog["parameters"]["perception_range"] == 60
    with _sim_rules("research_colony_spread_dev") as rules:
        spread = rules["mechanics"]["resource_spread"]
        assert spread["description"]
        assert spread["parameters"]["by_resource_type"]
        assert "zone_id" not in json.dumps(spread)
    with _sim_rules("forager_population_dev") as rules:
        fauna = rules["mechanics"]["fauna"]
        assert fauna["parameters"]["kinds"] == ["forager"]
        assert "eats" in fauna["forager"]["behavior"]
        assert fauna["parameters"]["forager"]["consumption_per_tick"] > 0
        # Only the kinds this episode can produce are described.
        assert not {"grazer", "stalker", "leviathan"} & set(fauna)


def test_get_rules_serves_the_running_episode_and_its_tools_act():
    env = ThawEnvironment(task_spec={
        "config": "shared_route_report_dev", "tick_rate": 2, "synchronous": True,
        "realtime": False, "sync_action_mode": "nonblocking",
        "prompt_variant": "default", "seed": 52,
    })
    try:
        env.setup()
        text = env.get_rules(GetRulesParams()).blocks[0].text
        # The operating guide generated for this episode, then the sim's rules.
        assert "shared_route_report_dev subsystem drain rates" in text
        assert "route_phased" not in text
        guide, served = text.split("EPISODE RULES", 1)
        rules = json.loads(served[served.index("{"):])
        assert "publish_route" in rules["actions"]
        assert "give_raw" not in rules["actions"]
        assert rules["mechanics"]["shared_routes"]["parameters"]["max_entries"] == 2

        # give_raw is not part of this episode: refused before it is sent,
        # so it costs no tick.
        tick = env.bridge.get_latest_observation(0)["tick"]
        refused = asyncio.run(env.give_raw(GiveRawParams(agent_id=0, target=1, slot=0)))
        assert refused.blocks[0].text.startswith("Raw stack not given:")
        assert refused.metadata["action_result"] == "rejected"
        assert refused.metadata["action_type"] == "give_raw"
        assert env.bridge.get_latest_observation(0)["tick"] == tick

        # A route that is not offered is refused before it is sent.
        unseen = asyncio.run(env.publish_route(PublishRouteParams(agent_id=0, route_id=1)))
        assert unseen.blocks[0].text.startswith("Route report not published:")
        assert unseen.metadata["action_result"] == "rejected"
        assert unseen.metadata["action_type"] == "publish_route"

        offered = env.bridge.get_latest_observation(0)["available_actions"][
            "can_publish_route"]
        assert offered == [0]
        published = asyncio.run(env.publish_route(
            PublishRouteParams(agent_id=0, route_id=0)))
        assert published.blocks[0].text.startswith("Route report success.")
        assert published.metadata["action_result"] == "success"
        board = env.bridge.get_latest_observation(1)["shared_routes"]
        assert [(row["owner"], row["route"]["route_id"]) for row in board] == [(0, 0)]
    finally:
        with contextlib.suppress(Exception):
            env.teardown()


def test_give_raw_checks_the_offer_and_hands_the_stack_over():
    env = ThawEnvironment(task_spec={
        "config": "direct_raw_handoff_dev", "tick_rate": 2, "synchronous": True,
        "realtime": False, "sync_action_mode": "nonblocking",
        "prompt_variant": "default", "seed": 51,
    })

    def carried(agent_id):
        inventory = env.bridge.get_latest_observation(agent_id)["self_state"]["inventory"]
        return {row["item_type"]: row["quantity"] for row in inventory if row["item_type"]}

    try:
        env.setup()
        node = env.bridge.get_latest_observation(0)["available_actions"][
            "can_gather"][0]["node_id"]
        asyncio.run(env.gather(GatherParams(agent_id=0, resource_node=node)))
        env.wait_for(WaitForParams(agent_id=0, max_ticks=30))
        offer = env.bridge.get_latest_observation(0)["available_actions"]["can_give_raw"][0]
        before = carried(0)
        assert offer["agent_id"] == 1 and before and carried(1) == {}

        # A slot the offer does not name is refused before it is sent.
        empty = max(offer["raw_inventory_slots"]) + 1
        refused = asyncio.run(env.give_raw(GiveRawParams(agent_id=0, target=1, slot=empty)))
        assert refused.metadata["action_result"] == "rejected"
        assert carried(0) == before

        given = asyncio.run(env.give_raw(GiveRawParams(
            agent_id=0, target=1, slot=offer["raw_inventory_slots"][0])))
        assert given.metadata["action_result"] == "success", given.blocks[0].text
        assert carried(0) == {} and carried(1) == before
    finally:
        with contextlib.suppress(Exception):
            env.teardown()


def test_get_rules_keeps_the_guide_when_the_sim_has_no_rules():
    class _Bridge:
        episode_finished = False
        terminal_data = None

        def request_rules(self):
            return json.dumps({"status": "error", "error": "no entry for action gather"})

    env = ThawEnvironment.__new__(ThawEnvironment)
    ThawEnvironment.__init__(env, task_spec={})
    env.bridge = _Bridge()
    env._episode_rulebook_text = "OPERATING GUIDE for this episode"
    text = env.get_rules(GetRulesParams()).blocks[0].text
    assert text == (
        "OPERATING GUIDE for this episode\n\n"
        "Rules unavailable for this episode: no entry for action gather."
    )


def test_get_rules_says_so_when_the_sim_has_no_rules():
    class _Bridge:
        episode_finished = False
        terminal_data = None

        def request_rules(self):
            return json.dumps({"status": "error", "error": "cannot read thaw-rules.json"})

    env = ThawEnvironment.__new__(ThawEnvironment)
    ThawEnvironment.__init__(env, task_spec={})
    env.bridge = _Bridge()
    text = env.get_rules(GetRulesParams()).blocks[0].text
    assert text == "Rules unavailable for this episode: cannot read thaw-rules.json."
