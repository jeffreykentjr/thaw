"""Tests for the coded preflight predicates."""

from __future__ import annotations

import gzip
import json
import struct
import sys
from pathlib import Path

import msgpack
import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (str(HERE), str(ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

import preflight_check as pc  # noqa: E402
from prereg import AMENDMENT1  # noqa: E402
from tools import decode_metrics as dm  # noqa: E402


def _row(condition_id, seed, *, attempt=1, outcome="loss", stratum="llm", controller="terra",
         level="L1", cadence_arm="paused", cost_usd=4.0, conversation_mode="stateless",
         tokens_prompt=100000, tokens_cached=85000, tokens_cache_write=13000,
         latency_replay_rate=None, latency_replay_total_ticks=None, infra_excluded=False,
         censored=False, censor_reason=None, system_prompt_sha256="sp", tool_schema_sha256="ts",
         config_sha256="cf", config="level1_1x", steps=None,
         compaction_mode="tokens", context_budget_tokens=120000):
    # Rows carry the prereg instrument (token-budget compaction at 120000)
    # unless a test says otherwise; rows from another instrument make the
    # calibrated cost and cache predicates SKIP.
    return {
        "compaction_mode": compaction_mode, "context_budget_tokens": context_budget_tokens,
        "condition_id": condition_id, "seed": seed, "attempt": attempt, "outcome": outcome,
        "stratum": stratum, "controller": controller, "level": level, "cadence_arm": cadence_arm,
        "cost_usd": cost_usd, "conversation_mode": conversation_mode,
        "tokens_prompt": tokens_prompt, "tokens_cached": tokens_cached,
        "tokens_cache_write": tokens_cache_write, "latency_replay_rate": latency_replay_rate,
        "latency_replay_total_ticks": latency_replay_total_ticks, "infra_excluded": infra_excluded,
        "censored": censored, "censor_reason": censor_reason,
        "system_prompt_sha256": system_prompt_sha256, "tool_schema_sha256": tool_schema_sha256,
        "config_sha256": config_sha256, "config": config, "steps": steps,
    }


def _write_rows(run_dir: Path, rows):
    run_dir.mkdir(parents=True, exist_ok=True)
    with (run_dir / "summary.jsonl").open("w") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")


def _write_trace(run_dir: Path, row, steps, gz=False):
    cond = row["condition_id"]
    d = run_dir / cond / "traces"
    d.mkdir(parents=True, exist_ok=True)
    slug = f"{cond}_s{row['seed']}_a{row['attempt']}.jsonl"
    header = {"record_type": "episode_header", "api_model": "openai.gpt-5.6-terra"}
    lines = [json.dumps(header)] + [json.dumps(s) for s in steps]
    path = d / (slug + (".gz" if gz else ""))
    if gz:
        with gzip.open(path, "wt") as fh:
            fh.write("\n".join(lines) + "\n")
    else:
        path.write_text("\n".join(lines) + "\n")
    return path


def _write_metrics(run_dir: Path, row, goods_per_tick):
    cond = row["condition_id"]
    d = run_dir / cond / "metrics"
    d.mkdir(parents=True, exist_ok=True)
    path = d / f"{cond}_s{row['seed']}_a{row['attempt']}.bin"
    with path.open("wb") as fh:
        for i, goods in enumerate(goods_per_tick, start=1):
            rec = [None] * len(dm.TICK_METRICS_FIELDS)
            rec[dm.TICK_METRICS_FIELDS.index("tick")] = i
            rec[dm.TICK_METRICS_FIELDS.index("base_health")] = 100.0
            rec[dm.TICK_METRICS_FIELDS.index("goods_delivered_this_tick")] = goods
            payload = msgpack.packb(rec)
            fh.write(struct.pack("<I", len(payload)) + payload)
    return path


def _step(step, tick_after, action="gather", *, agent_id=0, wall_ms=1000.0, adv=None, result="success",
          injected_ms=None):
    s = {
        "record_type": "step", "step": step, "tick_before": tick_after - 1, "tick_after": tick_after,
        "agent_id": agent_id, "action_name": action, "action_valid": True, "action_result": result,
        "tokens_prompt": 5000, "tokens_completion": 20, "inference_wall_ms": wall_ms,
        "dispatched": action in {"gather", "deposit", "move_to", "process", "repel"},
    }
    if adv is not None:
        s["latency_advanced_ticks"] = adv
    if injected_ms is not None:
        s["injected_latency_ms"] = injected_ms
    return s


def _by_name(report, name):
    return next(p for p in report["predicates"] if p["name"] == name)


def test_empty_run_is_inconclusive_not_passing(tmp_path):
    _write_rows(tmp_path, [])
    report = pc.run_preflight(tmp_path, AMENDMENT1)
    assert report["overall"] == "INCONCLUSIVE"
    assert report["evidence_episodes"] == 0
    assert all(p["status"] == "SKIP" for p in report["predicates"])


def test_clock_billed_marker_excludes_copied_control_rows(tmp_path):
    """Rows written since clock_billed exists are selected by the flag: a
    control row copying the last draw and its ticks (clock_billed False) does
    not count, and a terminal_state row that did bill (True) does."""
    row = _row("terra_L1_injected", 1, cadence_arm="injected", latency_replay_rate=2.0,
               latency_replay_total_ticks=8)
    steps = [
        dict(_step(0, 2, adv=2, injected_ms=1000.0), clock_billed=True),
        dict(_step(1, 4, adv=2, injected_ms=1000.0), clock_billed=True),
        # extra_tool_call row: same call, copied ticks, never billed
        dict(_step(2, 4, agent_id=-1, action="advance_ticks", adv=2, injected_ms=1000.0), clock_billed=False),
        # final call whose advance ended the episode: billed on the control row
        {"record_type": "step", "step": 3, "tick_before": 4, "tick_after": 8, "agent_id": -1,
         "action_name": "terminal_state", "latency_advanced_ticks": 4, "injected_latency_ms": 2000.0,
         "clock_billed": True},
    ]
    _write_rows(tmp_path, [row])
    _write_trace(tmp_path, row, steps)
    pred = _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "replay_clock_reconciles")
    assert pred["status"] == "PASS", pred
    per = pred["per_condition"]["terra_L1_injected/s1"]
    assert per["sum_latency_advanced_ticks"] == 8 and per["calls"] == 3


def test_clock_tolerance_is_tight(tmp_path):
    """Two ticks plus 0.001 per call: a four-tick shortfall over 100 calls is
    a FAIL (the old one-tick-per-call slack would have hidden it)."""
    row = _row("terra_L1_replay_f1", 1, cadence_arm="replay_f1", latency_replay_rate=2.0,
               latency_replay_total_ticks=196)
    steps = [_step(i, 2 * (i + 1), wall_ms=1000.0, adv=2) for i in range(98)]
    steps += [_step(98, 197, wall_ms=1000.0, adv=0), _step(99, 197, wall_ms=1000.0, adv=0)]
    _write_rows(tmp_path, [row])
    _write_trace(tmp_path, row, steps)
    pred = _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "replay_clock_reconciles")
    assert pred["status"] == "FAIL"
    assert pred["per_condition"]["terra_L1_replay_f1/s1"]["tolerance_ticks"] == 2.1


