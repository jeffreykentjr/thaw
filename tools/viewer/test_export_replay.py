"""Tests for tools/viewer/export_replay.py on a synthetic metrics log."""

from __future__ import annotations

import json
import struct
import sys
from pathlib import Path

import msgpack
import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))

import export_replay  # noqa: E402

CONFIG = ROOT / "episodes" / "latstress_1x.toml"
AGENTS = 2
TICKS = 25


def _agent(agent_id: int, tick: int) -> list:
    # Positional layout matches decode_metrics.AGENT_METRICS_FIELDS.
    return [agent_id, "move", 1, float(tick), float(-tick * agent_id), 100.0 - tick,
            0.0, "clean", 0, 0, 0]


def _tick(tick: int) -> list:
    # Positional layout matches decode_metrics.TICK_METRICS_FIELDS.
    return [tick, tick / 60.0, tick * 4, 100.0 - tick * 0.5, 1.0,
            [_agent(a, tick) for a in range(AGENTS)],
            0.0, 0, 5, 7, 0, 16666, []]


@pytest.fixture
def metrics_bin(tmp_path: Path) -> Path:
    path = tmp_path / "metrics.bin"
    with open(path, "wb") as fh:
        for tick in range(1, TICKS + 1):
            payload = msgpack.packb(_tick(tick), use_bin_type=True)
            fh.write(struct.pack("<I", len(payload)))
            fh.write(payload)
    return path


def test_full_resolution(metrics_bin: Path):
    replay = export_replay.export_replay(CONFIG, metrics_bin)
    frames = replay["frames"]
    assert len(frames) == TICKS
    assert all(len(f["agents"]) == AGENTS for f in frames)
    assert replay["episode"]["agent_count"] == AGENTS
    ticks = [f["tick"] for f in frames]
    assert ticks == sorted(ticks) and len(set(ticks)) == len(ticks)
    assert frames[3]["agents"][1]["x"] == 4.0
    assert frames[3]["agents"][1]["y"] == -4.0
    assert replay["has_buffers"] is False
    assert "buffers" not in frames[0]


def test_stride_keeps_last_tick(metrics_bin: Path):
    replay = export_replay.export_replay(CONFIG, metrics_bin, stride=4)
    ticks = [f["tick"] for f in replay["frames"]]
    assert ticks[:3] == [1, 5, 9]
    assert ticks[-1] == TICKS
    # 1, 5, 9, 13, 17, 21, 25: 25 is both a stride hit and the last tick.
    assert len(ticks) == 7
    assert all(b > a for a, b in zip(ticks, ticks[1:]))


def test_stride_must_be_positive(metrics_bin: Path):
    with pytest.raises(ValueError):
        export_replay.export_replay(CONFIG, metrics_bin, stride=0)


def test_map_from_config(metrics_bin: Path):
    replay = export_replay.export_replay(CONFIG, metrics_bin)
    zmap = replay["map"]
    assert zmap["outpost"]["zone_id"] == 0
    assert any(z["is_outpost"] for z in zmap["zones"])
    zone_ids = {z["id"] for z in zmap["zones"]}
    assert all(r["zone_a"] in zone_ids and r["zone_b"] in zone_ids for r in zmap["routes"])
    assert all(n["zone_id"] in zone_ids for n in zmap["resources"])


def test_buffers_carry_forward(metrics_bin: Path, tmp_path: Path):
    trace = tmp_path / "trace.jsonl"
    rows = [
        {"tick": 3, "state_before": {"base_status": {
            "thermal": {"buffer": 10.0}, "power": {"buffer": 11.0},
            "biofilter": {"buffer": 12.0}}}},
        {"tick_before": 10, "buffer_snapshot": {"thermal": {"buffer": 5.0}}},
    ]
    trace.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    log = tmp_path / "run.log"
    log.write_text(
        "step=    1 tick=    20 a=0 gather z=1 pos=(0.0, 0.0) T=  1.5 P=  2.5 B=  3.5\n"
        'RESULT_JSON: {"agent": "heuristic", "outcome": "win", "seed": 7}\n'
    )
    replay = export_replay.export_replay(
        CONFIG, metrics_bin, trace_path=trace, dispatch_log_path=log,
    )
    by_tick = {f["tick"]: f for f in replay["frames"]}
    assert "buffers" not in by_tick[2]
    assert by_tick[3]["buffers"] == {"thermal": 10.0, "power": 11.0, "biofilter": 12.0}
    assert by_tick[9]["buffers"]["power"] == 11.0
    assert by_tick[10]["buffers"] == {"thermal": 5.0}
    assert by_tick[25]["buffers"] == {"thermal": 1.5, "power": 2.5, "biofilter": 3.5}
    assert replay["episode"]["outcome"] == "win"


def test_cli_writes_json(metrics_bin: Path, tmp_path: Path):
    out = tmp_path / "replay.json"
    assert export_replay.main([str(CONFIG), str(metrics_bin), "--stride", "5",
                               "-o", str(out)]) == 0
    data = json.loads(out.read_text())
    assert data["version"] == export_replay.REPLAY_VERSION
    assert [f["tick"] for f in data["frames"]] == [1, 6, 11, 16, 21, 25]
