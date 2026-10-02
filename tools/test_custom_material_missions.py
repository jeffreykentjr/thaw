"""Creator-made delivery examples can be won through offered player actions."""

from __future__ import annotations

from pathlib import Path
import tomllib

import pytest

from openreward import sim_manager
from openreward.python_api import ThawMultiSeat


ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "thaw-sim/content/registry_custom_materials.toml"
LUA_DEPOSIT = ROOT / "thaw-sim/content/lua_custom_raw_deposit.lua"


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
    try:
        sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip("build a matching thaw-sim binary first")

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
