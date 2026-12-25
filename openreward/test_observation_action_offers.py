"""Text action offers use only the acting scientist's filtered wire view."""

from __future__ import annotations

import copy
import json

import pytest
import toml

from openreward import sim_manager
from openreward.observation import (
    _available_actions_json,
    format_observation,
    render_observation_json,
)
from openreward.python_api import ThawMultiSeat


def _sim_binary_available():
    try:
        sim_manager._find_thaw_sim_binary()
        return True
    except FileNotFoundError:
        return False


def _seat(position, available):
    return {
        "tick": 2,
        "self_state": {"position": position, "current_zone": 1,
                       "inventory": [], "energy": 100.0, "max_energy": 100.0},
        "base_status": {"integrity": 100.0},
        "available_actions": available,
    }


def test_human_world_detail_is_opt_in_and_uses_only_the_acting_view():
    own = _seat({"x": 17.5, "y": -3.0}, {
        "can_build": {"buildable": [{"structure_type": "CommRelay", "can_afford": True}]},
        "can_repair": [{"structure_id": 812, "structure_type": "CommRelay"}],
    })
    own["self_state"]["location"] = {"kind": "zone", "id": 1}
    own["visible_structures"] = [{"id": 812}]
    own["visible_zones"] = [{"zone_id": 1, "terrain": "thawed", "extraction_pollution": 0.4,
                             "weather_active": True, "weather_energy_drain_per_tick": 0.5}]
    own["visible_routes"] = [{"route_id": 3, "traversable": True, "terrain": "thawed",
                              "movement_speed_multiplier": 0.5, "slowdown_ends_at_tick": 6}]
    own["scenario_item_progress"] = [{"item": "FuelRod", "delivered": 1, "required": 2}]
    hidden = _seat({"x": 99.0, "y": 99.0}, {})
    hidden["visible_structures"] = [{"id": 999}]
    legacy = render_observation_json(0, own, {0: own, 1: hidden}, {})
    assert "position" not in legacy["agent"]
    assert "can_build" not in legacy["available_actions"]
    assert "visible_structures" not in legacy
    assert "weather_active" not in legacy["world"][0]
    assert "extraction_pollution" not in legacy["world"][0]
    assert "movement_speed_multiplier" not in legacy["visible_routes"][0]
    rich = render_observation_json(0, own, {0: own, 1: hidden}, {}, world_details=True)
    assert rich["agent"]["position"] == own["self_state"]["position"]
    assert rich["available_actions"]["can_build"]["position"] == own["self_state"]["position"]
    assert rich["visible_structures"] == [{"id": 812}]
    assert rich["scenario_item_progress"] == own["scenario_item_progress"]
    assert rich["world"][0]["weather_active"] is True
    assert rich["world"][0]["extraction_pollution"] == 0.4
    assert rich["world"][0]["weather_energy_drain_per_tick"] == 0.5
    assert rich["visible_routes"][0]["movement_speed_multiplier"] == 0.5
    assert rich["visible_routes"][0]["slowdown_ends_at_tick"] == 6
    hidden["visible_structures"] = [{"id": 777}]
    hidden["visible_zones"] = [{"zone_id": 99, "weather_active": True, "extraction_pollution": 1.0}]
    hidden["visible_routes"] = [{"route_id": 999, "movement_speed_multiplier": 0.1}]
    assert rich == render_observation_json(0, own, {0: own, 1: hidden}, {}, world_details=True)


def test_research_feedback_uses_observed_commitments_and_reveals_only():
    own = _seat({"x": 0.0, "y": 0.0}, {})
    empty = render_observation_json(0, own, {0: own}, {}, world_details=True)
    assert 'research_unlocked' not in empty and 'research_revealed_effects' not in empty
    own['research_unlocked'] = ['survey', 'thermal_focus']
    own['research_revealed_effects'] = [{
        'node_id': 'thermal_focus', 'effects': [
            {'type': 'drain_multiplier', 'subsystem': 'thermal', 'multiplier': 0.5}]}]
    hidden = _seat({"x": 9.0, "y": 9.0}, {})
    hidden['research_unlocked'] = ['teammate_decoy']
    hidden['research_revealed_effects'] = [{'node_id': 'teammate_decoy'}]
    info = {'tech_tree': {'nodes': [{'id': 'uncommitted_decoy',
                                   'effect': {'private_outcome': True}}]}}
    baseline = render_observation_json(0, own, {0: own, 1: hidden}, info)
    assert 'research_unlocked' not in baseline and 'research_revealed_effects' not in baseline
    rich = render_observation_json(0, own, {0: own, 1: hidden}, info, world_details=True)
    assert rich['research_unlocked'] == own['research_unlocked']
    assert rich['research_revealed_effects'] == own['research_revealed_effects']
    assert 'teammate_decoy' not in json.dumps(rich)
    assert 'uncommitted_decoy' not in json.dumps(rich)
    rich['research_revealed_effects'][0]['effects'][0]['multiplier'] = 99
    assert own['research_revealed_effects'][0]['effects'][0]['multiplier'] == 0.5
    own['research_revealed_effects'] = []
    before = render_observation_json(0, own, {0: own, 1: hidden}, info, world_details=True)
    assert before['research_revealed_effects'] == []


