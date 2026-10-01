"""Tests for tools/viewer/record_spectator.py and export_replay --frames on a
synthetic spectator recording (no sim, no sockets)."""

from __future__ import annotations

import io
import json
import sys
from pathlib import Path

import msgpack
import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import export_replay  # noqa: E402
import record_spectator as rs  # noqa: E402

TICKS = 9


def _sub(buffer_max=30.0):
    return {"initial_buffer": 20.0, "buffer_max": buffer_max, "drain_rate": 0.01}


def _status(buffer):
    return {"buffer": buffer, "buffer_max": 30.0, "health": 100.0, "operational": True}


def header() -> dict:
    return {
        "kind": "header",
        "schema": 1,
        "protocol_version": "0.6.0",
        "config_name": "synthetic",
        "seed": 7,
        "spectate_every": 1,
        "episode": {
            "tick_rate": 60.0,
            "max_ticks": 100,
            "mode": "endurance",
            "agent_count": 2,
            "max_energy": 100.0,
            "zones": [
                {"zone_id": 1, "position": {"x": 40.0, "y": 0.0},
                 "initial_terrain": "frozen", "initial_thaw_level": 0.0},
                {"zone_id": 0, "position": {"x": 0.0, "y": 0.0},
                 "initial_terrain": "frozen", "initial_thaw_level": 0.0},
            ],
            "routes": [{"route_id": 0, "zone_a": 0, "zone_b": 1,
                        "initial_traversable": True, "length": 40.0}],
            "outpost": {"zone_id": 0, "position": {"x": 0.0, "y": 0.0},
                        "initial_integrity": 100.0, "thermal": _sub(),
                        "power": _sub(), "biofilter": _sub(40.0),
                        "processing_slots": 2},
        },
        "nodes": [{"node_id": 3, "zone_id": 1, "position": {"x": 40.0, "y": 0.0},
                   "resource_type": "CryoCrystal", "quantity_max": 80.0,
                   "quality": 0.9, "regen_rate": 0.01, "requires_thaw_level": 0.0}],
    }


def frame(tick: int) -> dict:
    return {
        "kind": "frame",
        "tick": tick,
        "sim_time": tick / 60.0,
        "thaw_progress": 0.0,
        "agents": [
            {"agent_id": 0, "position": {"x": 40.0, "y": 0.0},
             "location": {"kind": "in_zone", "zone_id": 1}, "current_zone": 1,
             "action": "gather", "action_target": "node 3",
             "action_target_position": {"x": 40.0, "y": 0.0},
             "action_ticks_remaining": 2, "action_ticks_total": 4,
             "last_action": "gather", "last_result": "pending", "last_result_tick": tick,
             "inventory": [{"slot_index": 0, "item_type": "CryoCrystal",
                            "quantity": 2, "quality": 0.9},
                           {"slot_index": 1, "item_type": None, "quantity": 0,
                            "quality": 0.0}],
             "energy": 90.0, "max_energy": 100.0, "is_exhausted": False,
             "corruption_phase": "clean", "last_message": None},
            {"agent_id": 1, "position": {"x": float(tick), "y": 0.0},
             "location": {"kind": "on_route", "route_id": 0, "progress": tick / 40.0},
             "current_zone": 0, "action": "move", "action_target": "zone 1",
             "action_target_position": {"x": 40.0, "y": 0.0},
             "action_ticks_remaining": None, "action_ticks_total": None,
             "last_action": "move", "last_result": "pending", "last_result_tick": tick,
             "inventory": [], "energy": 80.0, "max_energy": 100.0,
             "is_exhausted": False, "corruption_phase": "clean", "last_message": None},
        ],
        "nodes": [{"node_id": 3, "quantity": 80.0 - tick, "quantity_max": 80.0,
                   "accessible": True, "being_gathered_by": 0}],
        "zones": [{"zone_id": 0, "terrain": "frozen", "thaw_level": 0.0,
                   "biosphere_activity": 0.0, "has_leviathan": False, "noise_level": 0.0},
                  {"zone_id": 1, "terrain": "thawing" if tick >= 5 else "frozen",
                   "thaw_level": 0.0, "biosphere_activity": 0.0,
                   "has_leviathan": False, "noise_level": 0.0}],
        "routes": [],
        "base": {"integrity": 100.0 - tick, "thermal": _status(20.0 - tick),
                 "power": _status(21.0), "biofilter": _status(22.0),
                 "contamination_level": 0.0,
                 "processing_station": {"total_slots": 2, "occupied_slots": 0,
                                        "operational": True},
                 "extraction_depot": None},
        "fauna": [],
        "structures": [],
        "events": ([{"event_type": "terrain_change", "zone": 1, "detail": "thawing",
                     "tick": tick}] if tick == 5 else []),
    }


