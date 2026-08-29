"""Unit tests for deterministic simulator binary selection."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from openreward.sim_manager import SimManager, _find_thaw_sim_binary


class SimulatorBinarySelectionTest(unittest.TestCase):
    def test_explicit_binary_override_is_resolved_and_selected(self):
        with tempfile.TemporaryDirectory() as tmp:
            binary = Path(tmp) / "thaw-sim"
            binary.write_text("#!/bin/sh\n")
            binary.chmod(0o755)
            with mock.patch.dict(
                os.environ, {"THAW_SIM_BINARY": str(binary)}, clear=False
            ):
                self.assertEqual(_find_thaw_sim_binary(), str(binary.resolve()))

    def test_invalid_explicit_binary_fails_without_fallback(self):
        with mock.patch.dict(
            os.environ,
            {"THAW_SIM_BINARY": "/does/not/exist/thaw-sim"},
            clear=False,
        ):
            with self.assertRaisesRegex(FileNotFoundError, "THAW_SIM_BINARY"):
                _find_thaw_sim_binary()

    def test_metrics_path_can_be_isolated_per_controller_process(self):
        with mock.patch.dict(
            os.environ,
            {"THAW_METRICS_PATH": "/tmp/thaw-test-metrics.bin"},
            clear=False,
        ):
            manager = SimManager("level0_1x")
        self.assertEqual(
            manager._metrics_path, "/tmp/thaw-test-metrics.bin"
        )


if __name__ == "__main__":
    unittest.main()