def test_deposit_repair_and_build_text_keeps_wire_parameters_seat_filtered():
    own = _seat({"x": 17.5, "y": -3.0}, {
        "can_deposit": [{"target_id": 731, "target_type": "outpost",
                         "accepts": ["HeatCell"], "depositable_inventory_slots": [2]}],
        "can_repair": [{"structure_id": 812, "structure_type": "CommRelay",
                        "material_item": "building_material",
                        "health_fraction": 0.4}],
        "can_build": {"buildable": [
            {"structure_type": "FieldStation", "material_cost": 3,
             "can_afford": True, "duration_ticks": 5},
            {"structure_type": "CommRelay", "material_cost": 1,
             "can_afford": True, "unlocked": False},
        ]},
    })
    hidden = _seat({"x": 99.0, "y": 99.0}, {
        "can_deposit": [{"target_id": 999, "target_type": "secret",
                         "accepts": ["FuelRod"], "depositable_inventory_slots": [7]}],
        "can_repair": [{"structure_id": 998, "structure_type": "HiddenStructure",
                        "health_fraction": 0.1}],
        "can_build": {"buildable": [{"structure_type": "HiddenBuild",
                                      "material_cost": 1, "can_afford": True}]},
    })
    public_info = {"params": {"build_range": 10.0}}
    text = format_observation(0, own, {0: own, 1: hidden}, public_info)
    assert "deposit: outpost accepts HeatCell -- target_id=731, depositable slots [2]" in text
    assert ("repair: CommRelay material_item=building_material structure_id=812 "
            "health=0.40") in text
    assert ('build: FieldStation material_cost=3 '
            'position={"x":17.5,"y":-3.0} duration_ticks=5') in text
    assert ('placement: within 10 units of your current position, on unflooded '
            'terrain, and at least 20 units from existing structures') in text
    assert "build: CommRelay" not in text
    assert "locked by research: CommRelay" in text
    assert all(value not in text for value in ("999", "998", "HiddenStructure", "HiddenBuild"))
    changed_hidden = copy.deepcopy(hidden)
    changed_hidden["available_actions"] = {}
    changed = format_observation(0, own, {0: own, 1: changed_hidden}, public_info)
    assert text == changed
    no_offers = copy.deepcopy(own)
    no_offers["available_actions"] = {}
    private_text = format_observation(0, no_offers, {0: no_offers, 1: hidden}, public_info)
    assert not any(label in private_text for label in ("target_id=999", "structure_id=998",
                                                  "build: HiddenBuild"))
    missing_position = copy.deepcopy(own)
    missing_position["self_state"].pop("position")
    with pytest.raises(ValueError, match="acting seat's position"):
        format_observation(0, missing_position, {0: missing_position}, public_info)


def test_episode_control_offer_is_preserved_in_the_seat_view():
    own_offer = {
        "interaction_id": 4,
        "name": "Open ice gate",
        "description": "Clear the route through the ice gate",
        "zone_id": 1,
        "cost_item": "HeatCell",
        "available": True,
        "unavailable_reason": None,
    }
    own = _seat({"x": 10.0, "y": 5.0}, {"can_interact": [own_offer]})
    assert _available_actions_json(own["available_actions"])["can_interact"] == [own_offer]

    hidden_offer = {**own_offer, "interaction_id": 7, "name": "Hidden gate"}
    teammate = _seat({"x": 90.0, "y": 90.0}, {"can_interact": [hidden_offer]})
    rendered = render_observation_json(0, own, {0: own, 1: teammate}, {"zones": []})
    changed_teammate = copy.deepcopy(teammate)
    changed_teammate["available_actions"]["can_interact"][0]["name"] = "Changed hidden gate"
    unchanged = render_observation_json(
        0, own, {0: own, 1: changed_teammate}, {"zones": []})
    assert rendered == unchanged
    assert rendered["available_actions"]["can_interact"] == [own_offer]
    assert "Hidden gate" not in json.dumps(rendered)


