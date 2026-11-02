"""Free live episodes for opt-in processing choices."""

from __future__ import annotations

from pathlib import Path
import shlex

import pytest
import toml

from openreward.catalog_actions import CatalogMapper
from openreward.python_api import ThawMultiSeat
from openreward.sim_manager import _find_thaw_sim_binary


def _sim_available() -> bool:
    try:
        _find_thaw_sim_binary()
        return True
    except FileNotFoundError:
        return False


pytestmark = pytest.mark.skipif(not _sim_available(), reason="thaw-sim binary not built")


def _episode(tmp_path: Path, name: str, *, enabled: bool,
             process_duration: int = 3) -> str:
    config = toml.load(Path(__file__).parents[1] / "episodes/level0_1x.toml")
    config["params"]["geothermal_fuel_recipe"] = enabled
    config["params"]["gather_duration"] = 2
    config["params"]["process_duration"] = process_duration
    config["map"]["zones"][1]["position"] = {"x": -8.0, "y": 0.0}
    config["max_ticks"] = 80
    path = tmp_path / f"{name}.toml"
    path.write_text(toml.dumps(config))
    return str(path)


def _until(env: ThawMultiSeat, action: dict, result: str = "success"):
    state = env.step({0: action})
    for _ in range(10):
        outcome = state.observations[0]["last_action_outcome"]
        if outcome["result"] == result:
            return state
        assert outcome["result"] in {"started", "pending"}, outcome
        state = env.step()
    raise AssertionError(f"action did not reach {result}")


def _gather(env: ThawMultiSeat, state):
    nodes = state.observations[0]["available_actions"]["can_gather"]
    node = next(node for node in nodes if node["resource_type"] == "GeothermalOre")
    state = _until(env, {"Gather": {"resource_node": node["node_id"]}})
    inventory = state.observations[0]["self_state"]["inventory"]
    assert inventory[0]["item_type"] == "GeothermalOre"
    return state


def _arm(config: str, recipe_id: str | None):
    with ThawMultiSeat() as env:
        state = _gather(env, env.reset(config, seed=42))
        choices = state.observations[0]["available_actions"]["can_process"][0]["recipes"]
        assert [(choice["recipe_id"], choice["output_item"]) for choice in choices] == [
            ("geothermal_ore_to_heat_cell", "HeatCell"),
            ("geothermal_ore_to_fuel_rod", "FuelRod"),
        ]
        command = {"input_slot": 0, "station": 0}
        if recipe_id is not None:
            command["recipe_id"] = recipe_id
        state = _until(env, {"Process": command})
        inventory = state.observations[0]["self_state"]["inventory"]
        product = inventory[1]
        before = state.observations[0]["base_status"]
        state = _until(env, {"Deposit": {"target": 0, "slot": 1}})
        after = state.observations[0]["base_status"]
        return product, before, after


def test_paired_geothermal_choice_changes_the_outpost_supply(tmp_path):
    config = _episode(tmp_path, "choice", enabled=True)
    heat, heat_before, heat_after = _arm(config, None)
    fuel, fuel_before, fuel_after = _arm(config, "geothermal_ore_to_fuel_rod")
    assert heat["item_type"] == "HeatCell" and heat["quantity"] > 0
    assert fuel["item_type"] == "FuelRod" and fuel["quantity"] > 0
    assert fuel["quantity"] < heat["quantity"]
    assert heat_after["thermal"]["buffer"] > heat_before["thermal"]["buffer"]
    assert fuel_after["power"]["buffer"] > fuel_before["power"]["buffer"]
    assert heat_after["thermal"]["buffer"] - heat_before["thermal"]["buffer"] > (
        fuel_after["thermal"]["buffer"] - fuel_before["thermal"]["buffer"]
    )
    assert fuel_after["power"]["buffer"] - fuel_before["power"]["buffer"] > (
        heat_after["power"]["buffer"] - heat_before["power"]["buffer"]
    )


def test_invalid_recipe_fails_early_and_switch_interrupts_in_flight_work(tmp_path):
    # Leave enough processing ticks for a command that lands one tick late
    # at the manual-step boundary (#292) to interrupt before completion.
    config = _episode(tmp_path, "switch", enabled=True, process_duration=6)

    def switched(env, command, detail):
        for _ in range(3):
            state = env.step({0: command})
            outcome = state.observations[0]["last_action_outcome"]
            if outcome["result"] == "interrupted":
                assert outcome["detail"] == detail
                return state
            assert outcome["result"] == "pending", outcome
        raise AssertionError(f"process switch did not interrupt: {detail}")

    with ThawMultiSeat() as env:
        state = _gather(env, env.reset(config, seed=42))
        raw = state.observations[0]["self_state"]["inventory"][0]
        state = env.step({0: {"Process": {"input_slot": 0, "station": 0, "recipe_id": "unknown"}}})
        obs = state.observations[0]
        assert obs["last_action_outcome"]["result"] == "failed_precondition"
        assert "recipe" in obs["last_action_outcome"]["detail"]
        assert obs["self_state"]["inventory"][0] == raw
        assert obs["base_status"]["processing_station"]["occupied_slots"] == 0

        fuel = {"Process": {"input_slot": 0, "station": 0,
                            "recipe_id": "geothermal_ore_to_fuel_rod"}}
        default = {"Process": {"input_slot": 0, "station": 0}}
        assert env.step({0: fuel}).observations[0]["last_action_outcome"]["result"] == "started"
        state = switched(env, default, "recipe changed")
        assert state.observations[0]["self_state"]["inventory"][0] == raw
        assert state.observations[0]["base_status"]["processing_station"]["occupied_slots"] == 0
        assert env.step({0: default}).observations[0]["last_action_outcome"]["result"] == "started"
        material = {"Process": {"input_slot": 0, "station": 0, "building_material": True}}
        state = switched(env, material, "conversion changed")
        assert state.observations[0]["self_state"]["inventory"][0] == raw
        state = _until(env, default)
        assert state.observations[0]["self_state"]["inventory"][1]["item_type"] == "HeatCell"