def test_cost_predicate_skips_rows_from_another_instrument(tmp_path):
    rows = [
        _row("terra_L1_paused", 1, cost_usd=100.0, conversation_mode="chained"),
        _row("terra_L1_paused", 2, cost_usd=4.0, conversation_mode="stateless"),
    ]
    _write_rows(tmp_path, rows)
    pred = _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "cost_within_projection")
    assert pred["status"] == "PASS"
    assert pred["per_condition"]["terra_L1_paused/s1"]["status"] == "SKIP"
    assert pred["evaluated"] == 1


def test_terminal_or_disclosed_cap_fails_on_undisclosed_outcome(tmp_path):
    rows = [
        _row("terra_L1_paused", 1),
        _row("terra_L1_paused", 2, outcome="action_budget_exhausted", censored=True, censor_reason="action_budget"),
        _row("terra_L1_paused", 3, outcome="incomplete"),
    ]
    _write_rows(tmp_path, rows)
    p = _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "terminal_or_disclosed_cap")
    assert p["status"] == "FAIL"
    assert "seed 3" in p["per_condition"]["terra_L1_paused"][0]
    _write_rows(tmp_path, rows[:2])
    assert _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "terminal_or_disclosed_cap")["status"] == "PASS"


def test_infra_fraction_uses_all_attempts(tmp_path):
    rows = [
        _row("luna_L1_replay_f1", 1, attempt=1, outcome="provider_failure", infra_excluded=True,
             controller="luna", cadence_arm="replay_f1", cost_usd=0.01),
        _row("luna_L1_replay_f1", 1, attempt=2, controller="luna", cadence_arm="replay_f1", cost_usd=0.5),
        _row("luna_L1_replay_f1", 2, controller="luna", cadence_arm="replay_f1", cost_usd=0.5),
        _row("luna_L1_replay_f1", 3, controller="luna", cadence_arm="replay_f1", cost_usd=0.5),
    ]
    _write_rows(tmp_path, rows)
    p = _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "infra_fraction_under_threshold")
    assert p["status"] == "FAIL"  # 1 of 4 attempts = 0.25 >= 0.20
    assert p["per_condition"]["luna_L1_replay_f1"]["fraction"] == 0.25
    rows += [_row("luna_L1_replay_f1", s, controller="luna", cadence_arm="replay_f1", cost_usd=0.5) for s in (4, 5)]
    _write_rows(tmp_path, rows)
    assert _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "infra_fraction_under_threshold")["status"] == "PASS"


