"""Companions contribute through legal orders without sharing private views."""

from pathlib import Path
import json

import pytest

from openreward import sim_manager
from openreward.live_session import LiveSession
from openreward.live_record import replay
from tools.seat.continuous import ControllerSeat, controller_view
from tools.seat.scripted_crew import LANES, ScriptedCrew, assignments, controller

ROOT = Path(__file__).resolve().parents[2]


def test_assignments_reserve_the_humans_supply_lane():
    for player in range(4):
        jobs = assignments(4, player)
        assert player not in jobs
        assert set(LANES).difference(jobs.values()) == {LANES[player % 3]}


@pytest.mark.parametrize("count,player", [(2, 0), (4, None), (4, -1), (4, 4)])
def test_invalid_assignment_cannot_leave_a_seat_unowned(count, player):
    with pytest.raises(ValueError):
        assignments(count, player)


class FilteredGame:
    started = True
    episode_info = {"agent_count": 4, "routes": [
        {"route_id": 9, "zone_a": 100, "zone_b": 107},
        {"route_id": 10, "zone_a": 100, "zone_b": 114}],
        "resources": [{"zone_id": 107, "resource_type": "CryoCrystal"}]}

    def __init__(self):
        self.calls = []
        self.reads = []

    def observe(self, name):
        assert name.startswith("companion-")
        scientist = int(name.rsplit("-", 1)[1])
        self.reads.append(scientist)
        return {"tick": 1, "terminated": False, "orders": {}, "receipts": [], "order_history": [],
                "observations": {scientist: {
                    "self_state": {"current_zone": 100, "inventory": [], "location": {"kind": "in_zone"}},
                    "visible_resources": [], "visible_routes": [{"route_id": 9, "traversable": False}],
                    "available_actions": {"can_move": True}, "base_status": {}}}}

    def submit(self, *args):
        self.calls.append(args)


def test_exploration_respects_visible_closures_and_never_uses_hidden_resource_placement():
    game = FilteredGame()
    crew = ScriptedCrew(game, 0)
    crew.update()
    assert game.reads == [1, 2, 3]
    assert [(call[1], call[2], call[3]) for call in game.calls] == [
        (1, "move_to", {"target_zone": 114}), (2, "move_to", {"target_zone": 114})]
    assert not any(call[2] == "standing_order" for call in game.calls)
    crew.update()
    assert len(game.calls) == 2, "transport polling must not resubmit within one tick"


def test_companions_stay_idle_on_the_ready_screen():
    game = FilteredGame()
    game.started = False
    ScriptedCrew(game, 0).update()
    assert not game.reads and not game.calls


@pytest.fixture(scope="module")
def contribution(tmp_path_factory):
    try:
        sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip("build thaw-sim first")
    path = tmp_path_factory.mktemp("crew") / "actions.jsonl"
    grants = {"player": [0], **{controller(s): [s] for s in assignments(4, 0)}}
    game = LiveSession(grants, pace_tps=60)
    try:
        game.reset(str(ROOT / "episodes/play/first_supply.toml"), 42, now=0., record=path)
        crew = ScriptedCrew(game, 0)
        for tick in range(1, 851):
            crew.update()
            game.pump(now=tick / 60 + .00001, max_ticks=1)
        before = game.observe("player")
        assert not before["terminated"]
        assert next(g for g in before["observations"][0]["scenario_item_progress"] if g["item"] == "HeatCell")["delivered"] == 0
        assert all(m.finished for m in crew.members if m.job != "maintenance")
        assert any(r["sender"] == 2 and r["payload"] == {"Note": {"text": "Check the station receipts."}}
                   for r in before["radio"])
        game.submit("player", 0, "standing_order", {"kind": "supply_trip", "lane": "thermal"}, "human-supply")
        for tick in range(851, 2401):
            crew.update()
            game.pump(now=tick / 60 + .00001, max_ticks=1)
            if game.observe("player")["terminated"]:
                break
        after = game.observe("player")
        assert after["terminated"] and after["result"]["outcome"] == "win"
        yield game, crew, before, after, path
    finally:
        game.close()


@pytest.mark.local_validation
def test_companions_work_and_send_delivered_radio_without_gaining_player_control(contribution):
    game, crew, before, after, _ = contribution
    assert set(after["observations"]) == {0}
    assert {r["request"]["scientist"] for r in after["receipts"]} == {0}
    assert all(set(game.observe(controller(m.scientist))["observations"]) == {m.scientist}
               for m in crew.members)
    view = controller_view(before, 0, game.episode_info)
    assert {s["scientist"] for s in view["controlled_scientists"]} == {0}
    with pytest.raises(ValueError, match="grant"):
        game.submit("player", 1, "cancel_order", {}, "cannot-take-over")


@pytest.mark.local_validation
def test_companion_actions_replay_exactly(contribution):
    game, _, _, _, path = contribution
    assert replay(path)["replay"] == "passed"
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    assert rows[0]["grants"] == {"player": [0], "companion-1": [1], "companion-2": [2], "companion-3": [3]}
    assert any("SendMessage" in action for row in rows[1:] for action in row.get("actions", {}).values())


def test_ready_screen_identifies_scripted_companions_and_retains_single_grant():
    try:
        sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip("build thaw-sim first")
    grants = {"player": [0], **{controller(s): [s] for s in assignments(4, 0)}}
    game = LiveSession(grants, pace_tps=60)
    try:
        game.reset(str(ROOT / "episodes/play/first_supply.toml"), 42, now=0.)
        crew = ScriptedCrew(game, 0)
        seat = ControllerSeat(game, companions=crew)
        messages = []
        seat.server.send = lambda route, text: messages.append(json.loads(text))
        try:
            seat.hello()
            hello = messages[-1]
            assert hello["controller"]["scientists"] == [0]
            assert hello["teammates"][0]["kind"] == "human"
            assert all(t["kind"] == "scripted" for t in hello["teammates"][1:])
            assert "You handle thermal supplies" in hello["system_prompt"]
        finally:
            seat.close()
    finally:
        game.close()