def test_disabled_choice_keeps_legacy_observation_and_processing(tmp_path):
    config = _episode(tmp_path, "disabled", enabled=False)
    with ThawMultiSeat() as env:
        state = _gather(env, env.reset(config, seed=42))
        target = state.observations[0]["available_actions"]["can_process"][0]
        assert "recipes" not in target
        state = env.step({0: {"Process": {"input_slot": 0, "station": 0,
                                          "recipe_id": "geothermal_ore_to_fuel_rod"}}})
        assert state.observations[0]["last_action_outcome"]["result"] == "failed_precondition"
        state = _until(env, {"Process": {"input_slot": 0, "station": 0}})
        assert state.observations[0]["self_state"]["inventory"][1]["item_type"] == "HeatCell"


def test_cryo_recipe_candidate_changes_live_yield_and_filtered_offer(tmp_path, monkeypatch):
    source = (Path(__file__).parents[1] / "thaw-sim/content/registry_v1.toml").read_text()
    candidate = tmp_path / "low_cryo_yield.toml"
    candidate.write_text(source.replace(
        "id = \"cryo_crystal_to_fuel_rod\"\ninput = \"cryo_crystal\"\n"
        "output = \"fuel_rod\"\nyield_factor = 0.6",
        "id = \"cryo_crystal_to_fuel_rod\"\ninput = \"cryo_crystal\"\n"
        "output = \"fuel_rod\"\nyield_factor = 0.2",
    ))
    assert candidate.read_text() != source
    config = toml.load(Path(__file__).parents[1] / "episodes/level0_1x.toml")
    config["params"].update(gather_duration=2, process_duration=2,
                            geothermal_fuel_recipe=True)
    cryo = next(row for row in config["resources"]
                if row["resource_type"] == "cryo_crystal")
    cryo.update(zone_id=0, quality=1.0)
    episode = tmp_path / "cryo_recipe.toml"
    episode.write_text(toml.dumps(config))

    def run(registry):
        if registry is None:
            monkeypatch.delenv("THAW_SIM_EXTRA_ARGS", raising=False)
        else:
            monkeypatch.setenv("THAW_SIM_EXTRA_ARGS",
                               f"--content-registry {shlex.quote(str(registry))}")
        with ThawMultiSeat() as env:
            state = env.reset(str(episode), seed=42)
            node = next(row for row in
                        state.observations[0]["available_actions"]["can_gather"]
                        if row["resource_type"] == "CryoCrystal")
            state = _until(env, {"Gather": {"resource_node": node["node_id"]}})
            inventory = state.observations[0]["self_state"]["inventory"]
            raw = next(row for row in inventory if row["item_type"] == "CryoCrystal")
            offer = state.observations[0]["available_actions"]["can_process"][0]
            assert offer["processable_inventory_slots"] == [raw["slot_index"]]
            assert len(offer["recipes"]) == 3
            recipe = next(row for row in offer["recipes"]
                          if row["recipe_id"] == "cryo_crystal_to_fuel_rod")
            assert recipe["input_slot"] == raw["slot_index"]
            assert recipe["recipe_id"] == "cryo_crystal_to_fuel_rod"
            assert recipe["output_item"] == "FuelRod"
            assert recipe["yield_factor"] == pytest.approx(
                0.6 if registry is None else 0.2)
            filter_recipe = next(row for row in offer["recipes"]
                                 if row["recipe_id"] == "cryo_crystal_to_filter_compound")
            assert filter_recipe["output_item"] == "FilterCompound"
            assert filter_recipe["yield_factor"] == pytest.approx(0.35)
            assert state.observations[1]["available_actions"]["can_process"] == []
            mapper = CatalogMapper(env.episode_layout, env.outpost_location)
            catalog, commands = mapper.project(state.observations[0], state.tick,
                                               False, seat_id=0)
            assert mapper.observation_space.contains(catalog)
            recipe_rows = [i for i, command in enumerate(commands)
                           if command == {"Process": {
                               "input_slot": raw["slot_index"], "station": 0,
                               "recipe_id": "cryo_crystal_to_fuel_rod"}}]
            assert len(recipe_rows) == 1
            assert catalog["candidate_recipe_codes"][recipe_rows[0]] == 3
            assert catalog["candidate_features"][recipe_rows[0], 6] == pytest.approx(
                recipe["yield_factor"])
            filter_rows = [i for i, command in enumerate(commands)
                           if command == {"Process": {
                               "input_slot": raw["slot_index"], "station": 0,
                               "recipe_id": "cryo_crystal_to_filter_compound"}}]
            assert len(filter_rows) == 1
            assert catalog["candidate_recipe_codes"][filter_rows[0]] == 4
            state = _until(env, {"Process": {
                "input_slot": raw["slot_index"], "station": 0,
                "recipe_id": "cryo_crystal_to_fuel_rod",
            }})
            return raw["quantity"], next(row for row in
                                          state.observations[0]["self_state"]["inventory"]
                                          if row["item_type"] == "FuelRod")["quantity"]

    default_raw, default_fuel = run(None)
    changed_raw, changed_fuel = run(candidate)
    assert default_raw == changed_raw
    assert default_fuel > changed_fuel