def test_cost_within_projection_uses_prereg_estimates(tmp_path):
    rows = [_row("terra_L1_paused", 1, cost_usd=12.0), _row("terra_L1_paused", 2, cost_usd=20.5)]
    _write_rows(tmp_path, rows)
    p = _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "cost_within_projection")
    assert p["status"] == "FAIL"
    assert "seed 2" in p["detail"]
    assert p["per_condition"]["terra_L1_paused"]["limit_usd"] == pytest.approx(13.5 * 1.5)
    rows[1]["cost_usd"] = 20.0
    _write_rows(tmp_path, rows)
    assert _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "cost_within_projection")["status"] == "PASS"
    _write_rows(tmp_path, [_row("qwen_L1_paused", 1, controller="qwen", cost_usd=99.0)])
    assert _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "cost_within_projection")["status"] == "SKIP"


def test_hash_freeze_detects_a_second_prompt_hash(tmp_path):
    rows = [_row("terra_L1_paused", 1), _row("terra_L1_paused", 2, system_prompt_sha256="other")]
    _write_rows(tmp_path, rows)
    p = _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "hash_freeze")
    assert p["status"] == "FAIL" and "system_prompt_sha256" in p["detail"]
    rows[1]["system_prompt_sha256"] = "sp"
    rows[1]["config_sha256"] = "cf2"
    _write_rows(tmp_path, rows)
    p = _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "hash_freeze")
    assert p["status"] == "FAIL" and "config" in p["detail"]
    rows[1]["config_sha256"] = "cf"
    _write_rows(tmp_path, rows)
    assert _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "hash_freeze")["status"] == "PASS"


