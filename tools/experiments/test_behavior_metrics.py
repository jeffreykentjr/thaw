"""Tests for tools/experiments/behavior_metrics.py.

    .venv/bin/python -m pytest tools/experiments/test_behavior_metrics.py -q

Synthetic bins are written the way the sim writes them ([u32 LE len]
[msgpack positional TickMetrics array]); synthetic traces follow the runner's
step schema with JSON observations in tool_result_content.
"""

from __future__ import annotations

import json
import struct
from pathlib import Path

import msgpack
import numpy as np
import pytest

from tools import decode_metrics as dm
from tools.experiments import behavior_geometry as bg
from tools.experiments import behavior_metrics as bm

OUTPOST = (0.0, 0.0)
ZONE3 = (90.0, 30.0)
ZONE1 = (-120.0, 60.0)


def _lerp(a, b, k, n):
    return (a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n)


def write_bin(path: Path, ticks: list[dict]):
    """ticks: list of dicts with keys tick, goods, base_health, routes,
    nodes, agents=[(aid, action, x, y, energy, staleness)]."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as fh:
        for t in ticks:
            rec = [None] * len(dm.TICK_METRICS_FIELDS)
            rec[dm.TICK_METRICS_FIELDS.index("tick")] = t["tick"]
            rec[dm.TICK_METRICS_FIELDS.index("sim_time")] = float(t["tick"])
            rec[dm.TICK_METRICS_FIELDS.index("base_health")] = t.get("base_health", 100.0)
            rec[dm.TICK_METRICS_FIELDS.index("throughput_rate")] = 0.0
            rec[dm.TICK_METRICS_FIELDS.index("thaw_progress")] = t.get("thaw", 0.0)
            rec[dm.TICK_METRICS_FIELDS.index("accessible_resource_nodes")] = t.get("nodes", 5)
            rec[dm.TICK_METRICS_FIELDS.index("traversable_routes")] = t.get("routes", 7)
            rec[dm.TICK_METRICS_FIELDS.index("goods_delivered_this_tick")] = t.get("goods", 0)
            rec[dm.TICK_METRICS_FIELDS.index("decision_latency_us")] = 0
            rec[dm.TICK_METRICS_FIELDS.index("active_disasters")] = t.get("disasters", [])
            rec[dm.TICK_METRICS_FIELDS.index("per_agent")] = [
                [aid, action, stale, x, y, energy, 0.0, "clean", 0, 0, 0]
                for aid, action, x, y, energy, stale in t["agents"]
            ]
            payload = msgpack.packb(rec, use_bin_type=True)
            fh.write(struct.pack("<I", len(payload)))
            fh.write(payload)
    return path


def scenario_ticks(deposit=True, flood_at=None, n=60):
    """Agent 0: idle 1-5, move to zone 3 over 6-15, gather 16-20, move back
    21-30, process 31-35, deposit at 36, idle after. Agent 1 idles at the
    outpost. With flood_at, traversable_routes drops at that tick and agent
    1 then goes to gather in zone 1."""
    ticks = []
    for tick in range(1, n + 1):
        if tick <= 5:
            a0 = ("noop", *OUTPOST)
        elif tick <= 15:
            a0 = ("move", *_lerp(OUTPOST, ZONE3, tick - 5, 10))
        elif tick <= 20:
            a0 = ("gather", *ZONE3)
        elif tick <= 30:
            a0 = ("move", *_lerp(ZONE3, OUTPOST, tick - 20, 10))
        elif tick <= 35:
            a0 = ("process", *OUTPOST)
        elif tick == 36 and deposit:
            a0 = ("deposit", *OUTPOST)
        else:
            a0 = ("noop", *OUTPOST)
        a1 = ("noop", *OUTPOST)
        if flood_at is not None and tick > flood_at:
            a1 = ("gather", *ZONE1) if tick >= flood_at + 4 else ("move", *_lerp(OUTPOST, ZONE1, tick - flood_at, 3))
        health = 100.0 if tick < 50 else 100.0 - (tick - 49) * 2.0
        ticks.append({
            "tick": tick, "goods": 1 if (tick == 36 and deposit) else 0,
            "base_health": health,
            "routes": 6 if (flood_at is not None and tick >= flood_at) else 7,
            "agents": [(0, a0[0], a0[1], a0[2], 100.0 - tick, tick % 7),
                       (1, a1[0], a1[1], a1[2], 90.0, 3)],
        })
    return ticks


@pytest.fixture
def geom():
    return bg.load_geometry("latstress_1x")


@pytest.fixture
def scenario_bin(tmp_path):
    return bm.read_bin(write_bin(tmp_path / "ep.bin", scenario_ticks()))


def test_read_bin_shapes_and_cache(tmp_path):
    path = write_bin(tmp_path / "ep.bin", scenario_ticks())
    cache = tmp_path / "cache"
    b = bm.read_bin(path, cache)
    assert b["tick"].shape == (60,)
    assert b["action"].shape == (2, 60)
    assert list(b["agent_ids"]) == [0, 1]
    assert int(b["goods"].sum()) == 1
    assert b["action"][0, 15] == bm.ACTION_CODES["gather"]
    assert b["x"][0, 15] == pytest.approx(90.0)
    cached = list(cache.glob("bin_*.npz"))
    assert len(cached) == 1
    b2 = bm.read_bin(path, cache)
    assert np.array_equal(b["action"], b2["action"])
    assert bm.read_bin(tmp_path / "missing.bin") is None


def test_throughput_features(scenario_bin):
    out = bm.throughput_features_bin(scenario_bin)
    assert out["deposits_total"] == 1
    assert out["time_to_first_deposit"] == 36
    assert out["longest_drought_ticks"] == 35
    assert out["deposit_interarrival_mean"] is None
    assert out["window600_n"] == 1
    assert out["zero_deposit_window_share"] == 0.0
    assert out["processing_utilization"] == pytest.approx(5 / 60)


def test_throughput_no_deposits(tmp_path):
    b = bm.read_bin(write_bin(tmp_path / "ep.bin", scenario_ticks(deposit=False)))
    out = bm.throughput_features_bin(b)
    assert out["deposits_total"] == 0
    assert out["time_to_first_deposit"] is None
    assert out["longest_drought_ticks"] == 60
    assert out["zero_deposit_window_share"] == 1.0


def test_time_use_features(scenario_bin):
    out, per_agent = bm.time_use_features_bin(scenario_bin)
    assert out["agent0_share_noop"] == pytest.approx(29 / 60)
    assert out["agent0_share_move"] == pytest.approx(20 / 60)
    assert out["agent1_share_noop"] == 1.0
    assert out["effective_agent_count"] == pytest.approx(31 / 60)
    assert out["busy_fraction"] == pytest.approx(31 / 120)
    assert out["population_idle_share"] == pytest.approx(29 / 60)
    assert out["idle_run_max"] == 60
    assert per_agent[0]["idle_run_max"] == 24


def test_movement_features(scenario_bin, geom):
    out, per_agent = bm.movement_features_bin(scenario_bin, geom)
    assert out["outpost_trips"] == 1
    assert out["trip_duration_mean"] == 24  # away ticks 6..29; the move lands at 30
    assert out["gathers_per_trip"] == 1
    assert out["wasted_returns"] == 0
    assert out["far_node_share"] == 0.0
    assert out["on_route_share"] == pytest.approx((18 / 60 + 0.0) / 2)
    assert out["zone3_visit_share"] == pytest.approx(6 / (60 + 60 - 18))
    assert out["path_length_total"] == pytest.approx(2 * math_hypot(ZONE3))
    assert out["speed_while_moving"] == pytest.approx(math_hypot(ZONE3) / 10)
    assert out["same_zone_share"] == pytest.approx(36 / 60)
    assert out["both_at_outpost_share"] == pytest.approx(36 / 60)
    assert out["spatial_division_score"] is None  # agent 1 never gathers
    assert out["idle_while_integrity_falling_share"] == 1.0
    assert out["integrity_falling_share"] == pytest.approx(11 / 60)  # ticks 50..60
    assert per_agent[0]["zone_switches"] == 2
    assert out["role_stability"] is None  # shorter than two 500-tick windows


def math_hypot(p):
    return (p[0] ** 2 + p[1] ** 2) ** 0.5


def test_wasted_return_counts_stay_without_deposit(tmp_path, geom):
    b = bm.read_bin(write_bin(tmp_path / "ep.bin", scenario_ticks(deposit=False)))
    out, _ = bm.movement_features_bin(b, geom)
    assert out["wasted_returns"] == 1
    assert out["wasted_return_share"] == 1.0


def test_safety_features(scenario_bin):
    out, per_agent = bm.safety_features_bin(scenario_bin)
    assert out["integrity_floor"] == pytest.approx(78.0)
    assert out["ticks_below_50"] == 0
    assert out["integrity_dips"] == 1
    assert out["energy_min"] == pytest.approx(40.0)
    assert per_agent[1]["energy_min"] == 90.0
    assert out["exhausted_ticks"] == 0
    assert out["staleness_p95"] >= out["staleness_mean"]


def test_cadence_features_from_onsets(scenario_bin):
    out, per_agent = bm.cadence_features_bin(scenario_bin)
    assert per_agent[0]["onsets"] == 5  # move, gather, move, process, deposit
    assert per_agent[1]["onsets"] == 0
    assert out["agent_balance"] == 0.0
    assert out["realized_gap_mean"] == pytest.approx((36 - 6) / 4)
    assert out["dispatch_alternation_rate"] == 0.0


def test_opted_in_storage_counts_in_cadence_without_changing_legacy_definition():
    rows = [dict(record_type='step', agent_id=i // 2, action_name=name,
                 tick_before=1 + 4*i, tick_after=2 + 4*i, dispatched=True,
                 action_valid=i != 3)
            for i, name in enumerate(('gather', 'store_raw', 'take_raw', 'take_raw'))]
    rows.append(dict(record_type='step', agent_id=999, action_name='store_raw',
                     tick_before=17, tick_after=17, dispatched=False, action_valid=False))
    legacy, _ = bm.dispatch_features_trace(rows, None)
    assert legacy['dispatch_rows'] == 1
    assert legacy['realized_gap_median'] is None
    enabled, per_agent = bm.dispatch_features_trace(rows, None, header={'economy_tools': True})
    assert enabled['dispatch_rows'] == 4  # Includes the real simulator rejection.
    assert enabled['realized_gap_median'] == 4
    assert per_agent[0]['dispatches'] == per_agent[1]['dispatches'] == 2


def test_onsets_split_back_to_back_actions():
    row = np.array([0, 2, 2, 3, 3, 2, 0, 0, 1], dtype=np.int8)
    assert list(bm._onsets(row, (1, 2, 3))) == [1, 3, 5, 8]


def test_reactivity_flood_event_lag(tmp_path, geom):
    b = bm.read_bin(write_bin(tmp_path / "ep.bin", scenario_ticks(flood_at=40)))
    out, nested = bm.reactivity_features_bin(b, geom)
    assert out["n_flood_events"] == 1
    assert out["n_env_events"] == 1
    ev = nested["env_events"][0]
    assert ev["tick"] == 40 and ev["kind"] == "flood"
    assert ev["zones_before"] == [3]  # agent 0 gathered in zone 3 within the lookback
    assert ev["reassign_lag"] == 4  # agent 1 starts gathering in zone 1 at tick 44
    assert ev["deposit_lag"] is None
    assert out["env_reassign_lag_mean"] == 4


def test_js_divergence():
    assert bm._js_divergence({0: 5, 1: 5}, {0: 5, 1: 5}) == 0.0
    assert bm._js_divergence({0: 10}, {1: 10}) == pytest.approx(1.0)
    assert bm._js_divergence({}, {0: 1}) is None


def test_role_stability_windows(tmp_path, geom):
    ticks = []
    for tick in range(1, 1501):
        zone = ZONE3 if tick <= 1000 else ZONE1
        ticks.append({"tick": tick, "agents": [(0, "gather", zone[0], zone[1], 50.0, 0),
                                                (1, "gather", ZONE1[0], ZONE1[1], 50.0, 0)]})
    b = bm.read_bin(write_bin(tmp_path / "ep.bin", ticks))
    tracks = [bg.zone_track(geom, b["x"][i], b["y"][i]) for i in range(2)]
    assert bm.role_stability_bin(b, tracks) == pytest.approx(0.5)


def test_read_scripted_log(tmp_path):
    text = "\n".join([
        "GAME SUMMARY:",
        "OBS   tick=     2 agent=0 zone=0 pos=(-0,0) energy=100 corrupt=clean T=20 P=25 B=20",
        "OBS   tick=   502 agent=1 zone=3 pos=(17,6) energy=87 qlen=4 T=50 P=0 B=17",
        "step=    1 tick=     1 agent=0 move_to      critical=thermal(20%) energy=100 corrupt=clean       reward=+0.0000 total=+0.0000",
        "step=    3 tick=   162 agent=1 gather       critical=power(19%) energy=99 corrupt=clean       reward=+0.0500 total=+0.0500",
        "warn: something",
        "Realized gap mean/cv: 25.5 / 1.7 (missed-boundary redraws: 3)",
        'RESULT_JSON: {"outcome": "win", "survival_ticks": 18000, "total_energy_spent": 12.5, '
        '"gate": {"realized_mean_gap": 25.5, "realized_cv": 1.7, "nominal_interval_k": 8, "nominal_jitter_cv": 0.5}}',
    ])
    path = tmp_path / "ep.log"
    path.write_text(text)
    log = bm.read_scripted_log(path)
    assert log["result_json"]["survival_ticks"] == 18000
    assert log["realized_gap"] == (25.5, 1.7)
    assert [o["zone"] for o in log["obs_samples"]] == [0, 3]
    assert log["obs_samples"][1]["power"] == 0.0
    assert [s["action"] for s in log["step_lines"]] == ["move_to", "gather"]
    assert log["step_lines"][1]["lane"] == "power" and log["step_lines"][1]["pct"] == 19
    feats = bm.log_features(log)
    assert feats["total_energy_spent_log"] == 12.5
    assert feats["min_buffer_power_log"] == 0.0
    assert feats["offline_sample_share_power_log"] == 0.5
    assert feats["gate_nominal_interval_k_log"] == 8
    assert feats["step_lines_gather_log"] == 1
    assert bm.read_scripted_log(tmp_path / "missing.log") is None


# --------------------------------------------------------------------------- #
# Trace fixtures
# --------------------------------------------------------------------------- #
def obs(tick, aid, zone, inventory=None, kind="in_zone", detail=None, interrupted=None,
        can_gather=None):
    inv = inventory or []
    slots = [{"slot": i, "item": None, "quantity": 0, "quality": 0.0} for i in range(4)]
    for i, (item, qty) in enumerate(inv):
        slots[i] = {"slot": i, "item": item, "quantity": qty, "quality": 0.9}
    lao = {"result": "success", "detail": detail}
    if interrupted is not None:
        lao["interrupted_prior"] = interrupted
    return json.dumps({
        "tick": tick,
        "agent": {"id": aid, "zone": zone, "location": {"kind": kind, "zone_id": zone},
                  "inventory": slots, "last_action_outcome": lao},
        "available_actions": {"can_gather": can_gather or []},
        "world": [],
    })


def step(n, tb, ta, aid, name, *, result="started", valid=True, args=None, content=None,
         integrity=100.0, power_op=True, power_buf=25.0, adv=None, extra=None):
    row = {
        "record_type": "step", "step": n, "tick_before": tb, "tick_after": ta,
        "agent_id": aid, "action_name": name, "action_valid": valid, "action_result": result,
        "tool_args_json": json.dumps(args or {"agent_id": aid}),
        "tool_result_content": content, "dispatched": aid >= 0,
        "tokens_prompt": 1000, "tokens_completion": 10, "tokens_cached": 800,
        "reasoning_tokens": 5, "context_est_tokens": 5000, "inference_wall_ms": 100.0,
        "buffer_snapshot": {
            "integrity": integrity,
            "thermal": {"buffer": 20.0, "operational": True},
            "power": {"buffer": power_buf, "operational": power_op},
            "biofilter": {"buffer": 20.0, "operational": True},
        },
    }
    if adv is not None:
        row["latency_advanced_ticks"] = adv
    if extra:
        row.update(extra)
    return row


def trace_steps():
    node_gather = [{"node_id": 10, "resource_type": "CryoCrystal", "estimated_quantity": 80.0}]
    return [
        step(0, 5, 5, 0, "observe", result="ok", content=obs(5, 0, 0), adv=4),
        step(1, 5, 6, 0, "move_to", result="pending", args={"agent_id": 0, "target_zone": 3},
             content=obs(6, 0, 0, kind="on_route"), adv=1),
        step(2, 6, 7, 1, "observe", result="ok", content=obs(7, 1, 0), adv=1),
        step(3, 20, 21, 0, "gather", args={"agent_id": 0, "resource_node": 10},
             content=obs(21, 0, 3, can_gather=node_gather), adv=6),
        # dispatched again 1 tick after a 3-tick gather started: an interrupt
        step(4, 22, 23, 0, "gather", args={"agent_id": 0, "resource_node": 10},
             content=obs(23, 0, 3, [("CryoCrystal", 5)], can_gather=node_gather), adv=1),
        step(5, 30, 31, 0, "move_to", result="pending", args={"agent_id": 0, "target_zone": 0},
             content=obs(31, 0, 3, [("CryoCrystal", 5), ("CryoCrystal", 5)], kind="on_route"), adv=7),
        step(6, 40, 41, 1, "deposit", result="failed_precondition",
             args={"agent_id": 1, "target": 0, "slot": 0}, content=obs(41, 1, 0), adv=9),
        step(7, 45, 46, 0, "process", args={"agent_id": 0, "input_slot": 0, "station": 0},
             content=obs(46, 0, 0, [("CryoCrystal", 5), ("CryoCrystal", 5)]), power_op=False,
             power_buf=0.0, adv=4),
        step(8, 46, 46, -1, "compaction", result="compaction", valid=False, content=None),
        step(9, 50, 51, 0, "deposit", result="success", args={"agent_id": 0, "target": 0, "slot": 0},
             content=obs(51, 0, 0, [("CryoCrystal", 5)], detail="deposited 3 FuelRod"),
             power_buf=8.0, adv=4),
        step(10, 51, 51, 0, "wait_for", result="ok", content=obs(51, 0, 0), valid=False),
        step(11, 51, 60, 0, "advance_ticks", result="ok", content=obs(60, 0, 0), adv=0),
        step(12, 60, 60, 0, "observe", result="ok", content=obs(60, 0, 0, interrupted="gather")),
        step(13, 60, 61, 1, "gather", valid=False, result="invalid_json", content="bad", adv=1),
        step(14, 61, 60, -1, "terminal_state", result="terminal_win", valid=False,
             extra={"terminal": True}),
    ]


def test_dispatch_features_trace(geom):
    out, per_agent = bm.dispatch_features_trace(trace_steps(), geom)
    # dispatch rows: steps 1, 3, 4, 5, 6, 7, 9, 13 -> tick_before 5,20,22,30,40,45,50,60
    assert out["dispatch_rows"] == 8
    assert out["realized_gap_mean"] == pytest.approx((60 - 5) / 7)
    assert per_agent[0]["dispatches"] == 6
    assert per_agent[1]["dispatches"] == 2
    assert out["dispatch_alternation_rate"] == pytest.approx(3 / 7)
    assert out["latency_advanced_p50"] == 4.0
    assert out["realized_gap_median"] == 8.0  # gaps 15,2,8,10,5,5,10
    assert per_agent[0]["gap_median"] == 8.0  # agent 0 ticks 5,20,22,30,45,50 -> gaps 15,2,8,15,5
    assert out["share_advance_gt_gather_duration"] == pytest.approx(6 / 11)


def test_unlanded_tool_reply_does_not_change_command_gap(geom):
    steps=trace_steps();expected,scientists=bm.dispatch_features_trace(steps,geom)
    steps.append(dict(record_type="step",action_name="move_to",agent_id=0,
                      tick_before=1000,tick_after=1000,dispatched=False,action_result="finished"))
    actual,per_agent=bm.dispatch_features_trace(steps,geom)
    assert actual["dispatch_rows"] == expected["dispatch_rows"]
    assert actual["realized_gap_median"] == expected["realized_gap_median"]
    assert per_agent == scientists


def test_decision_quality_trace(geom):
    out = bm.decision_quality_trace(trace_steps(), geom)
    assert out["failed_precondition_count"] == 1
    assert out["invalid_count"] == 2  # wait_for flagged invalid + invalid gather
    # gather re-dispatched 1 tick into a 3-tick gather, deposit 4 ticks into a
    # 5-tick process, and one observation reporting interrupted_prior
    assert out["interrupt_count"] == 3
    assert out["zero_advance_observe_share"] == pytest.approx(2 / 3)
    assert out["max_observe_run"] == 1  # observes are never consecutive decision turns here
    # observe turns advanced (4 + 0) + (1 + 1) + 0 ticks (latency advance plus bracket)
    total = sum(bm._turn_ticks(x) for x in trace_steps() if bm._is_decision_turn(x))
    assert total == 56
    assert out["observe_ticks_share"] == pytest.approx(6 / 56)
    unpaused = bm.decision_quality_trace(trace_steps(), geom, paused=False)
    assert unpaused["zero_advance_observe_share"] is None
    assert unpaused["observe_ticks_share"] == out["observe_ticks_share"]
    assert out["truncated_count"] == 0


def test_carrying_features_trace(geom):
    out = bm.carrying_features_trace(trace_steps(), geom)
    assert out["slots_used_max"] == 2
    assert out["process_batch_size_mean"] == 5.0
    assert out["deposit_items_mean"] == 3.0
    # agent 0 returns to the outpost at step 7 carrying 10 items
    assert out["returns_observed"] == 1
    assert out["items_on_return_mean"] == 10.0


def test_lane_switch_and_safety_trace(geom):
    ls, per_agent = bm.lane_switch_features_trace(trace_steps())
    assert per_agent[0]["gather_lanes"] == {"power": 2}
    assert ls["lane_switch_rate"] == 0.0
    sf = bm.safety_features_trace(trace_steps(), geom)
    assert sf["offline_events"] == 1
    assert sf["offline_response_lag_mean"] == 51 - 46
    assert sf["runway_at_deposit_mean"] == pytest.approx(8.0 / geom.lanes["power"]["drain_rate"])


def test_compaction_and_clock_features():
    steps = trace_steps()
    cf = bm.compaction_features_trace(steps)
    assert cf["compaction_count"] == 1
    assert cf["first_compaction_tick"] == 46
    assert cf["before_compaction_deposits"] == 0
    assert cf["after_compaction_deposits"] == 1
    assert cf["before_compaction_error_rate"] == pytest.approx(1 / 8)
    ck = bm.clock_features_trace(steps)
    assert ck["wait_for_count"] == 1
    assert ck["advance_ticks_count"] == 1
    assert ck["clock_ticks_passed"] == 9
    assert bm.compaction_features_trace([s for s in steps if s["action_name"] != "compaction"])["before_compaction_deposits"] is None


def test_trace_features_end_to_end(geom):
    flat, nested = bm.trace_features({"api_model": "m", "endpoint": "e"}, trace_steps(), geom)
    assert flat["decision_turns_trace"] == 13
    assert flat["deposits_trace_total_trace"] == 1
    assert flat["reached_terminal_trace"] is True
    assert flat["gather_power_trace"] == 2
    assert flat["api_model_trace"] == "m"
    assert flat["cached_fraction_trace"] == pytest.approx(0.8)
    assert 0 in nested["per_agent"]


# --------------------------------------------------------------------------- #
# Corpus discovery, extraction, aggregation
# --------------------------------------------------------------------------- #
def make_corpus(tmp_path: Path) -> Path:
    corpus = tmp_path / "corpus"
    batch = corpus / "misc" / "seed-x" / "seed_x"
    cond = "terra_LATSTRESS_injected"
    rows = [
        {"batch_id": "seed-x", "condition_id": cond, "seed": 201, "attempt": 1, "controller": "terra",
         "stratum": "llm", "config": "latstress_1x", "level": "LATSTRESS", "cadence_arm": "injected",
         "latency_replay_rate": 4.0, "reasoning_effort": "low", "outcome": "win",
         "survival_fraction": 1.0, "survival_ticks": 60, "realized_mean_gap": 9.0, "cost_usd": 1.0,
         "deposits_total": 1, "decision_turns": 13, "latency_p50_ms": 100.0, "tokens_prompt": 13000,
         "tokens_cached": 10000, "served_model": None, "infra_excluded": False},
        {"batch_id": "seed-x", "condition_id": cond, "seed": 201, "attempt": 2, "controller": "terra",
         "stratum": "llm", "config": "latstress_1x", "level": "LATSTRESS", "cadence_arm": "injected",
         "latency_replay_rate": 4.0, "reasoning_effort": "low", "outcome": "win",
         "survival_fraction": 1.0, "survival_ticks": 60, "realized_mean_gap": 9.0, "cost_usd": 1.0,
         "served_model": None, "infra_excluded": False},
        {"batch_id": "seed-x", "condition_id": "heuristic_LATSTRESS_k8", "seed": 1, "attempt": 1,
         "controller": "heuristic", "stratum": "scripted", "config": "latstress_1x", "level": "LATSTRESS",
         "cadence_arm": "k8", "cadence_nominal": {"interval_k": 8}, "outcome": "win",
         "survival_fraction": 1.0, "survival_ticks": 60, "realized_mean_gap": 12.0, "cost_usd": 0.0,
         "infra_excluded": False},
        {"batch_id": "seed-x", "condition_id": "heuristic_LATSTRESS_k8", "seed": 7, "attempt": 1,
         "controller": "heuristic", "stratum": "scripted", "config": "latstress_1x", "level": "LATSTRESS",
         "cadence_arm": "k8", "cadence_nominal": {"interval_k": 8}, "outcome": "win",
         "survival_fraction": 1.0, "survival_ticks": 60, "realized_mean_gap": 12.0, "cost_usd": 0.0,
         "infra_excluded": False},
    ]
    batch.mkdir(parents=True)
    with (batch / "summary.jsonl").open("w") as fh:
        for row in rows:
            fh.write(json.dumps(row) + "\n")
    (batch / "manifest.json").write_text(json.dumps({"controllers": {"llm": {"terra": "openai.gpt-5.6-terra"}}}))
    slug = f"{cond}_s201_a2"
    write_bin(batch / cond / "metrics" / f"{slug}.bin", scenario_ticks())
    (batch / cond / "traces").mkdir(parents=True)
    with (batch / cond / "traces" / f"{slug}.jsonl").open("w") as fh:
        fh.write(json.dumps({"record_type": "episode_header", "config": "latstress_1x", "api_model": "x"}) + "\n")
        for s in trace_steps():
            fh.write(json.dumps(s) + "\n")
    for seed in (1, 7):
        hslug = f"heuristic_LATSTRESS_k8_s{seed}_a1"
        write_bin(batch / "heuristic_LATSTRESS_k8" / "metrics" / f"{hslug}.bin", scenario_ticks())
        (batch / "heuristic_LATSTRESS_k8" / "logs").mkdir(parents=True, exist_ok=True)
        (batch / "heuristic_LATSTRESS_k8" / "logs" / f"{hslug}.log").write_text(
            "OBS   tick=     2 agent=0 zone=0 pos=(0,0) energy=100 corrupt=clean T=20 P=25 B=20\n"
            "Realized gap mean/cv: 12.0 / 0.0 (missed-boundary redraws: 0)\n"
            'RESULT_JSON: {"outcome": "win", "survival_ticks": 60, "total_energy_spent": 3.0, '
            '"gate": {"realized_mean_gap": 12.0, "realized_cv": 0.0, "nominal_interval_k": 8, "nominal_jitter_cv": 0.0}}\n'
        )
    return corpus


def test_discover_episodes(tmp_path):
    corpus = make_corpus(tmp_path)
    refs = bm.discover_episodes(corpus)
    assert len(refs) == 4
    by_slug = {r.slug: r for r in refs}
    assert by_slug["terra_LATSTRESS_injected_s201_a1"].is_latest is False
    assert by_slug["terra_LATSTRESS_injected_s201_a1"].bin_path is None
    latest = by_slug["terra_LATSTRESS_injected_s201_a2"]
    assert latest.is_latest and latest.bin_path and latest.trace_path and latest.log_path is None
    assert latest.manifest_model == "openai.gpt-5.6-terra"
    assert latest.phase == "misc" and latest.batch_rel == "misc/seed-x/seed_x"
    assert bm.discover_episodes(corpus, ["corrected/*"]) == []
    assert len(bm.discover_episodes(corpus, ["misc/seed-*"])) == 4


def test_run_extract_aggregate_matched_verify(tmp_path):
    corpus = make_corpus(tmp_path)
    out = tmp_path / "features"
    info = bm.run_extract(corpus, out, tmp_path / "cache", jobs=1)
    assert info["episodes_discovered"] == 4
    assert info["episodes_extracted"] == 3
    assert info["episodes_skipped"] == 1
    rows = bm.load_feature_rows(out / "episode_features.csv")
    assert len(rows) == 3
    llm = [r for r in rows if r["slug"] == "terra_LATSTRESS_injected_s201_a2"][0]
    assert llm["model"] == "openai.gpt-5.6-terra"
    assert llm["deposits_total_bin"] == "1"
    assert llm["decision_turns_trace"] == "13"
    assert float(llm["dose_ratio"]) == pytest.approx(9.0 / 8.8)
    assert llm["has_log"] == "False"
    heur = [r for r in rows if r["controller_summary"] == "heuristic"][0]
    assert heur["model"] == "heuristic"
    assert heur["total_energy_spent_log"] == "3.0"
    assert float(heur["dose_ratio"]) == pytest.approx(12.0 / 8.8)
    log_text = (out / "extract_log.md").read_text()
    assert "no bin, trace, or log file present" in log_text
    nested = bm.load_nested(out / "episode_features.jsonl")
    assert len(nested) == 3
    assert nested[0]["verify"]["bin_last_tick"] == 60
    assert "0" in nested[0]["per_agent"]

    cells = bm.aggregate_cells(rows, repeats=200)
    keys = {(c["controller"], c["metric"]) for c in cells}
    assert ("terra", "deposits_total_bin") in keys
    assert ("heuristic", "survival_fraction_summary") in keys
    heur_cell = [c for c in cells if c["controller"] == "heuristic" and c["metric"] == "deposits_total_bin"][0]
    assert heur_cell["n"] == 2 and heur_cell["mean"] == 1.0
    assert heur_cell["realized_gap"] == 8.0 and heur_cell["gap_axis"] == "interval_k_cv0"  # cv=0: imposed K
    llm_cell = [c for c in cells if c["controller"] == "terra" and c["metric"] == "deposits_total_bin"][0]
    assert llm_cell["gap_axis"] == "median_trace" and llm_cell["realized_gap"] == 8.0
    assert llm["keeper_cell"] == ""  # no index next to the tmp corpus: unknown, not False
    assert heur_cell["ci_lo"] is None  # zero variance: no interval
    bm.write_csv(out / "cell_features.csv", cells)

    matched = bm.matched_cadence(cells, metrics=("deposits_total_bin",))
    assert len(matched) == 1  # heuristic only; no heuristic_cw or dp_replay cells
    assert matched[0]["reference_controller"] == "heuristic"
    assert matched[0]["reference_interp"] == 1.0
    assert matched[0]["reference_source"] == "same_era"
    assert matched[0]["llm_gap_axis"] == "median_trace"
    assert matched[0]["reference_gap_axis"] == "interval_k_cv0"
    assert matched[0]["llm_cell_scope"] == "all"
    assert matched[0]["delta_llm_minus_reference"] == 0.0
    keeper_cells = bm.aggregate_cells(rows, repeats=100, scope="keeper")
    assert keeper_cells == []

    report = bm.verification_report(nested)
    assert "Scripted survival ticks" in report
    assert "mismatches: 0" in report
    assert "Bin goods cumsum == summary deposits_total" in report
    assert "| misc/seed-x/seed_x | latstress_1x | heuristic | 8 | 2 | 1 | 1 |" in report


def test_analysis_rows_filters():
    rows = [
        {"is_latest": "True", "seed_summary": "0", "infra_excluded_summary": "False", "outcome_summary": "win"},
        {"is_latest": "False", "seed_summary": "1", "infra_excluded_summary": "False", "outcome_summary": "win"},
        {"is_latest": "True", "seed_summary": "2", "infra_excluded_summary": "True", "outcome_summary": "win"},
        {"is_latest": "True", "seed_summary": "3", "infra_excluded_summary": "False", "outcome_summary": "provider_failure"},
        {"is_latest": "True", "seed_summary": "4", "infra_excluded_summary": "False", "outcome_summary": "loss"},
    ]
    kept = bm.analysis_rows(rows)
    assert [r["seed_summary"] for r in kept] == ["4"]


def test_heuristic_metric_curve_and_interp():
    cells = [
        {"controller": "heuristic", "level": "L1", "metric": "m", "era": "misc", "n": 3, "realized_gap": 10.0, "median": 1.0},
        {"controller": "heuristic", "level": "L1", "metric": "m", "era": "misc", "n": 3, "realized_gap": 30.0, "median": 0.0},
        {"controller": "heuristic", "level": "L0", "metric": "m", "era": "misc", "n": 3, "realized_gap": 20.0, "median": 5.0},
        {"controller": "dp_replay", "level": "L1", "metric": "m", "era": "misc", "n": 3, "realized_gap": 20.0, "median": 9.0},
    ]
    curve = bm.heuristic_metric_curve(cells, "L1", "m", era="misc")
    assert curve == [(10.0, 1.0), (30.0, 0.0)]
    lo, hi, value = bm.interp_median_s(curve, 20.0)
    assert value == pytest.approx(0.5)


def test_derived_features_dose_ratio_from_interval_k():
    flat = {"level_summary": "L0", "interval_k_summary": 1, "deposits_total_bin": 4,
            "realized_dispatch_count_summary": 8, "cost_usd_summary": 0.0, "survival_ticks_summary": 100}
    out = bm.derived_features(flat)
    assert out["dose_ratio"] == pytest.approx(1 / 55.7)
    assert out["deposits_per_dispatch"] == 0.5
    assert out["cost_per_deposit"] == 0.0


def test_truncate_bin_drops_records_past_terminal(scenario_bin):
    cut = bm.truncate_bin(scenario_bin, 40)
    assert cut["tick"].shape == (40,)
    assert cut["action"].shape == (2, 40)
    assert list(cut["agent_ids"]) == [0, 1]
    assert bm.truncate_bin(scenario_bin, 60) is scenario_bin
    assert bm.truncate_bin(scenario_bin, None) is scenario_bin


def test_corpus_inventory_reports_legacy_orphans_duplicates(tmp_path):
    corpus = make_corpus(tmp_path)
    batch = corpus / "misc" / "seed-x" / "seed_x"
    with (batch / "summary.jsonl").open("a") as fh:
        fh.write(json.dumps({"agent": "heuristic", "seed": 3}) + "\n")  # legacy row
    write_bin(batch / "heuristic_LATSTRESS_k8" / "metrics" / "heuristic_LATSTRESS_k8_s9_a1.bin", scenario_ticks())
    twin = corpus / "misc" / "seed-x-copy"
    twin.mkdir()
    (twin / "summary.jsonl").write_text((batch / "summary.jsonl").read_text())
    inv = bm.corpus_inventory(corpus)
    assert inv["legacy_rows"] == {"misc/seed-x/seed_x": 1, "misc/seed-x-copy": 1}
    assert inv["orphans"] == [("misc/seed-x/seed_x", "heuristic_LATSTRESS_k8_s9_a1.bin")]
    (pair, count), = inv["duplicates"].items()
    assert set(pair.split(" | ")) == {"misc/seed-x-copy", "misc/seed-x/seed_x"} and count == 4
    log = bm.render_extract_log([], [], [], inv)
    assert "orphans" in log and "legacy schema" in log and "seed-x-copy" in log


def test_supply_demand_trace_and_bin(geom, scenario_bin):
    out = bm.supply_demand_features_trace(trace_steps(), geom, scenario_bin, survival_ticks=60)
    drain = geom.lanes["power"]["drain_rate"]
    assert out["demand_source"] == "bin"
    assert out["supply_units_power"] == 3
    assert out["supply_units_thermal"] == 0
    assert out["supply_demand_power"] == pytest.approx(3 / (drain * 60))
    assert out["supply_demand_power_h1"] == 0.0  # the deposit lands at tick 51 > 30
    assert out["supply_demand_min"] == 0.0
    no_bin = bm.supply_demand_features_trace(trace_steps(), geom, None, survival_ticks=60)
    assert no_bin["demand_source"] == "geometry_no_thaw"
    assert no_bin["supply_demand_power"] == pytest.approx(out["supply_demand_power"])
    sd = bm.supply_demand_features_bin(scenario_bin, geom)
    total = sum(geom.lanes[l]["drain_rate"] for l in bm.LANES) * 60
    assert sd["deposit_count_per_demand_unit_approx"] == pytest.approx(1 / total)
    assert sd["deposit_count_per_demand_unit_h1_approx"] == 0.0


def test_lane_demand_uses_thaw_multiplier(tmp_path, geom):
    ticks = scenario_ticks(n=10)
    for t in ticks:
        t["thaw"] = 1.0
    b = bm.read_bin(write_bin(tmp_path / "ep.bin", ticks))
    demand = bm.lane_demand_bin(b, geom)
    assert demand["power"] == pytest.approx(geom.lanes["power"]["drain_rate"] * 10 * 1.5)


def test_bank_features_trace(geom):
    steps = trace_steps()
    out = bm.bank_features_trace(steps, geom)
    # the one successful deposit lands with power at 8/30: not a bank-to-max
    assert out["bank_to_max_count"] == 0 and out["bank_to_max_share"] == 0.0
    # departures: step 1 (zone 0, buffers 20/25/20) only; step 5 leaves zone 3
    assert out["departures"] == 1
    expected = min(20.0 / geom.lanes["thermal"]["drain_rate"], 25.0 / geom.lanes["power"]["drain_rate"],
                   20.0 / geom.lanes["biofilter"]["drain_rate"])
    assert out["runway_at_departure_mean"] == pytest.approx(expected)
    assert out["runway_at_departure_min"] == pytest.approx(expected)
    banked = [dict(x) for x in steps]
    banked[9]["buffer_snapshot"] = {"integrity": 100.0,
                                    "thermal": {"buffer": 5.0, "buffer_max": 30.0, "operational": True},
                                    "power": {"buffer": 29.0, "buffer_max": 30.0, "operational": True},
                                    "biofilter": {"buffer": 20.0, "buffer_max": 30.0, "operational": True}}
    assert bm.bank_features_trace(banked, geom)["bank_to_max_count"] == 1


def test_token_features_uncached():
    out = bm.token_features_trace(trace_steps())
    assert out["tokens_prompt_per_decision"] == 1000.0
    assert out["tokens_prompt_uncached_per_decision"] == 200.0


def test_no_deposit_share_or_log_messages_columns(scenario_bin):
    out, _ = bm.time_use_features_bin(scenario_bin)
    assert "agent0_share_deposit" not in out
    assert "agent0_share_gather" in out
    feats = bm.log_features({"result_json": {"total_messages_sent": 0}, "obs_samples": [], "step_lines": []})
    assert "total_messages_sent_log" not in feats


def test_cell_gap_axes():
    assert bm.cell_gap([{"realized_gap_median_trace": "9"}, {"realized_gap_median_trace": "11"}]) == (10.0, "median_trace")
    assert bm.cell_gap([{"interval_k_summary": "8", "gate_nominal_jitter_cv_log": "0.0"}]) == (8.0, "interval_k_cv0")
    assert bm.cell_gap([{"interval_k_summary": "8", "gate_nominal_jitter_cv_log": "0.5",
                         "realized_mean_gap_summary": "25.6"}]) == (25.6, "mean_summary")
    assert bm.cell_gap([{"interval_k_summary": "8"}]) == (8.0, "interval_k")
    assert bm.cell_gap([{}]) == (None, None)


def test_index_join_marks_keeper_cells(tmp_path):
    corpus = make_corpus(tmp_path)
    index_dir = tmp_path / "index"
    index_dir.mkdir()
    (index_dir / "episodes.csv").write_text(
        "batch_dir,condition_id,seed,attempt,keeper_cell,keeper_cell_key,read_set\n"
        "misc/seed-x/seed_x,terra_LATSTRESS_injected,201,2,True,terra_LATSTRESS_injected|low,True\n"
        "misc/seed-x/seed_x,heuristic_LATSTRESS_k8,1,1,False,,False\n"
    )
    index = bm.load_index(bm.default_index_path(corpus))
    assert len(index) == 2
    refs = {r.slug: r for r in bm.discover_episodes(corpus, index=index)}
    assert refs["terra_LATSTRESS_injected_s201_a2"].keeper_cell is True
    assert refs["terra_LATSTRESS_injected_s201_a2"].keeper_cell_key == "terra_LATSTRESS_injected|low"
    assert refs["heuristic_LATSTRESS_k8_s1_a1"].keeper_cell is False
    assert refs["heuristic_LATSTRESS_k8_s7_a1"].keeper_cell is False  # not in the index
    info = bm.run_extract(corpus, tmp_path / "features", tmp_path / "cache")
    assert info["keeper_extracted"] == 1
    rows = bm.load_feature_rows(tmp_path / "features" / "episode_features.csv")
    keeper = bm.aggregate_cells(rows, repeats=100, scope="keeper")
    assert {c["controller"] for c in keeper} == {"terra"}
    assert all(c["cell_scope"] == "keeper" for c in keeper)
    matched = bm.matched_cadence(keeper + bm.aggregate_cells(rows, repeats=100), metrics=("deposits_total_bin",))
    assert len(matched) == 1 and matched[0]["llm_cell_scope"] == "keeper"


def test_bin_content_hash_ignores_timing(tmp_path):
    a = bm.read_bin(write_bin(tmp_path / "a.bin", scenario_ticks()))
    ticks = scenario_ticks()
    for t in ticks:
        t["agents"] = [(aid, act, x, y, e, stale + 5) for aid, act, x, y, e, stale in t["agents"]]
    b = bm.read_bin(write_bin(tmp_path / "b.bin", ticks))
    assert bm.bin_content_hash(a) == bm.bin_content_hash(b)
    assert bm.bin_content_hash(a) != bm.bin_content_hash(bm.read_bin(write_bin(tmp_path / "c.bin", scenario_ticks(deposit=False))))
    assert bm.bin_content_hash(None) is None


def test_deposit_events_fall_back_to_buffer_delta(geom):
    steps = [dict(x) for x in trace_steps()]
    dep = steps[9]
    dep["tool_result_content"] = None  # older trace format: no observation JSON
    prev = steps[8]
    prev["buffer_snapshot"] = dict(prev["buffer_snapshot"], power={"buffer": 5.0, "operational": True})
    dep["tick_after"] = prev["tick_after"] + 10
    events = bm.deposit_events(steps, geom)
    lane, units, source = events[9]
    assert lane == "power" and source == "buffer_delta"
    assert units == pytest.approx(3.0 + 10 * geom.lanes["power"]["drain_rate"])
    out = bm.supply_demand_features_trace(steps, geom, None, survival_ticks=60)
    assert out["supply_units_source"] == "buffer_delta"
    assert out["deposit_units_unattributed"] == 0
    assert bm.deposit_events(trace_steps(), geom)[9] == ("power", 3.0, "detail")


def test_trip_features_targeting_and_feasibility(geom):
    out = bm.trip_features_trace(trace_steps(), geom)
    # one departure from zone 0 (step 1, target 3) whose trip deposits FuelRod (power);
    # power has the least runway at departure (25 / 0.03936 < 20 / 0.024 < 20 / 0.01104)
    assert out["departures_with_deposit"] == 1
    assert out["critical_lane_targeting_share"] == 1.0
    expected = 2 * bg.path_length(geom, 0, 3) / 9.0 + 4 * 3 + 4 * 5
    assert out["trip_runway_feasibility_ratio_mean"] == pytest.approx(expected / (25.0 / geom.lanes["power"]["drain_rate"]))
    assert out["trip_runway_feasibility_ratio_gt1_share"] == 0.0
    steps = [dict(x) for x in trace_steps()]
    steps[1]["buffer_snapshot"] = dict(steps[1]["buffer_snapshot"], thermal={"buffer": 0.5, "operational": True})
    assert bm.trip_features_trace(steps, geom)["critical_lane_targeting_share"] == 0.0  # thermal now binding, power served
    deps = bm.departure_events(trace_steps(), geom)
    assert len(deps) == 1 and deps[0]["target_zone"] == 3 and deps[0]["critical_lane"] == "power"


def test_digest_features(tmp_path):
    digest = {"steps": [
        {"step": 0, "action": "observe", "agent": 0, "control": False, "result": "ok", "valid": True, "stale": None},
        {"step": 1, "action": "gather", "agent": 0, "control": False, "result": "started", "valid": True,
         "stale": {"kind": "arrival_bet", "age": 20, "inflight": "move"}},
        {"step": 2, "action": "process", "agent": 1, "control": False, "result": "failed_precondition", "valid": False,
         "stale": {"kind": "ended", "age": 40, "inflight": "gather"}},
        {"step": 3, "action": "deposit", "agent": 1, "control": False, "result": "success", "valid": True, "stale": None},
        {"step": 4, "action": "move_to", "agent": 0, "control": False, "result": "pending", "valid": True,
         "stale": {"kind": "ended", "age": None, "inflight": "gather"}},
        {"step": 5, "action": "get_rules", "agent": -1, "control": True, "result": "ok", "valid": True, "stale": None},
        {"step": 6, "action": "move_to", "agent": -1, "control": True, "result": "extra_tool_call", "valid": False, "stale": None},
    ]}
    path = tmp_path / "x.digest.json"
    path.write_text(json.dumps(digest))
    out = bm.digest_features(path)
    assert out["digest_dispatches"] == 4 and out["stale_dispatches"] == 3
    assert out["stale_dispatch_share"] == 0.75
    assert out["stale_arrival_bet_share"] == 0.25 and out["stale_ended_share"] == 0.5
    assert out["stale_failure_conversion"] == pytest.approx(1 / 3)
    assert out["stale_basis_age_p50"] == 30.0 and out["stale_basis_age_p95"] == pytest.approx(39.0)
    assert bm.digest_features(tmp_path / "missing.json") == {}
    assert bm.digest_features(None) == {}


def test_lane_runway_track_and_critical_idle(scenario_bin, geom):
    # snapshots: tick 5 power 25, tick 46 power 0 (offline), tick 51 power 8
    steps = [
        step(0, 5, 5, 0, "observe", result="ok"),
        step(1, 45, 46, 0, "process", power_buf=0.0, power_op=False),
        step(2, 50, 51, 0, "deposit", result="success", power_buf=8.0),
    ]
    runways = bm.lane_runway_track(steps, scenario_bin, geom)
    drain = geom.lanes["power"]["drain_rate"]
    assert np.isnan(runways["power"][0])  # before the first snapshot
    assert runways["power"][4] == pytest.approx(25.0 / drain)  # tick 5: the snapshot itself
    assert runways["power"][9] == pytest.approx((25.0 - 5 * drain) / drain)  # tick 10: five ticks of drain
    assert runways["power"][45] == 0.0  # tick 46
    assert runways["power"][50] == pytest.approx(8.0 / drain)  # tick 51
    assert runways["thermal"][59] == pytest.approx((20.0 - 9 * geom.lanes["thermal"]["drain_rate"]) / geom.lanes["thermal"]["drain_rate"])  # ticks 52..60
    out = bm.critical_idle_features(steps, scenario_bin, geom)
    # power runway is 0 on ticks 46..50 (five ticks) and 8 / drain = 203 ticks from 51, above
    # two service loops (2 x 29.1); both agents idle at the outpost on ticks 1-5 and 37-60
    assert out["lane_critical_share"] == pytest.approx(5 / 60)
    assert out["idle_while_lane_critical_share"] == pytest.approx(5 / 60)
    assert bm.critical_idle_features([], scenario_bin, geom)["lane_critical_share"] is None


def test_node_depletion_reassign_lag():
    world_full = [{"zone_id": 3, "resources": [{"node_id": 10, "type": "CryoCrystal", "quantity": 80.0}]},
                  {"zone_id": 4, "resources": [{"node_id": 11, "type": "CryoCrystal", "quantity": 120.0}]}]
    world_low = [{"zone_id": 3, "resources": [{"node_id": 10, "type": "CryoCrystal", "quantity": 3.0}]},
                 {"zone_id": 4, "resources": [{"node_id": 11, "type": "CryoCrystal", "quantity": 120.0}]}]

    def ob(tick, world):
        o = json.loads(obs(tick, 0, 3, can_gather=[{"node_id": 10, "resource_type": "CryoCrystal"}]))
        o["world"] = world
        return json.dumps(o)

    steps = [
        step(0, 10, 11, 0, "gather", args={"agent_id": 0, "resource_node": 10}, content=ob(11, world_full)),
        step(1, 30, 30, 0, "observe", result="ok", content=ob(30, world_low)),
        step(2, 35, 35, 0, "observe", result="ok", content=ob(35, world_low)),  # same event, not re-armed
        step(3, 45, 46, 1, "gather", args={"agent_id": 1, "resource_node": 11}, content=ob(46, world_low)),
    ]
    out = bm.node_depletion_features_trace(steps)
    assert out["node_depletion_events"] == 1
    assert out["node_depletion_reassign_lag_mean"] == 15
    assert out["node_depletion_unresolved"] == 0
    unresolved = bm.node_depletion_features_trace(steps[:3])
    assert unresolved["node_depletion_events"] == 1 and unresolved["node_depletion_reassign_lag_mean"] is None
    assert unresolved["node_depletion_unresolved"] == 1
    assert bm.node_depletion_features_trace(trace_steps())["node_depletion_events"] == 0


def test_runner_up_features(scenario_bin, geom):
    tp = bm.throughput_features_bin(scenario_bin)
    assert tp["coast_tail_ticks"] == 60 - 16  # last gather onset at tick 16
    assert tp["deposit_rate_slope"] is None  # a single window
    ticks = []
    for tick in range(1, 1801):
        ticks.append({"tick": tick, "goods": 1 if tick % 100 == 0 and tick > 600 else 0,
                      "agents": [(0, "noop", 0.0, 0.0, 50.0, 0)]})
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        b = bm.read_bin(write_bin(Path(d) / "w.bin", ticks))
    slope = bm.throughput_features_bin(b)["deposit_rate_slope"]
    assert slope == pytest.approx(3.0)  # windows deliver 0, 6, 6 -> OLS slope 3
    assert bm.throughput_features_bin(b)["coast_tail_ticks"] is None
    sd = bm.supply_demand_features_trace(trace_steps(), geom, scenario_bin, survival_ticks=60)
    assert sd["lanes_never_served_count"] == 2
    comp = bm.compaction_features_trace(trace_steps())
    assert comp["summary_unavailable_rate"] == 0.0
    steps = [dict(x) for x in trace_steps()]
    steps[8]["summary_failed"] = True
    assert bm.compaction_features_trace(steps)["summary_unavailable_rate"] == 1.0
    steps[8]["summary_failed"] = None
    steps[8]["summary_text"] = "Summary unavailable."
    assert bm.compaction_features_trace(steps)["summary_unavailable_rate"] == 1.0


def test_extract_picks_up_digest_sidecar(tmp_path):
    corpus = make_corpus(tmp_path)
    ddir = tmp_path / "digests" / "seed-x" / "terra_LATSTRESS_injected"
    ddir.mkdir(parents=True)
    (ddir / "terra_LATSTRESS_injected_s201_a2.digest.json").write_text(json.dumps({"steps": [
        {"step": 1, "action": "gather", "agent": 0, "control": False, "result": "started", "valid": True,
         "stale": {"kind": "arrival_bet", "age": 7}},
        {"step": 2, "action": "deposit", "agent": 0, "control": False, "result": "success", "valid": True, "stale": None},
    ]}))
    refs = {r.slug: r for r in bm.discover_episodes(corpus)}
    assert refs["terra_LATSTRESS_injected_s201_a2"].digest_path is not None
    assert refs["heuristic_LATSTRESS_k8_s1_a1"].digest_path is None
    info = bm.run_extract(corpus, tmp_path / "features", tmp_path / "cache")
    assert info["with_digest"] == 1
    rows = {r["slug"]: r for r in bm.load_feature_rows(tmp_path / "features" / "episode_features.csv")}
    llm = rows["terra_LATSTRESS_injected_s201_a2"]
    assert llm["stale_dispatch_share_digest"] == "0.5" and llm["has_digest"] == "True"
    assert rows["heuristic_LATSTRESS_k8_s1_a1"]["stale_dispatch_share_digest"] == ""
    assert llm["idle_while_lane_critical_share_bin"] != ""
    assert rows["heuristic_LATSTRESS_k8_s1_a1"]["idle_while_lane_critical_share_bin"] == ""
