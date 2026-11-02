"""Manages the thaw-sim subprocess lifecycle."""

from __future__ import annotations

import atexit
import json
import os
import shlex
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import toml


def _find_free_port():
    """Find a free TCP port in the ephemeral range.

    Only for a sim binary too old to announce its endpoints: the port is free
    when this returns but another process can take it before the sim binds
    it, so parallel launches can collide.
    """
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("", 0))
        return s.getsockname()[1]


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def episode_config_candidates(config_name, project_root=PROJECT_ROOT):
    """Match the episode paths the simulator manager accepts."""
    name = os.fspath(config_name)
    if os.path.isabs(name):
        return [name] if name.endswith(".toml") else []
    return [os.path.join(project_root, "episodes", f"{name}.toml"),
            os.path.join(project_root, "episodes", "demand", f"{name}.toml")]


def select_thaw_sim_binary(project_root: str = PROJECT_ROOT) -> tuple[str, str]:
    """The thaw-sim binary to run and how it was chosen, as (path, source).

    The one rule every launcher uses (tools/rebuttal/common.find_thaw_sim
    calls this too):

    1. THAW_SIM_BINARY, when set ("env"). It must be an executable file.
    2. target/release/thaw-sim ("release").
    3. target/debug/thaw-sim ("debug"), only when there is no release build,
       with a warning on stderr: a debug sim is several times slower, and
       picking whichever build is newer let a `cargo build` or `cargo test`
       swap a debug binary into a paid run.
    4. thaw-sim on PATH ("path"), the Docker and installed case.

    Raises FileNotFoundError when none exists.
    """
    explicit = os.environ.get("THAW_SIM_BINARY")
    if explicit:
        candidate = os.path.realpath(explicit)
        if os.path.isfile(candidate) and os.access(candidate, os.X_OK):
            return candidate, "env"
        raise FileNotFoundError(
            f"THAW_SIM_BINARY is not an executable file: {explicit}"
        )
    for profile in ("release", "debug"):
        candidate = os.path.join(project_root, "target", profile, "thaw-sim")
        if os.path.isfile(candidate) and os.access(candidate, os.X_OK):
            if profile == "debug":
                print(
                    f"WARNING: no release build; using the debug thaw-sim at "
                    f"{candidate}. Run `cargo build --release` or set "
                    f"THAW_SIM_BINARY.",
                    file=sys.stderr,
                    flush=True,
                )
            return candidate, profile
    found = shutil.which("thaw-sim")
    if found:
        return found, "path"
    raise FileNotFoundError(
        "thaw-sim binary not found in target/{release,debug}/ or on PATH"
    )


def _find_thaw_sim_binary():
    """Locate the thaw-sim binary (see select_thaw_sim_binary)."""
    return select_thaw_sim_binary()[0]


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


SPECTATE_PORT_PLACEHOLDER = "{spectate_port}"
# What the placeholder becomes for a sim that announces its endpoints: a
# wildcard port, which the sim binds to a port the OS assigns.
AUTO_PORT = "*"


def _extra_sim_args(spectate_port: int | str | None = None) -> list[str]:
    """Extra thaw-sim flags from THAW_SIM_EXTRA_ARGS (shell-quoted).

    Lets a caller add flags the harness does not know about, e.g.
    ``--zmq-spectate tcp://127.0.0.1:9110 --spectate-name latstress_1x``
    for the spectator stream, without touching every controller script.

    A fixed endpoint binds once per machine, so with sims running in
    parallel the second one fails to bind and exits. Write
    ``--zmq-spectate tcp://127.0.0.1:{spectate_port}`` (or ``--zmq-spectate
    auto``) instead. SimManager replaces every {spectate_port} with ``*``,
    so the sim binds a port the OS assigns and announces it, and reads the
    endpoint back (``spectate_endpoint``). For a sim too old to announce its
    endpoints it substitutes a port it picked instead. Without a
    spectate_port the placeholder is left as written.
    """
    args = shlex.split(os.environ.get("THAW_SIM_EXTRA_ARGS", ""))
    if spectate_port is None:
        return args
    if spectate_port != AUTO_PORT:
        spectate_port = int(spectate_port)
    return [a.replace(SPECTATE_PORT_PLACEHOLDER, str(spectate_port)) for a in args]


def _extra_args_need_spectate_port() -> bool:
    return SPECTATE_PORT_PLACEHOLDER in os.environ.get("THAW_SIM_EXTRA_ARGS", "")


_ANNOUNCES_ENDPOINTS: dict[tuple[str, float], bool] = {}


def _binary_announces_endpoints(binary: str) -> bool:
    """Whether the sim binary takes --endpoints-file (and so binds ports the
    OS assigns and reports them). Pinned older binaries do not; SimManager
    then falls back to picking ports itself. Cached per binary and mtime."""
    try:
        key = (binary, os.path.getmtime(binary))
    except OSError:
        return False
    if key not in _ANNOUNCES_ENDPOINTS:
        try:
            help_text = subprocess.run(
                [binary, "--help"], capture_output=True, text=True, timeout=10,
            ).stdout
        except (OSError, subprocess.SubprocessError):
            help_text = ""
        _ANNOUNCES_ENDPOINTS[key] = "--endpoints-file" in help_text
    return _ANNOUNCES_ENDPOINTS[key]