def test_replay_clock_reconciles_and_accepts_unlogged_final_call(tmp_path):
    row = _row("terra_L1_replay_f1", 1, cadence_arm="replay_f1", latency_replay_rate=2.0,
               latency_replay_total_ticks=8, cost_usd=10.0)
    steps = [
        _step(0, 3, wall_ms=1500.0, adv=3),
        _step(1, 6, wall_ms=1500.0, adv=3),
        # The last call ended the episode: no step row, only terminal_state.
        {"record_type": "step", "step": 2, "tick_after": 8, "agent_id": -1,
         "action_name": "terminal_state", "latency_advanced_ticks": 2, "terminal": True},
    ]
    _write_rows(tmp_path, [row])
    _write_trace(tmp_path, row, steps, gz=True)
    p = _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "replay_clock_reconciles")
    assert p["status"] == "PASS", p
    entry = p["per_condition"]["terra_L1_replay_f1/s1"]
    assert entry["sum_latency_advanced_ticks"] == 6 and entry["unlogged_final_call_ticks"] == 2
    # A duplicated final_state row after a cap must not count twice.
    row2 = dict(row, seed=2, latency_replay_total_ticks=6)
    cap_steps = steps[:2] + [{"record_type": "step", "step": 2, "tick_after": 6, "agent_id": -1,
                              "action_name": "final_state", "latency_advanced_ticks": 3}]
    _write_rows(tmp_path, [row, row2])
    _write_trace(tmp_path, row2, cap_steps)
    p = _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "replay_clock_reconciles")
    assert p["status"] == "PASS", p
    # Injected rows bill the drawn latency, not the measured wall time.
    row3 = _row("terra_L1_injected", 1, cadence_arm="injected", latency_replay_rate=2.0,
                latency_replay_total_ticks=10, cost_usd=10.0)
    inj_steps = [_step(0, 5, wall_ms=100.0, adv=5, injected_ms=2500.0), _step(1, 10, wall_ms=100.0, adv=5, injected_ms=2500.0)]
    _write_rows(tmp_path, [row3])
    _write_trace(tmp_path, row3, inj_steps)
    assert _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "replay_clock_reconciles")["status"] == "PASS"
    # Wrong total fails.
    row4 = dict(row3, latency_replay_total_ticks=14)
    _write_rows(tmp_path, [row4])
    assert _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "replay_clock_reconciles")["status"] == "FAIL"


def test_deposits_match_compares_metrics_file_with_trace(tmp_path):
    row = _row("terra_L1_paused", 1)
    steps = [_step(0, 10, "deposit"), _step(1, 20, "deposit"), _step(2, 30, "gather")]
    _write_rows(tmp_path, [row])
    _write_trace(tmp_path, row, steps)
    _write_metrics(tmp_path, row, [0] * 9 + [1] + [0] * 9 + [1] + [0] * 10)
    assert _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "deposits_match")["status"] == "PASS"
    _write_metrics(tmp_path, row, [0] * 9 + [1] + [0] * 20)
    p = _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "deposits_match")
    assert p["status"] == "FAIL" and "metrics 1 != trace 2" in p["detail"]


def test_stateless_cache_band(tmp_path):
    row = _row("terra_L1_paused", 1, tokens_prompt=100000, tokens_cached=97000, tokens_cache_write=13000)
    steps = [_step(i, i + 1) for i in range(10)]
    _write_rows(tmp_path, [row])
    _write_trace(tmp_path, row, steps)
    p = _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "stateless_cache_band")
    assert p["status"] == "PASS"
    assert p["per_condition"]["terra_L1_paused/s1"]["cache_writes_per_call"] == 1300.0
    row["tokens_cached"] = 85000
    _write_rows(tmp_path, [row])
    assert _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "stateless_cache_band")["status"] == "FAIL"
    row["conversation_mode"] = "chained"
    _write_rows(tmp_path, [row])
    assert _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "stateless_cache_band")["status"] == "SKIP"


def test_injected_tool_surface_matches_replay(tmp_path):
    rows = [
        _row("terra_L1_replay_f1", 1, cadence_arm="replay_f1", tool_schema_sha256="replay7", cost_usd=10.0),
        _row("terra_L1_injected", 1, cadence_arm="injected", tool_schema_sha256="replay7", cost_usd=10.0),
    ]
    _write_rows(tmp_path, rows)
    assert _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "injected_tool_surface")["status"] == "PASS"
    rows[1]["tool_schema_sha256"] = "paused9"
    _write_rows(tmp_path, rows)
    assert _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "injected_tool_surface")["status"] == "FAIL"


