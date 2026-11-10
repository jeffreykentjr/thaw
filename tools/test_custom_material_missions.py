"""Creator-made missions win through legal player actions."""

from __future__ import annotations

from pathlib import Path
import tomllib

import pytest

from openreward import sim_manager
from openreward.python_api import ThawMultiSeat


ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "thaw-sim/content/registry_custom_materials.toml"
LUA_DEPOSIT = ROOT / "thaw-sim/content/lua_custom_raw_deposit.lua"


def _available_sim() -> None:
    try:
        sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip("build a matching thaw-sim binary first")


def _slot_for(observation: dict, item: str) -> int | None:
    return next(
        (
            row["slot_index"]
            for row in observation["self_state"]["inventory"]
            if row["item_type"] and row["item_type"].casefold() == item.casefold()
            and row["quantity"] > 0
        ),
        None,
    )


def _process_action(observation: dict, output_item: str) -> dict | None:
    offers = observation["available_actions"]
    for station in offers["can_process"]:
        recipe = next(
            (
                row
                for row in station.get("recipes", [])
                if row["output_item"].casefold() == output_item.casefold()
                and row["input_slot"] in station["processable_inventory_slots"]
            ),
            None,
        )
        if recipe:
            return {
                "Process": {
                    "input_slot": recipe["input_slot"],
                    "station": station["station_id"],
                    "recipe_id": recipe["recipe_id"],
                }
            }
    return None


def _deposit_action(observation: dict, item: str) -> dict | None:
    slot = _slot_for(observation, item)
    if slot is None:
        return None
    target = next(
        (
            row
            for row in observation["available_actions"]["can_deposit"]
            if item.casefold() in {name.casefold() for name in row["accepts"]}
            and slot in row["depositable_inventory_slots"]
        ),
        None,
    )
    if target is None:
        return None
    return {"Deposit": {"target": target["target_id"], "slot": slot}}


def _is_running_action(observation: dict) -> bool:
    outcome = observation.get("last_action_outcome") or {}
    return outcome.get("result") in {"started", "pending"}