def test_shipped_recipe_demo_supports_research_and_blending_from_normal_start(monkeypatch):
    root = Path(__file__).parents[1]
    monkeypatch.setenv('THAW_SIM_EXTRA_ARGS',
                       f'--content-registry {root / "thaw-sim/content/registry_recipe_options.toml"}')
    with ThawMultiSeat() as env:
        state = env.reset(str(root / 'episodes/processing_yield_research_dev.toml'), seed=42)

        def gather(material):
            nonlocal state
            node = next(n for n in state.observations[0]['available_actions']['can_gather']
                        if n['resource_type'] == material)
            state = _until(env, {'Gather': {'resource_node': node['node_id']}})
            return next(s['slot_index'] for s in state.observations[0]['self_state']['inventory']
                        if s['item_type'] == material)

        def process(slot, recipe=None):
            nonlocal state
            args = {'input_slot': slot, 'station': 0}
            if recipe:
                args['recipe_id'] = recipe
            state = _until(env, {'Process': args})
            return next(s for s in state.observations[0]['self_state']['inventory']
                        if s['item_type'] in {'HeatCell', 'FilterCompound'})

        def deposit(product):
            nonlocal state
            state = _until(env, {'Deposit': {'target': 0, 'slot': product['slot_index']}})

        before = process(gather('CryoCrystal'), 'cryo_crystal_to_filter_compound')
        assert before['quantity'] == 2
        deposit(before)
        heat = process(gather('GeothermalOre'))
        deposit(heat)
        assert 'thermal_focus' in state.observations[0]['research_unlocked']
        after = process(gather('CryoCrystal'), 'cryo_crystal_to_filter_compound')
        assert after['quantity'] == 3
        deposit(after)
        primary = gather('CryoCrystal')
        gather('XenofloraSample')
        blended = process(primary, 'cryo_xenoflora_to_filter_compound')
        assert blended['quantity'] == 2  # The bonus targets the other recipe only.
        inventory = state.observations[0]['self_state']['inventory']
        assert not any(s['quantity'] > 0 and s['item_type'] in {'CryoCrystal', 'XenofloraSample'}
                       for s in inventory)
        assert state.tick < 80 and not state.terminated