def test_cli_writes_reports_and_exit_code(tmp_path, capsys):
    _write_rows(tmp_path, [_row("terra_L1_paused", 1, outcome="incomplete")])
    rc = pc.main([str(tmp_path), "--out-json", str(tmp_path / "r.json"), "--out-md", str(tmp_path / "r.md")])
    assert rc == 1
    report = json.loads((tmp_path / "r.json").read_text())
    assert report["overall"] == "FAIL"
    assert "| terminal_or_disclosed_cap | FAIL |" in (tmp_path / "r.md").read_text()


COMMITTED_C = ROOT / "rebuttal" / "runs" / "instrument_equivalence_v1" / "C"
COMMITTED_SMOKE = ROOT / "rebuttal" / "runs" / "cost_floor_smoke_v1" / "stateless"


@pytest.mark.skipif(not COMMITTED_C.is_dir(), reason="committed probe run not present")
def test_committed_probe_arm_c_passes():
    report = pc.run_preflight(COMMITTED_C, AMENDMENT1)
    by = {p["name"]: p["status"] for p in report["predicates"]}
    assert by["hash_freeze"] == "PASS"
    assert by["deposits_match"] == "PASS"
    # Arm C ran the 8-turn reset instrument; the calibrated bands belong to
    # the compaction instrument, so the two calibrated predicates SKIP.
    assert by["stateless_cache_band"] == "SKIP"
    assert by["cost_within_projection"] == "SKIP"
    details = {p["name"]: p["detail"] for p in report["predicates"]}
    assert "instrument differs" in details["stateless_cache_band"]
    assert report["overall"] == "PASS"


@pytest.mark.skipif(not COMMITTED_SMOKE.is_dir(), reason="committed smoke run not present")
def test_committed_smoke_stateless_passes():
    report = pc.run_preflight(COMMITTED_SMOKE, AMENDMENT1)
    by = {p["name"]: p["status"] for p in report["predicates"]}
    assert by["replay_clock_reconciles"] == "PASS"
    assert report["overall"] == "PASS"


def test_replay_cost_limit_scales_with_calls(tmp_path):
    # 8000 calls at 0.01887 USD per call is 151; the limit is 1.5 x max(118, 151).
    _write_rows(tmp_path, [_row("terra_L1_replay_f1", 0, cadence_arm="replay_f1", cost_usd=180.0,
                                latency_replay_rate=2.0, steps=8000)])
    p = _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "cost_within_projection")
    assert p["status"] == "PASS"
    ep = p["per_condition"]["terra_L1_replay_f1"]["episodes"][0]
    assert ep["calls"] == 8000
    assert ep["per_call_limit_usd"] == pytest.approx(0.01887 * 8000 * 1.5, rel=1e-6)
    assert ep["limit_usd"] == pytest.approx(0.01887 * 8000 * 1.5, rel=1e-6)
    # 3100 calls price at 58.5, below the table floor, so the table limit applies and 180 fails.
    _write_rows(tmp_path, [_row("terra_L1_replay_f1", 0, cadence_arm="replay_f1", cost_usd=180.0,
                                latency_replay_rate=2.0, steps=3100)])
    p = _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "cost_within_projection")
    assert p["status"] == "FAIL"
    assert p["per_condition"]["terra_L1_replay_f1"]["episodes"][0]["limit_usd"] == pytest.approx(118.0 * 1.5)
    # Paused arms keep the table limit regardless of calls.
    _write_rows(tmp_path, [_row("terra_L1_paused", 0, cost_usd=25.0, steps=5000)])
    p = _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "cost_within_projection")
    assert p["status"] == "FAIL"
    assert p["per_condition"]["terra_L1_paused"]["episodes"][0]["per_call_limit_usd"] is None


