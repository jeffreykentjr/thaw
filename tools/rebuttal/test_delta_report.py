"""Tests for the B6 delta_report generator.

Builds tiny synthetic committed + fixed JSONL fixtures and checks the
reclassification counts, a delta computation, and the commit-window-vs-plain
rescue detection.
"""

from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import delta_report as dr


# ---------------------------------------------------------------------------
# Fixture builders
# ---------------------------------------------------------------------------


def committed_rec(agent, episode, sched, k, cv, seed, outcome, survival, reward=10.0):
    return {
        "family": "boundary",
        "agent": agent,
        "episode": episode,
        "schedule_mode": sched,
        "action_interval_ticks": k,
        "action_interval_jitter_cv": cv,
        "seed": seed,
        "status": "ok",
        "result": {
            "outcome": outcome,
            "survival_ticks": survival,
            "total_reward": reward,
            "win": outcome == "win",
        },
    }


def fixed_rec(agent, episode, sched, k, cv, seed, arm, outcome, survival, reward=10.0, gate=None):
    if gate is None:
        if k in (0, 0.0):
            gate = {"gate_active": False, "realized_mean_gap": None, "realized_cv": None, "missed_boundary_redraws": 0}
        else:
            gate = {"gate_active": True, "realized_mean_gap": 25.0, "realized_cv": 1.5, "missed_boundary_redraws": 1000}
    return {
        "family": "boundary",
        "agent": agent,
        "episode": episode,
        "schedule_mode": sched,
        "action_interval_ticks": k,
        "action_interval_jitter_cv": cv,
        "seed": seed,
        "arm": arm,
        "status": "ok",
        "result": {
            "outcome": outcome,
            "survival_ticks": survival,
            "total_reward": reward,
            "win": outcome == "win",
            "reward_attribution": "dispatch_time_v1+terminal",
            "gate": gate,
        },
    }


def build_committed():
    recs = []
    # Cell A: heuristic/route_phased/None/K=0/cv=0.0, deterministic-style, both loss
    recs.append(committed_rec("heuristic", "route_phased", None, 0, 0.0, 0, "loss", 11841))
    recs.append(committed_rec("heuristic", "route_phased", None, 0, 0.0, 7, "loss", 11841))
    # Cell B: heuristic/route_phased/None/K=10/cv=0.25, both win (win_rate 1.0)
    recs.append(committed_rec("heuristic", "route_phased", None, 10, 0.25, 0, "win", 18000))
    recs.append(committed_rec("heuristic", "route_phased", None, 10, 0.25, 7, "win", 18000))
    # Reclassification: route_interconnected died_unexpectedly cases
    #  - one at full horizon (36000) -> mislabeled win
    #  - one below horizon (real death)
    recs.append(committed_rec("heuristic", "route_interconnected", None, 10, 0.0, 0, "died_unexpectedly", 36000))
    recs.append(committed_rec("heuristic", "route_interconnected", None, 10, 0.0, 7, "died_unexpectedly", 20000))
    return recs


def build_fixed():
    recs = []
    # plain cell A (K=0, cv=0.0), single deterministic seed, loss -> matches committed A
    recs.append(fixed_rec("heuristic", "route_phased", None, 0, 0.0, 0, "plain", "loss", 11841))
    # plain cell B (K=10, cv=0.25): one win one loss -> win_rate 0.5 (committed was 1.0 -> delta -0.5)
    recs.append(fixed_rec("heuristic", "route_phased", None, 10, 0.25, 0, "plain", "win", 18000))
    recs.append(fixed_rec("heuristic", "route_phased", None, 10, 0.25, 1, "plain", "loss", 17000))
    # commit_window cell A (K=0, cv=0.0): WIN -> rescue vs plain collapse at K=0
    recs.append(fixed_rec("heuristic", "route_phased", None, 0, 0.0, 0, "commit_window", "win", 18000))
    return recs


def write_jsonl(path, recs):
    path.write_text("\n".join(json.dumps(r) for r in recs) + "\n")


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


def test_reclassification_counts():
    committed = build_committed()
    horizons = dr.build_horizons(dr.ok_records(committed))
    rc = dr.reclassify(committed, horizons)
    assert rc["outcomes"]["died_unexpectedly"] == 2
    # Only the survival==36000 death is at full horizon (mislabeled win).
    assert rc["full_horizon"] == 1
    assert rc["full_by_ep"]["route_interconnected"] == 1
    assert rc["outcomes"]["win"] == 2
    assert rc["outcomes"]["loss"] == 2


def test_fixed_no_died_and_status_ok():
    fixed = build_fixed()
    horizons = dr.build_horizons(dr.ok_records(fixed))
    rc = dr.reclassify(fixed, horizons)
    assert rc["died"] == 0
    assert rc["non_ok"] == 0
    assert rc["infra"] == 0


