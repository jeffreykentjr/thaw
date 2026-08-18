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
        self.assertEqual(len(factorial.SPECS), 4)
        self.assertEqual(
            {
                (spec.scientists, spec.drains)
                for spec in factorial.SPECS
            },
            {
                (scientists, drains)
                for scientists in (2, 4)
                for drains in ("asymmetric", "symmetric")
            },
        )

    def test_dropped_graph_factor_is_absent(self):
        self.assertFalse(hasattr(factorial, "RICHER_ROUTES"))
        self.assertFalse(hasattr(factorial.SPECS[0], "graph"))
        for spec in factorial.SPECS:
            self.assertNotIn("richer", spec.filename)
            self.assertNotIn("base", spec.filename)

    def test_generation_writes_and_verifies_all_four_configs(self):
        generated = factorial.generate_configs(
            factorial.BASE_CONFIG,
            self.output_dir,
        )
        verified = factorial.verify_matrix(
            factorial.BASE_CONFIG,
            self.output_dir,
        )
        self.assertEqual(set(generated), set(verified))
        self.assertEqual(len(verified), 4)

    def test_checked_in_matrix_verifies(self):
        verified = factorial.verify_matrix()
        self.assertEqual(len(verified), 4)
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
                # The dropped graph factor never added routes; every config
                # keeps the base route set untouched.
                self.assertEqual(config["map"]["routes"], base_routes)
                factorial.verify_config(self.base, config, spec)

    def test_verifier_rejects_undeclared_scalar_change(self):
        spec = factorial.FactorialSpec(4, "symmetric")
        candidate = factorial.build_config(self.base, spec)
        candidate["params"]["movement_speed"] = 0.75
        with self.assertRaisesRegex(
            factorial.VerificationError,
            r"\$\.params\.movement_speed",
        ):
            factorial.verify_config(self.base, candidate, spec)

    def test_verifier_rejects_unexpected_extra_route(self):
        spec = factorial.FactorialSpec(2, "asymmetric")
        candidate = factorial.build_config(self.base, spec)
        candidate["map"]["routes"].append(
            {
                "route_id": 99,
                "zone_a": 1,
                "zone_b": 3,
                "initial_traversable": True,
                "base_traversal_cost": 1.0,
                "initial_terrain": "frozen",
            }
        )
        with self.assertRaisesRegex(
            factorial.VerificationError,
            r"\$\.map\.routes: expected .* items",
        ):
            factorial.verify_config(self.base, candidate, spec)

    def test_verifier_rejects_wrong_scalar_type(self):
        spec = factorial.FactorialSpec(2, "asymmetric")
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