def test_cryo_choice_can_restore_biofilter_when_xenoflora_is_unavailable(tmp_path):
    config = toml.load(Path(__file__).parents[1] / "episodes/level0_1x.toml")
    config["params"].update(gather_duration=2, process_duration=2,
                            deposit_duration=2, geothermal_fuel_recipe=True)
    config["max_ticks"] = 100
    config["outpost"]["biofilter"]["initial_buffer"] = 0.0
    for resource in config["resources"]:
        if resource["resource_type"] == "xenoflora_sample":
            resource["requires_thaw_level"] = 1.0
    cryo = next(row for row in config["resources"]
                if row["resource_type"] == "cryo_crystal")
    cryo.update(zone_id=0, quality=1.0)
    episode = tmp_path / "cryo_supply_choice.toml"
    episode.write_text(toml.dumps(config))

    def supply(recipe_id):
        with ThawMultiSeat() as env:
            state = env.reset(str(episode), seed=42)
            gather = state.observations[0]["available_actions"]["can_gather"]
            assert not any(row["resource_type"] == "XenofloraSample" for row in gather)
            assert not state.observations[0]["base_status"]["biofilter"]["operational"]
            node = next(row["node_id"] for row in gather
                        if row["resource_type"] == "CryoCrystal")
            state = _until(env, {"Gather": {"resource_node": node}})
            raw = next(row for row in state.observations[0]["self_state"]["inventory"]
                       if row["item_type"] == "CryoCrystal")
            offered = state.observations[0]["available_actions"]["can_process"][0]["recipes"]
            assert {row["recipe_id"] for row in offered} == {
                "cryo_crystal_to_fuel_rod",
                "cryo_crystal_to_filter_compound",
                "cryo_xenoflora_to_filter_compound",
            }
            blend = next(row for row in offered
                         if row["recipe_id"] == "cryo_xenoflora_to_filter_compound")
            assert blend["additional_inputs"] == [
                {"item_type": "XenofloraSample", "quantity_per_input": 1}
            ]
            assert state.observations[1]["available_actions"]["can_process"] == []
            state = _until(env, {"Process": {
                "input_slot": raw["slot_index"], "station": 0,
                "recipe_id": recipe_id}})
            product = next(row for row in state.observations[0]["self_state"]["inventory"]
                           if row["item_type"] in {"FuelRod", "FilterCompound"})
            before = state.observations[0]["base_status"]
            target = next(row for row in
                          state.observations[0]["available_actions"]["can_deposit"]
                          if row["target_id"] == 0)
            assert product["slot_index"] in target["depositable_inventory_slots"]
            state = _until(env, {"Deposit": {"target": 0, "slot": product["slot_index"]}})
            after = state.observations[0]["base_status"]
            return product, before, after

    fuel, fuel_before, fuel_after = supply("cryo_crystal_to_fuel_rod")
    filter_good, filter_before, filter_after = supply(
        "cryo_crystal_to_filter_compound")
    assert fuel["item_type"] == "FuelRod"
    assert filter_good["item_type"] == "FilterCompound"
    assert fuel["quantity"] > filter_good["quantity"] > 0
    assert fuel_after["power"]["buffer"] > fuel_before["power"]["buffer"]
    assert not fuel_after["biofilter"]["operational"]
    assert filter_after["biofilter"]["buffer"] > filter_before["biofilter"]["buffer"]
    assert filter_after["biofilter"]["operational"]


    config["params"]["geothermal_fuel_recipe"] = False
    legacy_episode = tmp_path / "cryo_legacy.toml"
    legacy_episode.write_text(toml.dumps(config))
    with ThawMultiSeat() as env:
        state = env.reset(str(legacy_episode), seed=42)
        node = next(row["node_id"] for row in
                    state.observations[0]["available_actions"]["can_gather"]
                    if row["resource_type"] == "CryoCrystal")
        state = _until(env, {"Gather": {"resource_node": node}})
        raw = next(row for row in state.observations[0]["self_state"]["inventory"]
                   if row["item_type"] == "CryoCrystal")
        assert "recipes" not in state.observations[0]["available_actions"]["can_process"][0]
        state = _until(env, {"Process": {"input_slot": raw["slot_index"], "station": 0}})
        product = next(row for row in state.observations[0]["self_state"]["inventory"]
                       if row["item_type"] == "FuelRod")
        assert product["quantity"] == fuel["quantity"]


def test_creator_authored_material_gathers_processes_and_restores(tmp_path, monkeypatch):
    repo = Path(__file__).parents[1]
    episode = toml.load(repo / "episodes/custom_material_economy_dev.toml")
    assert episode["params"]["geothermal_fuel_recipe"] is False
    monkeypatch.setenv(
        "THAW_SIM_EXTRA_ARGS",
        f"--content-registry {shlex.quote(str(repo / 'thaw-sim/content/registry_custom_materials.toml'))}",
    )
    with ThawMultiSeat() as env:
        state = env.reset(str(repo / "episodes/custom_material_economy_dev.toml"), seed=42)
        observation = state.observations[0]
        node = next(row for row in observation["available_actions"]["can_gather"]
                    if row["resource_type"] == "obsidian")
        state = _until(env, {"Gather": {"resource_node": node["node_id"]}})
        raw = next(row for row in state.observations[0]["self_state"]["inventory"]
                   if row["item_type"] == "obsidian")
        recipes = state.observations[0]["available_actions"]["can_process"][0]["recipes"]
        assert [(row["recipe_id"], row["output_item"]) for row in recipes] == [
            ("obsidian_to_ceramic", "Ceramic")
        ]
        saved = env.save_snapshot()

        def process():
            result = _until(env, {"Process": {
                "input_slot": raw["slot_index"], "station": 0,
                "recipe_id": "obsidian_to_ceramic",
            }})
            return next(row for row in result.observations[0]["self_state"]["inventory"]
                        if row["item_type"] == "ceramic")

        first_product = process()
        restored = env.restore_snapshot(saved)
        assert next(row for row in restored.observations[0]["self_state"]["inventory"]
                    if row["item_type"] == "obsidian") == raw
        assert process() == first_product