def test_task_choices_use_only_own_visible_markers_and_quarantine():
    own = _seat({"x": 0.0, "y": 0.0}, {})
    hidden = _seat({"x": 5.0, "y": 5.0}, {})
    hidden["team_markers"] = [{"owner": 9, "zone_id": 9, "text": "private task",
                               "updated_tick": 4, "age_ticks": 1,
                               "ticks_remaining": 10}]
    baseline = format_observation(0, own, {0: own, 1: hidden}, {})
    assert baseline == format_observation(
        0, {**own, "team_markers": []}, {0: own, 1: hidden}, {})
    assert "TEAM MARKERS:" not in baseline

    own["team_markers"] = [
        {"owner": 1, "zone_id": 1, "text": 'restore "power"',
         "updated_tick": 7, "age_ticks": 1, "ticks_remaining": 10},
        {"owner": 2, "zone_id": 2, "text": "check relay",
         "updated_tick": 8, "age_ticks": 0, "ticks_remaining": 11,
         "claimed_by": 0},
        {"owner": 3, "zone_id": 3, "text": "deliver ore",
         "updated_tick": 8, "age_ticks": 0, "ticks_remaining": 11,
         "claimed_by": 1},
    ]
    text = format_observation(0, own, {0: own, 1: hidden}, {})
    actions = [json.loads(line.strip().removeprefix("action: "))
               for line in text.splitlines() if line.strip().startswith("action: {")]
    assert actions == [
        {"ClaimTeamTask": {"owner": 1, "updated_tick": 7,
                           "text": 'restore "power"'}},
        {"ReleaseTeamTask": {"owner": 2, "updated_tick": 8}},
    ]
    assert '"text":"restore \\"power\\""' in text
    assert "private task" not in text
    own["quarantined_until"] = [{"agent_id": 0, "until_tick": 20}]
    quarantined = format_observation(0, own, {0: own, 1: hidden}, {})
    assert "TEAM MARKERS:" in quarantined
    assert "action: {" not in quarantined


def test_interaction_offers_are_named_and_stay_with_the_acting_seat():
    offer = {
        "interaction_id": 42,
        "name": "Open the west gate",
        "description": "Clear the route to the ice shelf.",
        "zone_id": 1,
        "position": {"x": 17.5, "y": -3.0},
        "interaction_range": 8.0,
        "cost_item": "fuel_rod",
        "available": True,
        "unavailable_reason": None,
    }
    own = _seat({"x": 17.5, "y": -3.0}, {"can_interact": [offer]})
    hidden = _seat({"x": 99.0, "y": 99.0}, {"can_interact": [{
        **offer,
        "interaction_id": 99,
        "name": "Hidden east control",
    }]})

    text = format_observation(0, own, {0: own, 1: hidden}, {})
    assert 'interact: "Open the west gate" (interaction_id=42) available' in text
    assert "Hidden east control" not in text and "interaction_id=99" not in text

    structured = render_observation_json(0, own, {0: own, 1: hidden}, {})
    assert structured["available_actions"]["can_interact"] == [{
        key: value for key, value in offer.items()
        if key not in {"position", "interaction_range"}
    }]
    changed_hidden = {**hidden, "available_actions": {}}
    assert structured == render_observation_json(
        0, own, {0: own, 1: changed_hidden}, {},
    )


