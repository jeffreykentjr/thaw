"""Free deterministic G1 graph and abstract-solvability checks."""

from __future__ import annotations

from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import sys
import tomllib

import pytest
import toml

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from openreward.sim_manager import SimManager, _find_thaw_sim_binary  # noqa: E402
from openreward.python_api import ThawMultiSeat  # noqa: E402
from openreward.zmq_bridge import ZmqBridge  # noqa: E402
from tools import generate_tech_graph as g1  # noqa: E402

TRAIN = ROOT / "generator_configs/tech_train_v1.json"
HELD_OUT = ROOT / "generator_configs/tech_heldout_v1.json"
BRANCHES = ROOT / "generator_configs/tech_branches_v1.json"
PUBLIC_TEST_SEEDS = (0, 1, 7, 42, 2**63 - 1)


@pytest.mark.parametrize("config_path", [TRAIN, HELD_OUT, BRANCHES])
@pytest.mark.parametrize("seed", PUBLIC_TEST_SEEDS)
def test_seeded_dags_are_bounded_deterministic_and_witnessed(config_path, seed):
    config = g1.load_config(config_path)
    tree = g1.generate_tree(config, seed)
    assert tree == g1.generate_tree(config, seed)
    assert len(tree["nodes"]) == 1 + config["depth"] * config["branching"]
    assert [node["id"] for node in tree["nodes"]] == [
        "survey", *(f"r{level}_{index}"
                    for level in range(1, config["depth"] + 1)
                    for index in range(config["branching"]))]
    for node in tree["nodes"][1:]:
        level = int(node["id"].split("_")[0][1:])
        expected = {"survey"} if level == 1 else {
            f"r{level - 1}_{index}" for index in range(config["branching"])}
        assert set(node["prerequisites"]) <= expected
        assert len(node["prerequisites"]) == min(config["prerequisites_per_node"],
                                                    len(expected))
    goal_nodes = ([node["id"] for node in tree["nodes"]
                   if node["id"].startswith(f"r{config['depth']}_")]
                  if config["choice_level"] is not None else
                  [node["id"] for node in tree["nodes"][1:]])
    goal_mode = "any" if config["choice_level"] is not None else "all"
    witness = g1.make_witness(tree, goal_nodes, goal_mode)
    g1.verify_witness(tree, witness)
    if goal_mode == "any":
        assert witness["goal_unlocked"]
        assert all(node.get("choice_group") == "research_level_1"
                   for node in tree["nodes"] if node["id"].startswith("r1_"))
        assert all(len(node["prerequisites"]) == 1
                   for node in tree["nodes"] if node["id"].startswith("r2_"))
    else:
        assert witness["goal_unlocked"] == sorted(goal_nodes)


@pytest.mark.parametrize("branching", [2, 3])
@pytest.mark.parametrize("choice_level", [1, 2])
def test_every_generated_branch_has_a_selectable_goal(branching, choice_level):
    config = g1.load_config(BRANCHES)
    config.update(branching=branching, depth=choice_level + 1, choice_level=choice_level)
    for seed in (0, 7, 42, 201, 202, 206, 210):
        tree = g1.generate_tree(config, seed)
        choices = [n for n in tree["nodes"] if n.get("choice_group")]
        assert len({n["trigger"]["item"] for n in choices}) == branching
        assert len({tuple(n["prerequisites"]) for n in choices}) == 1
        for index in range(branching):
            goal = f"r{config['depth']}_{index}"
            witness = g1.make_witness(tree, [goal], "any")
            g1.verify_witness(tree, witness, [goal], "any")
            unlocked_choices = {node for step in witness["deposits"]
                                for node in step["committed"] if node in {n["id"] for n in choices}}
            assert unlocked_choices == {f"r{choice_level}_{index}"}


def test_all_exposed_heldout_seeds_are_policy_excluded():
    heldout = g1.load_config(HELD_OUT)
    train = g1.load_config(TRAIN)
    assert set(heldout["public_smoke_seeds"]) == set(PUBLIC_TEST_SEEDS)
    assert train["public_smoke_seeds"] == []


@pytest.mark.parametrize("seeds", [[7, 7], [True], [-1], [2**63], []])
def test_heldout_public_smoke_seed_policy_rejects_invalid_values(tmp_path, seeds):
    data = json.loads(HELD_OUT.read_text())
    data["public_smoke_seeds"] = seeds
    path = tmp_path / "invalid-smoke-seeds.json"
    path.write_text(json.dumps(data))
    with pytest.raises(g1.GeneratorError, match="public_smoke_seeds"):
        g1.load_config(path)