def test_creator_material_delivery_mission_wins_from_shipped_episode_and_registry(
        monkeypatch):
    repo = Path(__file__).parents[1]
    registry = repo / "thaw-sim/content/registry_custom_materials.toml"
    episode = repo / "episodes/custom_material_delivery_dev.toml"
    monkeypatch.setenv("THAW_SIM_EXTRA_ARGS", f"--content-registry {shlex.quote(str(registry))}")

    with ThawMultiSeat() as env:
        state = env.reset(str(episode), seed=43)
        assert state.observations[0]["scenario_item_progress"] == [{
            "item": "ceramic", "delivered": 0, "required": 1,
        }]

        observation = state.observations[0]
        node = next(row for row in observation["available_actions"]["can_gather"]
                    if row["resource_type"] == "obsidian")
        state = _until(env, {"Gather": {"resource_node": node["node_id"]}})
        raw = next(row for row in state.observations[0]["self_state"]["inventory"]
                   if row["item_type"] == "obsidian")

        process_offer, recipe = next(
            (station, row)
            for station in state.observations[0]["available_actions"]["can_process"]
            for row in station.get("recipes", [])
            if row["input_slot"] == raw["slot_index"]
            and row["recipe_id"] == "obsidian_to_ceramic"
        )
        state = _until(env, {"Process": {
            "input_slot": raw["slot_index"], "station": process_offer["station_id"],
            "recipe_id": recipe["recipe_id"],
        }})
        ceramic = next(row for row in state.observations[0]["self_state"]["inventory"]
                       if row["item_type"] == "ceramic")
        deposit = next(row for row in
                       state.observations[0]["available_actions"]["can_deposit"]
                       if row["target_id"] == 0
                       and "ceramic" in row["accepts"]
                       and ceramic["slot_index"] in row["depositable_inventory_slots"])
        state = _until(env, {"Deposit": {
            "target": deposit["target_id"], "slot": ceramic["slot_index"],
        }})
        for _ in range(5):
            if state.terminated:
                break
            state = env.step()

        assert state.terminated
        assert state.result["outcome"] == "win"
        assert state.result["scenario_results"][0]["met"] is True


def test_creator_named_raw_resource_can_win_its_shipped_delivery_mission(monkeypatch):
    repo = Path(__file__).parents[1]
    registry = repo / "thaw-sim/content/registry_custom_materials.toml"
    episode = repo / "episodes/custom_raw_delivery_dev.toml"
    monkeypatch.setenv("THAW_SIM_EXTRA_ARGS", f"--content-registry {shlex.quote(str(registry))}")

    with ThawMultiSeat() as env:
        state = env.reset(str(episode), seed=43)
        observation = state.observations[0]
        assert observation["scenario_item_progress"] == [
            {"item": "frostglass", "delivered": 0, "required": 1}
        ]

        node = next(
            row for row in observation["available_actions"]["can_gather"]
            if row["resource_type"] == "moon_ice"
        )
        state = _until(env, {"Gather": {"resource_node": node["node_id"]}})
        raw = next(
            row for row in state.observations[0]["self_state"]["inventory"]
            if row["item_type"] == "moon_ice"
        )
        saved = env.save_snapshot()

        def finish_mission(current):
            raw_slot = next(
                row["slot_index"]
                for row in current.observations[0]["self_state"]["inventory"]
                if row["item_type"] == "moon_ice"
            )
            recipes = [
                row for station in current.observations[0]["available_actions"]["can_process"]
                for row in station.get("recipes", [])
                if row["input_slot"] == raw_slot
            ]
            assert [(row["recipe_id"], row["output_item"]) for row in recipes] == [
                ("moon_ice_to_frostglass", "Frostglass")
            ]
            current = _until(env, {"Process": {
                "input_slot": raw_slot, "station": 0,
                "recipe_id": recipes[0]["recipe_id"],
            }})

            product = next(
                row for row in current.observations[0]["self_state"]["inventory"]
                if row["item_type"] == "frostglass"
            )
            deposit = next(
                row for row in current.observations[0]["available_actions"]["can_deposit"]
                if row["target_id"] == 0
            )
            assert product["slot_index"] in deposit["depositable_inventory_slots"]
            assert "frostglass" in deposit["accepts"]
            current = _until(env, {"Deposit": {
                "target": deposit["target_id"], "slot": product["slot_index"],
            }})

            for _ in range(5):
                if current.terminated:
                    break
                current = env.step()
            assert current.terminated
            assert current.result["outcome"] == "win"
            assert current.result["scenario_results"][0]["met"]
            return product, current.result

        first_product, first_result = finish_mission(state)
        restored = env.restore_snapshot(saved)
        restored_raw = next(
            row for row in restored.observations[0]["self_state"]["inventory"]
            if row["item_type"] == "moon_ice"
        )
        assert restored_raw == raw
        second_product, second_result = finish_mission(restored)
        assert second_product == first_product
        assert second_result["outcome"] == first_result["outcome"] == "win"
        assert second_result["scenario_results"] == first_result["scenario_results"]


