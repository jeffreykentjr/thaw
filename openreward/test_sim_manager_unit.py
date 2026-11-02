"""Unit tests for deterministic simulator binary selection."""

from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from openreward import sim_manager
from openreward.sim_manager import SimManager, _extra_sim_args, _find_thaw_sim_binary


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

    def test_absolute_materialized_scenario_path_is_loaded(self):
        with tempfile.TemporaryDirectory() as tmp:
            config = Path(tmp) / "scenario.toml"
            config.write_text("seed = 73\n")
            manager = SimManager(config)
            self.assertEqual(manager._parsed_config["seed"], 73)
            config.write_text("seed = 74\n")
            self.assertEqual(manager.config_source_text, "seed = 73\n")


    def test_extra_sim_args_are_shell_split(self):
        with mock.patch.dict(
            os.environ,
            {"THAW_SIM_EXTRA_ARGS": "--zmq-spectate tcp://127.0.0.1:9110 --spectate-name 'lat stress'"},
            clear=False,
        ):
            self.assertEqual(
                _extra_sim_args(),
                ["--zmq-spectate", "tcp://127.0.0.1:9110", "--spectate-name", "lat stress"],
            )

    def test_extra_sim_args_default_to_none(self):
        env = {k: v for k, v in os.environ.items() if k != "THAW_SIM_EXTRA_ARGS"}
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertEqual(_extra_sim_args(), [])

    def test_spectate_port_placeholder_is_substituted(self):
        with mock.patch.dict(
            os.environ,
            {"THAW_SIM_EXTRA_ARGS": "--zmq-spectate tcp://127.0.0.1:{spectate_port} --spectate-name x"},
            clear=False,
        ):
            self.assertEqual(
                _extra_sim_args(41234),
                ["--zmq-spectate", "tcp://127.0.0.1:41234", "--spectate-name", "x"],
            )
            # Without a port the placeholder is left as written.
            self.assertEqual(_extra_sim_args()[1], "tcp://127.0.0.1:{spectate_port}")


class _FakeProc:
    stderr = None
    returncode = None

    def poll(self):
        return None

    def send_signal(self, sig):
        self.returncode = -sig

    def wait(self, timeout=None):
        return self.returncode


class _FakeSim:
    """Popen stand-in: writes the --endpoints-file a real sim would, with
    ports it hands out itself, as the OS does for a wildcard bind."""

    next_port = 50000

    def __init__(self):
        self.launched = []

    def popen(self, cmd, **kwargs):
        self.launched.append(cmd)
        if "--endpoints-file" in cmd:
            endpoints = {}
            for name in ("obs", "act", "state", "ctrl"):
                endpoints[name] = f"tcp://127.0.0.1:{self._port()}"
            spectate = None
            if "--zmq-spectate" in cmd:
                spectate = cmd[cmd.index("--zmq-spectate") + 1]
                if spectate == "auto" or spectate.endswith(":*"):
                    spectate = f"tcp://127.0.0.1:{self._port()}"
            endpoints["spectate"] = spectate
            endpoints["pid"] = 1
            path = cmd[cmd.index("--endpoints-file") + 1]
            with open(path, "w") as f:
                json.dump(endpoints, f)
        return _FakeProc()

    def _port(self):
        _FakeSim.next_port += 1
        return _FakeSim.next_port


