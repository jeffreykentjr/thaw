"""Tests for tools/experiments/compare_instruments.py."""

from __future__ import annotations

import json
import os
import struct
import sys
from pathlib import Path

import msgpack
import pytest

from tools import decode_metrics as dm
from tools.experiments import compare_instruments as ci


# ---------------------------------------------------------------------------
# Synthetic run-dir builders
# ---------------------------------------------------------------------------

def _write_metrics_bin(path: Path, goods_per_tick: list[int]):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as fh:
        for i, goods in enumerate(goods_per_tick, start=1):
            rec = [None] * len(dm.TICK_METRICS_FIELDS)
            rec[dm.TICK_METRICS_FIELDS.index("tick")] = i
            rec[dm.TICK_METRICS_FIELDS.index("base_health")] = 100.0
            rec[dm.TICK_METRICS_FIELDS.index("goods_delivered_this_tick")] = goods
            rec[dm.TICK_METRICS_FIELDS.index("per_agent")] = []
            rec[dm.TICK_METRICS_FIELDS.index("active_disasters")] = []
            payload = msgpack.packb(rec, use_bin_type=True)
            fh.write(struct.pack("<I", len(payload)))
            fh.write(payload)


def _step(step, tick_before, tick_after, action, *, agent_id=0,
          result="success", latency_ms=1000.0, tokens_prompt=5000,
          reset=False, terminal=False):
    return {
        "record_type": "step", "step": step, "tick_before": tick_before,
        "tick_after": tick_after, "agent_id": agent_id,
        "action_name": action, "action_valid": True, "action_result": result,
        "tool_args_json": json.dumps({"agent_id": agent_id}),
        "inference_wall_ms": latency_ms, "tokens_prompt": tokens_prompt,
        "tokens_completion": 20, "conversation_reset": reset,
        "terminal": terminal,
        "buffer_snapshot": {"integrity": 100.0},
    }


def make_arm(root: Path, label: str, *, seeds, survival, deposits_by_seed,
             cadence_arm="paused", conversation_mode="chained",
             cache_mode="off", latency_ms=1000.0, n_dispatch=6, n_observe=2,
             n_clock=2, cost=1.0, deposit_ticks=(100, 3000, 5000, 9000),
             missing_seeds=(), replay_ticks=None):
    """Build a run dir with one condition and one episode per seed.

    deposits_by_seed: {seed: total deposits}; they are placed at
    deposit_ticks[:total] so deposits-by-T is controllable.
    """
    run = root / label
    cond = "terra_L1_" + ("replay_f1" if cadence_arm != "paused" else "paused")
    rows = []
    for seed in seeds:
        if seed in missing_seeds:
            continue
        s = survival[seed]
        total_deposits = deposits_by_seed[seed]
        ticks = [t for t in deposit_ticks[:total_deposits]]
        goods = [0] * 10000
        for t in ticks:
            goods[t - 1] += 1
        slug = f"{cond}_s{seed}_a1"
        _write_metrics_bin(run / cond / "metrics" / f"{slug}.bin", goods)
        steps = []
        n = 0
        for _ in range(n_dispatch):
            steps.append(_step(n, n * 10, n * 10 + 10, "gather",
                               latency_ms=latency_ms)); n += 1
        for _ in range(n_observe):
            steps.append(_step(n, n * 10, n * 10 + 10, "observe",
                               latency_ms=latency_ms)); n += 1
        for _ in range(n_clock):
            steps.append(_step(n, n * 10, n * 10 + 10, "wait_for",
                               latency_ms=latency_ms)); n += 1
        for t in ticks:
            steps.append(_step(n, t - 1, t, "deposit", latency_ms=latency_ms))
            n += 1
        steps[-1]["terminal"] = True
        steps[4]["conversation_reset"] = True
        header = {"record_type": "episode_header", "system_prompt": "x"}
        tp = run / cond / "traces" / f"{slug}.jsonl"
        tp.parent.mkdir(parents=True, exist_ok=True)
        tp.write_text("\n".join(json.dumps(r) for r in [header, *steps]) + "\n")
        calls = len(steps)
        rows.append({
            "schema_version": 6, "condition_id": cond, "seed": seed,
            "attempt": 1, "outcome": "loss", "cadence_arm": cadence_arm,
            "survival_fraction": s, "survival_ticks": int(s * 18000),
            "infra_excluded": False, "censored": False,
            "conversation_mode": conversation_mode, "cache_mode": cache_mode,
            "mechanics_in_system_prompt": True,
            "tokens_prompt": 5000 * calls, "tokens_cached": 4000 * calls,
            "tokens_cache_write": 1000 * calls, "tokens_completion": 20 * calls,
            "cost_usd": cost, "cost_usd_legacy_flat": cost * 3,
            "latency_replay_total_ticks": replay_ticks,
        })
    run.mkdir(parents=True, exist_ok=True)
    (run / "summary.jsonl").write_text(
        "\n".join(json.dumps(r) for r in rows) + "\n"
    )
    return run