def test_player_control_triggers_lua_raw_deposit_and_delivery_win(monkeypatch):
    repo = Path(__file__).parents[1]
    registry = repo / "thaw-sim/content/registry_custom_materials.toml"
    script = repo / "thaw-sim/content/lua_custom_raw_deposit.lua"
    episode = repo / "episodes/lua_custom_material_delivery_dev.toml"
    monkeypatch.setenv(
        "THAW_SIM_EXTRA_ARGS",
        f"--content-registry {shlex.quote(str(registry))} --lua-mod {shlex.quote(str(script))}",
    )

    with ThawMultiSeat() as env:
        state = env.reset(str(episode), seed=43)
        observation = state.observations[0]
        assert observation["scenario_item_progress"] == [
            {"item": "ceramic", "delivered": 0, "required": 1}
        ]
        assert not any(
            row["resource_type"] == "obsidian"
            for row in observation["available_actions"]["can_gather"]
        )
        scan = next(
            row for row in observation["available_actions"]["can_interact"]
            if row["name"] == "Scan the outpost berm"
        )
        state = _until(env, {"Interact": {"interaction_id": scan["interaction_id"]}})
        state = env.step()
        observation = state.observations[0]
        node = next(
            row for row in observation["available_actions"]["can_gather"]
            if row["resource_type"] == "obsidian"
        )
        node_id = node["node_id"]
        saved = env.save_snapshot()

        def finish_mission(current):
            current = _until(env, {"Gather": {"resource_node": node_id}})
            raw = next(
                row for row in current.observations[0]["self_state"]["inventory"]
                if row["item_type"] == "obsidian"
            )
            recipes = [
                choice
                for station in current.observations[0]["available_actions"]["can_process"]
                for choice in station.get("recipes", [])
                if choice["input_slot"] == raw["slot_index"]
            ]
            assert [(choice["recipe_id"], choice["output_item"]) for choice in recipes] == [
                ("obsidian_to_ceramic", "Ceramic")
            ]
            current = _until(env, {"Process": {
                "input_slot": raw["slot_index"], "station": 0,
                "recipe_id": recipes[0]["recipe_id"],
            }})
            ceramic = next(
                row for row in current.observations[0]["self_state"]["inventory"]
                if row["item_type"] == "ceramic"
            )
            current = _until(env, {"Deposit": {
                "target": 0, "slot": ceramic["slot_index"],
            }})
            for _ in range(5):
                if current.terminated:
                    break
                current = env.step()
            assert current.terminated
            assert current.result["outcome"] == "win"
            assert current.result["scenario_results"][0]["met"]
            return current.result

        first_result = finish_mission(state)
        restored = env.restore_snapshot(saved)
        restored_node = next(
            row for row in restored.observations[0]["available_actions"]["can_gather"]
            if row["resource_type"] == "obsidian"
        )
        assert restored_node["node_id"] == node_id
        second_result = finish_mission(restored)
        assert second_result == first_result


def test_creator_processed_good_refills_its_configured_outpost_buffer(monkeypatch):
    repo = Path(__file__).parents[1]
    registry = repo / "thaw-sim/content/registry_custom_materials.toml"
    episode = repo / "episodes/custom_material_buffer_dev.toml"
    monkeypatch.setenv("THAW_SIM_EXTRA_ARGS", f"--content-registry {shlex.quote(str(registry))}")

    with ThawMultiSeat() as env:
        state = env.reset(str(episode), seed=43)
        initial = state.observations[0]["base_status"]
        before_thermal = initial["thermal"]["buffer"]
        before_power = initial["power"]["buffer"]
        before_biofilter = initial["biofilter"]["buffer"]

        offers = state.observations[0]["available_actions"]["can_gather"]
        node = next(row for row in offers if row["resource_type"] == "obsidian")
        state = _until(env, {"Gather": {"resource_node": node["node_id"]}})
        raw = next(row for row in state.observations[0]["self_state"]["inventory"]
                   if row["item_type"] == "obsidian")
        recipe = next(row for station in
                      state.observations[0]["available_actions"]["can_process"]
                      for row in station.get("recipes", [])
                      if row["recipe_id"] == "obsidian_to_ceramic")
        assert recipe["output_item"] == "Ceramic"
        state = _until(env, {"Process": {
            "input_slot": raw["slot_index"], "station": 0,
            "recipe_id": recipe["recipe_id"],
        }})
        ceramic = next(row for row in state.observations[0]["self_state"]["inventory"]
                       if row["item_type"] == "ceramic")
        deposit = next(row for row in
                       state.observations[0]["available_actions"]["can_deposit"]
                       if row["target_id"] == 0)
        assert ceramic["slot_index"] in deposit["depositable_inventory_slots"]
        assert "ceramic" in deposit["accepts"]
        state = _until(env, {"Deposit": {
            "target": 0, "slot": ceramic["slot_index"]
        }})
        after = state.observations[0]["base_status"]
        expected_thermal = min(
            initial["thermal"]["buffer_max"],
            before_thermal + ceramic["quantity"] * 10.0,
        )
        assert after["thermal"]["buffer"] == pytest.approx(expected_thermal)
        assert after["power"]["buffer"] == before_power
        assert after["biofilter"]["buffer"] == before_biofilter