def _write_manifest(run_dir: Path, conditions, llm_seeds, scripted_seeds=()):
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "manifest.json").write_text(json.dumps({
        "conditions": list(conditions),
        "seed_sets": {"llm": list(llm_seeds), "scripted": list(scripted_seeds)},
        "controllers": {"llm": ["terra", "luna"], "scripted": ["heuristic", "dp_replay"]},
    }))


def test_plan_complete_fails_on_missing_pairs_and_cap_hit(tmp_path):
    _write_manifest(tmp_path, ["terra_L1_paused", "terra_L1_replay_f1"], [0])
    _write_rows(tmp_path, [_row("terra_L1_paused", 0)])
    p = _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "plan_complete")
    assert p["status"] == "FAIL"
    assert p["per_condition"]["missing"] == ["terra_L1_replay_f1/s0"]
    _write_rows(tmp_path, [_row("terra_L1_paused", 0), _row("terra_L1_replay_f1", 0, cadence_arm="replay_f1")])
    p = _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "plan_complete")
    assert p["status"] == "PASS"
    (tmp_path / "run_status.json").write_text(json.dumps({"cap_hit": True, "completed": False}))
    p = _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "plan_complete")
    assert p["status"] == "FAIL"
    assert "spend cap" in p["detail"]


def test_plan_complete_skips_without_manifest(tmp_path):
    _write_rows(tmp_path, [_row("terra_L1_paused", 0)])
    p = _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "plan_complete")
    assert p["status"] == "SKIP"


def test_replay_clock_counts_billed_terminal_row_without_latency(tmp_path):
    """The terminal_state row carries the last call's advancement with
    clock_billed True but no latency; its ticks must count toward the total
    and the expected ticks (seed-0 preflight of 2026-09-03)."""
    run_dir = tmp_path
    row = _row("terra_L1_replay_f1", 0, cadence_arm="replay_f1", latency_replay_rate=2.0,
               latency_replay_total_ticks=18)
    steps = [
        {"record_type": "step", "agent_id": 0, "action_name": "observe",
         "inference_wall_ms": 1500.0, "latency_advanced_ticks": 3, "clock_billed": True}
        for _ in range(3)
    ]
    steps.append({"record_type": "step", "agent_id": -1, "action_name": "terminal_state",
                  "inference_wall_ms": None, "latency_advanced_ticks": 9,
                  "clock_billed": True, "terminal": True})
    _write_rows(run_dir, [row])
    _write_trace(run_dir, row, steps)
    pred = _by_name(pc.run_preflight(run_dir, AMENDMENT1), "replay_clock_reconciles")
    assert pred["status"] == "PASS", pred


def test_uncalibrated_bands_and_cost_skip(tmp_path):
    import dataclasses
    uncalibrated = dataclasses.replace(
        AMENDMENT1, analysis=dataclasses.replace(AMENDMENT1.analysis, bands_calibrated=False))
    row = _row("terra_L1_paused", 1, tokens_prompt=100000, tokens_cached=85000, tokens_cache_write=13000)
    steps = [_step(i, i + 1) for i in range(10)]
    _write_rows(tmp_path, [row])
    _write_trace(tmp_path, row, steps)
    report = pc.run_preflight(tmp_path, uncalibrated)
    band = _by_name(report, "stateless_cache_band")
    assert band["status"] == "SKIP" and "uncalibrated" in band["detail"]
    cost = _by_name(report, "cost_within_projection")
    assert cost["status"] == "SKIP" and "uncalibrated" in cost["detail"]
    assert cost.get("evaluated", 0) >= 1