def test_witness_rejects_wrong_deposit_missing_step_and_changed_graph():
    tree = g1.generate_tree(g1.load_config(TRAIN), 7)
    witness = g1.make_witness(tree)
    changed = deepcopy(witness)
    changed["deposits"][0]["item"] = "fuel_rod" if (
        changed["deposits"][0]["item"] == "heat_cell") else "heat_cell"
    with pytest.raises(g1.GeneratorError, match="commitment differs"):
        g1.verify_witness(tree, changed)
    changed = deepcopy(witness)
    changed["deposits"].pop()
    with pytest.raises(g1.GeneratorError, match="does not unlock a required research goal"):
        g1.verify_witness(tree, changed)
    changed_tree = deepcopy(tree)
    changed_tree["nodes"][1]["prerequisites"] = ["missing"]
    with pytest.raises(g1.GeneratorError, match="prerequisite"):
        g1.verify_witness(changed_tree, witness)
    changed = deepcopy(witness)
    changed["tree_sha256"] = "0" * 64
    with pytest.raises(g1.GeneratorError, match="tree hash"):
        g1.verify_witness(tree, changed)


def test_generator_rejects_bad_parameters_and_heldout_repo_output(tmp_path):
    data = json.loads(TRAIN.read_text())
    legacy = dict(data)
    legacy.pop("choice_level")
    legacy_path = tmp_path / "legacy-v1.json"
    legacy_path.write_text(json.dumps(legacy))
    assert g1.load_config(legacy_path)["choice_level"] is None

    data["depth"] = 0
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps(data))
    with pytest.raises(g1.GeneratorError, match="depth"):
        g1.load_config(bad)
    data["depth"] = 2
    data["split"] = "held_out"
    bad.write_text(json.dumps(data))
    with pytest.raises(g1.GeneratorError, match="id and split"):
        g1.load_config(bad)
    with pytest.raises(g1.GeneratorError, match="outside the repository"):
        g1.generate(HELD_OUT, 7, ROOT / "episodes/generated_heldout")
    with pytest.raises(g1.GeneratorError, match="seed"):
        g1.generate_tree(g1.load_config(TRAIN), -1)
    with pytest.raises(g1.GeneratorError, match="seed"):
        g1.generate_tree(g1.load_config(TRAIN), 2**63)

    data = json.loads(BRANCHES.read_text())
    data["choice_level"] = data["depth"]
    bad.write_text(json.dumps(data))
    with pytest.raises(g1.GeneratorError, match="choice_level"):
        g1.load_config(bad)
    data["choice_level"] = 1
    data["branching"] = 1
    bad.write_text(json.dumps(data))
    with pytest.raises(g1.GeneratorError, match="at least two nodes"):
        g1.load_config(bad)


def test_schema_versions_require_json_integer(tmp_path):
    data = json.loads(TRAIN.read_text())
    data["schema_version"] = True
    path = tmp_path / "boolean-schema.json"
    path.write_text(json.dumps(data))
    with pytest.raises(g1.GeneratorError, match="schema_version"):
        g1.load_config(path)

    tree = g1.generate_tree(g1.load_config(TRAIN), 7)
    tree["schema_version"] = True
    with pytest.raises(g1.GeneratorError, match="schema_version"):
        g1.validate_tree(tree)

    tree["schema_version"] = 1
    witness = g1.make_witness(tree)
    witness["schema_version"] = True
    with pytest.raises(g1.GeneratorError, match="schema"):
        g1.verify_witness(tree, witness)


def test_generated_episode_and_witness_replay_byte_for_byte(tmp_path):
    first = g1.generate(TRAIN, 7, tmp_path / "first")
    second = g1.generate(TRAIN, 7, tmp_path / "second")
    assert first["status"] == "generated_unadmitted"
    assert first["benchmark_admitted"] is False
    assert first["heldout_evaluation_eligible"] is False
    assert first["generator_source_sha256"] == g1._sha(Path(g1.__file__).read_bytes())
    assert first["tree_sha256"] == second["tree_sha256"]
    assert (tmp_path / "first/episode.toml").read_bytes() == (
        tmp_path / "second/episode.toml").read_bytes()
    assert (tmp_path / "first/witness.json").read_bytes() == (
        tmp_path / "second/witness.json").read_bytes()
    episode = tomllib.loads((tmp_path / "first/episode.toml").read_text())
    witness = json.loads((tmp_path / "first/witness.json").read_text())
    assert episode["seed"] == 7
    assert g1.main(["verify", "--episode", first["episode"],
                    "--witness", first["witness"]]) == 0
    g1.verify_witness(episode["tech_tree"], witness)
    held = g1.generate(HELD_OUT, 7, tmp_path / "held")
    assert held["split"] == "held_out" and held["benchmark_admitted"] is False
    assert held["heldout_evaluation_eligible"] is False
    assert held["seed_exclusion_reason"] == "public_smoke_fixture"
    assert held["tree_sha256"] != first["tree_sha256"]