def _port_of(endpoint: str) -> int:
    """The port of a tcp:// endpoint."""
    if not endpoint.startswith("tcp://"):
        raise RuntimeError(
            f"SimManager needs TCP endpoints, the sim bound {endpoint}"
        )
    return int(endpoint.rsplit(":", 1)[1])


def _tail(path: str | None, limit: int = 4000) -> str:
    """The last `limit` characters of a text file, or "" if unreadable."""
    if not path:
        return ""
    try:
        with open(path, "rb") as f:
            return f.read().decode(errors="replace")[-limit:]
    except OSError:
        return ""


def read_endpoints_file(path: str, proc, timeout: float = 30.0,
                        stderr_path: str | None = None) -> dict:
    """Wait for the sim to write its --endpoints-file and return it.

    The sim writes the file once every socket is bound, by renaming a
    complete temporary file into place, so a file that exists is complete.
    Raises RuntimeError if the process exits first or the timeout passes."""
    deadline = time.monotonic() + timeout
    while True:
        try:
            with open(path) as f:
                return json.load(f)
        except FileNotFoundError:
            pass
        if proc.poll() is not None:
            stderr = _tail(stderr_path)
            raise RuntimeError(
                f"thaw-sim exited before binding its sockets "
                f"(code {proc.returncode}):\nstderr: {stderr}"
            )
        if time.monotonic() > deadline:
            raise RuntimeError(
                f"thaw-sim did not write {path} within {timeout:.0f}s"
            )
        time.sleep(0.01)


def _default_metrics_path() -> str | None:
    """THAW_METRICS_PATH, else thaw-metrics.bin under THAW_METRICS_DIR (set
    per run by tools/orchestrate.py), else None: the sim then writes no
    metrics log."""
    explicit = os.environ.get("THAW_METRICS_PATH")
    if explicit:
        return explicit
    directory = os.environ.get("THAW_METRICS_DIR")
    if directory:
        return os.path.join(directory, "thaw-metrics.bin")
    return None


def _spectate_endpoint_of(args: list[str]) -> str | None:
    """The endpoint given to --zmq-spectate in args, or None."""
    for i, arg in enumerate(args):
        if arg == "--zmq-spectate" and i + 1 < len(args):
            return args[i + 1]
        if arg.startswith("--zmq-spectate="):
            return arg.split("=", 1)[1]
    return None


