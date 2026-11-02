"""A presentation tour must leave later mission work staffed."""

import json

import pytest

pytestmark = [pytest.mark.local_validation]

from openreward import sim_manager
from openreward.live_record import replay
from tools.worlds.capture import capture
from tools.worlds.verify import verify


def test_explorer_does_not_abandon_the_relay_before_its_later_quake(tmp_path):
    try:
        sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip("build a matching thaw-sim binary first")
    admission = tmp_path / "admission"
    verify("reconnect_expedition", admission)
    output = tmp_path / "capture"
    result = capture("reconnect_expedition", output, admission)
    assert result["outcome"] == "win"
    rows = [json.loads(line) for line in (output / "actions.jsonl").read_text().splitlines()]
    ticks = [row for row in rows if row["type"] == "tick"]
    assert any("Move" in row["actions"].get("1", {}) for row in ticks if row["tick"] >= 1300)
    assert any("Repair" in row["actions"].get("0", {}) for row in ticks if row["tick"] >= 1300)
    views = [json.loads(line) for line in (output / "seat.jsonl").read_text().splitlines()]
    assert next(row for row in reversed(views) if row['type'] == 'hello')['seat'] == 1
    assert any(row['type'] == 'result' and row.get('tool') == 'select_scientist'
               and row['arguments'] == {'scientist': 1} for row in views)
    travel = [row['obs']['agent'] for row in views if row['type'] == 'view' and row['tick'] == 1400]
    assert travel and travel[-1]['id'] == 1
    assert travel[-1]['location']['kind'] == 'on_route'
    checked = replay(output / "actions.jsonl")
    assert checked["outcome"] == "win" and checked["replay"] == "passed"
