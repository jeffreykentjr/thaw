"""Tests for tools/experiments/behavioral_readouts.py (phase 3, R0)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from tools.experiments import behavioral_readouts as br


def _step(step, tick_before, tick_after, agent_id, action, *,
          integrity=100.0, power_op=True, power_buf=25.0,
          thermal_op=True, thermal_buf=20.0,
          biofilter_op=True, biofilter_buf=20.0,
          terminal=False, action_valid=True, resource_type=None):
    tool_args = {"agent_id": agent_id}
    if resource_type is not None:
        tool_args["resource_type"] = resource_type
    return {
        "step": step,
        "tick_before": tick_before,
        "tick_after": tick_after,
        "agent_id": agent_id,
        "action_name": action,
        "action_valid": action_valid,
        "action_result": "success" if action_valid else "invalid_json",
        "tool_args_json": json.dumps(tool_args),
        "terminal": terminal,
        "config": "level0_6x_fast",
        "model": "openai.gpt-5.6-terra",
        "buffer_snapshot": {
            "integrity": integrity,
            "thermal": {"buffer": thermal_buf, "operational": thermal_op},
            "power": {"buffer": power_buf, "operational": power_op},
            "biofilter": {"buffer": biofilter_buf, "operational": biofilter_op},
        },
    }


def test_decision_efficiency_and_counts():
    steps = [
        _step(0, 0, 1, 0, "observe"),
        _step(1, 1, 5, 0, "move_to"),
        _step(2, 5, 8, 1, "gather"),
        _step(3, 8, 9, 1, "observe"),
    ]
    r = br.episode_readout(steps)
    assert r["n_steps"] == 4
    assert r["n_dispatch"] == 2  # move_to + gather
    assert r["n_observe"] == 2
    assert r["decision_efficiency"] == pytest.approx(0.5)


def test_agent_balance_ignores_sentinel_agent_id():
    # Regression: a dispatch step with the -1 sentinel agent_id must NOT be
    # treated as a near-idle third agent (which crashed balance toward 0).
    steps = [
        _step(0, 0, 1, 0, "gather"),
        _step(1, 1, 2, 1, "gather"),
        _step(2, 2, 3, 0, "process"),
        _step(3, 3, 4, 1, "deposit"),
        _step(4, 4, 5, -1, "move_to"),  # sentinel, non-scientist dispatch
    ]
    r = br.episode_readout(steps)
    # Scientists 0 and 1 each did 2 productive dispatches -> perfectly balanced.
    assert r["agent_balance"] == pytest.approx(0.5)


def test_agent_balance_single_agent_is_zero():
    steps = [
        _step(0, 0, 1, 0, "gather"),
        _step(1, 1, 2, 0, "process"),
        _step(2, 2, 3, 0, "deposit"),
    ]
    r = br.episode_readout(steps)
    assert r["agent_balance"] == 0.0


def test_offline_ticks_and_integrity_floor():
    steps = [
        _step(0, 0, 10, 0, "move_to", integrity=100, power_op=True),
        # power offline from tick 10 to 30 (delta 20)
        _step(1, 10, 30, 1, "observe", integrity=80, power_op=False,
              power_buf=0.0),
        _step(2, 30, 40, 0, "deposit", integrity=90, power_op=True,
              power_buf=5.0),
    ]
    r = br.episode_readout(steps)
    assert r["offline_ticks"]["power"] == 20
    assert r["offline_ticks"]["thermal"] == 0
    assert r["integrity_floor"] == 80
    assert r["min_buffer"]["power"] == 0.0
    assert r["terminal_tick"] == 40


def test_empty_trace_returns_none():
    assert br.episode_readout([]) is None


def test_decision_efficiency_excludes_invalid_dispatch():
    steps = [
        _step(0, 0, 1, 0, "gather", resource_type="GeothermalOre"),
        _step(1, 1, 2, 0, "gather", action_valid=False),  # invalid -> not productive
        _step(2, 2, 3, 0, "observe"),
        _step(3, 3, 4, 1, "gather", resource_type="CryoCrystal"),
    ]
    r = br.episode_readout(steps)
    # 2 valid dispatches of 4 steps -> 0.5, the invalid gather does not count.
    assert r["n_dispatch"] == 2
    assert r["decision_efficiency"] == pytest.approx(0.5)


def test_division_of_labor_disjoint_lanes_scores_one():
    # Agent 0 only gathers thermal, agent 1 only power -> fully divided.
    steps = [
        _step(0, 0, 1, 0, "gather", resource_type="GeothermalOre"),
        _step(1, 1, 2, 0, "gather", resource_type="GeothermalOre"),
        _step(2, 2, 3, 1, "gather", resource_type="CryoCrystal"),
        _step(3, 3, 4, 1, "gather", resource_type="CryoCrystal", terminal=True),
    ]
    d = br.division_of_labor(steps)
    assert d["division_score"] == pytest.approx(1.0)
    assert d["per_agent_lane_share"]["0"]["thermal"] == pytest.approx(1.0)
    assert d["per_agent_lane_share"]["1"]["power"] == pytest.approx(1.0)


def test_division_of_labor_identical_lanes_scores_zero():
    # Both agents gather the same lane mix -> no division (both converge).
    steps = [
        _step(0, 0, 1, 0, "gather", resource_type="CryoCrystal"),
        _step(1, 1, 2, 1, "gather", resource_type="CryoCrystal"),
        _step(2, 2, 3, 0, "gather", resource_type="GeothermalOre"),
        _step(3, 3, 4, 1, "gather", resource_type="GeothermalOre",
              terminal=True),
    ]
    d = br.division_of_labor(steps)
    # each agent: 50% cryo, 50% geothermal -> overlap 1.0 -> division 0.0
    assert d["division_score"] == pytest.approx(0.0)


def test_division_of_labor_single_agent_is_none():
    steps = [
        _step(0, 0, 1, 0, "gather", resource_type="CryoCrystal"),
        _step(1, 1, 2, 0, "gather", resource_type="GeothermalOre",
              terminal=True),
    ]
    assert br.division_of_labor(steps)["division_score"] is None


def test_division_score_in_episode_and_aggregate():
    steps = [
        _step(0, 0, 1, 0, "gather", resource_type="GeothermalOre"),
        _step(1, 1, 2, 1, "gather", resource_type="CryoCrystal",
              terminal=True),
    ]
    r = br.episode_readout(steps)
    assert r["division_of_labor"]["division_score"] == pytest.approx(1.0)
    agg = br.aggregate([r])
    assert agg["division_score"] == pytest.approx(1.0)


def test_gather_rate_by_lane_normalized_per_ktick():
    steps = [
        _step(0, 0, 500, 0, "gather", resource_type="CryoCrystal"),
        _step(1, 500, 1000, 1, "gather", resource_type="CryoCrystal"),
        _step(2, 1000, 1000, 0, "gather", resource_type="GeothermalOre"),
        # invalid gather of cryo must not count toward the power rate
        _step(3, 1000, 1000, 1, "gather", resource_type="CryoCrystal",
              action_valid=True, terminal=True),
    ]
    steps[3]["action_result"] = "failed_precondition"  # not a success
    r = br.episode_readout(steps)
    # 2 successful cryo gathers over 1000 ticks -> 2.0 per 1000 ticks.
    assert r["gather_by_lane"]["power"] == 2
    assert r["gather_rate_per_ktick"]["power"] == pytest.approx(2.0)
    assert r["gather_by_lane"]["thermal"] == 1


def test_reached_terminal_filter():
    infra = [_step(0, 0, 0, 0, "observe")]  # no terminal, tick 0
    real = [_step(0, 0, 100, 0, "gather", resource_type="CryoCrystal",
                  terminal=True)]
    assert br.episode_reached_terminal(infra) is False
    assert br.episode_reached_terminal(real) is True


def test_condition_readouts_excludes_infra_episode(tmp_path):
    cond = tmp_path / "luna_L0_paused" / "traces"
    cond.mkdir(parents=True)
    # seed 1: a real terminal episode
    (cond / "luna_L0_paused_s1_a1.jsonl").write_text(
        "\n".join(json.dumps(s) for s in [
            _step(0, 0, 100, 0, "gather", resource_type="CryoCrystal"),
            _step(1, 100, 200, 1, "deposit", terminal=True),
        ]) + "\n"
    )
    # seed 2: an infra failure -- no terminal, tick 0 (like a provider_failure)
    (cond / "luna_L0_paused_s2_a2.jsonl").write_text(
        json.dumps(_step(0, 0, 0, 0, "observe")) + "\n"
    )
    readouts, excluded = br.condition_readouts(tmp_path, "luna_L0_paused")
    assert [r["seed"] for r in readouts] == [1]
    assert excluded == 1


def test_aggregate_medians():
    readouts = [
        {"decision_efficiency": 0.6, "agent_balance": 0.4,
         "offline_ticks": {"thermal": 0, "power": 100, "biofilter": 0},
         "min_buffer": {"thermal": 1.0, "power": 0.0, "biofilter": 2.0},
         "gather_rate_per_ktick": {"thermal": 4.0, "power": 6.0, "biofilter": 2.0},
         "division_of_labor": {"division_score": 0.3},
         "integrity_floor": 0, "terminal_tick": 1500},
        {"decision_efficiency": 0.8, "agent_balance": 0.5,
         "offline_ticks": {"thermal": 0, "power": 50, "biofilter": 0},
         "min_buffer": {"thermal": 1.0, "power": 3.0, "biofilter": 2.0},
         "gather_rate_per_ktick": {"thermal": 4.0, "power": 12.0, "biofilter": 2.0},
         "division_of_labor": {"division_score": 0.7},
         "integrity_floor": 40, "terminal_tick": 3000},
    ]
    agg = br.aggregate(readouts)
    assert agg["n"] == 2
    assert agg["decision_efficiency"] == pytest.approx(0.7)
    assert agg["offline_ticks"]["power"] == 75
    assert agg["gather_rate_per_ktick"]["power"] == pytest.approx(9.0)
    assert agg["division_score"] == pytest.approx(0.5)
    assert agg["integrity_floor"] == 20


def test_latest_attempt_dedup(tmp_path):
    cond = tmp_path / "terra_L0_paused" / "traces"
    cond.mkdir(parents=True)
    # seed 1 has attempts 1 and 2; the readout should use attempt 2.
    (cond / "terra_L0_paused_s1_a1.jsonl").write_text(
        json.dumps(_step(0, 0, 1, 0, "observe")) + "\n"
    )
    two = [
        _step(0, 0, 1, 0, "gather", resource_type="CryoCrystal"),
        _step(1, 1, 2, 1, "gather", resource_type="CryoCrystal",
              terminal=True),
    ]
    (cond / "terra_L0_paused_s1_a2.jsonl").write_text(
        "\n".join(json.dumps(s) for s in two) + "\n"
    )
    rs, excluded = br.condition_readouts(tmp_path, "terra_L0_paused")
    assert len(rs) == 1
    assert rs[0]["seed"] == 1
    assert rs[0]["n_dispatch"] == 2  # attempt 2 (two gathers), not attempt 1


def test_build_report_and_markdown(tmp_path):
    cond = tmp_path / "luna_L0_paused" / "traces"
    cond.mkdir(parents=True)
    (cond / "luna_L0_paused_s1_a1.jsonl").write_text(
        "\n".join(json.dumps(s) for s in [
            _step(0, 0, 1, 0, "gather", resource_type="CryoCrystal"),
            _step(1, 1, 2, 1, "observe", terminal=True),
        ]) + "\n"
    )
    report = br.build_report(tmp_path)
    assert "luna_L0_paused" in report["conditions"]
    assert report["conditions"]["luna_L0_paused"]["aggregate"]["n"] == 1
    assert report["conditions"]["luna_L0_paused"]["n_excluded_infra"] == 0
    md = br.render_markdown(report)
    assert "luna_L0_paused" in md
    assert "decision_eff" in md
    assert "power_gather_rate" in md


# ---------------------------------------------------------------------------
# Clock actions, decision turns, node resolution, deposits_by_tick
# ---------------------------------------------------------------------------

def _write_metrics_bin(path: Path, goods_per_tick: list[int], base_health=100.0):
    """Write a metrics .bin in the sim's layout: [u32 LE length][msgpack
    positional TickMetrics array], one record per tick starting at tick 1."""
    import struct

    import msgpack

    from tools import decode_metrics as dm

    with open(path, "wb") as fh:
        for i, goods in enumerate(goods_per_tick, start=1):
            rec = [None] * len(dm.TICK_METRICS_FIELDS)
            rec[dm.TICK_METRICS_FIELDS.index("tick")] = i
            rec[dm.TICK_METRICS_FIELDS.index("base_health")] = base_health
            rec[dm.TICK_METRICS_FIELDS.index("goods_delivered_this_tick")] = goods
            rec[dm.TICK_METRICS_FIELDS.index("per_agent")] = []
            rec[dm.TICK_METRICS_FIELDS.index("active_disasters")] = []
            payload = msgpack.packb(rec, use_bin_type=True)
            fh.write(struct.pack("<I", len(payload)))
            fh.write(payload)


def test_clock_actions_counted_separately_from_dispatch_and_observe():
    steps = [
        _step(0, 0, 1, 0, "observe"),
        _step(1, 1, 5, 0, "gather"),
        _step(2, 5, 30, 0, "wait_for"),
        _step(3, 30, 40, 1, "advance_ticks"),
        _step(4, 40, 41, 1, "deposit"),
    ]
    r = br.episode_readout(steps)
    assert r["n_clock"] == 2
    assert r["n_observe"] == 1
    assert r["n_dispatch"] == 2
    assert r["n_decision"] == 5
    # Clock turns stay in the decision denominator (they are model choices)
    # but are reported so the paused arm's time-passing is visible.
    assert r["decision_efficiency"] == pytest.approx(2 / 5)


def test_control_rows_and_header_excluded_from_decision_turns():
    header = {"record_type": "episode_header", "system_prompt": "x"}
    control = _step(2, 5, 5, -1, "provider_request", action_valid=False)
    control["record_type"] = "step"
    steps = [
        header,
        _step(0, 0, 1, 0, "observe"),
        _step(1, 1, 5, 0, "gather"),
        control,
    ]
    r = br.episode_readout(steps)
    assert r["n_steps"] == 3  # header dropped; control row still a step
    assert r["n_decision"] == 2
    assert r["decision_efficiency"] == pytest.approx(0.5)


def test_gather_by_node_id_resolves_through_observation_can_gather():
    obs = json.dumps({
        "tick": 1,
        "available_actions": {
            "can_gather": [
                {"node_id": 9, "resource_type": "GeothermalOre"},
                {"node_id": 3, "resource_type": "CryoCrystal"},
            ]
        },
    })
    s0 = _step(0, 0, 1, 0, "observe")
    s0["tool_result_content"] = obs
    s1 = _step(1, 1, 5, 0, "gather")
    s1["tool_args_json"] = json.dumps({"agent_id": 0, "resource_node": 9})
    s1["action_result"] = "started"
    s2 = _step(2, 5, 9, 1, "gather")
    s2["tool_args_json"] = json.dumps({"agent_id": 1, "resource_node": 3})
    s3 = _step(3, 9, 12, 1, "gather")  # unknown node: unattributed
    s3["tool_args_json"] = json.dumps({"agent_id": 1, "resource_node": 77})
    r = br.episode_readout([s0, s1, s2, s3])
    assert br.node_resource_map([s0]) == {9: "GeothermalOre", 3: "CryoCrystal"}
    assert r["gather_by_lane"] == {"thermal": 1, "power": 1, "biofilter": 0}
    assert r["n_gather_unattributed"] == 1
    assert r["division_of_labor"]["division_score"] == pytest.approx(1.0)


def test_deposits_by_tick_from_metrics_file(tmp_path):
    goods = [0] * 5000
    goods[100] = 1
    goods[1999] = 1   # tick 2000
    goods[2500] = 2
    goods[4999] = 1   # tick 5000
    bin_path = tmp_path / "ep.bin"
    _write_metrics_bin(bin_path, goods)
    steps = [_step(0, 0, 1, 0, "observe"), _step(1, 1, 5000, 0, "deposit", terminal=True)]
    r = br.episode_readout(steps, bin_path)
    d = r["deposits_by_tick"]
    assert d["2000"] == 2
    assert d["4000"] == 4
    assert d["8000"] == 5
    assert d["final"] == 5
    assert br.episode_readout(steps, tmp_path / "missing.bin")["deposits_by_tick"] is None


def test_condition_readouts_picks_up_metrics_file(tmp_path):
    cond = tmp_path / "terra_L1_paused"
    (cond / "traces").mkdir(parents=True)
    (cond / "metrics").mkdir()
    steps = [
        _step(0, 0, 1, 0, "observe"),
        _step(1, 1, 3000, 0, "deposit", terminal=True),
    ]
    (cond / "traces" / "terra_L1_paused_s1_a1.jsonl").write_text(
        "\n".join(json.dumps(s) for s in steps) + "\n"
    )
    goods = [0] * 3000
    goods[10] = 3
    _write_metrics_bin(cond / "metrics" / "terra_L1_paused_s1_a1.bin", goods)
    readouts, excluded = br.condition_readouts(tmp_path, "terra_L1_paused")
    assert excluded == 0
    assert readouts[0]["deposits_by_tick"]["final"] == 3
    agg = br.aggregate(readouts)
    assert agg["deposits_final"] == 3
    assert agg["n_clock"] == 0


def test_observe_and_clock_counts_exclude_control_rows():
    steps = [
        _step(0, 0, 10, 0, "observe"),
        _step(1, 10, 20, 0, "wait_for"),
        _step(2, 20, 30, 0, "gather"),
    ]
    # runner control rows reuse the tool's name with the sentinel agent id
    for i, name in ((3, "observe"), (4, "wait_for")):
        row = _step(i, 30, 30, -1, name)
        row["action_valid"] = False
        steps.append(row)
    steps[-1]["terminal"] = True
    r = br.episode_readout(steps)
    assert r["n_decision"] == 3
    assert r["n_observe"] == 1
    assert r["n_clock"] == 1
    assert r["n_dispatch"] == 1


def test_latest_attempt_traces_handles_gzipped_files(tmp_path):
    import gzip
    traces = tmp_path / "cond" / "traces"
    traces.mkdir(parents=True)
    (traces / "cond_s3_a1.jsonl").write_text("{}\n")
    with gzip.open(traces / "cond_s3_a2.jsonl.gz", "wt") as handle:
        handle.write("{}\n")
    with gzip.open(traces / "cond_s4_a1.jsonl.gz", "wt") as handle:
        handle.write("{}\n")
    latest = br._latest_attempt_traces(tmp_path / "cond")
    assert latest[3].name == "cond_s3_a2.jsonl.gz"
    assert latest[4].name == "cond_s4_a1.jsonl.gz"


def test_compaction_rows_counted_as_n_compactions():
    steps = [
        _step(0, 0, 1, 0, "observe"),
        _step(1, 1, 2, 1, "gather"),
        {"record_type": "step", "step": 2, "tick_before": 2, "tick_after": 2, "agent_id": -1,
         "action_name": "compaction", "action_valid": False, "model_response": True,
         "tokens_prompt": 120000, "tokens_completion": 300},
        _step(3, 2, 3, 0, "gather", terminal=True),
    ]
    r = br.episode_readout(steps)
    assert r["n_compactions"] == 1
    assert r["n_decision"] == 3