@pytest.mark.parametrize(
    ("episode_name", "uses_lua"),
    [
        ("custom_material_delivery_dev.toml", False),
        ("custom_raw_delivery_dev.toml", False),
        ("lua_custom_material_delivery_dev.toml", True),
    ],
)
def test_custom_delivery_missions_win_from_their_original_setup(
    episode_name: str,
    uses_lua: bool,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _available_sim()

    args = ["--content-registry", str(REGISTRY)]
    if uses_lua:
        args.extend(["--lua-mod", str(LUA_DEPOSIT)])
    monkeypatch.setenv("THAW_SIM_EXTRA_ARGS", " ".join(args))

    episode = ROOT / "episodes" / episode_name
    episode_config = tomllib.loads(episode.read_text())
    with ThawMultiSeat() as env:
        state = env.reset(str(episode), seed=episode_config["seed"])
        initial = state.observations[0]
        goals = initial["scenario_item_progress"]
        assert len(goals) == 1
        target_item = goals[0]["item"].casefold()
        actions_used: list[str] = []
        interaction_sent = False

        if uses_lua:
            assert not any(
                resource["resource_type"] == "obsidian"
                for resource in initial["visible_resources"]
            )
            assert initial["available_actions"]["can_interact"]

        for _ in range(24):
            if state.terminated:
                break

            observation = state.observations[0]
            offers = observation["available_actions"]
            inventory = observation["self_state"]["inventory"]
            outcome = observation.get("last_action_outcome") or {}
            if outcome.get("result") in ("started", "pending"):
                # An omitted command lets the currently offered action finish.
                state = env.step()
                continue

            delivered_item = next(
                (
                    item
                    for item in inventory
                    if item["item_type"]
                    and item["item_type"].casefold() == target_item
                    and item["quantity"] > 0
                ),
                None,
            )
            deposit = next(
                (
                    target
                    for target in offers["can_deposit"]
                    if delivered_item
                    and target_item
                    in {item.casefold() for item in target["accepts"]}
                    and delivered_item["slot_index"]
                    in target["depositable_inventory_slots"]
                ),
                None,
            )
            if deposit:
                action = {
                    "Deposit": {
                        "target": deposit["target_id"],
                        "slot": delivered_item["slot_index"],
                    }
                }
                actions_used.append("Deposit")
                state = env.step({0: action})
                continue

            process = None
            for station in offers["can_process"]:
                recipe = next(
                    (
                        recipe
                        for recipe in station["recipes"]
                        if recipe["output_item"].casefold() == target_item
                        and recipe["input_slot"]
                        in station["processable_inventory_slots"]
                    ),
                    None,
                )
                if recipe:
                    process = {
                        "Process": {
                            "input_slot": recipe["input_slot"],
                            "station": station["station_id"],
                            "recipe_id": recipe["recipe_id"],
                        }
                    }
                    break

            if process:
                actions_used.append("Process")
                state = env.step({0: process})
            elif offers["can_gather"]:
                node = offers["can_gather"][0]
                actions_used.append("Gather")
                state = env.step({0: {"Gather": {"resource_node": node["node_id"]}}})
            elif uses_lua and not interaction_sent and offers["can_interact"]:
                control = offers["can_interact"][0]
                actions_used.append("Interact")
                interaction_sent = True
                state = env.step({0: {"Interact": {
                    "interaction_id": control["interaction_id"],
                }}})
            else:
                state = env.step()

        assert state.terminated, f"{episode_name} did not end within its episode limit"
        assert state.result["outcome"] == "win", state.result["scenario_results"]
        assert all(result["met"] for result in state.result["scenario_results"])
        assert {"Gather", "Process", "Deposit"} <= set(actions_used)
        if uses_lua:
            assert actions_used[0] == "Interact"


def test_custom_relay_mission_wins_with_the_registered_build_material(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _available_sim()
    monkeypatch.setenv("THAW_SIM_EXTRA_ARGS", f"--content-registry {REGISTRY}")
    episode = ROOT / "episodes/custom_material_relay_dev.toml"
    config = tomllib.loads(episode.read_text())
    relay_position = next(
        zone["position"]
        for zone in config["map"]["zones"]
        if zone["zone_id"] == 1
    )
    with ThawMultiSeat() as env:
        state = env.reset(str(episode), seed=43)
        actions_used: set[str] = set()

        for _ in range(30):
            if state.terminated:
                break
            observation = state.observations[0]
            if _is_running_action(observation):
                state = env.step()
                continue

            progress = observation["scenario_structure_progress"][0]
            if progress["built"]:
                state = env.step()
                continue

            ceramic = _slot_for(observation, "ceramic")
            obsidian = _slot_for(observation, "obsidian")
            if ceramic is not None:
                if observation["self_state"]["current_zone"] != progress["zone_id"]:
                    assert observation["available_actions"]["can_move"]
                    action = {"Move": {"target": relay_position}}
                    actions_used.add("Move")
                    state = env.step({0: action})
                    continue

                build = observation["available_actions"]["can_build"]
                assert build is not None
                relay = next(
                    row
                    for row in build["buildable"]
                    if row["structure_type"] == "CommRelay"
                )
                assert relay["can_afford"]
                action = {
                    "Build": {
                        "structure_type": "CommRelay",
                        "position": relay_position,
                    }
                }
                actions_used.add("Build")
                state = env.step({0: action})
                continue

            process = _process_action(observation, "ceramic")
            if process:
                actions_used.add("Process")
                state = env.step({0: process})
            else:
                assert obsidian is None, "the offered Obsidian recipe is missing"
                node = next(
                    row
                    for row in observation["available_actions"]["can_gather"]
                    if row["resource_type"].casefold() == "obsidian"
                )
                actions_used.add("Gather")
                state = env.step({0: {"Gather": {"resource_node": node["node_id"]}}})

        assert state.terminated, "custom relay mission did not reach its deadline"
        assert state.result["outcome"] == "win", state.result["scenario_results"]
        assert all(row["met"] for row in state.result["scenario_results"])
        assert {"Gather", "Process", "Move", "Build"} <= actions_used


def test_custom_research_mission_unlocks_and_uses_its_recipe(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _available_sim()
    monkeypatch.setenv("THAW_SIM_EXTRA_ARGS", f"--content-registry {REGISTRY}")
    episode = ROOT / "episodes/custom_material_research_dev.toml"
    with ThawMultiSeat() as env:
        state = env.reset(str(episode), seed=42)
        actions_used: set[str] = set()
        research_unlocked = False
        unlocked_recipe_seen = False
        assert not any(
            recipe["recipe_id"] == "silica_to_glass"
            for station in state.observations[0]["available_actions"]["can_process"]
            for recipe in station["recipes"]
        )

        for _ in range(24):
            if state.terminated:
                break
            observation = state.observations[0]
            if _is_running_action(observation):
                state = env.step()
                continue

            if "glass_study" in observation["research_unlocked"]:
                research_unlocked = True
                unlocked_recipe_seen |= any(
                    recipe["recipe_id"] == "silica_to_glass"
                    for station in observation["available_actions"]["can_process"]
                    for recipe in station["recipes"]
                )

            ceramic = _slot_for(observation, "ceramic")
            glass = _slot_for(observation, "glass")
            if ceramic is not None and not research_unlocked:
                action = _deposit_action(observation, "ceramic")
                if action:
                    actions_used.add("Deposit")
                    state = env.step({0: action})
                    continue

            if glass is not None:
                action = _deposit_action(observation, "glass")
                if action:
                    actions_used.add("Deposit")
                    state = env.step({0: action})
                    continue

            process = _process_action(
                observation, "glass" if research_unlocked else "ceramic"
            )
            if process:
                actions_used.add("Process")
                state = env.step({0: process})
                continue

            needed_raw = "silica" if research_unlocked else "obsidian"
            node = next(
                (
                    row
                    for row in observation["available_actions"]["can_gather"]
                    if row["resource_type"].casefold() == needed_raw
                ),
                None,
            )
            if node:
                actions_used.add("Gather")
                state = env.step({0: {"Gather": {"resource_node": node["node_id"]}}})
            else:
                state = env.step()

        assert research_unlocked, "Ceramic delivery did not commit the research node"
        assert unlocked_recipe_seen, "research did not expose the Glass recipe"
        assert state.terminated, "custom research mission did not reach its deadline"
        assert state.result["outcome"] == "win", state.result["scenario_results"]
        assert all(row["met"] for row in state.result["scenario_results"])
        assert {"Gather", "Process", "Deposit"} <= actions_used


def test_custom_repair_material_is_visible_before_it_is_carried(monkeypatch):
    _available_sim()
    monkeypatch.setenv("THAW_SIM_EXTRA_ARGS", f"--content-registry {REGISTRY}")
    from openreward.observation import render_observation_json

    with ThawMultiSeat() as env:
        state = env.reset(str(ROOT / "episodes/custom_material_repair_dev.toml"), seed=42)
        for _ in range(70):
            observation = state.observations[0]
            relay = next((s for s in observation["visible_structures"]
                          if s["structure_type"] == "CommRelay"), None)
            if relay:
                assert relay["repair_material_item"] == "glass"
                assert _slot_for(observation, "glass") is None
                assert not observation["available_actions"]["can_repair"]
                model = render_observation_json(0, observation, {0: observation},
                    env.episode_layout, world_details=True)
                assert model["visible_structures"][0]["repair_material_item"] == "glass"
                assert state.tick < 80 and not state.terminated
                return
            if _is_running_action(observation):
                state = env.step()
                continue
            goal = observation["scenario_structure_progress"][0]
            if _slot_for(observation, "ceramic") is not None:
                if observation["self_state"]["current_zone"] != goal["zone_id"]:
                    position = next(z["position"] for z in env.episode_layout["zones"]
                                    if z["zone_id"] == goal["zone_id"])
                    action = {"Move": {"target": position}}
                else:
                    action = {"Build": {"structure_type": goal["structure"],
                                        "position": observation["self_state"]["position"]}}
            else:
                action = _process_action(observation, "ceramic")
                if not action:
                    node = next(n for n in observation["available_actions"]["can_gather"]
                                if n["resource_type"] == "obsidian")
                    action = {"Gather": {"resource_node": node["node_id"]}}
            state = env.step({0: action})
        pytest.fail("the legal construction path did not expose its relay")


def test_custom_repair_mission_wins_after_the_scheduled_quake(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _available_sim()
    monkeypatch.setenv("THAW_SIM_EXTRA_ARGS", f"--content-registry {REGISTRY}")
    episode = ROOT / "episodes/custom_material_repair_dev.toml"
    config = tomllib.loads(episode.read_text())
    relay_position = next(
        zone["position"]
        for zone in config["map"]["zones"]
        if zone["zone_id"] == 1
    )
    with ThawMultiSeat() as env:
        state = env.reset(str(episode), seed=42)
        actions_used: set[str] = set()
        quake_damaged_relay = False
        relay_restored = False

        for _ in range(280):
            if state.terminated:
                break
            observation = state.observations[0]
            if _is_running_action(observation):
                state = env.step()
                continue

            progress = observation["scenario_structure_progress"][0]
            if progress["built"]:
                health = observation["scenario_structure_health_progress"][0]
                quake_damaged_relay |= health["health_fraction"] < 0.8
                relay_restored |= (
                    quake_damaged_relay and health["health_fraction"] >= 0.8
                )
                repair = next(
                    iter(observation["available_actions"]["can_repair"]), None
                )
                glass_slot = _slot_for(observation, "glass")
                if repair and glass_slot is not None:
                    assert repair["material_item"].casefold() == "glass"
                    actions_used.add("Repair")
                    state = env.step(
                        {0: {"Repair": {"target": repair["structure_id"]}}}
                    )
                else:
                    state = env.step()
                continue

            ceramic_slot = _slot_for(observation, "ceramic")
            glass_slot = _slot_for(observation, "glass")
            obsidian_slot = _slot_for(observation, "obsidian")
            silica_slot = _slot_for(observation, "silica")

            if ceramic_slot is None and obsidian_slot is None:
                raw_type = "obsidian"
            elif ceramic_slot is None:
                raw_type = None
                process = _process_action(observation, "ceramic")
                if process:
                    actions_used.add("Process")
                    state = env.step({0: process})
                    continue
            elif glass_slot is None and silica_slot is None:
                raw_type = "silica"
            elif glass_slot is None:
                raw_type = None
                process = _process_action(observation, "glass")
                if process:
                    actions_used.add("Process")
                    state = env.step({0: process})
                    continue
            else:
                raw_type = None

            if raw_type:
                node = next(
                    row
                    for row in observation["available_actions"]["can_gather"]
                    if row["resource_type"].casefold() == raw_type
                )
                actions_used.add("Gather")
                state = env.step({0: {"Gather": {"resource_node": node["node_id"]}}})
                continue

            if observation["self_state"]["current_zone"] != progress["zone_id"]:
                assert observation["available_actions"]["can_move"]
                actions_used.add("Move")
                state = env.step({0: {"Move": {"target": relay_position}}})
                continue

            build = observation["available_actions"]["can_build"]
            assert build is not None
            relay = next(
                row
                for row in build["buildable"]
                if row["structure_type"] == "CommRelay"
            )
            assert relay["can_afford"]
            actions_used.add("Build")
            state = env.step(
                {0: {"Build": {"structure_type": "CommRelay", "position": relay_position}}}
            )

        assert state.terminated, "custom repair mission did not reach its deadline"
        assert state.result["outcome"] == "win", state.result["scenario_results"]
        assert all(row["met"] for row in state.result["scenario_results"])
        assert quake_damaged_relay, "the scheduled quake did not damage the relay"
        assert relay_restored, "the Glass repair did not restore the required health"
        assert {"Gather", "Process", "Move", "Build", "Repair"} <= actions_used


def test_authored_resource_deposit_control_completes_a_delivery_mission(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _available_sim()
    monkeypatch.setenv("THAW_SIM_EXTRA_ARGS", f"--content-registry {REGISTRY}")
    episode = ROOT / "episodes/resource_cache_interaction_dev.toml"
    config = tomllib.loads(episode.read_text())
    positions = {
        zone["zone_id"]: zone["position"] for zone in config["map"]["zones"]
    }
    with ThawMultiSeat() as env:
        state = env.reset(str(episode), seed=42)
        initial = state.observations[0]
        assert not initial["available_actions"]["can_gather"]
        initial_control = next(
            row
            for row in initial["available_actions"]["can_interact"]
            if row["interaction_id"] == 1
        )
        assert not initial_control["available"]
        actions_used: set[str] = set()
        interaction_used = False

        for _ in range(40):
            if state.terminated:
                break
            observation = state.observations[0]
            if _is_running_action(observation):
                state = env.step()
                continue

            fuel_rod = _slot_for(observation, "FuelRod")
            if fuel_rod is not None:
                action = _deposit_action(observation, "FuelRod")
                if action:
                    actions_used.add("Deposit")
                    state = env.step({0: action})
                    continue

            crystal = _slot_for(observation, "CryoCrystal")
            if crystal is not None:
                if observation["self_state"]["current_zone"] != 0:
                    assert observation["available_actions"]["can_move"]
                    actions_used.add("Move")
                    state = env.step({0: {"Move": {"target": positions[0]}}})
                    continue
                process = _process_action(observation, "FuelRod")
                if process:
                    actions_used.add("Process")
                    state = env.step({0: process})
                    continue

            if observation["self_state"]["current_zone"] != 1:
                assert observation["available_actions"]["can_move"]
                actions_used.add("Move")
                state = env.step({0: {"Move": {"target": positions[1]}}})
                continue

            if not interaction_used:
                control = next(
                    row
                    for row in observation["available_actions"]["can_interact"]
                    if row["interaction_id"] == 1
                )
                assert control["available"]
                interaction_used = True
                actions_used.add("Interact")
                state = env.step(
                    {0: {"Interact": {"interaction_id": control["interaction_id"]}}}
                )
                state = env.step()
                continue

            node = next(
                (
                    row
                    for row in observation["available_actions"]["can_gather"]
                    if row["resource_type"].casefold() == "cryocrystal"
                ),
                None,
            )
            if node is None:
                state = env.step()
                continue
            actions_used.add("Gather")
            state = env.step({0: {"Gather": {"resource_node": node["node_id"]}}})

        assert interaction_used
        assert state.terminated, "resource-cache mission did not reach its deadline"
        assert state.result["outcome"] == "win", state.result["scenario_results"]
        assert all(row["met"] for row in state.result["scenario_results"])
        assert {"Move", "Interact", "Gather", "Process", "Deposit"} <= actions_used


def test_extraction_depot_stockpiles_a_required_registry_good(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """An extraction episode can require a registry good at the depot."""
    _available_sim()
    monkeypatch.setenv("THAW_SIM_EXTRA_ARGS", f"--content-registry {REGISTRY}")

    episode = ROOT / "episodes" / "custom_material_extraction_dev.toml"
    with ThawMultiSeat() as env:
        state = env.reset(str(episode), seed=58)
        assert env.episode_info["extraction"]["required_goods"] == {"ceramic": 1}
        goal = state.observations[0]["scenario_item_progress"][0]
        assert (goal["item"].casefold(), goal["delivered"], goal["required"]) == (
            "ceramic", 0, 1)

        node = state.observations[0]["available_actions"]["can_gather"][0]["node_id"]
        state = env.step({0: {"Gather": {"resource_node": node}}})
        while _is_running_action(state.observations[0]):
            state = env.step()
        state = env.step({0: _process_action(state.observations[0], "ceramic")})
        while _is_running_action(state.observations[0]):
            state = env.step()

        observation = state.observations[0]
        slot = _slot_for(observation, "ceramic")
        depot = next(row for row in observation["available_actions"]["can_deposit"]
                     if row["target_type"] == "extraction_depot")
        assert "ceramic" in {name.casefold() for name in depot["accepts"]}
        assert slot in depot["depositable_inventory_slots"]
        state = env.step({0: {"Deposit": {"target": depot["target_id"], "slot": slot}}})
        goal = state.observations[0]["scenario_item_progress"][0]
        assert goal["delivered"] >= 1

        while not state.terminated:
            state = env.step()
        assert state.result["outcome"] == "win"
        assert state.result["extraction_completion"] == 1.0


def test_extraction_falls_short_without_the_required_registry_good(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The three built-in requirements are zero here, so only the registry
    good keeps an idle team from a full extraction."""
    _available_sim()
    monkeypatch.setenv("THAW_SIM_EXTRA_ARGS", f"--content-registry {REGISTRY}")

    episode = ROOT / "episodes" / "custom_material_extraction_dev.toml"
    with ThawMultiSeat() as env:
        state = env.reset(str(episode), seed=58)
        extraction = env.episode_info["extraction"]
        assert extraction["required_goods"] == {"ceramic": 1}
        assert (extraction["required_heat_cells"], extraction["required_fuel_rods"],
                extraction["required_filter_compound"]) == (0, 0, 0)
        while not state.terminated:
            state = env.step()
        assert state.result["outcome"] != "win"
        assert state.result["extraction_completion"] == 0.0