@pytest.mark.skipif(
    not _sim_binary_available(), reason="thaw-sim binary not built in this checkout",
)
def test_live_cross_zone_task_text_actions_round_trip(tmp_path):
    config = toml.load("episodes/level0_1x.toml")
    config["max_ticks"] = 30
    config["agents"]["perception_range"] = 1.0
    config["params"]["movement_speed"] = 10000.0
    config["team_markers"] = {"ttl_ticks": 20}
    path = tmp_path / "text_task_choices.toml"
    path.write_text(toml.dumps(config))

    with ThawMultiSeat() as env:
        turn = env.reset(str(path), seed=7)
        assert "TEAM MARKERS:" not in format_observation(
            1, turn.observations[1], {1: turn.observations[1]}, env.episode_layout)
        remote = next(zone["position"] for zone in env.episode_layout["zones"]
                      if zone["zone_id"] == 1)
        turn = env.step({1: {"Move": {"target": remote}}})
        assert turn.observations[1]["self_state"]["current_zone"] == 1
        assert {zone["zone_id"] for zone in turn.observations[1]["visible_zones"]} == {1}

        turn = env.step({0: {"SetTeamMarker": {"text": "restore power"}}})
        seat = turn.observations[1]
        marker = seat["team_markers"][0]
        text = format_observation(1, seat, {1: seat}, env.episode_layout)
        claim_line = next(line for line in text.splitlines()
                          if 'action: {"ClaimTeamTask":' in line)
        claim = json.loads(claim_line.strip().removeprefix("action: "))
        assert claim == {"ClaimTeamTask": {"owner": marker["owner"],
                                            "updated_tick": marker["updated_tick"],
                                            "text": marker["text"]}}
        turn = env.step({1: claim})
        seat = turn.observations[1]
        assert seat["team_markers"][0]["claimed_by"] == 1
        text = format_observation(1, seat, {1: seat}, env.episode_layout)
        release_line = next(line for line in text.splitlines()
                            if 'action: {"ReleaseTeamTask":' in line)
        release = json.loads(release_line.strip().removeprefix("action: "))
        assert release == {"ReleaseTeamTask": {"owner": marker["owner"],
                                                "updated_tick": marker["updated_tick"]}}
        turn = env.step({1: release})
        assert "claimed_by" not in turn.observations[1]["team_markers"][0]


@pytest.mark.skipif(
    not _sim_binary_available(), reason="thaw-sim binary not built in this checkout",
)
def test_live_fogged_seat_text_does_not_inherit_teammate_offers(tmp_path):
    config = toml.load("episodes/fog_r60_1x.toml")
    config["max_ticks"] = 15
    config["params"]["movement_speed"] = 200.0
    path = tmp_path / "fog_text_offers.toml"
    path.write_text(toml.dumps(config))
    with ThawMultiSeat() as env:
        env.reset(str(path), seed=7)
        target = env.episode_layout["zones"][1]["position"]
        turn = env.step({0: {"Move": {"target": target}}, 1: "Noop"})
        own, other = turn.observations[0], turn.observations[1]
        assert own["available_actions"]["can_gather"]
        assert not other["available_actions"]["can_gather"]
        public_info = env.episode_layout
        own_text = format_observation(0, own, {0: own}, public_info)
        other_text = format_observation(1, other, {1: other}, public_info)
        for offer in own["available_actions"]["can_gather"]:
            marker = f"node_{offer['node_id']}"
            assert marker in own_text
            assert marker not in other_text


def test_exposure_treatment_shows_phase_exposure_and_quarantine():
    """quarantined_until without a station log is an exposure episode whose
    quarantine treats exposure: nothing about it is hidden."""
    own = _seat({"x": 0.0, "y": 0.0}, {
        "can_quarantine": {"targets": [0], "file_ticks": 30, "duration_ticks": 600}})
    own["self_state"].update(corruption_phase="blending", biosphere_exposure=3.25)
    mate = _seat({"x": 5.0, "y": 5.0}, {})
    mate["self_state"].update(corruption_phase="assimilated", biosphere_exposure=9.0)
    own["quarantined_until"] = [{"agent_id": 0, "until_tick": None},
                                {"agent_id": 1, "until_tick": 700}]
    text = format_observation(0, own, {0: own, 1: mate}, {})
    assert "Corruption: blending | Biosphere exposure: 3.25" in text
    assert "QUARANTINE: Agent 0 free | Agent 1 until tick 700" in text
    assert "STATION LOG" not in text
    structured = render_observation_json(0, own, {0: own, 1: mate}, {})
    assert structured["agent"]["corruption_phase"] == "blending"
    assert structured["agent"]["biosphere_exposure"] == 3.25
    assert structured["team"][0]["corruption_phase"] == "assimilated"
    assert structured["available_actions"]["can_quarantine"]["targets"] == [0]
    assert structured["quarantined_until"] == own["quarantined_until"]
    assert "station_log" not in structured

    hidden = copy.deepcopy(own)
    hidden["station_log"] = []
    hidden["self_state"].update(corruption_phase="hidden", biosphere_exposure=0.0)
    text = format_observation(0, hidden, {0: hidden}, {})
    assert "Biosphere exposure" not in text and "hidden" not in text
