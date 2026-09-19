"""Tests for behavior_corpus: listing parse, bulk index, classification."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import behavior_corpus as bc  # noqa: E402


LISTING = """2026-09-08 10:00:00      12439 thaw-experiments/misc/seed-x/seed_x/manifest.json
2026-09-08 10:00:00       1000 thaw-experiments/misc/seed-x/seed_x/summary.jsonl
2026-09-08 10:00:00    4008349 thaw-experiments/misc/seed-x/seed_x/terra_LATSTRESS_replay_f3/traces/terra_LATSTRESS_replay_f3_s201_a1.jsonl
2026-09-08 10:00:00     428802 thaw-experiments/misc/seed-x/seed_x/terra_LATSTRESS_replay_f3/metrics/terra_LATSTRESS_replay_f3_s201_a1.bin
2026-09-08 10:00:00      60804 thaw-experiments/misc/seed-x/seed_x/terra_LATSTRESS_replay_f3/logs/terra_LATSTRESS_replay_f3_s201_a1.log
2026-09-08 10:00:00    4000000 thaw-experiments/misc/seed-x/seed_x/terra_LATSTRESS_replay_f3/traces/terra_LATSTRESS_replay_f3_s0_a1.jsonl
2026-08-29 12:59:40      83848 thaw-experiments/corrected/phase12_scripted_1x_v1/heuristic_L1_k8/logs/heuristic_L1_k8_s1_a1.log
2026-08-29 12:59:42    2192564 thaw-experiments/corrected/phase12_scripted_1x_v1/heuristic_L1_k8/metrics/heuristic_L1_k8_s1_a1.bin
"""


def make_corpus(tmp_path):
    batch = tmp_path / "misc" / "seed-x" / "seed_x"
    batch.mkdir(parents=True)
    manifest = {
        "batch_id": "seed-x", "created": "2026-09-07T10:55:00+00:00",
        "controllers": {"llm": {"terra": "openai.gpt-5.6-terra"}},
        "cadence_grid": {"llm_replay_rates": [2.0, 4.0, 8.0, 16.0], "jitter_cv": 0.5},
        "llm_instrument": {"endpoint": "mantle"},
        "git": {"commit": "a35e5097deadbeef"},
        "runtime": {"simulator_sha256": "d39c71f491bfaddd", "simulator_path": "/x/thaw-sim-d39c71f491bf"},
    }
    (batch / "manifest.json").write_text(json.dumps(manifest))
    rows = [
        {"batch_id": "seed-x", "condition_id": "terra_LATSTRESS_replay_f3", "controller": "terra",
         "stratum": "llm", "level": "LATSTRESS", "config": "latstress_1x", "cadence_arm": "replay_f3",
         "latency_replay_rate": 8.0, "reasoning_effort": "low", "seed": 201, "attempt": 1,
         "outcome": "loss", "survival_fraction": 0.7, "served_model": "openai.gpt-5.6-terra",
         "run_id": "seed-x/terra_LATSTRESS_replay_f3/seed-201", "config_sha256": "525446ff"},
        {"batch_id": "seed-x", "condition_id": "terra_LATSTRESS_replay_f3", "controller": "terra",
         "stratum": "llm", "level": "LATSTRESS", "config": "latstress_1x", "cadence_arm": "replay_f3",
         "latency_replay_rate": 8.0, "reasoning_effort": "low", "seed": 0, "attempt": 1,
         "outcome": "win", "survival_fraction": 1.0, "served_model": "openai.gpt-5.6-terra"},
    ]
    (batch / "summary.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    (batch / "run_status.json").write_text(json.dumps({"completed": False, "cap_hit": True}))
    corrected = tmp_path / "corrected" / "phase12_scripted_1x_v1"
    corrected.mkdir(parents=True)
    (corrected / "manifest.json").write_text(json.dumps({"batch_id": "corrected_phase12_scripted_1x_v1", "runtime": {"simulator_sha256": "c10c83512348"}}))
    (corrected / "summary.jsonl").write_text(json.dumps({
        "batch_id": "corrected_phase12_scripted_1x_v1", "condition_id": "heuristic_L1_k8", "controller": "heuristic",
        "stratum": "scripted", "level": "L1", "config": "level1_1x", "cadence_arm": "k8",
        "cadence_nominal": {"k": 8}, "seed": 1, "attempt": 1, "outcome": "win", "survival_fraction": 1.0}) + "\n")
    listing = tmp_path / "listing.txt"
    listing.write_text(LISTING)
    return tmp_path, listing


def test_parse_listing_and_bulk_index(tmp_path):
    _, listing = make_corpus(tmp_path)
    parsed = bc.parse_listing(listing)
    assert len(parsed) == 8
    bulk = bc.bulk_index(parsed)
    unit = ("misc/seed-x/seed_x", "terra_LATSTRESS_replay_f3", 201, 1)
    assert set(k for k in bulk[unit] if not k.startswith("_")) == {"traces", "metrics", "logs"}
    assert bulk[("corrected/phase12_scripted_1x_v1", "heuristic_L1_k8", 1, 1)]["logs"][1] == 83848


def test_build_index_classifies_keeper_and_scripted(tmp_path):
    corpus, listing = make_corpus(tmp_path)
    out = tmp_path / "index"
    summary = bc.build_index(corpus, listing, out, None)
    assert summary["batches"] == 2
    rows = list(__import__("csv").DictReader(open(out / "episodes.csv")))
    by_unit = {r["unit_id"]: r for r in rows}
    keeper = by_unit["misc/seed-x/seed_x/terra_LATSTRESS_replay_f3/s201_a1"]
    assert keeper["era"] == "keeper" and keeper["keeper_cell"] == "True"
    assert keeper["replay_rate_hz"] == "8.0" and keeper["model"] == "openai.gpt-5.6-terra"
    assert keeper["has_trace"] == "True" and keeper["has_bin"] == "True"
    seed0 = by_unit["misc/seed-x/seed_x/terra_LATSTRESS_replay_f3/s0_a1"]
    assert seed0["keeper_cell"] == "False" and seed0["tier"] == "keeper_extra"
    assert seed0["read_set"] == "True" and seed0["has_bin"] == "False"
    scripted = by_unit["corrected/phase12_scripted_1x_v1/heuristic_L1_k8/s1_a1"]
    assert scripted["era"] == "corrected" and scripted["stratum"] == "scripted"
    assert scripted["interval_k"] == "8"
    text = (out / "inconsistencies.md").read_text()
    assert "stopped at spend cap" in text
    assert (out / "coverage.md").exists()


def test_orphan_trace_becomes_unit(tmp_path):
    corpus, listing = make_corpus(tmp_path)
    extra = listing.read_text() + "2026-09-08 10:00:00 100 thaw-experiments/misc/seed-x/seed_x/terra_LATSTRESS_replay_f3/traces/terra_LATSTRESS_replay_f3_s202_a1.jsonl\n"
    listing.write_text(extra)
    out = tmp_path / "index"
    bc.build_index(corpus, listing, out, None)
    rows = list(__import__("csv").DictReader(open(out / "episodes.csv")))
    orphan = [r for r in rows if r["seed"] == "202"]
    assert len(orphan) == 1 and orphan[0]["tier"] == "orphan" and orphan[0]["read_set"] == "True"