class SimManager:
    """Start, configure, and stop a thaw-sim subprocess."""

    def __init__(self, config_name: str | os.PathLike[str],
                 tick_rate: float | None = 2.0, realtime: bool = True,
                 seed: int | None = None, metrics_path: str | None = None,
                 synchronous: bool = False):
        self._config_name = config_name
        # Cast to float so an int passed by older callers gets promoted; the
        # sim's wire schema is f32, integer literals coerce cleanly.
        # None preserves the episode config's own tick rate. Existing callers
        # keep the historical 2 Hz default unless they pass an override.
        self._tick_rate = float(tick_rate) if tick_rate is not None else None
        self._realtime = realtime
        self._synchronous = synchronous
        self._seed = seed
        self._metrics_path = metrics_path or _default_metrics_path()
        self._proc = None
        self._tmp_toml = None
        self._tmp_dir = None
        self.stderr_path = None
        self._ports = None
        # Set by start(): the endpoints the sim bound, as it announced them
        # (None for a sim too old to announce them).
        self.endpoints = None
        self._parsed_config = None
        self.content_registry_text = None
        self.lua_mod_text = None
        # Set by start(): the port of the spectator stream when it was
        # assigned per sim ({spectate_port} in THAW_SIM_EXTRA_ARGS, or
        # --zmq-spectate auto; None otherwise) and the endpoint the stream
        # is on (None without --zmq-spectate).
        self.spectate_port = None
        self.spectate_endpoint = None

        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        # A materialized scenario has an absolute path. Existing named
        # configs still search episodes/ then episodes/demand/ as before.
        candidate_paths = episode_config_candidates(config_name, project_root)
        base_path = next((p for p in candidate_paths if os.path.isfile(p)), None)
        if base_path is None:
            raise FileNotFoundError(
                f"Episode config not found: tried {candidate_paths}"
            )
        self.config_source_text = Path(base_path).read_text()
        self._parsed_config = toml.loads(self.config_source_text)

    def start(self):
        """Write the temp config, launch thaw-sim and learn its endpoints.

        The sim binds loopback TCP on ports the OS assigns and writes them to
        an --endpoints-file, which this reads back, so parallel sims never
        race for a port. A sim binary too old for --endpoints-file gets
        ports picked here instead (see _find_free_port)."""
        if self._proc is not None:
            raise RuntimeError("SimManager already started")

        # Write temp TOML with tick_rate override and realtime_lock
        config = dict(self._parsed_config)
        if self._tick_rate is not None:
            config["tick_rate"] = self._tick_rate
        config["realtime_lock"] = self._realtime
        if self._seed is not None:
            config["seed"] = self._seed

        self._tmp_dir = tempfile.mkdtemp(prefix="thaw_or_")
        self._tmp_toml = os.path.join(self._tmp_dir, "episode.toml")
        with open(self._tmp_toml, "w") as f:
            toml.dump(config, f)

        binary = _find_thaw_sim_binary()
        _warn_if_binary_stale(binary)
        announces = _binary_announces_endpoints(binary)
        cmd = [
            binary,
            "--json-mode",
            "--config", self._tmp_toml,
            "--handshake-timeout", "30",
        ]
        endpoints_file = None
        if announces:
            endpoints_file = os.path.join(self._tmp_dir, "endpoints.json")
            cmd.extend(["--endpoints-file", endpoints_file])
        else:
            self._ports = {
                "obs": _find_free_port(),
                "act": _find_free_port(),
                "state": _find_free_port(),
                "ctrl": _find_free_port(),
            }
            cmd.extend([
                "--tcp",
                "--zmq-obs", f"tcp://127.0.0.1:{self._ports['obs']}",
                "--zmq-act", f"tcp://127.0.0.1:{self._ports['act']}",
                "--zmq-state", f"tcp://127.0.0.1:{self._ports['state']}",
                "--zmq-ctrl", f"tcp://127.0.0.1:{self._ports['ctrl']}",
            ])
        if self._synchronous:
            cmd.insert(1, "--manual-step")
        if self._metrics_path:
            cmd.extend(["--metrics-path", self._metrics_path])
        if self._realtime:
            cmd.insert(1, "--realtime")
        spectate_port = None
        if _extra_args_need_spectate_port():
            spectate_port = AUTO_PORT if announces else _find_free_port()
        extra_args = _extra_sim_args(spectate_port)
        # Keep the selected rules with the run, even if their source file is
        # edited or removed while the controller is running.
        for flag, attribute, filename in (
            ("--content-registry", "content_registry_text", "content-registry.toml"),
            ("--lua-mod", "lua_mod_text", "mechanic.lua"),
        ):
            for index, arg in enumerate(extra_args):
                if arg == flag or arg.startswith(flag + "="):
                    inline = arg.startswith(flag + "=")
                    source = arg.split("=", 1)[1] if inline else extra_args[index + 1]
                    text = Path(source).read_text(encoding="utf-8")
                    setattr(self, attribute, text)
                    frozen = Path(self._tmp_dir) / filename
                    frozen.write_text(text, encoding="utf-8")
                    if inline:
                        extra_args[index] = f"{flag}={frozen}"
                    else:
                        extra_args[index + 1] = str(frozen)
        self.spectate_endpoint = _spectate_endpoint_of(extra_args)
        cmd.extend(extra_args)

        # The sim's stderr goes to a file in the temp directory: a pipe that
        # nobody reads until stop() fills up under a chatty sim and stalls it.
        self.stderr_path = os.path.join(self._tmp_dir, "sim.stderr")
        with open(self.stderr_path, "wb") as stderr_log:
            self._proc = subprocess.Popen(
                cmd,
                stdout=subprocess.DEVNULL,
                stderr=stderr_log,
            )

        # Register cleanup in case Python exits without calling stop()
        atexit.register(self.stop)

        try:
            if announces:
                self.endpoints = read_endpoints_file(
                    endpoints_file, self._proc, stderr_path=self.stderr_path)
                self._ports = {
                    name: _port_of(self.endpoints[name])
                    for name in ("obs", "act", "state", "ctrl")
                }
                if self.spectate_endpoint is not None:
                    self.spectate_endpoint = self.endpoints.get("spectate")
            else:
                # Brief wait for sim to bind sockets
                time.sleep(1.0)
                if self._proc.poll() is not None:
                    stderr = _tail(self.stderr_path)
                    raise RuntimeError(
                        f"thaw-sim exited immediately (code {self._proc.returncode}):\n"
                        f"stderr: {stderr}"
                    )
        except Exception:
            self.stop()
            raise

        requested = _spectate_endpoint_of(extra_args)
        assigned_per_sim = requested is not None and (
            spectate_port is not None
            or requested == "auto"
            or requested.endswith(":" + AUTO_PORT)
        )
        self.spectate_port = (
            _port_of(self.spectate_endpoint) if assigned_per_sim else None
        )
        if self.spectate_endpoint:
            # One line per sim so a recorder started alongside can find the
            # stream (the endpoint differs per sim with {spectate_port}).
            print(
                f"thaw-sim spectate endpoint: {self.spectate_endpoint}",
                file=sys.stderr,
                flush=True,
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
        self._proc = None
        self._cleanup_tmp()

    def _cleanup_tmp(self):
        if self._tmp_dir and os.path.isdir(self._tmp_dir):
            shutil.rmtree(self._tmp_dir, ignore_errors=True)
        self._tmp_dir = None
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
