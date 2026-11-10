"""The Python seat protocol is pinned to the Rust fixtures (HS-1,
docs/reboot/human_seat_design.md section 6.3).

thaw-protocol/tests/seat_fixtures.rs writes one fixture per message with
every optional field set, from the Rust types that refuse unknown fields.
These checks hold the Python allowlists (seat_protocol.py) to exactly those
keys, so a field cannot reach a seat on one side only.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pytest

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
sys.path.insert(0, str(_HERE))

import seat_protocol as sp  # noqa: E402

FIXTURES = _ROOT / "thaw-protocol" / "tests" / "fixtures" / "seat"
SEAT_RS = _ROOT / "thaw-protocol" / "src" / "seat.rs"


def _fixture(name):
    return json.loads((FIXTURES / f"{name}.json").read_text())


def test_the_protocol_version_matches_rust():
    match = re.search(r"pub const SEAT_PROTOCOL_VERSION: u32 = (\d+);", SEAT_RS.read_text())
    assert match and int(match.group(1)) == sp.SEAT_PROTOCOL_VERSION


def test_every_fixture_has_a_tree_and_every_tree_a_fixture():
    names = sorted(p.stem for p in FIXTURES.glob("*.json"))
    expected = sorted(
        [f"server_{k}" for k in sp.SERVER_TYPES] + [f"client_{k}" for k in sp.CLIENT_TYPES]
    )
    assert names == expected
    assert tuple(sp.SERVER_TREES) == sp.SERVER_TYPES
    assert tuple(sp.CLIENT_TREES) == sp.CLIENT_TYPES


@pytest.mark.parametrize("kind", sp.SERVER_TYPES)
def test_server_allowlists_equal_the_rust_fixtures(kind):
    fixture = _fixture(f"server_{kind}")
    assert fixture["type"] == kind
    tree = sp.SERVER_TREES[kind]
    actual_tree = sp.tree_of(fixture, tree)
    expected_tree = tree
    if kind == "hello":
        # Scenario goals are a tagged union: this fixture selects each goal
        # shape, while the allowlist contains both shapes.
        actual_tree["episode"].pop("scenario_goal_groups")
        expected_tree = {**tree, "episode": {**tree["episode"]}}
        expected_tree["episode"].pop("scenario_goal_groups")
    assert actual_tree == expected_tree
    assert sp.validate_server(fixture) == []
    assert sp.filter_allowed(tree, fixture) == fixture


@pytest.mark.parametrize("kind", sp.CLIENT_TYPES)
def test_client_allowlists_equal_the_rust_fixtures(kind):
    fixture = _fixture(f"client_{kind}")
    tree = sp.CLIENT_TREES[kind]
    assert sp.tree_of(fixture, tree) == tree
    assert sp.parse_client(json.dumps(fixture)) == fixture
    # The keys a client must send are the fixture's non-null keys that
    # Rust does not treat as optional.
    assert set(sp.CLIENT_REQUIRED[kind]) <= set(fixture) - {"type"}


def test_the_filter_drops_what_rust_would_refuse():
    view = _fixture("server_view")
    leaky = json.loads(json.dumps(view))
    leaky["obs"]["agent"]["satellite_position"] = {"x": 1.0, "y": 2.0}
    leaky["obs"]["fauna_schedule"] = [{"tick": 7200}]
    leaky["obs"]["team"][0]["inventory"] = [{"item": "HeatCell"}]
    leaky["obs"]["world"][0]["resources"][0]["position"] = {"x": 0, "y": 0}
    problems = sp.validate_server(leaky)
    assert {p.split(":")[0] for p in problems} == {
        "$.obs.agent.satellite_position", "$.obs.fauna_schedule", "$.obs.team[0].inventory",
        "$.obs.world[0].resources[0].position",
    }
    assert sp.filter_allowed(sp.SERVER_TREES["view"], leaky) == view
    # A structure in a scalar slot is not passed either.
    leaky = json.loads(json.dumps(view))
    leaky["obs"]["agent"]["zone"] = {"nodes": [1, 2]}
    assert sp.validate_server(leaky) == ["$.obs.agent.zone: expected a scalar"]
    assert sp.filter_allowed(sp.SERVER_TREES["view"], leaky)["obs"]["agent"]["zone"] is None


def test_scenario_progress_keeps_only_the_public_goal_summary():
    view = _fixture("server_view")
    obs = view["obs"]
    obs["scenario_item_progress"] = [{
        "item": "HeatCell", "delivered": 2, "required": 4,
        "agent_id": 2, "position": {"x": 14, "y": 9},
    }]
    obs["scenario_structure_progress"] = [{
        "structure": "CommRelay", "zone_id": 3, "built": False,
        "builder_position": {"x": 14, "y": 9},
    }]
    obs["scenario_pollution_progress"] = [{
        "zone_id": 3, "current_level": 0.31, "max_level": 0.25,
        "hidden_zone_name": "Private Basin",
    }]
    obs["research_unlocked"] = ["survey", "power_focus"]

    filtered = sp.filter_allowed(sp.SERVER_TREES["view"], view)
    assert filtered["obs"]["scenario_item_progress"] == [
        {"item": "HeatCell", "delivered": 2, "required": 4},
    ]
    assert filtered["obs"]["scenario_structure_progress"] == [
        {"structure": "CommRelay", "zone_id": 3, "built": False},
    ]
    assert filtered["obs"]["scenario_pollution_progress"] == [
        {"zone_id": 3, "current_level": 0.31, "max_level": 0.25},
    ]
    assert filtered["obs"]["research_unlocked"] == ["survey", "power_focus"]
    assert sp.validate_server(filtered) == []


def test_hello_keeps_only_supported_scenario_goal_variants():
    hello = _fixture("server_hello")
    hello["episode"]["scenario_goal_groups"] = [{
        "any_of": True,
        "goals": [
            {"type": "build_structure", "structure": "CommRelay", "zone_id": 1,
             "hidden_schedule": [7200]},
            {"type": "deliver_item_quantity", "item": "FuelRod", "quantity": 1},
            {"type": "complete_research", "node_ids": ["thermal_focus"],
             "private_config": True},
        ],
        "private_config": {"seed": 42},
    }]
    leaky = json.loads(json.dumps(hello))
    filtered = sp.filter_allowed(sp.SERVER_TREES["hello"], leaky)
    assert filtered["episode"]["scenario_goal_groups"] == [{
        "any_of": True,
        "goals": [
            {"type": "build_structure", "structure": "CommRelay", "zone_id": 1},
            {"type": "deliver_item_quantity", "item": "FuelRod"},
            {"type": "complete_research", "node_ids": ["thermal_focus"]},
        ],
    }]
    assert {path.rsplit(":", 1)[0] for path in sp.violations(
        sp.SERVER_TREES["hello"], leaky
    )} == {
        "$.episode.scenario_goal_groups[0].goals[0].hidden_schedule",
        "$.episode.scenario_goal_groups[0].goals[1].quantity",
        "$.episode.scenario_goal_groups[0].goals[2].private_config",
        "$.episode.scenario_goal_groups[0].private_config",
    }
    assert sp.validate_server(filtered) == []


@pytest.mark.parametrize("text, reason", [
    ("not json", "not JSON"),
    ("[1]", "JSON object"),
    ('{"type": "spectate"}', "unknown message type"),
    ('{"type": "ping"}', "missing nonce"),
    ('{"type": "ping", "nonce": 1, "agent_id": 1}', "agent_id: not allowed"),
    ('{"type": "command", "turn_id": 1, "tool": "gather", "arguments": [], "source": "bot"}',
     "arguments must be an object"),
    ('{"type": "queue", "commands": [{"tool": "gather"}]}', "arguments object"),
])
def test_bad_client_messages_are_refused(text, reason):
    with pytest.raises(sp.SeatProtocolError, match=reason):
        sp.parse_client(text)


@pytest.mark.parametrize("goal", [
    {"type": "maintain_throughput", "min_rate": 0.5, "for_ticks": 20},
    {"type": "recover_from_plague", "resource_type": "XenofloraSample", "recovery_ticks": 60},
    {"type": "complete_any_research", "node_ids": ["survey"]},
])
def test_added_mission_kinds_keep_their_public_fields_only(goal):
    hello = _fixture("server_hello")
    hello["episode"]["scenario_goal_groups"] = [{
        "any_of": False, "goals": [dict(goal, hidden_schedule=[7200])],
    }]
    filtered = sp.filter_allowed(sp.SERVER_TREES["hello"], hello)
    assert filtered["episode"]["scenario_goal_groups"][0]["goals"] == [goal]
    assert sp.validate_server(filtered) == []
