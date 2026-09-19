"""Tests for tools/experiments/behavior_geometry.py.

    .venv/bin/python -m pytest tools/experiments/test_behavior_geometry.py -q

Sample-file tests (real LATSTRESS trace + bin) run only when
THAW_BEHAVIOR_SAMPLE_DIR points at a directory holding
terra_LATSTRESS_injected_s201_a1.{jsonl,bin}.
"""

from __future__ import annotations

import json
import os
import struct
from pathlib import Path

import msgpack
import pytest

from tools.experiments import behavior_geometry as bg


def test_load_geometry_latstress():
    g = bg.load_geometry("latstress_1x")
    assert g.config_name == "latstress_1x"
    assert g.n_zones == 7
    assert g.zones[3] == (90.0, 30.0)
    assert g.routes[3] == (0, 3)
    assert g.outpost_zone == 0
    assert g.params["movement_speed"] == 9.0
    assert g.params["gather_duration"] == 3
    assert g.params["inventory_slots"] == 4
    assert g.lanes["power"]["drain_rate"] == pytest.approx(0.03936)
    assert g.lanes["power"]["buffer_max"] == 30.0
    assert g.nodes[3]["zone_id"] == 3 and g.nodes[3]["lane"] == "power"
    assert g.far_zones() == {4, 5, 6}
    assert g.lane_zones() == {"thermal": [1, 2], "power": [3, 4], "biofilter": [1]}
    assert g.floods == []
    assert g.max_ticks == 3500


def test_load_geometry_flood_schedule():
    g = bg.load_geometry("flood_r3bypass_1x")
    assert len(g.floods) == 3
    assert g.floods[0]["tick"] == 5000
    assert g.floods[0]["routes"] == [3]
    assert g.floods[0]["duration_ticks"] == 2200
    assert 7 in g.routes  # the bypass


def test_config_path_accepts_toml_suffix_and_rejects_unknown():
    assert bg.config_path("latstress_1x.toml").name == "latstress_1x.toml"
    with pytest.raises(FileNotFoundError):
        bg.config_path("no_such_config_zzz")


def test_zone_of_uses_small_radius():
    g = bg.load_geometry("latstress_1x")
    assert bg.zone_of(g, 0.0, 0.0) == 0
    assert bg.zone_of(g, 90.0, 30.0) == 3
    # one movement step away is already on a route
    assert bg.zone_of(g, 8.5, 2.8) is None
    assert bg.zone_of(g, 8.5, 2.8, radius=10.0) == 0


def test_zone_track_vectorised_matches_zone_of():
    g = bg.load_geometry("latstress_1x")
    xs = [0.0, 8.5, 90.0, -120.0, 45.0]
    ys = [0.0, 2.8, 30.0, 60.0, 15.0]
    track = bg.zone_track(g, xs, ys)
    assert list(track) == [0, bg.ON_ROUTE, 3, 1, bg.ON_ROUTE]
    assert [bg.zone_of(g, x, y) for x, y in zip(xs, ys)] == [0, None, 3, 1, None]


def test_route_of_projects_and_reads_heading():
    g = bg.load_geometry("latstress_1x")
    rid, progress, heading = bg.route_of(g, 45.0, 15.0)
    assert rid == 3
    assert progress == pytest.approx(0.5)
    assert heading is None
    rid, progress, heading = bg.route_of(g, 54.0, 18.0, prev=(45.0, 15.0))
    assert rid == 3 and heading == 3
    rid, progress, heading = bg.route_of(g, 36.0, 12.0, prev=(45.0, 15.0))
    assert rid == 3 and heading == 0
    assert list(bg.route_track(g, [45.0, -60.0], [15.0, 30.0])) == [3, 0]


def test_hop_distance_and_far_zones():
    g = bg.load_geometry("latstress_1x")
    assert g.hop_distance() == {0: 0, 1: 1, 2: 1, 3: 1, 5: 1, 4: 2, 6: 2}


def test_observation_zone_samples_handles_on_route():
    rows = [
        {"record_type": "episode_header"},
        {"record_type": "step", "tool_result_content": json.dumps({
            "tick": 5, "agent": {"id": 0, "zone": 0, "location": {"kind": "in_zone"}}})},
        {"record_type": "step", "tool_result_content": json.dumps({
            "tick": 9, "agent": {"id": 1, "zone": 0, "location": {"kind": "on_route"}}})},
        {"record_type": "step", "tool_result_content": "Move dispatched"},
    ]
    assert bg.observation_zone_samples(rows) == [(5, 0, 0), (9, 1, None)]


