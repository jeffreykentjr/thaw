"""Tests for tools/plot_latency_sweep.py realized-cadence loading (#184).

load_sweep must read result.gate.realized_mean_gap / realized_cv /
missed_boundary_redraws (the same pattern analyze_evidence.py uses) and
tolerate old records without gate metadata.
"""

import json
import sys
import tempfile
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))

from plot_latency_sweep import _cv_labels, load_sweep


def _record(*, K, cv, seed, gate=None, outcome="win"):
    result = {
        "outcome": outcome,
        "survival_ticks": 18000,
        "total_reward": 1.5,
        "mean_throughput": 0.01,
        "rate_limit_skips": 3,
    }
    if gate is not None:
        result["gate"] = gate
    return {
        "agent": "dp_replay",
        "episode": "route_phased",
        "action_interval_ticks": K,
        "action_interval_jitter_cv": cv,
        "schedule_mode": "exhaustive",
        "seed": seed,
        "status": "ok",
        "elapsed_seconds": 1.0,
        "result": result,
    }


class LoadSweepTest(unittest.TestCase):
    def write_summary(self, tmp_path, records):
        (tmp_path / "summary.jsonl").write_text(
            "".join(json.dumps(record) + "\n" for record in records)
        )

    def test_gate_metrics_are_loaded(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            gate = {
                "realized_mean_gap": 10.4,
                "realized_cv": 0.18,
                "missed_boundary_redraws": 2,
            }
            self.write_summary(
                tmp_path, [_record(K=10, cv=0.25, seed=1, gate=gate)]
            )
            df = load_sweep(tmp_path)
        self.assertEqual(df.loc[0, "realized_mean_gap"], 10.4)
        self.assertEqual(df.loc[0, "realized_cv"], 0.18)
        self.assertEqual(df.loc[0, "missed_boundary_redraws"], 2)

    def test_old_records_without_gate_metadata_load_as_none(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            self.write_summary(
                tmp_path, [_record(K=10, cv=0.25, seed=1, gate=None)]
            )
            df = load_sweep(tmp_path)
        self.assertIn("realized_mean_gap", df.columns)
        self.assertTrue(df["realized_mean_gap"].isna().all())
        self.assertTrue(df["realized_cv"].isna().all())
        self.assertTrue(df["missed_boundary_redraws"].isna().all())

    def test_non_dict_gate_is_tolerated(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            self.write_summary(
                tmp_path, [_record(K=10, cv=0.25, seed=1, gate=None)]
            )
            records = [_record(K=10, cv=0.25, seed=2)]
            records[0]["result"]["gate"] = "corrupt"
            with (tmp_path / "summary.jsonl").open("a") as handle:
                handle.write(json.dumps(records[0]) + "\n")
            df = load_sweep(tmp_path)
        self.assertTrue(df["realized_mean_gap"].isna().all())

    def test_cv_labels_carry_realized_values(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            self.write_summary(
                tmp_path,
                [
                    _record(
                        K=10,
                        cv=1.0,
                        seed=1,
                        gate={
                            "realized_mean_gap": 10.9,
                            "realized_cv": 0.31,
                            "missed_boundary_redraws": 0,
                        },
                    ),
                    _record(K=10, cv=0.0, seed=1, gate=None),
                ],
            )
            df = load_sweep(tmp_path)
        labels = _cv_labels(df)
        # The nominal cv=1.0 cell is relabeled with the realized cv the
        # clamped gate actually delivered.
        self.assertEqual(labels[1.0], "cv=1 (realized 0.31)")
        # Records without gate metadata keep the plain nominal label.
        self.assertEqual(labels[0.0], "cv=0")


if __name__ == "__main__":
    unittest.main()
