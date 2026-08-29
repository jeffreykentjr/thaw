"""Manages the thaw-sim subprocess lifecycle."""

from __future__ import annotations

import atexit
import os
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time

import toml


def _find_free_port():
    """Find a free TCP port in the ephemeral range."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("", 0))
        return s.getsockname()[1]


def _find_thaw_sim_binary():
    """Locate the thaw-sim binary."""
    explicit = os.environ.get("THAW_SIM_BINARY")
    if explicit:
        candidate = os.path.realpath(explicit)
        if os.path.isfile(candidate) and os.access(candidate, os.X_OK):
            return candidate
        raise FileNotFoundError(
            f"THAW_SIM_BINARY is not an executable file: {explicit}"
        )
    # Check common build output locations relative to project root
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for profile in ("debug", "release"):
        candidate = os.path.join(project_root, "target", profile, "thaw-sim")
        if os.path.isfile(candidate) and os.access(candidate, os.X_OK):
            return candidate
    # Fall back to PATH (Docker / installed case)
    found = shutil.which("thaw-sim")
    if found:
        return found
    raise FileNotFoundError(
        "thaw-sim binary not found in PATH or target/{release,debug}/"
    )


def _warn_if_binary_stale(binary_path: str) -> None:
    """Warn if the thaw-sim binary is older than any tracked Rust source.

    Silent migrations (e.g. the pre-#33 / post-#33 drain-rate units change) can
    produce a sim that runs without errors but with wrong numerics. A mtime
    check against the source tree catches the common "forgot to rebuild"
    footgun without blocking intentional workflows.
    """
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    # If the binary lives outside the project (PATH install, container), skip
    # the check -- we don't have a meaningful source tree to compare against.
    try:
        if os.path.commonpath([binary_path, project_root]) != project_root:
            return
    except ValueError:
        return

    try:
        binary_mtime = os.path.getmtime(binary_path)
    except OSError:
        return

    watched_roots = [
        os.path.join(project_root, "thaw-sim", "src"),
        os.path.join(project_root, "thaw-protocol", "src"),
    ]
    watched_files = [
        os.path.join(project_root, "Cargo.toml"),
        os.path.join(project_root, "Cargo.lock"),
        os.path.join(project_root, "thaw-sim", "Cargo.toml"),
        os.path.join(project_root, "thaw-protocol", "Cargo.toml"),
    ]

    newest_source_mtime = 0.0
    newest_source_path = None
    for root in watched_roots:
        if not os.path.isdir(root):
            continue
        for dirpath, _dirnames, filenames in os.walk(root):
            for name in filenames:
                if not name.endswith(".rs"):
                    continue
                path = os.path.join(dirpath, name)
                try:
                    mt = os.path.getmtime(path)
                except OSError:
                    continue
                if mt > newest_source_mtime:
                    newest_source_mtime = mt
                    newest_source_path = path
    for path in watched_files:
        if not os.path.isfile(path):
            continue
        try:
            mt = os.path.getmtime(path)
        except OSError:
            continue
        if mt > newest_source_mtime:
            newest_source_mtime = mt
            newest_source_path = path

    if newest_source_path is None or newest_source_mtime <= binary_mtime:
        return

    lag = newest_source_mtime - binary_mtime
    print(
        f"WARNING: thaw-sim binary at {binary_path} is older than the source "
        f"tree by {lag:.0f}s (newest: {newest_source_path}). The sim may not "
        f"reflect recent changes. Run `cargo build --release` to rebuild.",
        file=sys.stderr,
        flush=True,
    )


class SimManager:
    """Start, configure, and stop a thaw-sim subprocess."""

    def __init__(self, config_name: str, tick_rate: float = 2.0, realtime: bool = True,
                 seed: int | None = None, metrics_path: str | None = None,
                 synchronous: bool = False):
        self._config_name = config_name
        # Cast to float so an int passed by older callers gets promoted; the
        # sim's wire schema is f32, integer literals coerce cleanly.
        self._tick_rate = float(tick_rate)
        self._realtime = realtime
        self._synchronous = synchronous
        self._seed = seed
        self._metrics_path = metrics_path or os.environ.get(
            "THAW_METRICS_PATH"
        )
        self._proc = None
        self._tmp_toml = None
        self._ports = None
        self._parsed_config = None

        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        # Search candidates in order: episodes/ then episodes/demand/.
        # Demand configs (reduced agent count per ceil(peak_demand)) live in
        # their own subfolder to keep the top-level episodes/ list scannable.
        candidate_paths = [
            os.path.join(project_root, "episodes", f"{config_name}.toml"),
            os.path.join(project_root, "episodes", "demand", f"{config_name}.toml"),
        ]
        base_path = next((p for p in candidate_paths if os.path.isfile(p)), None)
        if base_path is None:
            raise FileNotFoundError(
                f"Episode config not found: tried {candidate_paths}"
            )
        with open(base_path, "r") as f:
            self._parsed_config = toml.load(f)

    def start(self):
        """Allocate ports, write temp config, launch thaw-sim."""
        if self._proc is not None:
            raise RuntimeError("SimManager already started")

        # Allocate 4 dynamic TCP ports
        self._ports = {
            "obs": _find_free_port(),
            "act": _find_free_port(),
            "state": _find_free_port(),
            "ctrl": _find_free_port(),
        }

        # Write temp TOML with tick_rate override and realtime_lock
        config = dict(self._parsed_config)
        config["tick_rate"] = self._tick_rate
        config["realtime_lock"] = self._realtime
        if self._seed is not None:
            config["seed"] = self._seed

        fd, tmp_path = tempfile.mkstemp(suffix=".toml", prefix="thaw_or_")
        with os.fdopen(fd, "w") as f:
            toml.dump(config, f)
        self._tmp_toml = tmp_path

        binary = _find_thaw_sim_binary()
        _warn_if_binary_stale(binary)
        cmd = [
            binary,
            "--tcp",
            "--json-mode",
            "--config", self._tmp_toml,
            "--zmq-obs", f"tcp://127.0.0.1:{self._ports['obs']}",
            "--zmq-act", f"tcp://127.0.0.1:{self._ports['act']}",
            "--zmq-state", f"tcp://127.0.0.1:{self._ports['state']}",
            "--zmq-ctrl", f"tcp://127.0.0.1:{self._ports['ctrl']}",
            "--handshake-timeout", "30",
        ]
        if self._synchronous:
            cmd.insert(1, "--manual-step")
        if self._metrics_path:
            cmd.extend(["--metrics-path", self._metrics_path])
        if self._realtime:
            cmd.insert(1, "--realtime")

        self._proc = subprocess.Popen(
            cmd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
        )

        # Register cleanup in case Python exits without calling stop()
        atexit.register(self.stop)

        # Brief wait for sim to bind sockets
        time.sleep(1.0)

        # Check the process hasn't died immediately
        if self._proc.poll() is not None:
            stderr = self._proc.stderr.read().decode(errors="replace")
            self._cleanup_tmp()
            raise RuntimeError(
                f"thaw-sim exited immediately (code {self._proc.returncode}):\n"
                f"stderr: {stderr}"
            )

    def stop(self):
        """SIGTERM the subprocess, wait, force kill on timeout. Clean up temp TOML."""
        if self._proc is not None:
            if self._proc.poll() is None:
                self._proc.send_signal(signal.SIGTERM)
                try:
                    self._proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    self._proc.kill()
                    self._proc.wait()
            if self._proc.stderr is not None:
                self._proc.stderr.close()
        self._proc = None
        self._cleanup_tmp()

    def _cleanup_tmp(self):
        if self._tmp_toml and os.path.exists(self._tmp_toml):
            os.unlink(self._tmp_toml)
            self._tmp_toml = None

    def __del__(self):
        self.stop()

    @property
    def ports(self) -> dict:
        """Return {"obs": port, "act": port, "state": port, "ctrl": port}."""
        if self._ports is None:
            raise RuntimeError("SimManager not started")
        return dict(self._ports)

    @property
    def agent_count(self) -> int:
        """Read from the parsed TOML config's agents.count field."""
        return self._parsed_config["agents"]["count"]

    @property
    def parsed_resources(self) -> list[dict]:
        """Return the parsed [[resources]] entries from the TOML config.

        Each entry carries the fields needed by the LLM-facing NODE DIRECTORY
        (zone_id, resource_type, requires_thaw_level, optional
        degrade_at_thaw_level). The wire EpisodeInfo only carries
        resource_types as a flat string list, so reading the parsed TOML
        server-side is the cheapest way to expose thaw thresholds without
        a wire-schema extension.
        """
        return list(self._parsed_config.get("resources") or [])

    @property
    def process(self) -> subprocess.Popen | None:
        return self._proc