class SpectatePortPerSimTest(unittest.TestCase):
    """Each SimManager gets its own spectate port, so parallel sims do not
    collide on one --zmq-spectate endpoint."""

    announces = True

    def _start(self, extra_args):
        fake = _FakeSim()
        managers = []
        with mock.patch.dict(os.environ, {"THAW_SIM_EXTRA_ARGS": extra_args}, clear=False), \
                mock.patch.object(sim_manager, "_find_thaw_sim_binary", return_value="/bin/thaw-sim"), \
                mock.patch.object(sim_manager, "_warn_if_binary_stale"), \
                mock.patch.object(sim_manager, "_binary_announces_endpoints", return_value=self.announces), \
                mock.patch.object(sim_manager.subprocess, "Popen", side_effect=fake.popen), \
                mock.patch.object(sim_manager.time, "sleep"), \
                mock.patch.object(sim_manager.atexit, "register"), \
                mock.patch("sys.stderr") as stderr:
            for _ in range(2):
                manager = SimManager("level0_1x", realtime=False, synchronous=True)
                manager.start()
                managers.append(manager)
            ports = [manager.ports for manager in managers]
            for manager in managers:
                manager.stop()
        printed = "".join(str(c.args[0]) for c in stderr.write.call_args_list)
        return managers, fake.launched, printed, ports

    @staticmethod
    def _endpoint_in(cmd):
        return cmd[cmd.index("--zmq-spectate") + 1]

    def test_placeholder_gives_each_sim_its_own_endpoint(self):
        managers, launched, printed, ports = self._start(
            "--zmq-spectate tcp://127.0.0.1:{spectate_port} --spectate-name lat"
        )
        spectate_ports = [m.spectate_port for m in managers]
        self.assertTrue(all(isinstance(p, int) and p > 0 for p in spectate_ports))
        self.assertNotEqual(spectate_ports[0], spectate_ports[1])
        for manager, cmd, sim_ports in zip(managers, launched, ports):
            endpoint = f"tcp://127.0.0.1:{manager.spectate_port}"
            self.assertEqual(manager.spectate_endpoint, endpoint)
            # The sim is asked for a port the OS assigns, not a picked one.
            self.assertEqual(self._endpoint_in(cmd), "tcp://127.0.0.1:*")
            self.assertIn(f"thaw-sim spectate endpoint: {endpoint}", printed)
            self.assertNotIn(manager.spectate_port, sim_ports.values())
            self.assertNotIn("{spectate_port}", " ".join(cmd))

    def test_auto_spectate_is_read_back(self):
        managers, launched, _, _ = self._start("--zmq-spectate auto")
        for manager, cmd in zip(managers, launched):
            self.assertEqual(self._endpoint_in(cmd), "auto")
            self.assertEqual(manager.spectate_endpoint,
                             f"tcp://127.0.0.1:{manager.spectate_port}")

    def test_fixed_endpoint_is_passed_through_and_reported(self):
        managers, launched, _, _ = self._start("--zmq-spectate tcp://127.0.0.1:9110")
        for manager, cmd in zip(managers, launched):
            self.assertIsNone(manager.spectate_port)
            self.assertEqual(manager.spectate_endpoint, "tcp://127.0.0.1:9110")
            self.assertEqual(self._endpoint_in(cmd), "tcp://127.0.0.1:9110")

    def test_no_spectate_flag_leaves_the_attributes_unset(self):
        managers, launched, printed, _ = self._start("")
        for manager, cmd in zip(managers, launched):
            self.assertIsNone(manager.spectate_port)
            self.assertIsNone(manager.spectate_endpoint)
            self.assertNotIn("--zmq-spectate", cmd)
        self.assertNotIn("spectate endpoint", printed)

    def test_ports_come_from_the_endpoints_file(self):
        managers, launched, _, ports = self._start("")
        for manager, cmd, sim_ports in zip(managers, launched, ports):
            self.assertNotIn("--tcp", cmd)
            self.assertNotIn("--zmq-ctrl", cmd)
            self.assertIn("--endpoints-file", cmd)
            self.assertEqual(
                sim_ports,
                {name: int(manager.endpoints[name].rsplit(":", 1)[1])
                 for name in ("obs", "act", "state", "ctrl")},
            )
        self.assertNotEqual(ports[0], ports[1])
        # The temp directory with the config and the endpoints file is gone.
        for cmd in launched:
            self.assertFalse(os.path.exists(cmd[cmd.index("--endpoints-file") + 1]))


class LegacyBinaryTest(SpectatePortPerSimTest):
    """A sim binary without --endpoints-file gets ports picked by SimManager,
    as before."""

    announces = False

    def test_placeholder_gives_each_sim_its_own_endpoint(self):
        managers, launched, printed, ports = self._start(
            "--zmq-spectate tcp://127.0.0.1:{spectate_port} --spectate-name lat"
        )
        for manager, cmd, sim_ports in zip(managers, launched, ports):
            endpoint = f"tcp://127.0.0.1:{manager.spectate_port}"
            self.assertEqual(manager.spectate_endpoint, endpoint)
            self.assertEqual(self._endpoint_in(cmd), endpoint)
            self.assertNotIn(manager.spectate_port, sim_ports.values())

    def test_auto_spectate_is_read_back(self):
        self.skipTest("an old binary does not know --zmq-spectate auto")

    def test_ports_come_from_the_endpoints_file(self):
        managers, launched, _, ports = self._start("")
        for manager, cmd, sim_ports in zip(managers, launched, ports):
            self.assertIn("--tcp", cmd)
            self.assertNotIn("--endpoints-file", cmd)
            self.assertIsNone(manager.endpoints)
            self.assertEqual(cmd[cmd.index("--zmq-ctrl") + 1],
                             f"tcp://127.0.0.1:{sim_ports['ctrl']}")


