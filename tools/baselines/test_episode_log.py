"""Tests for tools/baselines/_episode_log.py, the shared dispatch-log format
used by both scripted baselines.

The drift guard at the bottom is the point of the file: the defect this
module fixes was an action-name allow-list that gated the print and omitted
move_to, so archived scripted logs silently lost every travel dispatch past
step 5. A unit test of the formatter cannot catch that coming back, so the
guard reads both agent sources directly.
"""

from __future__ import annotations

import os
import re
import sys

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

import _episode_log as el

_BASELINES_DIR = os.path.abspath(os.path.dirname(__file__))

OBS = {
    "tick": 616,
    "base_status": {
        "thermal": {"buffer": 17.7},
        "power": {"buffer": 21.2},
        "biofilter": {"buffer": 18.9},
    },
    "self_state": {
        "current_zone": 2,
        "position": {"x": -80.0, "y": 0.0},
        "energy": 97.0,
        "inventory": [
            {"item_type": "GeothermalOre"},
            {"item_type": "CryoCrystal"},
        ],
    },
    "visible_resources": [
        {"node_id": 9, "resource_type": "GeothermalOre",
         "estimated_quantity": 5.2, "accessible": True},
        {"node_id": 7, "resource_type": "GeothermalOre",
         "estimated_quantity": 80.1, "accessible": True},
        {"node_id": 12, "resource_type": "Xenoflora",
         "estimated_quantity": 50.2, "accessible": False},
    ],
}


def test_inventory_abbreviates_in_slot_order():
    assert el.format_inventory(OBS["self_state"]) == "Geo,Cry"


def test_inventory_empty_renders_dash():
    assert el.format_inventory({"inventory": []}) == "-"
    assert el.format_inventory(None) == "-"


def test_resource_nodes_sorted_by_id_with_quantities():
    out = el.format_resource_nodes(OBS)
    assert out == "7:Geo=80.1 9:Geo=5.2 12:Xen=50.2*"


def test_inaccessible_node_is_flagged():
    # The phased map keeps the southern nodes thaw-gated and inert until
    # mid-episode; their quantity is visible before they can be gathered, so
    # the flag is what separates "empty" from "not yet reachable".
    out = el.format_resource_nodes(OBS)
    assert "12:Xen=50.2*" in out
    assert "9:Geo=5.2*" not in out


def test_resource_nodes_tolerate_missing_fields():
    obs = {"visible_resources": [{"node_id": 3}]}
    assert el.format_resource_nodes(obs) == "3:?=?*"
    assert el.format_resource_nodes({}) == "-"
    assert el.format_resource_nodes(None) == "-"


def test_dispatch_line_carries_every_field():
    line = el.format_dispatch_line(
        step=14, tick=616, agent_id=0, action_name="move_to", obs=OBS,
        reward=0.0, total_reward=0.5, extra="crit=thermal(18%)",
    )
    assert line.startswith("step=   14 tick=   616 a=0 move_to      ")
    assert "z=2" in line
    assert "pos=( -80.0,   0.0)" in line
    assert "T= 17.7 P= 21.2 B= 18.9" in line
    assert "inv=[Geo,Cry]" in line
    assert "e= 97" in line
    assert "crit=thermal(18%)" in line
    assert "r=+0.0000 tot=+0.5000" in line
    assert "nodes=[7:Geo=80.1 9:Geo=5.2 12:Xen=50.2*]" in line


def test_move_target_is_appended_to_the_action_name():
    # Without a destination a move line says only that the agent left, which
    # is not enough to reconstruct a trip.
    line = el.format_dispatch_line(
        step=1, tick=1, agent_id=0, action_name="move_to", obs=OBS,
        reward=0.0, total_reward=0.0, target="z3",
    )
    assert "a=0 move_to>z3  " in line

    line = el.format_dispatch_line(
        step=1, tick=1, agent_id=0, action_name="move_to", obs=OBS,
        reward=0.0, total_reward=0.0, target="(90,30)",
    )
    assert "a=0 move_to>(90,30)" in line


def test_non_move_actions_carry_no_target():
    line = el.format_dispatch_line(
        step=1, tick=1, agent_id=0, action_name="gather", obs=OBS,
        reward=0.0, total_reward=0.0,
    )
    assert "a=0 gather       z=2" in line


def test_dispatch_line_without_extra_field():
    line = el.format_dispatch_line(
        step=1, tick=1, agent_id=1, action_name="gather", obs=OBS,
        reward=0.05, total_reward=0.05,
    )
    assert " e= 97 r=+0.0500" in line


def test_dispatch_line_survives_an_empty_observation():
    line = el.format_dispatch_line(
        step=1, tick=1, agent_id=0, action_name="noop", obs={},
        reward=0.0, total_reward=0.0,
    )
    assert "inv=[-]" in line
    assert "nodes=[-]" in line


def _source(name):
    with open(os.path.join(_BASELINES_DIR, name), encoding="utf-8") as fh:
        return fh.read()


def test_both_scripted_agents_use_the_shared_formatter():
    for name in ("heuristic_agent.py", "dp_replay_agent.py"):
        src = _source(name)
        assert "from _episode_log import format_dispatch_line" in src, name
        assert "format_dispatch_line(" in src, name


def test_no_action_name_allow_list_gates_the_dispatch_print():
    # Regression guard. Both agents used to print only a fixed set of action
    # names, which omitted move_to and dropped roughly 13 to 16 percent of
    # dispatches from every archived scripted log. Any reintroduction of a
    # gather/process/deposit tuple in these files fails here.
    pattern = re.compile(
        r'"gather"\s*,\s*"process"\s*,\s*"deposit"', re.S
    )
    for name in ("heuristic_agent.py", "dp_replay_agent.py"):
        src = _source(name)
        assert not pattern.search(src), (
            f"{name} reintroduced an action-name allow-list around the "
            "dispatch log; print every dispatch instead"
        )