def end() -> dict:
    return {"kind": "end", "tick": TICKS, "outcome": "win",
            "score": {"outcome": "win", "survival_ticks": TICKS}}


@pytest.fixture
def recording(tmp_path: Path) -> Path:
    path = tmp_path / "run.thawrec"
    with open(path, "wb") as fh:
        rec = rs.Recorder(fh)
        rec.add(header())
        for tick in range(1, TICKS + 1):
            rec.add(frame(tick))
            if tick == 4:
                rec.add(header())  # periodic republish, must be dropped
        rec.add(end())
    return path


def test_decode_json_and_msgpack():
    msg = frame(1)
    assert rs.decode_message(json.dumps(msg).encode()) == msg
    assert rs.decode_message(msgpack.packb(msg, use_bin_type=True)) == msg


def test_recorder_dedupes_headers_and_stops_at_end(recording: Path):
    messages = rs.read_recording(recording)
    kinds = [m["kind"] for m in messages]
    assert kinds.count("header") == 1
    assert kinds.count("frame") == TICKS
    assert kinds[-1] == "end"


def test_truncated_tail_is_ignored(recording: Path, tmp_path: Path):
    cut = tmp_path / "cut.thawrec"
    cut.write_bytes(recording.read_bytes()[:-3])
    messages = rs.read_recording(cut)
    assert messages[-1]["kind"] == "frame"
    assert len(messages) == TICKS + 1


def test_recorder_counts():
    rec = rs.Recorder(io.BytesIO())
    rec.add(header())
    rec.add(frame(1))
    rec.add(frame(2))
    assert (rec.headers, rec.frames, rec.last_tick, rec.ended) == (1, 2, 2, False)
    rec.add(end())
    assert rec.ended


def test_export_from_recording(recording: Path):
    replay = export_replay.export_from_recording(recording)
    assert replay["version"] == export_replay.REPLAY_VERSION
    ep = replay["episode"]
    assert ep["config"] == "synthetic" and ep["seed"] == 7
    assert ep["outcome"] == "win" and ep["survival_ticks"] == TICKS
    assert replay["has_buffers"] is True
    assert replay["subsystems"]["biofilter"]["buffer_max"] == 40.0

    zmap = replay["map"]
    assert [z["id"] for z in zmap["zones"]] == [0, 1]
    assert zmap["zones"][0]["is_outpost"] is True
    assert zmap["routes"][0]["a"] == [0.0, 0.0] and zmap["routes"][0]["b"] == [40.0, 0.0]
    assert zmap["resources"] == [{"id": 3, "zone_id": 1, "resource_type": "cryo_crystal",
                                  "quantity_max": 80.0, "requires_thaw_level": 0.0}]

    frames = replay["frames"]
    assert [f["tick"] for f in frames] == list(range(1, TICKS + 1))
    f3 = frames[2]
    assert f3["buffers"] == {"thermal": 17.0, "power": 21.0, "biofilter": 22.0}
    assert f3["base_health"] == 97.0
    gatherer, mover = f3["agents"]
    assert gatherer["progress"] == 0.5
    assert gatherer["target"] == "node 3"
    assert gatherer["carrying"] == ["cryo_crystal x2"]
    assert "progress" not in mover
    assert f3["nodes"] == [{"id": 3, "q": 77.0, "by": 0}]
    # Zones only where they changed: the first frame and the thaw at tick 5.
    assert [f["tick"] for f in frames if "zones" in f] == [1, 5]
    assert frames[4]["zones"][1]["terrain"] == "thawing"
    assert frames[4]["events"] == ["terrain_change: thawing"]