def test_rows_from_another_compaction_instrument_skip_the_calibrated_predicates(tmp_path):
    row = _row("terra_L1_paused", 1, tokens_prompt=100000, tokens_cached=85000, tokens_cache_write=13000,
               compaction_mode="turns", context_budget_tokens=None)
    steps = [_step(i, i + 1) for i in range(10)]
    _write_rows(tmp_path, [row])
    _write_trace(tmp_path, row, steps)
    report = pc.run_preflight(tmp_path, AMENDMENT1)
    for name in ("stateless_cache_band", "cost_within_projection"):
        pred = _by_name(report, name)
        assert pred["status"] == "SKIP" and "instrument differs" in pred["detail"], name
    row64 = _row("terra_L1_paused", 2, context_budget_tokens=64000)
    _write_rows(tmp_path, [row64])
    _write_trace(tmp_path, row64, steps)
    assert _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "stateless_cache_band")["status"] == "SKIP"


def test_context_budget_respected_pass_fail_skip(tmp_path):
    row = _row("terra_L1_paused", 1)
    row["compaction_mode"] = "tokens"
    row["context_budget_tokens"] = 20000
    steps = [_step(i, i + 1) for i in range(5)]
    for s in steps:
        s["model_response"] = True
        s["tokens_prompt"] = 15000
    steps.append({"record_type": "step", "step": 5, "agent_id": -1, "action_name": "compaction",
                  "model_response": True, "tokens_prompt": 26000, "tokens_completion": 300,
                  "inference_wall_ms": 2500.0, "clock_billed": True})
    _write_rows(tmp_path, [row])
    _write_trace(tmp_path, row, steps)
    pred = _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "context_budget_respected")
    assert pred["status"] == "PASS", pred
    steps[2]["tokens_prompt"] = 29000
    _write_trace(tmp_path, row, steps)
    pred = _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "context_budget_respected")
    assert pred["status"] == "FAIL" and "peak prompt 29000" in pred["detail"]
    row["compaction_mode"] = "turns"
    row["context_budget_tokens"] = None
    _write_rows(tmp_path, [row])
    assert _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "context_budget_respected")["status"] == "SKIP"


def test_budget_constants_come_from_the_provider():
    import llm_providers
    assert pc.CONTEXT_BUDGET_SLACK_TOKENS == llm_providers.CONTEXT_BUDGET_SLACK_TOKENS == 8000
    assert pc.PRICING_TIER_TOKENS == llm_providers.CONTEXT_PRICING_TIER_TOKENS == 272000


def _compaction_row(step, index, *, text="I plan to keep gathering.", status="completed", error=None):
    return {"record_type": "step", "step": step, "agent_id": -1, "action_name": "compaction",
            "model_response": True, "tokens_prompt": 26000, "tokens_completion": 300,
            "inference_wall_ms": 2500.0, "clock_billed": False, "compaction_index": index,
            "summary_text": text, "summary_status": status, "summary_error": error}


def test_compaction_summaries_ok_pass_fail_skip(tmp_path):
    row = _row("terra_L1_paused", 1)
    row["compaction_mode"] = "tokens"
    row["context_budget_tokens"] = 20000
    steps = [_step(i, i + 1) for i in range(4)]
    _write_rows(tmp_path, [row])
    _write_trace(tmp_path, row, steps)
    pred = _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "compaction_summaries_ok")
    assert pred["status"] == "SKIP", pred
    steps.append(_compaction_row(4, 1))
    steps.append(_compaction_row(5, 2))
    _write_trace(tmp_path, row, steps)
    pred = _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "compaction_summaries_ok")
    assert pred["status"] == "PASS" and pred["evaluated"] == 1, pred
    steps.append(_compaction_row(6, 3, text=pc.SUMMARY_FALLBACK, status="error", error="timed out"))
    steps.append(_compaction_row(7, 4, text="Cut", status="incomplete"))
    _write_trace(tmp_path, row, steps)
    pred = _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "compaction_summaries_ok")
    assert pred["status"] == "FAIL", pred
    assert "compaction 3" in pred["detail"] and "fallback text" in pred["detail"] and "timed out" in pred["detail"]
    assert "compaction 4: incomplete" in pred["detail"]
    row["compaction_mode"] = "turns"
    _write_rows(tmp_path, [row])
    assert _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "compaction_summaries_ok")["status"] == "SKIP"