class BinaryRuleTest(unittest.TestCase):
    """select_thaw_sim_binary: THAW_SIM_BINARY, else release, else debug."""

    def _root(self, tmp, profiles):
        for profile in profiles:
            binary = Path(tmp) / "target" / profile / "thaw-sim"
            binary.parent.mkdir(parents=True)
            binary.write_text("#!/bin/sh\n")
            binary.chmod(0o755)
        return tmp

    def _select(self, root):
        env = {k: v for k, v in os.environ.items() if k != "THAW_SIM_BINARY"}
        with mock.patch.dict(os.environ, env, clear=True), \
                mock.patch("sys.stderr") as stderr:
            chosen = sim_manager.select_thaw_sim_binary(root)
        printed = "".join(str(c.args[0]) for c in stderr.write.call_args_list)
        return chosen, printed

    def test_release_wins_even_when_debug_is_newer(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._root(tmp, ["release", "debug"])
            path, source = self._select(root)[0]
            self.assertEqual(source, "release")
            self.assertTrue(path.endswith("target/release/thaw-sim"))

    def test_debug_only_when_there_is_no_release_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._root(tmp, ["debug"])
            (path, source), printed = self._select(root)
            self.assertEqual(source, "debug")
            self.assertIn("no release build", printed)

    def test_env_override_wins(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._root(tmp, ["release"])
            binary = Path(tmp) / "custom-sim"
            binary.write_text("#!/bin/sh\n")
            binary.chmod(0o755)
            with mock.patch.dict(os.environ, {"THAW_SIM_BINARY": str(binary)}):
                self.assertEqual(
                    sim_manager.select_thaw_sim_binary(root),
                    (str(binary.resolve()), "env"),
                )


class StderrLogTest(unittest.TestCase):
    """The sim's stderr goes to a file, not a pipe nobody reads."""

    def test_stderr_is_a_file_in_the_temp_directory(self):
        seen = {}
        fake = _FakeSim()

        def popen(cmd, **kwargs):
            seen.update(kwargs)
            return fake.popen(cmd, **kwargs)

        with mock.patch.object(sim_manager, "_find_thaw_sim_binary", return_value="/bin/thaw-sim"), \
                mock.patch.object(sim_manager, "_warn_if_binary_stale"), \
                mock.patch.object(sim_manager, "_binary_announces_endpoints", return_value=True), \
                mock.patch.object(sim_manager.subprocess, "Popen", side_effect=popen), \
                mock.patch.object(sim_manager.atexit, "register"):
            manager = SimManager("level0_1x", realtime=False, synchronous=True)
            manager.start()
            self.assertNotEqual(seen["stderr"], sim_manager.subprocess.PIPE)
            self.assertEqual(seen["stderr"].name, manager.stderr_path)
            self.assertTrue(os.path.exists(manager.stderr_path))
            manager.stop()


class MetricsPathTest(unittest.TestCase):
    def test_metrics_dir_gives_a_per_run_path(self):
        env = {k: v for k, v in os.environ.items() if k != "THAW_METRICS_PATH"}
        env["THAW_METRICS_DIR"] = "/tmp/run-7"
        with mock.patch.dict(os.environ, env, clear=True):
            manager = SimManager("level0_1x")
        self.assertEqual(manager._metrics_path, "/tmp/run-7/thaw-metrics.bin")

    def test_no_metrics_by_default(self):
        env = {k: v for k, v in os.environ.items()
               if k not in ("THAW_METRICS_PATH", "THAW_METRICS_DIR")}
        with mock.patch.dict(os.environ, env, clear=True):
            manager = SimManager("level0_1x")
        self.assertIsNone(manager._metrics_path)


if __name__ == "__main__":
    unittest.main()