def test_generated_episode_loads_in_e2_sim(tmp_path):
    try:
        _find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip("no thaw-sim binary; run cargo build")
    report = g1.generate(TRAIN, 7, tmp_path / "live")
    sim = SimManager(Path(report["episode"]), tick_rate=60, realtime=False,
                     synchronous=True, seed=7)
    bridge = None
    try:
        sim.start()
        assert sim.agent_count == 2
        bridge = ZmqBridge(sim.ports)
        info = bridge.request_info()
        expected = tomllib.loads(Path(report["episode"]).read_text())["tech_tree"]
        registered = info["episode"]["tech_tree"]
        assert info["episode"]["mode"] == "scenario"
        assert info["episode"]["scenario_criteria"] == [{
            "type": "complete_research",
            "node_ids": [node["id"] for node in expected["nodes"][1:]],
        }]
        assert registered["schema_version"] == expected["schema_version"]
        for actual, source in zip(registered["nodes"], expected["nodes"], strict=True):
            assert actual["id"] == source["id"]
            assert actual["prerequisites"] == source["prerequisites"]
            assert actual["trigger"] == source["trigger"]
            assert actual["choice_group"] is None
            if "effect" in source:
                assert actual["effect"]["type"] == source["effect"]["type"]
                assert actual["effect"]["subsystem"] == source["effect"]["subsystem"]
                assert actual["effect"]["multiplier"] == pytest.approx(
                    source["effect"]["multiplier"])
            else:
                assert actual["effect"] is None
    finally:
        if bridge is not None:
            bridge.close()
        sim.stop()


def test_generated_choice_episode_exposes_nested_branch_goal(tmp_path):
    """A chosen level-one branch gates a later research node and the mission goal."""
    report = g1.generate(BRANCHES, 7, tmp_path / "branches")
    episode = tomllib.loads(Path(report["episode"]).read_text())
    witness = json.loads(Path(report["witness"]).read_text())
    assert episode["scenario"]["success_criteria"] == [{
        "type": "complete_any_research", "node_ids": ["r2_0", "r2_1"]}]
    assert [step["item"] for step in witness["deposits"]]
    assert witness["goal_mode"] == "any"
    g1.verify_witness(episode["tech_tree"], witness)
    selected = witness["goal_unlocked"][0]
    child = next(node for node in episode["tech_tree"]["nodes"]
                 if node["id"] == selected)
    parent = child["prerequisites"][0]
    assert parent.startswith("r1_")
    assert next(node for node in episode["tech_tree"]["nodes"]
                if node["id"] == parent)["choice_group"] == "research_level_1"
    with pytest.raises(g1.GeneratorError, match="does not unlock a required research goal"):
        g1.verify_witness(episode["tech_tree"], witness, ["survey"], "all")