def test_research_unlocks_custom_recipe_without_legacy_option(monkeypatch):
    repo = Path(__file__).parents[1]
    registry = repo / "thaw-sim/content/registry_custom_materials.toml"
    episode = repo / "episodes/custom_material_research_dev.toml"
    config = toml.load(episode)
    assert config["params"]["geothermal_fuel_recipe"] is False
    monkeypatch.setenv("THAW_SIM_EXTRA_ARGS", f"--content-registry {shlex.quote(str(registry))}")

    with ThawMultiSeat() as env:
        state = env.reset(str(episode), seed=42)

        def gather(resource_type):
            offers = state.observations[0]["available_actions"]["can_gather"]
            node = next(row["node_id"] for row in offers
                        if row["resource_type"] == resource_type)
            return _until(env, {"Gather": {"resource_node": node}})

        state = gather("obsidian")
        state = gather("silica")
        inventory = state.observations[0]["self_state"]["inventory"]
        obsidian = next(row for row in inventory if row["item_type"] == "obsidian")
        silica = next(row for row in inventory if row["item_type"] == "silica")
        silica_recipes = [choice for station in
                          state.observations[0]["available_actions"]["can_process"]
                          for choice in station.get("recipes", [])
                          if choice["input_slot"] == silica["slot_index"]]
        assert silica_recipes == []
        state = _until(env, {"Process": {
            "input_slot": obsidian["slot_index"], "station": 0,
            "recipe_id": "obsidian_to_ceramic",
        }})
        ceramic = next(row for row in state.observations[0]["self_state"]["inventory"]
                       if row["item_type"] == "ceramic")
        deposit = next(row for row in state.observations[0]["available_actions"]["can_deposit"]
                       if row["target_id"] == 0)
        assert ceramic["slot_index"] in deposit["depositable_inventory_slots"]
        state = _until(env, {"Deposit": {"target": 0, "slot": ceramic["slot_index"]}})
        assert "glass_study" in state.observations[0]["research_unlocked"]

        inventory = state.observations[0]["self_state"]["inventory"]
        silica = next(row for row in inventory if row["item_type"] == "silica")
        recipes = [choice for station in
                   state.observations[0]["available_actions"]["can_process"]
                   for choice in station.get("recipes", [])
                   if choice["input_slot"] == silica["slot_index"]]
        assert [(row["recipe_id"], row["output_item"]) for row in recipes] == [
            ("silica_to_glass", "Glass")
        ]
        state = _until(env, {"Process": {
            "input_slot": silica["slot_index"], "station": 0,
            "recipe_id": "silica_to_glass",
        }})
        glass = next(row for row in state.observations[0]["self_state"]["inventory"]
                     if row["item_type"] == "glass")
        state = _until(env, {"Deposit": {"target": 0, "slot": glass["slot_index"]}})
        for _ in range(20):
            if state.terminated:
                break
            state = env.step()
        assert state.terminated
        assert state.result["outcome"] == "win"


def test_custom_snapshot_rejects_a_changed_recipe_registry(tmp_path, monkeypatch):
    repo = Path(__file__).parents[1]
    registry = repo / "thaw-sim/content/registry_custom_materials.toml"
    monkeypatch.setenv("THAW_SIM_EXTRA_ARGS", f"--content-registry {shlex.quote(str(registry))}")
    with ThawMultiSeat() as env:
        state = env.reset(str(repo / "episodes/custom_material_economy_dev.toml"), seed=42)
        node = next(row for row in state.observations[0]["available_actions"]["can_gather"]
                    if row["resource_type"] == "obsidian")
        state = _until(env, {"Gather": {"resource_node": node["node_id"]}})
        saved = env.save_snapshot()

    changed = tmp_path / "changed_materials.toml"
    text = registry.read_text()
    changed.write_text(text.replace(
        'id = "obsidian_to_ceramic"\ninput = "obsidian"\noutput = "ceramic"\nyield_factor = 0.6',
        'id = "obsidian_to_ceramic"\ninput = "obsidian"\noutput = "ceramic"\nyield_factor = 0.5',
    ))
    assert changed.read_text() != text
    monkeypatch.setenv("THAW_SIM_EXTRA_ARGS", f"--content-registry {shlex.quote(str(changed))}")
    with ThawMultiSeat() as env:
        env.reset(str(repo / "episodes/custom_material_economy_dev.toml"), seed=42)
        with pytest.raises(RuntimeError, match="gameplay rules differ"):
            env.restore_snapshot(saved)


def test_creator_material_can_build_a_relay_from_the_shipped_episode(monkeypatch):
    repo = Path(__file__).parents[1]
    registry = repo / "thaw-sim/content/registry_custom_materials.toml"
    episode = repo / "episodes/custom_material_relay_dev.toml"
    monkeypatch.setenv("THAW_SIM_EXTRA_ARGS", f"--content-registry {shlex.quote(str(registry))}")

    with ThawMultiSeat() as env:
        state = env.reset(str(episode), seed=43)
        relay = next(row for row in state.observations[0]["available_actions"]["can_build"]["buildable"]
                     if row["structure_type"] == "CommRelay")
        assert relay["material_item"] == "ceramic"
        assert relay["can_afford"] is False

        node = next(row for row in state.observations[0]["available_actions"]["can_gather"]
                    if row["resource_type"] == "obsidian")
        state = _until(env, {"Gather": {"resource_node": node["node_id"]}})
        obsidian = next(row for row in state.observations[0]["self_state"]["inventory"]
                        if row["item_type"] == "obsidian")
        state = _until(env, {"Process": {
            "input_slot": obsidian["slot_index"], "station": 0,
            "recipe_id": "obsidian_to_ceramic",
        }})
        ceramic = next(row for row in state.observations[0]["self_state"]["inventory"]
                       if row["item_type"] == "ceramic")
        ceramic_quantity = ceramic["quantity"]
        relay = next(row for row in state.observations[0]["available_actions"]["can_build"]["buildable"]
                     if row["structure_type"] == "CommRelay")
        assert relay["can_afford"] is True

        state = _until(env, {"Move": {"target": {"x": 70.0, "y": 0.0}}})
        state = _until(env, {"Build": {
            "structure_type": "CommRelay", "position": {"x": 70.0, "y": 0.0},
        }})
        ceramic_after = next(row for row in state.observations[0]["self_state"]["inventory"]
                             if row["item_type"] == "ceramic")
        assert ceramic_after["quantity"] == ceramic_quantity - 1
        for _ in range(30):
            if state.terminated:
                break
            state = env.step()
        assert state.terminated
        assert state.result["outcome"] == "win"


