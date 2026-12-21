"""Offline tests for the radio bank generator's command line."""

from __future__ import annotations

import contextlib
import importlib.util
import io
import os
from pathlib import Path
import unittest
from unittest import mock

SPEC = importlib.util.spec_from_file_location(
    "radio_generate", Path(__file__).with_name("generate.py")
)
generate = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(generate)


class ParseArgsTest(unittest.TestCase):
    def test_lore_and_cast_required_without_env(self):
        env = {k: v for k, v in os.environ.items() if not k.startswith("THAW_RADIO_")}
        with mock.patch.dict(os.environ, env, clear=True):
            with contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit):
                    generate.parse_args([])
                with self.assertRaises(SystemExit):
                    generate.parse_args(["--lore", "/x"])
            args = generate.parse_args(["--lore", "/x", "--cast", "/y/cast.env"])
        self.assertEqual(args.lore, Path("/x"))
        self.assertEqual(args.cast, Path("/y/cast.env"))

    def test_env_vars_supply_defaults(self):
        env = {"THAW_RADIO_LORE": "/lore", "THAW_RADIO_CAST": "/cast.env"}
        with mock.patch.dict(os.environ, env):
            args = generate.parse_args([])
            self.assertEqual(args.lore, Path("/lore"))
            self.assertEqual(args.cast, Path("/cast.env"))
            args = generate.parse_args(["--cast", "/other.env"])
            self.assertEqual(args.cast, Path("/other.env"))


if __name__ == "__main__":
    unittest.main()