def test_delta_computation():
    committed = build_committed()
    fixed = build_fixed()
    committed_cells = dr.group_cells(dr.ok_records(committed))
    fixed_plain = [r for r in dr.ok_records(fixed) if dr.arm_of(r) == "plain"]
    fixed_plain_cells = dr.group_cells(fixed_plain)

    key_b = ("heuristic", "route_phased", None, 10, 0.25)
    c = committed_cells[key_b]
    f = fixed_plain_cells[key_b]
    assert c["win_rate"] == 1.0
    assert f["win_rate"] == 0.5
    delta = f["win_rate"] - c["win_rate"]
    assert abs(delta - (-0.5)) < 1e-9

    # cv=0 deterministic cell: single fixed seed, committed with two seeds, delta 0
    key_a = ("heuristic", "route_phased", None, 0, 0.0)
    assert dr.is_cv0(key_a) is True
    assert committed_cells[key_a]["win_rate"] == 0.0
    assert fixed_plain_cells[key_a]["win_rate"] == 0.0
    assert fixed_plain_cells[key_a]["n"] == 1  # single deterministic seed


def test_commit_window_rescue_detection():
    fixed = build_fixed()
    rows = dr.commit_window_vs_plain(dr.ok_records(fixed))
    by_key = {r["key"]: r for r in rows}
    key_a = ("heuristic", "route_phased", None, 0, 0.0)
    assert key_a in by_key
    row = by_key[key_a]
    assert row["rescue"] is True
    assert row["k0"] is True
    assert row["plain"]["win_rate"] == 0.0
    assert row["commit_window"]["win_rate"] == 1.0
    # survival distinguishes collapse (11841) from rescue (18000)
    assert row["plain"]["mean_survival"] == 11841
    assert row["commit_window"]["mean_survival"] == 18000


def test_verdicts_programmatic():
    committed = build_committed()
    fixed = build_fixed()
    committed_cells = dr.group_cells(dr.ok_records(committed))
    fixed_plain_cells = dr.group_cells([r for r in dr.ok_records(fixed) if dr.arm_of(r) == "plain"])
    fixed_cw_cells = dr.group_cells([r for r in dr.ok_records(fixed) if dr.arm_of(r) == "commit_window"])
    horizons = dr.build_horizons(dr.ok_records(committed) + dr.ok_records(fixed))
    rc_c = dr.reclassify(committed, horizons)
    rc_f = dr.reclassify(fixed, horizons)
    verdicts = dr.build_verdicts(committed_cells, fixed_plain_cells, fixed_cw_cells, rc_c, rc_f)
    by_claim = {v["claim"]: v for v in verdicts}
    assert by_claim["K=0 plain loses on route_phased (heuristic)"]["verdict"] == "survives"
    assert by_claim["commit_window wins at K=0 on route_phased (heuristic)"]["verdict"] == "survives"


def test_robust_to_missing_and_empty_fixed(tmp_path):
    # Missing file -> empty list, no crash.
    assert dr.load_jsonl(tmp_path / "does_not_exist.jsonl") == []

    committed = build_committed()
    cpath = tmp_path / "committed.jsonl"
    write_jsonl(cpath, committed)

    empty = tmp_path / "empty_fixed.jsonl"
    empty.write_text("")

    out = tmp_path / "delta_report.md"
    rc = dr.main([
        "--committed", str(cpath),
        "--fixed", str(empty),
        "--planned-k0", str(tmp_path / "no_planned.jsonl"),
        "--out", str(out),
    ])
    assert rc == 0
    text = out.read_text()
    # Committed-side reclassification still present.
    assert "## 1. Reclassification summary" in text
    assert "FIXED DATA PENDING" in text
    assert "## 6. Verdict table" in text


def test_partial_truncated_line_is_skipped(tmp_path):
    # A partially written final line (sweep still appending) must be skipped.
    fixed = build_fixed()
    path = tmp_path / "partial.jsonl"
    body = "\n".join(json.dumps(r) for r in fixed) + "\n" + '{"family": "boundary", "agent": "heur'
    path.write_text(body)
    recs = dr.load_jsonl(path)
    assert len(recs) == len(fixed)  # truncated line dropped, others intact


def test_end_to_end_report_sections(tmp_path):
    committed = build_committed()
    fixed = build_fixed()
    cpath = tmp_path / "committed.jsonl"
    fpath = tmp_path / "fixed.jsonl"
    write_jsonl(cpath, committed)
    write_jsonl(fpath, fixed)
    out = tmp_path / "report.md"
    dr.main(["--committed", str(cpath), "--fixed", str(fpath), "--out", str(out)])
    text = out.read_text()
    for header in [
        "## 1. Reclassification summary",
        "## 2. Per-cell win-rate table",
        "## 3. Boundary breakpoint shifts",
        "## 4. Requested-vs-realized cadence",
        "## 5. Commit-window vs plain",
        "## 6. Verdict table",
    ]:
        assert header in text, header
    # Rescue must be surfaced in the commit-window section.
    assert "RESCUE" in text