@pytest.mark.parametrize(("config_path", "seed"), [
    (TRAIN, 0), (TRAIN, 7), (TRAIN, 42), (TRAIN, 2**63 - 1),
    (BRANCHES, 7),
])
@pytest.mark.local_validation
def test_public_generated_research_goal_has_legal_action_path(tmp_path,
                                                               config_path, seed):
    """Generated research missions win from legal resource actions."""
    try:
        _find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip("no thaw-sim binary; run cargo build")

    report = g1.generate(config_path, seed, tmp_path / "physical")
    episode = tomllib.loads(Path(report["episode"]).read_text())
    tree = episode["tech_tree"]
    witness = json.loads(Path(report["witness"]).read_text())
    deposits = witness["deposits"]
    required = Counter(deposit["item"] for deposit in deposits)
    assert episode["max_ticks"] == 3000
    choice_mission = config_path == BRANCHES
    if choice_mission:
        assert [node["id"] for node in tree["nodes"]] == [
            "survey", "r1_0", "r1_1", "r2_0", "r2_1",
        ]

    def advance_until(env, state, predicate, phase):
        for _ in range(700):
            if predicate(state.observations[0]):
                return state
            assert not state.terminated, f"episode ended during {phase} at tick {state.tick}"
            state = env.step()
        raise AssertionError(f"{phase} did not finish by tick {state.tick}")

    def completed(env, state, action_type):
        return advance_until(
            env, state,
            lambda obs: obs["last_action_outcome"]["action_executed"]["action_type"]
            == action_type and obs["last_action_outcome"]["result"] == "success"
            and obs["last_action_outcome"]["outcome_tick"] == obs["tick"],
            action_type,
        )

    with ThawMultiSeat() as env:
        state = env.reset(report["episode"], seed=seed)
        assert env.agent_ids == (0, 1)
        assert state.observations[0]["research_unlocked"] == ["survey"]
        assert state.observations[1]["research_unlocked"] == ["survey"]
        # The second scientist remains idle. The witness uses this seat's
        # filtered observations, the public generated config for the outpost
        # position, and normal wire actions.
        for raw, product, item in (("GeothermalOre", "HeatCell", "heat_cell"),
                                   ("CryoCrystal", "FuelRod", "fuel_rod")):
            if not required[item]:
                continue
            visible = state.observations[0]["visible_resources"]
            node = next(node for node in visible if node["resource_type"] == raw
                        and node["zone_id"] in (1, 3))
            state = env.step({0: {"Move": {"target": node["position"]}}})
            state = advance_until(
                env, state,
                lambda obs: any(target["node_id"] == node["node_id"] for target in
                                obs["available_actions"]["can_gather"]),
                f"travel to {raw}",
            )
            for _ in range(required[item]):
                state = env.step({0: {"Gather": {"resource_node": node["node_id"]}}})
                state = completed(env, state, "gather")
                assert any(slot["item_type"] == raw for slot in
                           state.observations[0]["self_state"]["inventory"])

            state = env.step({0: {"Move": {"target": episode["outpost"]["position"]}}})
            state = advance_until(
                env, state,
                lambda obs: obs["self_state"]["current_zone"] ==
                episode["outpost"]["zone_id"] and bool(
                    obs["available_actions"]["can_process"]),
                f"return with {raw}",
            )
            for _ in range(required[item]):
                observation = state.observations[0]
                slots = observation["self_state"]["inventory"]
                slot = next(slot["slot_index"] for slot in slots
                            if slot["item_type"] == raw)
                station = next(target["station_id"] for target in
                               observation["available_actions"]["can_process"]
                               if slot in target["processable_inventory_slots"])
                state = env.step({0: {"Process": {"input_slot": slot,
                                                   "station": station}}})
                state = completed(env, state, "process")
                assert any(slot["item_type"] == product for slot in
                           state.observations[0]["self_state"]["inventory"])

        committed = []
        for deposit in deposits:
            product = {"heat_cell": "HeatCell", "fuel_rod": "FuelRod"}[
                deposit["item"]]
            observation = state.observations[0]
            slots = observation["self_state"]["inventory"]
            slot = next(slot["slot_index"] for slot in slots
                        if slot["item_type"] == product)
            target_id = next(target["target_id"] for target in
                             observation["available_actions"]["can_deposit"]
                             if target["target_type"] == "outpost"
                             and product in target["accepts"]
                             and slot in target["depositable_inventory_slots"])
            state = env.step({0: {"Deposit": {"target": target_id,
                                               "slot": slot}}})
            state = completed(env, state, "deposit")
            events = [event["data"]["node"] for event in
                      state.observations[0]["events"]
                      if event["event_type"] == "tech_committed"]
            assert events == deposit["committed"]
            committed.extend(events)
            assert state.observations[0]["research_unlocked"] == sorted(
                ["survey", *committed])
            assert state.observations[1]["research_unlocked"] == sorted(
                ["survey", *committed])

        if choice_mission:
            assert len(set(committed) & set(witness["goal_nodes"])) == 1
            assert sum(node.startswith("r1_") for node in committed) == 1
            assert sum(node.startswith("r2_") for node in committed) == 1
        else:
            assert set(committed) == {node["id"] for node in tree["nodes"][1:]}
        assert state.tick < episode["max_ticks"]
        assert not state.terminated
        saved = env.save_snapshot()
        first_continuation = env.step({0: "Noop", 1: "Noop"})
        assert env.restore_snapshot(saved) == state
        assert env.step({0: "Noop", 1: "Noop"}) == first_continuation
        state = first_continuation
        while not state.terminated:
            state = env.step({0: "Noop", 1: "Noop"})
        assert state.tick == episode["max_ticks"]
        assert state.result["outcome"] == "win"
        research_result = state.result["scenario_results"][0]
        assert research_result["met"] is True
        assert research_result["met"] is True
        if not choice_mission:
            assert research_result["detail"] == "committed 4 of 4 required research nodes"

    short = deepcopy(episode)
    short["max_ticks"] = 2
    short_path = tmp_path / "unfinished.toml"
    short_path.write_text(toml.dumps(short))
    with ThawMultiSeat() as passive:
        state = passive.reset(str(short_path), seed=seed)
        state = passive.step({0: "Noop", 1: "Noop"})
        assert state.result["outcome"] == "partial"
        research_result = state.result["scenario_results"][0]
        assert research_result["met"] is False
        assert research_result["met"] is False