def test_replay_clock_counts_compaction_rows_as_billed(tmp_path):
    row = _row("terra_L1_replay_f1", 1, cadence_arm="replay_f1", latency_replay_rate=2.0,
               latency_replay_total_ticks=14)
    steps = [_step(i, i + 1, wall_ms=1500.0, adv=3) for i in range(3)]
    for s in steps:
        s["clock_billed"] = True
        s["latency_advanced_ticks"] = 3
    steps.append({"record_type": "step", "step": 3, "agent_id": -1, "action_name": "compaction",
                  "model_response": True, "tokens_prompt": 26000, "tokens_completion": 300,
                  "inference_wall_ms": 2500.0, "latency_advanced_ticks": 5, "clock_billed": True})
    _write_rows(tmp_path, [row])
    _write_trace(tmp_path, row, steps)
    pred = _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "replay_clock_reconciles")
    assert pred["status"] == "PASS", pred


def test_cost_and_cache_predicates_skip_under_the_local_basis(tmp_path):
    rows = [dict(_row("terra_L1_paused", 1, cost_usd=0.0, tokens_cached=0, tokens_cache_write=0),
                 pricing_basis="local", compaction_mode="tokens")]
    _write_rows(tmp_path, rows)
    (tmp_path / "manifest.json").write_text(json.dumps({"llm_instrument": {"provider": "local"}}))
    cost = pc.check_cost_within_projection(rows, AMENDMENT1, tmp_path)
    assert cost["status"] == pc.SKIP and "local pricing basis" in cost["detail"]
    band = pc.check_stateless_cache_band(rows, tmp_path, AMENDMENT1)
    assert band["status"] == pc.SKIP and "local provider" in band["detail"]
    # A paid row is still evaluated (not skipped for the local reason).
    paid = [dict(_row("terra_L1_paused", 1), pricing_basis="bedrock_list")]
    _write_rows(tmp_path, paid)
    (tmp_path / "manifest.json").write_text(json.dumps({"llm_instrument": {"provider": "mantle"}}))
    assert "local pricing basis" not in pc.check_cost_within_projection(paid, AMENDMENT1, tmp_path)["detail"]


def test_context_budget_fails_on_zero_prompt_turn_rows(tmp_path):
    row = _row("terra_L1_paused", 1)
    row["compaction_mode"] = "tokens"
    row["context_budget_tokens"] = 20000
    steps = [_step(i, i + 1) for i in range(5)]
    for s in steps:
        s["model_response"] = True
        s["tokens_prompt"] = 15000
    # A compaction row whose summary call failed legitimately carries zero.
    steps.append({"record_type": "step", "step": 5, "agent_id": -1, "action_name": "compaction",
                  "model_response": True, "tokens_prompt": 0, "tokens_completion": 0,
                  "summary_failed": True, "inference_wall_ms": 100.0, "clock_billed": False})
    _write_rows(tmp_path, [row])
    _write_trace(tmp_path, row, steps)
    pred = _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "context_budget_respected")
    assert pred["status"] == "PASS", pred
    steps[1]["tokens_prompt"] = 0
    _write_trace(tmp_path, row, steps)
    pred = _by_name(pc.run_preflight(tmp_path, AMENDMENT1), "context_budget_respected")
    assert pred["status"] == "FAIL" and "zero prompt tokens" in pred["detail"], pred


def test_scenario_partial_and_timeout_are_disclosed_terminal_outcomes():
    for outcome in ('partial', 'timeout'):
        row = _row('luna_RECOVERY_replay_f1', 42, outcome=outcome)
        assert pc.check_terminal_or_disclosed_cap([row])['status'] == 'FAIL'
        row['mode'] = 'scenario'
        assert pc.check_terminal_or_disclosed_cap([row])['status'] == 'PASS'