# ---------------------------------------------------------------------------
# Unit tests
# ---------------------------------------------------------------------------

def test_episode_record_reads_rows_traces_and_metrics(tmp_path):
    run = make_arm(tmp_path, "A", seeds=[1], survival={1: 0.5},
                   deposits_by_seed={1: 3})
    rows = ci.load_summary_rows(run)
    rec = ci.episode_record(run, rows[0], (2000, 4000, 8000))
    assert rec["deposits_by_2000"] == 1
    assert rec["deposits_by_4000"] == 2
    assert rec["deposits_by_8000"] == 3
    assert rec["deposits_final"] == 3
    assert rec["deposits_trace_total"] == 3
    assert rec["dispatch_turns"] == 6 + 3  # gathers plus deposits
    assert rec["clock_turns"] == 2
    assert rec["observe_turns"] == 2
    assert rec["decision_turns"] == 13
    assert rec["decision_efficiency"] == pytest.approx(9 / 13)
    assert rec["resets"] == 1
    assert rec["latency_p50_ms"] == pytest.approx(1000.0)
    assert rec["cached_fraction"] == pytest.approx(0.8)
    assert rec["is_replay"] is False


def test_load_summary_rows_keeps_latest_attempt(tmp_path):
    run = tmp_path / "R"
    run.mkdir()
    rows = [
        {"condition_id": "c", "seed": 1, "attempt": 1, "outcome": "infrastructure_failure"},
        {"condition_id": "c", "seed": 1, "attempt": 2, "outcome": "loss"},
        {"condition_id": "c", "seed": 2, "attempt": 1, "outcome": "win"},
    ]
    (run / "summary.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    out = ci.load_summary_rows(run)
    assert [(r["seed"], r["attempt"]) for r in out] == [(1, 2), (2, 1)]


def test_pairing_and_differences_arm_minus_reference(tmp_path):
    ref = make_arm(tmp_path, "A", seeds=[1, 2, 3],
                   survival={1: 0.5, 2: 0.6, 3: 0.7},
                   deposits_by_seed={1: 2, 2: 2, 3: 2})
    arm = make_arm(tmp_path, "C", seeds=[1, 2, 3],
                   survival={1: 0.55, 2: 0.55, 3: 0.75},
                   deposits_by_seed={1: 3, 2: 2, 3: 1},
                   conversation_mode="stateless", cache_mode="explicit")
    report = ci.build_report([("A", ref), ("C", arm)], (2000, 4000, 8000))
    comp = report["comparisons"]["C"]
    sf = comp["behavior"]["metrics"]["survival_fraction"]
    assert sf["n"] == 3
    assert [round(p["diff"], 3) for p in sf["per_pair"]] == [0.05, -0.05, 0.05]
    assert sf["same_sign_count"] == 2
    assert sf["sign_flip_p"] == "n/a"
    dep = comp["behavior"]["metrics"]["deposits_final"]
    assert [p["diff"] for p in dep["per_pair"]] == [1, 0, -1]
    assert comp["verdict"]["verdict"] == "PASS"


def test_same_sign_shift_beyond_threshold_flags(tmp_path):
    ref = make_arm(tmp_path, "A", seeds=[1, 2, 3],
                   survival={1: 0.5, 2: 0.6, 3: 0.7},
                   deposits_by_seed={1: 4, 2: 4, 3: 4})
    arm = make_arm(tmp_path, "C", seeds=[1, 2, 3],
                   survival={1: 0.65, 2: 0.75, 3: 0.85},
                   deposits_by_seed={1: 4, 2: 4, 3: 4})
    report = ci.build_report([("A", ref), ("C", arm)], (2000, 4000, 8000))
    v = report["comparisons"]["C"]["verdict"]
    assert v["checks"]["survival_fraction"]["verdict"] == "FLAG"
    assert v["checks"]["survival_fraction"]["all_same_sign"] is True
    assert v["checks"]["deposits_by_8000"]["verdict"] == "PASS"
    assert v["verdict"] == "FLAG"


def test_relative_deposits_rule(tmp_path):
    # Reference 4 deposits by 8000; arm 2 (a 50 percent drop) on every seed.
    ticks = (100, 3000, 5000, 7000)
    ref = make_arm(tmp_path, "A", seeds=[1, 2, 3],
                   survival={1: 0.5, 2: 0.5, 3: 0.5},
                   deposits_by_seed={1: 4, 2: 4, 3: 4}, deposit_ticks=ticks)
    arm = make_arm(tmp_path, "C", seeds=[1, 2, 3],
                   survival={1: 0.5, 2: 0.5, 3: 0.5},
                   deposits_by_seed={1: 2, 2: 2, 3: 2}, deposit_ticks=ticks)
    report = ci.build_report([("A", ref), ("C", arm)], (2000, 4000, 8000))
    checks = report["comparisons"]["C"]["verdict"]["checks"]
    assert checks["deposits_by_8000"]["verdict"] == "FLAG"
    assert checks["deposits_by_8000"]["magnitudes"] == pytest.approx([0.5, 0.5, 0.5])
    # by 4000 the reference has 2 and the arm 2: no shift.
    assert checks["deposits_by_4000"]["verdict"] == "PASS"
    assert checks["survival_fraction"]["verdict"] == "PASS"


def test_mixed_sign_shift_passes_even_when_large(tmp_path):
    ref = make_arm(tmp_path, "A", seeds=[1, 2, 3],
                   survival={1: 0.5, 2: 0.5, 3: 0.5},
                   deposits_by_seed={1: 2, 2: 2, 3: 2})
    arm = make_arm(tmp_path, "C", seeds=[1, 2, 3],
                   survival={1: 0.9, 2: 0.1, 3: 0.9},
                   deposits_by_seed={1: 2, 2: 2, 3: 2})
    report = ci.build_report([("A", ref), ("C", arm)], (2000, 4000, 8000))
    c = report["comparisons"]["C"]["verdict"]["checks"]["survival_fraction"]
    assert c["verdict"] == "PASS"
    assert c["all_exceed_threshold"] is True
    assert c["all_same_sign"] is False


def test_missing_pairs_are_reported_not_fabricated(tmp_path):
    ref = make_arm(tmp_path, "A", seeds=[1, 2, 3],
                   survival={1: 0.5, 2: 0.5, 3: 0.5},
                   deposits_by_seed={1: 2, 2: 2, 3: 2})
    arm = make_arm(tmp_path, "C", seeds=[1, 2, 3],
                   survival={1: 0.5, 2: 0.5, 3: 0.5},
                   deposits_by_seed={1: 2, 2: 2, 3: 2},
                   missing_seeds=(2,))
    report = ci.build_report([("A", ref), ("C", arm)], (2000, 4000, 8000))
    comp = report["comparisons"]["C"]
    assert comp["behavior"]["pairs"] == [["terra_L1_paused", 1], ["terra_L1_paused", 3]]
    assert comp["behavior"]["missing_in_arm"] == [["terra_L1_paused", 2]]
    assert comp["behavior"]["metrics"]["survival_fraction"]["n"] == 2


def test_sign_flip_p_reported_for_five_or_more_pairs(tmp_path):
    seeds = [1, 2, 3, 4, 5]
    ref = make_arm(tmp_path, "A", seeds=seeds,
                   survival={s: 0.5 for s in seeds},
                   deposits_by_seed={s: 2 for s in seeds})
    arm = make_arm(tmp_path, "C", seeds=seeds,
                   survival={s: 0.5 + 0.02 * s for s in seeds},
                   deposits_by_seed={s: 2 for s in seeds})
    report = ci.build_report([("A", ref), ("C", arm)], (2000, 4000, 8000))
    p = report["comparisons"]["C"]["behavior"]["metrics"]["survival_fraction"]["sign_flip_p"]
    assert isinstance(p, float)
    assert p == pytest.approx(2 / 32)


def test_replay_latency_check_and_ticks_per_call(tmp_path):
    ref = make_arm(tmp_path, "A", seeds=[1], survival={1: 0.5},
                   deposits_by_seed={1: 2}, cadence_arm="replay_f1",
                   latency_ms=1000.0, replay_ticks=260)
    arm = make_arm(tmp_path, "C", seeds=[1], survival={1: 0.5},
                   deposits_by_seed={1: 2}, cadence_arm="replay_f1",
                   latency_ms=1300.0, replay_ticks=340,
                   conversation_mode="stateless", cache_mode="explicit")
    report = ci.build_report([("A", ref), ("C", arm)], (2000, 4000, 8000))
    comp = report["comparisons"]["C"]
    rl = comp["replay_latency"]
    assert rl["verdict"] == "FLAG"
    assert rl["shift_fraction"] == pytest.approx(0.3)
    tpc = comp["replay"]["metrics"]["ticks_per_call"]["per_pair"][0]
    assert tpc["reference"] == pytest.approx(260 / 12)
    assert tpc["arm"] == pytest.approx(340 / 12)
    ok = make_arm(tmp_path, "D", seeds=[1], survival={1: 0.5},
                  deposits_by_seed={1: 2}, cadence_arm="replay_f1",
                  latency_ms=1100.0, replay_ticks=280)
    report = ci.build_report([("A", ref), ("D", ok)], (2000, 4000, 8000))
    assert report["comparisons"]["D"]["replay_latency"]["verdict"] == "PASS"


def test_rules_none_skips_verdicts(tmp_path):
    ref = make_arm(tmp_path, "A", seeds=[1], survival={1: 0.5}, deposits_by_seed={1: 1})
    arm = make_arm(tmp_path, "C", seeds=[1], survival={1: 0.9}, deposits_by_seed={1: 1})
    report = ci.build_report([("A", ref), ("C", arm)], (2000,), rules="none")
    assert "verdict" not in report["comparisons"]["C"]


def test_markdown_renders_and_cli_writes_outputs(tmp_path):
    ref = make_arm(tmp_path, "A", seeds=[1, 2, 3],
                   survival={1: 0.5, 2: 0.6, 3: 0.7},
                   deposits_by_seed={1: 2, 2: 2, 3: 2})
    arm = make_arm(tmp_path, "C", seeds=[1, 2, 3],
                   survival={1: 0.5, 2: 0.6, 3: 0.7},
                   deposits_by_seed={1: 2, 2: 2, 3: 2})
    out_json = tmp_path / "out" / "cmp.json"
    out_md = tmp_path / "out" / "cmp.md"
    rc = ci.main([
        "--arm", f"A={ref}", "--arm", f"C={arm}",
        "--out-json", str(out_json), "--out-md", str(out_md),
    ])
    assert rc == 0
    md = out_md.read_text()
    assert "## Per-episode behavior" in md
    assert "### C: verdict PASS" in md
    assert "| survival_fraction | PASS |" in md
    data = json.loads(out_json.read_text())
    assert data["reference"] == "A"
    assert set(data["comparisons"]) == {"C"}


def test_single_arm_report_has_no_comparisons(tmp_path):
    ref = make_arm(tmp_path, "A", seeds=[1], survival={1: 0.5}, deposits_by_seed={1: 1})
    report = ci.build_report([("A", ref)], (2000,))
    assert report["comparisons"] == {}
    assert "Instrument comparison" in ci.render_markdown(report)


# ---------------------------------------------------------------------------
# Integration: two fake-provider runner arms through the real sim
# ---------------------------------------------------------------------------

def _sim_binary_available() -> bool:
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
        from openreward import sim_manager

        sim_manager._find_thaw_sim_binary()
        return True
    except Exception:
        return False


requires_sim = pytest.mark.skipif(
    not _sim_binary_available(),
    reason="thaw-sim binary not built in this checkout",
)


@requires_sim
def test_fake_provider_arms_end_to_end(tmp_path, monkeypatch):
    from tools.experiments import run_level_matrix as rlm

    monkeypatch.setattr(
        rlm, "require_clean_head", lambda **k: {"commit": "deadbeef"}
    )
    monkeypatch.setattr(rlm, "sync_dir_to_s3", lambda *a, **k: True)
    monkeypatch.setenv("THAW_S3_BUCKET", "")
    arms = {}
    for label, mode, cache in (("A", "chained", "off"), ("C", "stateless", "explicit")):
        out = tmp_path / label
        argv = [
            "--out-dir", str(out), "--batch-id", f"eq-fake-{label}",
            "--family", "1x", "--conditions", "terra_L1_paused",
            "--seeds", "1", "--llm-provider", "fake",
            "--llm-conversation-mode", mode, "--llm-cache-mode", cache,
            "--llm-max-steps", "12", "--llm-workers", "1",
            "--episode-cost-estimate-usd", "1", "--allow-unpushed",
        ]
        args = rlm.build_arg_parser().parse_args(argv)
        assert rlm.run(args) == 0
        arms[label] = out
    report = ci.build_report([("A", arms["A"]), ("C", arms["C"])], (2000, 4000, 8000))
    a_ep = report["arms"][0]["episodes"][0]
    c_ep = report["arms"][1]["episodes"][0]
    assert a_ep["conversation_mode"] == "chained"
    assert c_ep["conversation_mode"] == "stateless"
    assert a_ep["calls"] and c_ep["calls"]
    assert a_ep["deposits_trace_total"] == a_ep["deposits_final"]
    assert c_ep["cached_fraction"] is not None and c_ep["cached_fraction"] > 0
    comp = report["comparisons"]["C"]
    assert comp["behavior"]["pairs"] == [["terra_L1_paused", 1]]
    # one seed can never FLAG under the default minimum of three pairs
    assert comp["verdict"]["verdict"].startswith("INSUFFICIENT_PAIRS (n=1)")
    md = ci.render_markdown(report)
    assert "C minus A" in md


def _mark_infra(run: Path, seed: int):
    path = run / "summary.jsonl"
    rows = [json.loads(l) for l in path.read_text().splitlines() if l.strip()]
    for r in rows:
        if r["seed"] == seed:
            r["infra_excluded"] = True
            r["outcome"] = "infrastructure_failure"
            r["survival_fraction"] = 0.0
    path.write_text("\n".join(json.dumps(r) for r in rows) + "\n")


def test_infra_excluded_attempt_is_not_paired(tmp_path):
    ref = make_arm(tmp_path, "A", seeds=[1, 2, 3],
                   survival={1: 0.5, 2: 0.5, 3: 0.5},
                   deposits_by_seed={1: 2, 2: 2, 3: 2})
    arm = make_arm(tmp_path, "C", seeds=[1, 2, 3],
                   survival={1: 0.9, 2: 0.9, 3: 0.9},
                   deposits_by_seed={1: 2, 2: 2, 3: 2})
    _mark_infra(arm, 2)
    report = ci.build_report([("A", ref), ("C", arm)], (2000, 4000, 8000))
    comp = report["comparisons"]["C"]
    assert comp["behavior"]["pairs"] == [["terra_L1_paused", 1], ["terra_L1_paused", 3]]
    assert comp["behavior"]["unpaired_infra"] == [["terra_L1_paused", 2, "C"]]
    assert comp["behavior"]["missing_in_arm"] == []
    assert report["arms"][1]["infra_excluded"][0]["seed"] == 2
    # two surviving pairs cannot FLAG under min_pairs 3, however large the shift
    c = comp["verdict"]["checks"]["survival_fraction"]
    assert c["n"] == 2 and c["verdict"] == "INSUFFICIENT_PAIRS (n=2)"
    assert comp["verdict"]["verdict"] == "INSUFFICIENT_PAIRS (n=2)"
    md = ci.render_markdown(report)
    assert "Unpaired (infra): terra_L1_paused seed 2 in C" in md


def test_min_pairs_gates_flag(tmp_path):
    ref = make_arm(tmp_path, "A", seeds=[1], survival={1: 0.5}, deposits_by_seed={1: 2})
    arm = make_arm(tmp_path, "C", seeds=[1], survival={1: 0.9}, deposits_by_seed={1: 2})
    report = ci.build_report([("A", ref), ("C", arm)], (2000, 4000, 8000))
    c = report["comparisons"]["C"]["verdict"]["checks"]["survival_fraction"]
    assert c["verdict"] == "INSUFFICIENT_PAIRS (n=1)"
    assert c["all_same_sign"] is True and c["all_exceed_threshold"] is True
    report = ci.build_report([("A", ref), ("C", arm)], (2000, 4000, 8000), min_pairs=1)
    c = report["comparisons"]["C"]["verdict"]["checks"]["survival_fraction"]
    assert c["verdict"] == "FLAG"
    assert report["comparisons"]["C"]["verdict"]["verdict"] == "FLAG"


def test_zero_reference_deposits_count_as_exceeding(tmp_path):
    ticks = (100, 3000, 5000, 7000)
    ref = make_arm(tmp_path, "A", seeds=[1, 2, 3],
                   survival={1: 0.5, 2: 0.5, 3: 0.5},
                   deposits_by_seed={1: 0, 2: 0, 3: 0}, deposit_ticks=ticks)
    arm = make_arm(tmp_path, "C", seeds=[1, 2, 3],
                   survival={1: 0.5, 2: 0.5, 3: 0.5},
                   deposits_by_seed={1: 3, 2: 3, 3: 3}, deposit_ticks=ticks)
    report = ci.build_report([("A", ref), ("C", arm)], (2000, 4000, 8000))
    c = report["comparisons"]["C"]["verdict"]["checks"]["deposits_by_8000"]
    assert c["verdict"] == "FLAG"
    assert c["magnitudes"] == ["undefined ratio (ref 0)"] * 3
    assert len(c["notes"]) == 3
    md = ci.render_markdown(report)
    assert "undefined ratio (ref 0)" in md
    # zero on both sides is no shift, not an undefined-ratio flag
    same = make_arm(tmp_path, "D", seeds=[1, 2, 3],
                    survival={1: 0.5, 2: 0.5, 3: 0.5},
                    deposits_by_seed={1: 0, 2: 0, 3: 0}, deposit_ticks=ticks)
    report = ci.build_report([("A", ref), ("D", same)], (2000, 4000, 8000))
    assert report["comparisons"]["D"]["verdict"]["checks"]["deposits_by_8000"]["verdict"] == "PASS"


def test_replay_section_only_for_replay_reference(tmp_path):
    ref = make_arm(tmp_path, "A", seeds=[1, 2, 3],
                   survival={1: 0.5, 2: 0.5, 3: 0.5},
                   deposits_by_seed={1: 2, 2: 2, 3: 2})
    arm = make_arm(tmp_path, "C", seeds=[1, 2, 3],
                   survival={1: 0.5, 2: 0.5, 3: 0.5},
                   deposits_by_seed={1: 2, 2: 2, 3: 2}, latency_ms=2000.0)
    report = ci.build_report([("A", ref), ("C", arm)], (2000, 4000, 8000))
    assert report["reference_is_replay"] is False
    assert report["comparisons"]["C"]["replay_latency"] is None
    md = ci.render_markdown(report)
    assert "replay arm" not in md
    assert "replay_latency_p50" not in md
