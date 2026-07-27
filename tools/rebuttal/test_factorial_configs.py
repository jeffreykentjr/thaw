"""Tests for factorial configuration generation and structural verification."""

from __future__ import annotations

import copy
import tempfile
import unittest
from pathlib import Path

import toml

from tools.rebuttal import factorial_configs as factorial


class FactorialConfigsTest(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary_directory.cleanup)
        self.output_dir = Path(self.temporary_directory.name)
        self.base = factorial.load_config(factorial.BASE_CONFIG)

    def test_matrix_crosses_each_factor_exactly(self):
        self.assertEqual(len(factorial.SPECS), 8)
        self.assertEqual(
            {
                (spec.scientists, spec.drains, spec.graph)
                for spec in factorial.SPECS
            },
            {
                (scientists, drains, graph)
                for scientists in (2, 4)
                for drains in ("asymmetric", "symmetric")
                for graph in ("base", "richer")
            },
        )

    def test_generation_writes_and_verifies_all_eight_configs(self):
        generated = factorial.generate_configs(
            factorial.BASE_CONFIG,
            self.output_dir,
        )
        verified = factorial.verify_matrix(
            factorial.BASE_CONFIG,
            self.output_dir,
        )
        self.assertEqual(set(generated), set(verified))
        self.assertEqual(len(verified), 8)

    def test_checked_in_matrix_verifies(self):
        verified = factorial.verify_matrix()
        self.assertEqual(len(verified), 8)
        self.assertTrue(all(path.parent == factorial.OUTPUT_DIR for path in verified))

    def test_each_config_has_only_its_declared_factor_levels(self):
        factorial.generate_configs(factorial.BASE_CONFIG, self.output_dir)
        base_routes = self.base["map"]["routes"]
        base_rates = {
            lane: self.base["outpost"][lane]["drain_rate"]
            for lane in factorial.LANES
        }

        for spec in factorial.SPECS:
            with self.subTest(spec=spec):
                config = factorial.load_config(self.output_dir / spec.filename)
                self.assertEqual(config["agents"]["count"], spec.scientists)
                expected_rates = (
                    {
                        lane: factorial.SYMMETRIC_DRAIN_RATE
                        for lane in factorial.LANES
                    }
                    if spec.drains == "symmetric"
                    else base_rates
                )
                self.assertEqual(
                    {
                        lane: config["outpost"][lane]["drain_rate"]
                        for lane in factorial.LANES
                    },
                    expected_rates,
                )
                expected_routes = (
                    base_routes + list(factorial.RICHER_ROUTES)
                    if spec.graph == "richer"
                    else base_routes
                )
                self.assertEqual(config["map"]["routes"], expected_routes)
                factorial.verify_config(self.base, config, spec)

    def test_verifier_rejects_undeclared_scalar_change(self):
        spec = factorial.FactorialSpec(4, "symmetric", "richer")
        candidate = factorial.build_config(self.base, spec)
        candidate["params"]["movement_speed"] = 0.75
        with self.assertRaisesRegex(
            factorial.VerificationError,
            r"\$\.params\.movement_speed",
        ):
            factorial.verify_config(self.base, candidate, spec)

    def test_verifier_rejects_altered_richer_route(self):
        spec = factorial.FactorialSpec(2, "asymmetric", "richer")
        candidate = factorial.build_config(self.base, spec)
        candidate["map"]["routes"][-1]["base_traversal_cost"] = 2.0
        with self.assertRaisesRegex(
            factorial.VerificationError,
            r"\$\.map\.routes\[9\]\.base_traversal_cost",
        ):
            factorial.verify_config(self.base, candidate, spec)

    def test_verifier_rejects_wrong_scalar_type(self):
        spec = factorial.FactorialSpec(2, "asymmetric", "base")
        candidate = factorial.build_config(self.base, spec)
        candidate["agents"]["count"] = 2.0
        with self.assertRaisesRegex(
            factorial.VerificationError,
            "expected int, found float",
        ):
            factorial.verify_config(self.base, candidate, spec)

    def test_matrix_verifier_rejects_missing_and_extra_files(self):
        factorial.generate_configs(factorial.BASE_CONFIG, self.output_dir)
        (self.output_dir / factorial.SPECS[0].filename).unlink()
        extra = self.output_dir / f"{factorial.FILE_PREFIX}undeclared.toml"
        extra.write_text(toml.dumps(copy.deepcopy(self.base)), encoding="utf-8")
        with self.assertRaisesRegex(
            factorial.VerificationError,
            "missing:.*unexpected:",
        ):
            factorial.verify_matrix(factorial.BASE_CONFIG, self.output_dir)


if __name__ == "__main__":
    unittest.main()
