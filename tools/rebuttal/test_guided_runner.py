"""Offline tests for the preregistered guided experiment runner."""

from __future__ import annotations

import unittest
from types import SimpleNamespace

from tools.rebuttal.run_guided_matrix import condition_id, phase_specs


class GuidedRunnerTest(unittest.TestCase):
    def args(self, phase, rates=None):
        return SimpleNamespace(phase=phase, rates=rates)

    def test_canonical_condition_ids(self):
        self.assertEqual(
            condition_id(60, True), "terra_dp_guided_60hz_paused"
        )
        self.assertEqual(
            condition_id(24, False), "terra_dp_guided_24hz_continuous"
        )

    def test_smoke_is_exactly_one_paused_seed(self):
        self.assertEqual(phase_specs(self.args("smoke")), [(60, 0, True)])

    def test_pilot_is_preregistered_seed_zero_grid(self):
        self.assertEqual(
            phase_specs(self.args("pilot")),
            [
                (16, 0, False),
                (24, 0, False),
                (32, 0, False),
                (40, 0, False),
            ],
        )

    def test_confirmation_is_two_rates_and_ten_held_out_seeds(self):
        specs = phase_specs(self.args("confirmation", [24, 32]))
        self.assertEqual(len(specs), 20)
        self.assertEqual({seed for _, seed, _ in specs}, set(range(1, 11)))

    def test_confirmation_rejects_wrong_rate_count(self):
        with self.assertRaisesRegex(ValueError, "exactly two"):
            phase_specs(self.args("confirmation", [24]))


if __name__ == "__main__":
    unittest.main()