def test_creator_material_can_repair_a_relay_after_a_quake(monkeypatch):
    repo = Path(__file__).parents[1]
    registry = repo / "thaw-sim/content/registry_custom_materials.toml"
    episode = repo / "episodes/custom_material_repair_dev.toml"
    monkeypatch.setenv("THAW_SIM_EXTRA_ARGS", f"--content-registry {shlex.quote(str(registry))}")

    def item(state, item_id):
        return next(row for row in state.observations[0]["self_state"]["inventory"]
                    if row["item_type"] == item_id)

    def gather_and_process(state, raw_id, recipe_id):
        node = next(row for row in state.observations[0]["available_actions"]["can_gather"]
                    if row["resource_type"] == raw_id)
        state = _until(env, {"Gather": {"resource_node": node["node_id"]}})
        raw = item(state, raw_id)
        recipe = next(row for station in state.observations[0]["available_actions"]["can_process"]
                      for row in station.get("recipes", [])
                      if row["recipe_id"] == recipe_id and row["input_slot"] == raw["slot_index"])
        state = _until(env, {"Process": {
            "input_slot": raw["slot_index"], "station": 0,
            "recipe_id": recipe["recipe_id"],
        }})
        return state

    def finish_build_or_repair(action):
        state = env.step({0: action})
        for _ in range(50):
            outcome = state.observations[0]["last_action_outcome"]
            if outcome["result"] == "success":
                return state
            assert outcome["result"] in {"started", "pending"}, outcome
            state = env.step()
        raise AssertionError(f"action did not finish: {state.observations[0]['last_action_outcome']}")

    with ThawMultiSeat() as env:
        state = env.reset(str(episode), seed=42)
        relay_offer = next(row for row in state.observations[0]["available_actions"]["can_build"]["buildable"]
                           if row["structure_type"] == "CommRelay")
        assert relay_offer["material_item"] == "ceramic"
        assert state.observations[0]["available_actions"]["can_repair"] == []

        state = gather_and_process(state, "obsidian", "obsidian_to_ceramic")
        assert item(state, "ceramic")["quantity"] >= 1
        state = _until(env, {"Move": {"target": {"x": 70.0, "y": 0.0}}})
        state = finish_build_or_repair({"Build": {
            "structure_type": "CommRelay", "position": {"x": 70.0, "y": 0.0},
        }})

        def relay_health(current):
            relay = next(row for row in current.observations[0]["visible_structures"]
                         if row["structure_type"] == "CommRelay")
            return relay["health_fraction"]

        for _ in range(500):
            if relay_health(state) < 0.8:
                break
            state = env.step()
        assert relay_health(state) == pytest.approx(0.65)
        assert state.observations[0]["available_actions"]["can_repair"] == []

        state = _until(env, {"Move": {"target": {"x": 0.0, "y": 0.0}}})
        state = gather_and_process(state, "silica", "silica_to_glass")
        assert item(state, "glass")["quantity"] >= 1
        state = _until(env, {"Move": {"target": {"x": 70.0, "y": 0.0}}})
        repair_offers = state.observations[0]["available_actions"]["can_repair"]
        assert repair_offers, {
            "inventory": [(row["item_type"], row["quantity"])
                          for row in state.observations[0]["self_state"]["inventory"]],
            "energy": state.observations[0]["self_state"]["energy"],
            "exhausted": state.observations[0]["self_state"].get("exhausted"),
            "position": state.observations[0]["self_state"]["position"],
            "tick": state.observations[0]["tick"],
        }
        repair = next(row for row in repair_offers if row["structure_type"] == "CommRelay")
        assert repair["material_item"] == "glass"
        glass_quantity = item(state, "glass")["quantity"]
        assert glass_quantity >= 1
        assert all(row["item_type"] != "building_material"
                   for row in state.observations[0]["self_state"]["inventory"])
        state = finish_build_or_repair({"Repair": {"target": repair["structure_id"]}})
        for _ in range(300):
            if state.terminated:
                break
            state = env.step()
        assert state.terminated
        assert state.result["outcome"] == "win"
        assert state.result["scenario_results"][-1]["met"]
        assert relay_health(state) >= 0.8
        remaining_glass = sum(row["quantity"] for row in
                              state.observations[0]["self_state"]["inventory"]
                              if row["item_type"] == "glass")
        assert remaining_glass <= glass_quantity - 1
