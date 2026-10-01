"""Model tool and text observation expose only offered E1 recipe choices."""

from __future__ import annotations

import asyncio
from types import SimpleNamespace

from openreward.observation import _format_available_actions
from openreward.server import InteractParams, ProcessParams, ThawEnvironment


def test_process_tool_forwards_optional_recipe_and_keeps_default_wire_shape():
    env = ThawEnvironment.__new__(ThawEnvironment)
    env._agent_count = 2
    sent = []
    recorded = []

    async def execute(seat, action):
        sent.append((seat, action))
        return action

    env._execute_action_async = execute
    env._record_command = lambda seat, summary: recorded.append((seat, summary))

    default = ProcessParams(agent_id=0, input_slot=1, station=0)
    assert default.recipe_id is None
    asyncio.run(env.process(default))
    selected = ProcessParams(agent_id=1, input_slot=0, station=0,
                             recipe_id="geothermal_ore_to_fuel_rod")
    assert selected.recipe_id == "geothermal_ore_to_fuel_rod"
    asyncio.run(env.process(selected))
    assert sent == [
        (0, {"Process": {"input_slot": 1, "station": 0, "building_material": False}}),
        (1, {"Process": {"input_slot": 0, "station": 0, "building_material": False,
                         "recipe_id": "geothermal_ore_to_fuel_rod"}}),
    ]
    assert recorded == [
        (0, "process(slot=1, station=0)"),
        (1, "process(slot=0, station=0, recipe=geothermal_ore_to_fuel_rod)"),
    ]


def test_interact_tool_forwards_only_a_current_offer_from_the_acting_seat():
    env = ThawEnvironment.__new__(ThawEnvironment)
    env._agent_count = 2
    sent = []
    recorded = []
    observations = {
        0: {"available_actions": {"can_interact": [
            {"interaction_id": 42, "available": True},
            {"interaction_id": 7, "available": False,
             "unavailable_reason": "already used"},
        ]}},
        1: {"available_actions": {"can_interact": [
            {"interaction_id": 43, "available": True},
        ]}},
    }
    env.bridge = SimpleNamespace(
        get_latest_observation=lambda agent_id: observations[agent_id]
    )

    async def execute(seat, action):
        sent.append((seat, action))
        return action

    env._execute_action_async = execute
    env._record_command = lambda seat, summary: recorded.append((seat, summary))

    asyncio.run(env.interact(InteractParams(agent_id=1, interaction_id=43)))
    stale_for_seat = asyncio.run(env.interact(
        InteractParams(agent_id=0, interaction_id=43),
    ))
    unavailable = asyncio.run(env.interact(InteractParams(agent_id=0, interaction_id=7)))
    observations[0] = {"available_actions": {"can_interact": [
        {"interaction_id": 44, "available": True},
    ]}}
    stale_after_refresh = asyncio.run(env.interact(
        InteractParams(agent_id=0, interaction_id=42),
    ))

    assert sent == [(1, {"Interact": {"interaction_id": 43}})]
    assert recorded == [
        (1, "interact(control_43)"),
        (0, "interact(control_43) -> not_offered"),
        (0, "interact(control_7) -> unavailable"),
        (0, "interact(control_42) -> not_offered"),
    ]
    for refused in (stale_for_seat, unavailable, stale_after_refresh):
        assert refused.metadata["action_result"] == "failed_precondition"
        assert refused.metadata["action_type"] == "interact"


def test_formatted_action_offer_names_slot_recipe_product_and_yield():
    target = {"station_id": 0, "open_slots": 2, "processable_inventory_slots": [0]}
    default = _format_available_actions({"can_process": [target]})
    assert "recipe_id=" not in default
    target["recipes"] = [{"input_slot": 0,
                          "recipe_id": "geothermal_ore_to_fuel_rod",
                          "output_item": "FuelRod", "yield_factor": 0.4}]
    offered = _format_available_actions({"can_process": [target]})
    assert "input_slot=0 recipe_id=geothermal_ore_to_fuel_rod -> FuelRod yield=0.40" in offered