def test_export_stride_moves_events_forward(recording: Path):
    replay = export_replay.export_from_recording(recording, stride=4)
    ticks = [f["tick"] for f in replay["frames"]]
    assert ticks == [1, 5, 9]
    assert replay["frames"][1]["events"] == ["terrain_change: thawing"]
    replay = export_replay.export_from_recording(recording, stride=3)
    assert [f["tick"] for f in replay["frames"]] == [1, 4, 7, 9]
    # Tick 5's event lands on the next kept frame, tick 7.
    assert replay["frames"][2]["events"] == ["terrain_change: thawing"]


def test_cli_frames(recording: Path, tmp_path: Path):
    out = tmp_path / "replay.json"
    assert export_replay.main(["--frames", str(recording), "--controller", "heuristic",
                               "-o", str(out)]) == 0
    data = json.loads(out.read_text())
    assert data["episode"]["controller"] == "heuristic"
    assert len(data["frames"]) == TICKS


def test_cli_requires_a_source(tmp_path: Path):
    with pytest.raises(SystemExit):
        export_replay.main(["-o", str(tmp_path / "x.json")])


def test_export_fauna_structures_routes_messages_and_names(tmp_path: Path):
    h = header()
    h["episode"]["zones"][0]["name"] = "Ridge Vent"
    frames_in = []
    for tick in (1, 2, 3):
        f = frame(tick)
        f["fauna"] = [{"fauna_id": 5, "position": {"x": 10.0 + tick, "y": 1.0},
                       "current_zone": 1, "fauna_type": "grazer",
                       "behavior_state": "patrolling", "apparent_target": None}]
        f["structures"] = [{"structure_id": 2, "position": {"x": 3.0, "y": 4.0},
                            "structure_type": "FieldStation", "health_fraction": 0.5,
                            "operational": True}]
        f["routes"] = [{"route_id": 0, "zone_a": 0, "zone_b": 1,
                        "traversable": tick < 3,
                        "terrain": "flooded" if tick == 3 else "frozen",
                        "thaw_level": 0.0}]
        f["zones"][1]["biosphere_activity"] = 0.25
        # Agents out of id order: the export sorts them.
        f["agents"].reverse()
        f["agents"][1]["last_message"] = {
            "sender": 0, "tick": 1,
            "payload": {"RoleDeclaration": {"role": "hauler"}}}
        frames_in.append(f)
    path = tmp_path / "rich.thawrec"
    with open(path, "wb") as fh:
        rec = rs.Recorder(fh)
        rec.add(h)
        for f in frames_in:
            rec.add(f)
    replay = export_replay.export_from_recording(path)
    zones = {z["id"]: z["name"] for z in replay["map"]["zones"]}
    assert zones == {0: "Outpost", 1: "Ridge Vent"}
    frames = replay["frames"]
    assert frames[0]["fauna"] == [{"id": 5, "type": "grazer", "x": 11.0, "y": 1.0,
                                   "state": "patrolling", "zone": 1}]
    assert frames[0]["structures"] == [{"id": 2, "type": "field_station", "x": 3.0,
                                        "y": 4.0, "hp": 0.5, "op": True}]
    # Routes only where they changed.
    assert [f["tick"] for f in frames if "routes" in f] == [1, 3]
    assert frames[2]["routes"] == [{"id": 0, "terrain": "flooded", "ok": False}]
    assert frames[0]["zones"][1]["bio"] == 0.25
    assert "bio" not in frames[0]["zones"][0]
    # Sorted by id; the message is written once, on the first frame.
    assert frames[0]["agents"][0]["target"] == "node 3"
    assert frames[0]["agents"][0]["msg"] == {
        "tick": 1, "payload": {"RoleDeclaration": {"role": "hauler"}}}
    assert "msg" not in frames[1]["agents"][0]


def test_recorder_keeps_the_run_identity(recording: Path):
    identity = rs.header_identity(recording)
    assert identity == {"run_id": None, "config_name": "synthetic", "seed": 7,
                        "spectate_every": 1}
    rec = rs.Recorder(io.BytesIO())
    rec.add({**header(), "run_id": "abc"})
    rec.add({**header(), "run_id": "abc", "restore_seq": 1})
    assert rec.identity["run_id"] == "abc"