def _write_bin(path: Path, per_tick):
    """per_tick: list of (tick, [(agent_id, x, y), ...])."""
    from tools import decode_metrics as dm

    with path.open("wb") as fh:
        for tick, agents in per_tick:
            rec = [None] * len(dm.TICK_METRICS_FIELDS)
            rec[dm.TICK_METRICS_FIELDS.index("tick")] = tick
            rec[dm.TICK_METRICS_FIELDS.index("base_health")] = 100.0
            rec[dm.TICK_METRICS_FIELDS.index("goods_delivered_this_tick")] = 0
            rec[dm.TICK_METRICS_FIELDS.index("active_disasters")] = []
            rec[dm.TICK_METRICS_FIELDS.index("per_agent")] = [
                [aid, "noop", 0, x, y, 100.0, 0.0, "clean", 0, 0, 0] for aid, x, y in agents
            ]
            payload = msgpack.packb(rec, use_bin_type=True)
            fh.write(struct.pack("<I", len(payload)))
            fh.write(payload)


def test_calibrate_zone_radius_synthetic(tmp_path):
    bin_path = tmp_path / "ep.bin"
    _write_bin(bin_path, [
        (1, [(0, 0.0, 0.0), (1, 0.0, 0.0)]),
        (2, [(0, 8.5, 2.8), (1, 0.0, 0.0)]),   # agent 0 one step out: on route
        (3, [(0, 17.1, 5.7), (1, 0.0, 0.0)]),
        (4, [(0, 90.0, 30.0), (1, 0.0, 0.0)]),
    ])
    trace = tmp_path / "ep.jsonl"
    obs = [
        (1, 0, 0, "in_zone"), (2, 0, 0, "on_route"), (3, 0, 0, "on_route"),
        (4, 0, 3, "in_zone"), (4, 1, 0, "in_zone"),
    ]
    with trace.open("w") as fh:
        fh.write(json.dumps({"record_type": "episode_header", "config": "latstress_1x"}) + "\n")
        for tick, aid, zone, kind in obs:
            fh.write(json.dumps({"record_type": "step", "tick_after": tick, "agent_id": aid,
                                 "tool_result_content": json.dumps({
                                     "tick": tick, "agent": {"id": aid, "zone": zone,
                                                             "location": {"kind": kind}}})}) + "\n")
    best, scores = bg.calibrate_zone_radius(trace, bin_path, radii=[0.05, 1.0, 10.0])
    assert scores[0.05] == 1.0
    assert scores[1.0] == 1.0
    assert scores[10.0] < 1.0
    assert best == 0.05


SAMPLE_DIR = os.environ.get("THAW_BEHAVIOR_SAMPLE_DIR")


@pytest.mark.skipif(not SAMPLE_DIR, reason="THAW_BEHAVIOR_SAMPLE_DIR not set")
def test_calibrate_zone_radius_on_latstress_sample():
    sample = Path(SAMPLE_DIR)
    trace = sample / "terra_LATSTRESS_injected_s201_a1.jsonl"
    bin_path = sample / "terra_LATSTRESS_injected_s201_a1.bin"
    if not (trace.is_file() and bin_path.is_file()):
        pytest.skip("sample files missing")
    best, scores = bg.calibrate_zone_radius(trace, bin_path, radii=[0.05, 1.0, 3.0, 10.0])
    assert scores[0.05] == 1.0
    assert scores[3.0] == 1.0
    assert scores[10.0] < 0.9
    assert best == 0.05


@pytest.mark.skipif(not SAMPLE_DIR, reason="THAW_BEHAVIOR_SAMPLE_DIR not set")
def test_node_id_offset_matches_sample_observations():
    from tools.experiments import behavior_metrics as bm

    trace = Path(SAMPLE_DIR) / "terra_LATSTRESS_injected_s201_a1.jsonl"
    if not trace.is_file():
        pytest.skip("sample files missing")
    g = bg.load_geometry("latstress_1x")
    _header, steps = bm.read_trace(trace)
    seen = {}
    for s in steps:
        obs = bm._observation_json(s)
        if not obs:
            continue
        for zone in obs.get("world") or []:
            for res in zone.get("resources") or []:
                seen.setdefault(res["node_id"], (zone["zone_id"], res["type"]))
    assert seen
    for node_id, (zone_id, rtype) in seen.items():
        node = g.node_by_observation_id(node_id)
        assert node is not None
        assert node["zone_id"] == zone_id
        assert bg.RESOURCE_TO_LANE[node["resource_type"]] == bg.RESOURCE_TO_LANE[rtype]


def test_path_length_and_service_loop():
    g = bg.load_geometry("latstress_1x")
    assert bg.path_length(g, 0, 0) == 0.0
    assert bg.path_length(g, 0, 3) == pytest.approx((90.0 ** 2 + 30.0 ** 2) ** 0.5)
    # zone 4 is reached through zone 3
    assert bg.path_length(g, 0, 4) == pytest.approx(bg.path_length(g, 0, 3) + 90.0)
    assert bg.path_length(g, 0, 99) is None
    loops = bg.service_loop_ticks(g)
    assert loops["power"] == pytest.approx(2 * bg.path_length(g, 0, 3) / 9.0 + 3 + 5)
    assert loops["thermal"] == pytest.approx(2 * 80.0 / 9.0 + 3 + 5)  # zone 2 is the nearest ore zone
    assert loops["biofilter"] == pytest.approx(2 * bg.path_length(g, 0, 1) / 9.0 + 3 + 5)
