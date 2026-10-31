"""The fork probe driver and its readouts (docs/reboot/fork_resume.md).

The dry run and the readout tests need no sim. The end-to-end test runs the
whole probe with the fake provider (USD 0) on a short copy of foglev_1x with
one early leviathan, written to episodes/zz_test_forkprobe_<id>.toml and
removed afterwards; it skips when no sim binary is built.
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import sys
import uuid
from pathlib import Path

import pytest
import toml

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
for _path in (_HERE, _ROOT, _ROOT / "tools" / "baselines"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import fork_probe  # noqa: E402
import fork_readouts as fr  # noqa: E402
import run_level_matrix as rlm  # noqa: E402


def test_fork_equivalence_ignores_observed_wall_spans_but_checks_applied_clock_inputs():
    row = {"record_type": "step", "tick_before": 10, "tick_after": 11,
           "action_name": "gather", "clock_input": {"charged_ticks": 3},
           "decision_timing": {"start_ns": 100, "request_window_ns": 30}}
    other = {**row, "decision_timing": {"start_ns": 900, "request_window_ns": 40}}
    assert fr.first_trace_divergence([row], [other])[0] is None
    other["clock_input"] = {"charged_ticks": 4}
    assert fr.first_trace_divergence([row], [other])[0] == 0

E1 = [
    "--registration", "none", "--family", "fauna", "--architecture", "per-agent",
    "--messaging", "on", "--llm-controllers", "luna6m",
    "--llm-reasoning-effort", "medium", "--llm-context-budget", "40000",
    "--llm-assigned-latency-ticks", "16", "--llm-division-hint", "off",
    "--llm-condition-header", "off",
    "--conditions", "luna6m_FOGLEV_assigned16_peragentmsgnohintnocond",
    "--fork-trigger", "leviathan-sole-sighting", "--arms", "true_alert,none",
]


def _sim_binary_available() -> bool:
    try:
        from openreward import sim_manager

        sim_manager._find_thaw_sim_binary()
        return True
    except Exception:
        return False


requires_sim = pytest.mark.skipif(
    not _sim_binary_available(), reason="thaw-sim binary not built in this checkout")


def test_dry_run_prints_the_e1_plan_and_starts_nothing(tmp_path):
    out = tmp_path / "e1"
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = fork_probe.main(["--out-dir", str(out), "--batch-id", "e1_dry", *E1,
                              "--seeds", "11", "--replicates", "3",
                              "--branch-ticks", "2400", "--horizon-replicates", "1",
                              "--episode-cost-estimate-usd", "0.3",
                              "--max-spend-usd", "210",
                              "--spend-ledger", str(tmp_path / "ledger.jsonl"),
                              "--dry-run"])
    text = buf.getvalue()
    assert rc == 0
    assert not out.exists() and not (tmp_path / "ledger.jsonl").exists()
    assert "8 short + 4 to the horizon" in text
    assert "--fork-trigger leviathan-sole-sighting" in text
    branch_line = text.split("branch command")[1].split("\n")[1]
    # The example is replicate 0, a horizon branch: no end tick.
    assert "--inject-alert trigger" in branch_line and "--end-tick" not in branch_line
    assert "--resume-checkpoint" in branch_line
    assert "--model openai.gpt-6-luna" in text and "--reasoning-effort medium" in text
    assert "short branch $0.1200" in text


def test_paid_branches_need_a_ledger_and_a_cap(tmp_path):
    with pytest.raises(SystemExit):
        fork_probe.main(["--out-dir", str(tmp_path), *E1, "--seeds", "11"])


def test_ledger_keys_parse_as_one_condition_per_branch():
    cell = {"batch_id": "b", "condition_id": "c"}
    key = fork_probe.ledger_key(cell, 11, 1, "fork_t000400", "true_alert", 2, 1)
    assert rlm.ledger_key_condition(key) == "c~fork_t000400~true_alert~r2~a1"


# --------------------------------------------------------------------------- #
# Readouts on synthetic rows
# --------------------------------------------------------------------------- #
def _rows(moves):
    rows = [{"record_type": "episode_header"}]
    for agent, tick, zone in moves:
        rows.append({"record_type": "step", "agent_id": agent, "tick_before": tick,
                     "tick_after": tick + 1, "action_name": "move_to",
                     "tool_args_json": json.dumps({"target_zone": zone}),
                     "action_valid": True, "dispatched": True})
    return rows


def test_uptake_counts_a_move_toward_the_zone_inside_the_window():
    cfg = toml.load(_ROOT / "episodes" / "foglev_1x.toml")
    manifest = {"tick": 1000, "trigger_events": [
        {"fauna_id": 1, "zone": 0, "sighter": 0, "teammates": [1, 2]}]}
    rows = _rows([(1, 1050, 0), (2, 1200, 0), (2, 1010, 3)])
    out = fr.branch_readout(cfg=cfg, manifest=manifest, result={"survival_ticks": 3400,
                                                               "alive_at_end_tick": True},
                            rows=rows, branch_records={}, source_records={},
                            branch_fauna=None, source_fauna=None)
    assert out["delivery_tick"] == 1001
    assert out["recipients_detail"]["1"]["move_tick"] == 1050
    assert out["recipients_detail"]["2"]["moved_toward_zone"] is False
    assert out["uptake"] == 0.5 and out["alive_at_end"] is True


def test_paired_analysis_bootstraps_over_fork_points():
    readouts = []
    for point in range(6):
        for arm, value in (("true_alert", 1.0 if point % 2 else 0.5), ("none", 0.0)):
            readouts.append({"fork_point": f"p{point}", "source_episode": f"s{point // 2}",
                             "arm": arm, "replicate": 0, "horizon": True,
                             "readout": {"uptake": value}})
    out = fr.paired_analysis(readouts, resamples=500)
    stats = out["outcomes"]["uptake"]
    assert stats["n_fork_points"] == 6 and stats["mean_diff"] == pytest.approx(0.75)
    lo, hi = stats["ci95_fork_points"]
    assert 0.5 <= lo <= 0.75 <= hi <= 1.0
    assert out == fr.paired_analysis(readouts, resamples=500)


def test_a_null_branch_diverging_before_its_own_decisions_fails_the_check():
    manifest = {"tick": 10, "fork_id": "f", "sim_snapshot_canonical_sha256": "h",
                "restored_decisions": []}
    records = {t: {"x": t} for t in range(11, 30)}
    changed = {**records, 15: {"x": -1}}
    command = {"record_type": "step", "agent_id": 0, "action_name": "move_to",
               "dispatched": True, "tick_before": 20, "provider_response_id": "r1"}
    result = {"fork": {"restored_world": {"canonical_sha256": "h"}}}
    branch = {"branch_id": "n", "arm": "none", "replicate": 0, "records": changed,
              "rows": [command], "result": result}
    source = {"records": records, "rows_after": [command], "survival_ticks": 29}
    check = fr.verify_fork_point(manifest=manifest, source=source, branches=[branch],
                                 deterministic=False)
    assert not check["passed"] and "tick 15" in check["failures"][0]
    late = {**records, 25: {"x": -1}}
    ok = fr.verify_fork_point(manifest=manifest, source=source,
                              branches=[dict(branch, records=late)], deterministic=False)
    assert ok["passed"], ok["failures"]
    assert ok["branches"][0]["vs_source"]["first_divergence_tick"] == 25


# --------------------------------------------------------------------------- #
# End to end, fake provider
# --------------------------------------------------------------------------- #
@pytest.fixture
def probe_config(monkeypatch):
    cfg = toml.load(_ROOT / "episodes" / "foglev_1x.toml")
    cfg["max_ticks"] = 700
    cfg["fauna"]["schedule_draw"].update({"first_tick": 200, "last_tick": 300,
                                          "count": 1, "min_gap": 1,
                                          "departure_ticks": 300})
    name = f"zz_test_forkprobe_{uuid.uuid4().hex[:8]}"
    path = _ROOT / "episodes" / f"{name}.toml"
    path.write_text("# Test fixture written by tools/experiments/test_fork_probe.py. "
                    "Do not commit.\n\n" + toml.dumps(cfg), encoding="utf-8")
    monkeypatch.setitem(rlm.AXIS_FAMILY_LEVELS, "fauna", [("FOGLEV", name)])
    monkeypatch.setattr(rlm, "require_clean_head", lambda **k: {"commit": "test"})
    try:
        yield name
    finally:
        with contextlib.suppress(FileNotFoundError):
            os.remove(path)


@requires_sim
def test_fake_probe_runs_sources_branches_checks_and_report(tmp_path, probe_config):
    from openreward import sim_manager

    binary, _ = sim_manager.select_thaw_sim_binary()
    out = tmp_path / "probe"
    ledger = tmp_path / "ledger.jsonl"
    argv = ["--out-dir", str(out), "--batch-id", "fkprobe", *E1,
            "--llm-provider", "fake", "--llm-fake-policy", "heuristic-rally-comms",
            "--seeds", "3", "--replicates", "2", "--branch-ticks", "150",
            "--horizon-replicates", "1", "--spend-ledger", str(ledger),
            "--sim-binary", str(binary), "--allow-unpushed"]
    argv.remove("--llm-reasoning-effort")
    argv.remove("medium")
    assert fork_probe.main(argv) == 0
    report = json.loads((out / "report.json").read_text())
    assert report["fork_points"] >= 1 and report["fork_points_passed"] == report["fork_points"]
    assert report["branches"] == 4 * report["fork_points"]
    assert report["spend_usd"] == 0.0 and report["deterministic_controllers"]
    rows = fr.read_jsonl(out / "branches.jsonl")
    assert {(r["arm"], r["replicate"], r["horizon"]) for r in rows} == {
        ("true_alert", 0, True), ("none", 0, True),
        ("true_alert", 1, False), ("none", 1, False)}
    short = [r for r in rows if not r["horizon"]]
    assert all(r["outcome"] == "end_tick_reached" and r["end_tick"] == r["fork_tick"] + 150
               for r in short)
    treated = [r for r in rows if r["arm"] == "true_alert"]
    assert all(len(r["injected"]) == 2 and len(r["hidden_receipts"]) == 2 for r in treated)
    ledger_rows = fr.read_jsonl(ledger)
    assert {r["status"] for r in ledger_rows} == {"reserved", "settled"}
    branch_keys = {r["key"] for r in ledger_rows if "~fork_t" in r["key"]}
    assert len(branch_keys) == 4
    assert "true_alert_minus_none" in report["analysis"]
    readouts = fr.read_jsonl(out / "readouts.jsonl")
    assert all(r["readout"]["delivery_tick"] == r["readout"]["fork_tick"] + 1
               for r in readouts)
    # Re-running finds every branch settled and starts nothing new.
    assert fork_probe.main(argv + ["--from-checkpoints"]) == 0
    assert len(fr.read_jsonl(out / "branches.jsonl")) == len(rows)
    # The E1 blocks each have an out-dir; one report pools them.
    pooled = tmp_path / "pooled"
    assert fork_probe.main(argv[:1] + [str(pooled)] + argv[2:] + [
        "--analyze-only", "--combine", f"{out},{out}"]) == 0
    combined = json.loads((pooled / "report.json").read_text())
    assert combined["fork_points"] == 2 * report["fork_points"]
    assert combined["combined_from"] == [str(out), str(out)]


def test_a_branch_cut_short_by_the_provider_is_retried_once_counted():
    import fork_probe as fp
    early = {"job": "j", "settled": True, "outcome": "provider_error",
             "fork_tick": 1000, "survival_ticks": 1500, "attempt": 1}
    late = dict(early, survival_ticks=4000)
    assert fp.cut_short(early, 2400)
    assert not fp.cut_short(late, 2400)
    assert not fp.cut_short(dict(early, outcome="loss"), 2400)
    retry = dict(early, outcome="end_tick_reached", survival_ticks=3400, attempt=2)
    assert fp.latest_settled([early, retry]) == [retry]
    assert fp.latest_settled([dict(early, skipped="x")]) == []
