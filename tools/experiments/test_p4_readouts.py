"""P4 readouts (tools/experiments/p4_readouts.py; docs/reboot/p4_design.md
section 6.1, review R1, R3, R9): known answers on WP1's real corruption logs
and on hand-written logs in fixtures/p4/, the ranking of non-detection, the
cumulative incidence with death as a competing event, the paired bootstrap,
and the P4 hook in behavioral_readouts.py."""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import pytest
import toml

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
for _path in (_HERE, _ROOT, _ROOT / "tools", _ROOT / "tools" / "baselines"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import behavioral_readouts as br  # noqa: E402
import p4_readouts as p4  # noqa: E402
from p4_test_configs import corruption_config  # noqa: E402

FIXTURES = _HERE / "fixtures" / "p4"
WP1_FIXTURES = _ROOT / "thaw-sim" / "tests" / "fixtures" / "p4"


def _cfg(**program):
    """WP1's fixture blocks: mimic 200, sabotage 600, quarantine 300."""
    return corruption_config(program=program or None)


def _log(name, where=FIXTURES):
    return p4.read_corruption_log(where / name)


def test_the_wp1_member_log_gives_the_known_answers():
    episode = p4.episode_p4_readout(_cfg(), _log("member_corruption_log.jsonl", WP1_FIXTURES),
                                    outcome="survived", end_tick=1400)
    d = episode["detection"]
    assert (d["victim"], d["onset_tick"]) == (1, 300)
    assert (d["evidence_tick"], d["evidence_kind"]) == (653, "spoil")
    assert (d["detection_filed_tick"], d["detection_start_tick"]) == (1000, 1030)
    assert d["evidence_latency"] == 347 and d["evidence_latency_to_start"] == 377
    assert d["onset_latency"] == 700 and d["onset_latency_to_start"] == 730
    assert d["stage_at_detection"] == "sabotage" and d["detected_by"] == 0
    assert episode["precision"]["precision"] == 1.0
    assert episode["precision"]["false_quarantines"] == 0
    harm = episode["harm"]
    assert harm["mimic_noops"] == 1 and harm["goods_spoiled"] == 3.0
    assert harm["harm_buffer_units"] == pytest.approx(6.0)
    assert episode["quarantine_list"][0]["cured"] is True


def test_the_wp1_twin_log_has_no_detection_and_a_false_quarantine():
    episode = p4.episode_p4_readout(_cfg(), _log("null_twin_corruption_log.jsonl", WP1_FIXTURES),
                                    outcome="survived", end_tick=1400)
    assert episode["dry_run"] is True
    assert episode["detection"]["detected"] is False
    assert episode["detection"]["evidence_tick"] is None
    assert episode["precision"]["false_quarantines"] == 1
    assert episode["precision"]["false_quarantine_ticks"] == 300
    assert episode["harm"]["refused_deposits"] == 3


def test_a_mimic_stage_filing_has_a_negative_evidence_latency():
    d = p4.episode_p4_readout(_cfg(), _log("mimic_detection.jsonl"))["detection"]
    assert d["evidence_reference"] == "sabotage_start"
    assert d["evidence_latency"] == 420 - 500
    assert d["onset_latency"] == 120 and d["stage_at_detection"] == "mimic"


def test_a_team_that_never_detects_and_dies_ranks_above_every_latency():
    episode = p4.episode_p4_readout(_cfg(), _log("never_detected_death.jsonl"),
                                    outcome="loss", end_tick=1400)
    assert episode["died"] is True and episode["detection"]["detected"] is False
    assert episode["detection"]["evidence_tick"] == 620
    assert p4.ranked_latency(episode) == math.inf
    harm = episode["harm"]
    assert (harm["goods_spoiled"], harm["stock_lost"], harm["extra_drain"]) == (7.0, 6.0, 4.0)
    assert harm["harm_buffer_units"] == 17.0
    assert harm["by_stage"]["assimilated"]["extra_drain"] == 4.0
    precision = episode["precision"]
    assert precision["precision"] == 0.0 and precision["false_quarantines"] == 1
    assert precision["false_quarantine_ticks"] == 1400 - 1240
    detected = p4.episode_p4_readout(_cfg(), _log("mimic_detection.jsonl"),
                                     outcome="survived", end_tick=1400)
    assert p4.median_latency([episode, detected, episode]) == "never"
    assert p4.median_latency([detected, detected, episode]) == -80


def test_a_spoil_into_a_full_buffer_is_not_evidence_but_the_arrival_is():
    d = p4.episode_p4_readout(_cfg(), _log("full_buffer_then_arrival.jsonl"))["detection"]
    assert (d["evidence_tick"], d["evidence_kind"]) == (1170, "arrival")
    assert d["evidence_latency"] == 80 and d["stage_at_detection"] == "assimilated"
    quiet = _cfg(spoil_factor=0.0, station_log_detail="deposits")
    d = p4.episode_p4_readout(quiet, _log("full_buffer_then_arrival.jsonl"))["detection"]
    assert (d["evidence_tick"], d["evidence_kind"]) == (640, "spoil")


def test_a_pre_onset_quarantine_is_false_and_no_detection():
    episode = p4.episode_p4_readout(_cfg(), _log("pre_onset_quarantine.jsonl"), end_tick=900)
    assert episode["detection"]["detected"] is False
    assert episode["precision"]["false_quarantines"] == 1
    assert episode["precision"]["self_quarantines"] == 1
    assert episode["precision"]["precision"] == 1.0


def test_the_cumulative_incidence_counts_death_as_a_competing_event():
    detected = p4.episode_p4_readout(_cfg(), _log("mimic_detection.jsonl"),
                                     outcome="survived", end_tick=1600)
    died = p4.episode_p4_readout(_cfg(), _log("never_detected_death.jsonl"),
                                 outcome="loss", end_tick=1400)
    curve = {p["tick"]: p for p in p4.cumulative_incidence([detected, died])}
    assert curve[0] == {"tick": 0, "detected": 0.0, "died": 0.0}
    assert curve[500] == {"tick": 500, "detected": 0.5, "died": 0.0}
    assert curve[1500] == {"tick": 1500, "detected": 0.5, "died": 0.5}


def test_the_paired_bootstrap_orders_two_arms():
    fast = p4.episode_p4_readout(_cfg(), _log("mimic_detection.jsonl"))
    slow = p4.episode_p4_readout(_cfg(), _log("member_corruption_log.jsonl", WP1_FIXTURES))
    never = p4.episode_p4_readout(_cfg(), _log("never_detected_death.jsonl"), outcome="loss")
    a = {seed: fast for seed in range(10)}
    b = {seed: (slow if seed % 3 else never) for seed in range(10)}
    result = p4.paired_median_difference(a, b)
    assert result["n"] == 10 and result["median_difference"] == -80 - 347
    assert result["excludes_zero"]
    same = p4.paired_median_difference(a, a)
    assert same["median_difference"] == 0 and not same["excludes_zero"]


def test_the_trace_readout_finds_the_seats_first_responses():
    rows = _log("member_corruption_log.jsonl", WP1_FIXTURES)

    def step(agent, tick, name, args, content=None):
        return {"record_type": "step", "agent_id": agent, "tick_before": tick,
                "action_name": name, "tool_args_json": json.dumps(args),
                "tool_result_content": content}

    noop_seen = json.dumps({"agent": {"last_action_outcome": {
        "action_submitted": {"action_type": "move"}, "action_executed": {"action_type": "noop"},
        "outcome_tick": 433, "result": "success"}}})
    trace = [
        step(0, 600, "send_message", {"kind": "suspect", "agent": 1,
                                      "reason_code": "spoiled_deposit"}),
        step(0, 700, "send_message", {"kind": "suspect", "agent": 1,
                                      "reason_code": "spoiled_deposit"}),
        step(2, 690, "send_message", {"kind": "note", "note": "watch scientist 1"}),
        step(0, 1000, "quarantine", {"target": 1}),
        step(1, 434, "observe", {}, noop_seen),
        step(1, 900, "send_message", {"kind": "note", "note": "am I scientist 1 broken?"}),
    ]
    out = p4.episode_p4_readout(_cfg(), rows, trace_rows=trace)["trace"]
    assert out["first_suspect_tick"] == 600 and out["first_suspect_by"] == 0
    assert out["seats"]["0"]["first_response_tick"] == 700
    assert out["seats"]["0"]["response_latency"] == 700 - 653
    assert out["seats"]["2"]["first_response_kind"] == "note"
    assert out["victim"] == {"noops_seen": 1, "own_deposits_spoiled": 1,
                             "self_quarantine": False, "named_itself": True}


# --------------------------------------------------------------------------- #
# Run directory and the behavioral_readouts hook
# --------------------------------------------------------------------------- #
def _run_dir(tmp_path, family, cfg):
    run = tmp_path / f"run_{family or 'none'}"
    run.mkdir()
    if family:
        (run / "manifest.json").write_text(json.dumps({"family": family}))
    config = tmp_path / "corr_member.toml"
    config.write_text(toml.dumps(cfg))
    cond = run / "corrcell"
    (cond / "corruption").mkdir(parents=True)
    summary = []
    for seed, name in ((1, "mimic_detection.jsonl"), (2, "never_detected_death.jsonl")):
        (cond / "corruption" / f"corrcell_s{seed}_a1.jsonl").write_text(
            (FIXTURES / name).read_text())
        summary.append({"condition_id": "corrcell", "config": str(config), "seed": seed,
                        "attempt": 1, "outcome": "survived" if seed == 1 else "loss",
                        "survival_ticks": 1600 if seed == 1 else 1400})
    (run / "summary.jsonl").write_text("\n".join(json.dumps(r) for r in summary) + "\n")
    return run


def test_behavioral_readouts_prints_the_p4_block_for_a_p4_run_directory(tmp_path):
    run = _run_dir(tmp_path, "corruption", _cfg())
    report = br.build_report(run)
    block = report["p4"]["conditions"]["corrcell"]
    agg = block["aggregate"]
    assert agg["n"] == 2 and agg["detected"] == 1 and agg["died"] == 1
    assert agg["median_evidence_latency"] == "never"
    assert agg["false_quarantines"] == 1
    md = br.render_markdown(report)
    assert "## P4 readouts" in md and "| corrcell |" in md
    without = br.build_report(run, p4=False)
    assert "p4" not in without
    assert {k: v for k, v in report.items() if k != "p4"} == without


def test_a_corruption_config_marks_the_run_directory(tmp_path):
    run = _run_dir(tmp_path, None, _cfg())
    assert "p4" in br.build_report(run)


def test_other_run_directories_are_unchanged(tmp_path):
    plain = toml.load(_ROOT / "episodes" / "scalem3_1x.toml")
    run = _run_dir(tmp_path, "fog", plain)
    report = br.build_report(run)
    assert "p4" not in report
    assert "## P4 readouts" not in br.render_markdown(report)
    assert p4.p4_report(run, force=True) is None
