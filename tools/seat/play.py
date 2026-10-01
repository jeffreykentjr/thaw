#!/usr/bin/env python3
"""Play one scientist's seat: the human-seat launcher (HS-5,
docs/reboot/human_seat_design.md sections 6.6 and 6.7).

One command starts one session:

- the per-agent runner (`tools/baselines/llm_agent.py`) with `--human-seat`
  for the chosen scientist, scripted teammates (or, with `--teammate model`,
  model teammates on the fake provider), `--condition-header off`, and the
  sim with its spectator stream on a port the OS assigns
  (`{spectate_port}` in THAW_SIM_EXTRA_ARGS, as docs/reboot/running.md
  describes);
- thaw-bridge on a free loopback port, with a fresh token for the seat and
  one for observers (the spectator route refuses a request with no token);
- the spectator recorder, in process, writing the session's `.thawrec`;
- the viewer pointed at the seat: the web build served from
  `thaw-viewer/dist` on a free loopback port and opened in the browser, or
  the native viewer (`--viewer native`).

Every port is assigned by the OS, so sessions and other sims on the machine
do not collide. A browser reload takes the seat over (the bridge's takeover
rule) and the session goes on; closing the browser pauses the paced world
until it comes back. Ctrl-C, or the end of the episode, shuts everything
down and writes the session record under `target/sessions/<session>/`:

  manifest.json      config, seed, arm, seats, command lines, versions (git
                     sha, protocol versions, binary hashes), timings, exit codes
  episode.toml       the episode config as the runner loaded it
  trace.jsonl        the runner's step log (every seat's decisions)
  seat_io.jsonl      every seat message both ways, with wall time
  seat_endpoints.json the runner's seat endpoints file (owner-only)
  runner.log         the runner's stdout, RESULT_JSON included
  runner.stderr.log  the runner's stderr
  result.json        RESULT_JSON
  metrics.bin        the sim's per-tick metrics log
  session.thawrec    the spectator recording (the reveal)
  bridge.log         the bridge's output (it never prints a token)
  replay.json/.txt   the replay check (tools/seat/replay_session.py)
  summary.md         one page: outcome, survival, commands, wall time

The tokens file is deleted once the bridge has read it; no token is written
to the record. After the end the bridge and the page stay up for the reveal
(the spectator route with the seat's token) until Enter, Ctrl-C or --linger-s.

Model teammates run on the fake provider (USD 0) by default. FP2 can use
GPT-6 Luna on Mantle with a per-session spend ceiling. The trace and the
modeled spend are retained in the session record.

Usage:

  scripts/play.sh                                   # FP1 defaults, web viewer
  .venv/bin/python tools/seat/play.py --viewer native
  .venv/bin/python tools/seat/play.py --arm paused --teammate heuristic-mem
  .venv/bin/python tools/seat/play.py --headless --max-steps 40 --pace 0

`--headless` puts the seat bot in place of a person: the standalone bot
(`tools/baselines/seat_bot.py --url`) reaches the seat through the bridge's
WebSocket route exactly as the browser does. The launcher then checks that
the session record is complete and that the replay check passed, and exits
nonzero otherwise (CI runs it, `tools/seat/test_play.py`).
"""

from __future__ import annotations

import argparse
import datetime as dt
import fcntl
import functools
import hashlib
import http.server
import json
import math
import os
import re
import secrets
import select
import shlex
import signal
import subprocess
import sys
import threading
import time
import tomllib
import urllib.parse
import webbrowser
from pathlib import Path

_HERE = Path(__file__).resolve().parent
ROOT = _HERE.parents[1]
BASELINES = ROOT / "tools" / "baselines"
for _path in (ROOT, BASELINES, ROOT / "tools" / "viewer"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

LLM_AGENT = BASELINES / "llm_agent.py"
SEAT_BOT = BASELINES / "seat_bot.py"
REPLAY = _HERE / "replay_session.py"
VIEWER_DIR = ROOT / "thaw-viewer"
SESSIONS = ROOT / "target" / "sessions"

FAKE_MODEL = "openai.gpt-5.6-fake"
PAID_MODEL = "openai.gpt-6-luna"
PAID_STOP_RESERVE_USD = 0.02
P5_LEDGER = ROOT / "rebuttal" / "runs" / "reboot_p5_spend.jsonl"
P5_ENVELOPE_USD = 150.0
SCRIPTED_TEAMMATES = ("heuristic-comms", "heuristic-mem", "heuristic")
SPECTATE_LINE = "thaw-sim spectate endpoint: "
RESULT_PREFIX = "RESULT_JSON: "

# What a complete session record holds (the tokens file is deleted, and the
# viewer's output is kept only when a native viewer ran).
RECORD_FILES = (
    "manifest.json", "episode.toml", "trace.jsonl", "seat_io.jsonl",
    "seat_endpoints.json", "runner.log", "runner.stderr.log", "result.json",
    "metrics.bin", "session.thawrec", "bridge.log", "replay.json", "replay.txt",
    "summary.md",
)


# -- small helpers --------------------------------------------------------------

def log(message):
    print(f"play: {message}", file=sys.stderr, flush=True)


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def write_private(path, text):
    """Write a file only its owner can read."""
    fd = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as fh:
        fh.write(text)
    os.chmod(str(path), 0o600)


def git(*args):
    try:
        return subprocess.run(
            ["git", *args], cwd=ROOT, capture_output=True, text=True, timeout=30,
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None


def cargo_version(manifest):
    try:
        data = tomllib.loads(Path(manifest).read_text())
    except (OSError, tomllib.TOMLDecodeError):
        return None
    return (data.get("package") or {}).get("version")


def newest_mtime(paths):
    newest = 0.0
    for base in paths:
        base = Path(base)
        if base.is_file():
            newest = max(newest, base.stat().st_mtime)
            continue
        for path in base.rglob("*"):
            if path.is_file():
                newest = max(newest, path.stat().st_mtime)
    return newest


def redact(text, secrets_):
    for value in secrets_:
        if value:
            text = text.replace(value, "<token>")
    return text


def read_result(path):
    try:
        text = Path(path).read_text()
    except OSError:
        return None
    for line in reversed(text.splitlines()):
        if line.startswith(RESULT_PREFIX):
            return json.loads(line[len(RESULT_PREFIX):])
    return None


# -- binaries -------------------------------------------------------------------

def find_bridge(profile_first="release"):
    """THAW_BRIDGE_BINARY, else Cargo's active target/release or debug."""
    explicit = os.environ.get("THAW_BRIDGE_BINARY")
    if explicit:
        return Path(explicit) if Path(explicit).is_file() else None
    order = ("release", "debug") if profile_first == "release" else ("debug", "release")
    target_dir = Path(os.environ.get("CARGO_TARGET_DIR") or ROOT / "target")
    for profile in order:
        path = target_dir / profile / "thaw-bridge"
        if path.is_file():
            return path
    return None


def viewer_target_dir():
    explicit = os.environ.get("CARGO_TARGET_DIR")
    return Path(explicit) if explicit else VIEWER_DIR / "target"


def build_binaries(args):
    """cargo build the sim and the bridge (a no-op when they are current)."""
    if args.no_build:
        return
    log("building thaw-sim and thaw-bridge (release)")
    subprocess.run(
        ["cargo", "build", "--release", "-p", "thaw-sim", "-p", "thaw-bridge"],
        cwd=ROOT, check=True,
    )


def ensure_web_viewer(args):
    """The web bundle in thaw-viewer/dist, built with trunk when it is
    missing, older than the viewer's sources, or --rebuild-viewer."""
    dist = VIEWER_DIR / "dist"
    index = dist / "index.html"
    sources = [VIEWER_DIR / "src", VIEWER_DIR / "index.html", VIEWER_DIR / "Cargo.toml",
               VIEWER_DIR / "assets", ROOT / "thaw-protocol" / "src"]
    stale = not index.is_file() or newest_mtime(sources) > index.stat().st_mtime
    if stale or args.rebuild_viewer:
        if args.no_build:
            if not index.is_file():
                raise SystemExit("play: no web viewer bundle in thaw-viewer/dist "
                                 "(run without --no-build, or `trunk build --release`)")
            log("the web viewer bundle is older than its sources (--no-build given)")
        else:
            log("building the web viewer (trunk build --release; a few minutes the first time)")
            subprocess.run(["trunk", "build", "--release"], cwd=VIEWER_DIR, check=True)
    return dist


def ensure_native_viewer(args):
    binary = viewer_target_dir() / "release" / "thaw-viewer"
    if not args.no_build:
        log("building the native viewer (release)")
        subprocess.run(["cargo", "build", "--release"], cwd=VIEWER_DIR, check=True)
    if not binary.is_file():
        raise SystemExit(f"play: no native viewer at {binary}")
    return binary


# -- the static server for the web viewer ------------------------------------------

class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    """Serves the bundle and logs nothing: the page URL carries the seat's
    token in its query string."""

    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".wasm": "application/wasm",
        ".js": "text/javascript",
    }

    def log_message(self, format, *args):  # noqa: A002 - the base class's name
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


def serve_directory(directory, port):
    handler = functools.partial(_QuietHandler, directory=str(directory))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", port), handler)
    server.daemon_threads = True
    thread = threading.Thread(target=server.serve_forever, name="viewer-http", daemon=True)
    thread.start()
    return server


# -- the session ----------------------------------------------------------------

class Interrupted(Exception):
    pass


class Session:
    """One play session: its processes, its directory and its record."""

    def __init__(self, args):
        self.args = args
        self.started = time.time()
        self.started_mono = time.monotonic()
        stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        arm = args.arm
        self.name = args.session or f"{stamp}_{args.config}_{arm}_s{args.seed}"
        if not re.fullmatch(r"[A-Za-z0-9_.-]+", self.name):
            raise SystemExit(f"play: session name {self.name!r} must be letters, digits, _ . -")
        self.dir = Path(args.out_root) / self.name
        if self.dir.exists() and any(self.dir.iterdir()):
            raise SystemExit(f"play: {self.dir} exists and is not empty")
        self.dir.mkdir(parents=True, exist_ok=True)
        os.chmod(self.dir, 0o700)
        self.seat_token = secrets.token_hex(16)
        self.observer_token = secrets.token_hex(16)
        self.tokens_file = self.dir / "tokens.json"
        self.procs = {}
        self.files = []
        self.commands = {}
        self.exit_codes = {}
        self.recorder_stop = threading.Event()
        self.recorder_thread = None
        self.recorder_result = {}
        self.http = None
        self.bridge_addr = None
        self.spectate_endpoint = None
        self.viewer_url = None
        self.status = "starting"
        self.sim_binary = None
        self.sim_source = None
        self.bridge_binary = None
        self.viewer_artifact = None
        self.reveal_route = None
        self.paid_reserved = False
        # Snapshot source provenance before a paid reservation dirties the
        # tracked ledger or another local commit lands during a long session.
        self.git_identity = {
            "git_sha": git("rev-parse", "HEAD"),
            "git_branch": git("rev-parse", "--abbrev-ref", "HEAD"),
            "git_dirty": bool(git("status", "--porcelain", "--untracked-files=no")),
        }

    # -- paths --

    def path(self, name):
        return self.dir / name

    # -- process handling --

    def spawn(self, name, cmd, *, stdout, stderr, env=None, new_group=True):
        self.commands[name] = [str(c) for c in cmd]
        out = open(self.path(stdout), "w") if stdout else subprocess.DEVNULL
        err = (open(self.path(stderr), "w") if stderr and stderr != stdout
               else (subprocess.STDOUT if stderr == stdout else subprocess.DEVNULL))
        for fh in (out, err):
            if hasattr(fh, "close"):
                self.files.append(fh)
        proc = subprocess.Popen(
            [str(c) for c in cmd], cwd=ROOT, stdout=out, stderr=err, env=env,
            stdin=subprocess.DEVNULL, start_new_session=new_group,
        )
        self.procs[name] = proc
        return proc

    def stop_process(self, name, *, first=signal.SIGTERM, grace_s=10.0):
        """Stop a process and its group: `first`, then SIGTERM, then SIGKILL."""
        proc = self.procs.get(name)
        if proc is None:
            return
        if proc.poll() is None:
            for sig, wait_s in ((first, grace_s), (signal.SIGTERM, 5.0), (signal.SIGKILL, 5.0)):
                try:
                    os.killpg(proc.pid, sig)
                except (ProcessLookupError, PermissionError):
                    try:
                        proc.send_signal(sig)
                    except ProcessLookupError:
                        pass
                try:
                    proc.wait(timeout=wait_s)
                    break
                except subprocess.TimeoutExpired:
                    continue
        # Whatever the runner started in its group (the sim) goes too.
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass
        self.exit_codes.setdefault(name, proc.returncode)

    # -- the steps --

    def corruption_config(self):
        """True when the config has a corruption schedule (P4): the runner
        then refuses the teammate kinds (p4_design.md section 7.3, review
        R4), so the seat is told none."""
        import tomllib

        from openreward import corruption_text

        path = ROOT / "episodes" / f"{self.args.config}.toml"
        if not path.is_file():
            return False
        return corruption_text.config_has_schedule(tomllib.loads(path.read_text()))

    def runner_command(self):
        a = self.args
        seat = a.seat
        paid = a.teammate == "model" and a.teammate_provider == "mantle"
        cmd = [
            sys.executable, str(LLM_AGENT),
            "--provider", "mantle" if paid else "fake",
            "--model", PAID_MODEL if paid else FAKE_MODEL,
            "--config", a.config, "--seed", str(a.seed),
            "--synchronous", "--no-realtime", "--sync-tool-mode", "nonblocking",
            "--architecture", "per-agent",
            "--fake-policy", a.teammate_policy,
            "--max-steps", str(a.max_steps),
            "--messaging", a.messaging,
            "--condition-header", "off",
            "--condition-id", f"human_{a.config}_{a.arm}",
            "--run-id", f"seat/{self.name}",
            "--human-seat", str(seat),
            "--seat-pace-tps", str(a.pace),
            "--seat-pseudonym", a.pseudonym,
            "--seat-endpoints-file", str(self.path("seat_endpoints.json")),
            "--seat-io-log", str(self.path("seat_io.jsonl")),
            "--step-log", str(self.path("trace.jsonl")),
        ]
        if paid:
            cmd += ["--api-model", PAID_MODEL, "--aws-region", "us-east-1",
                    "--reasoning-effort", "medium",
                    "--mantle-context-budget", "40000"]
        if self.corruption_config():
            cmd += ["--seat-disclose-teammates", "off"]
        if a.messaging == "on":
            cmd += ["--wake-on-message", a.wake_on_message]
        if a.assigned_ticks is not None:
            cmd += ["--assigned-latency-ticks", str(a.assigned_ticks)]
        if a.teammate != "model":
            for other in range(self.agent_count):
                if other != seat:
                    cmd += ["--scripted-seat", f"{other}:{a.teammate}"]
        if a.wall_timeout is not None:
            cmd += ["--wall-timeout", str(a.wall_timeout)]
        for flag, value in (("--seat-reminder-s", a.seat_reminder_s),
                            ("--seat-timeout-s", a.seat_timeout_s),
                            ("--seat-abandon-s", a.seat_abandon_s)):
            if value is not None:
                cmd += [flag, str(value)]
        return cmd

    def start_runner(self):
        from openreward import sim_manager

        self.sim_binary, self.sim_source = sim_manager.select_thaw_sim_binary(str(ROOT))
        env = dict(os.environ)
        env["THAW_SIM_BINARY"] = self.sim_binary
        env["THAW_METRICS_PATH"] = str(self.path("metrics.bin"))
        env["THAW_SIM_EXTRA_ARGS"] = "--zmq-spectate tcp://127.0.0.1:{spectate_port}"
        env["PYTHONUNBUFFERED"] = "1"
        env.pop("THAW_METRICS_DIR", None)
        self.env_recorded = {k: env[k] for k in (
            "THAW_SIM_BINARY", "THAW_METRICS_PATH", "THAW_SIM_EXTRA_ARGS")}
        log(f"starting the runner ({self.args.config}, {self.args.arm}, seat {self.args.seat})")
        self.spawn("runner", self.runner_command(), stdout="runner.log",
                   stderr="runner.stderr.log", env=env)

    def wait_for_spectate_endpoint(self, timeout_s=180.0):
        deadline = time.monotonic() + timeout_s
        path = self.path("runner.stderr.log")
        while time.monotonic() < deadline:
            self.check_interrupt()
            try:
                text = path.read_text()
            except OSError:
                text = ""
            for line in text.splitlines():
                if line.startswith(SPECTATE_LINE):
                    self.spectate_endpoint = line[len(SPECTATE_LINE):].strip()
                    return self.spectate_endpoint
            if self.procs["runner"].poll() is not None:
                raise RuntimeError(
                    "the runner exited before the sim started:\n"
                    + text[-3000:] + self.path("runner.log").read_text()[-3000:])
            time.sleep(0.05)
        raise RuntimeError("the sim's spectator endpoint did not appear in the runner's stderr")

    def start_recorder(self):
        import record_spectator

        def run():
            try:
                rec = record_spectator.record(
                    self.spectate_endpoint, self.path("session.thawrec"),
                    idle_timeout=1e9, max_seconds=None, quiet=True,
                    stop=self.recorder_stop,
                )
                self.recorder_result.update(
                    frames=rec.frames, headers=rec.headers, ended=rec.ended,
                    last_tick=rec.last_tick, identity=rec.identity)
            except Exception as exc:  # recorded in the manifest
                self.recorder_result["error"] = repr(exc)

        self.commands["recorder"] = [
            "record_spectator.record", self.spectate_endpoint, str(self.path("session.thawrec"))]
        self.recorder_thread = threading.Thread(target=run, name="recorder", daemon=True)
        self.recorder_thread.start()

    def start_bridge(self):
        self.bridge_binary = find_bridge()
        if self.bridge_binary is None:
            raise SystemExit("play: no thaw-bridge binary (cargo build --release -p thaw-bridge)")
        write_private(self.tokens_file, json.dumps({
            "seats": {str(self.args.seat): self.seat_token},
            "observer": self.observer_token,
        }))
        cmd = [
            self.bridge_binary, "--spectate", self.spectate_endpoint,
            "--listen", f"127.0.0.1:{self.args.bridge_port}",
            "--seat-tokens", self.tokens_file,
            "--seat-endpoints", self.path("seat_endpoints.json"),
            "--stats-every", "30",
        ]
        proc = self.spawn("bridge", cmd, stdout="bridge.log", stderr="bridge.log")
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            self.check_interrupt()
            text = self.path("bridge.log").read_text() if self.path("bridge.log").exists() else ""
            match = re.search(r"-> ws://(\S+)", text)
            if match:
                self.bridge_addr = match.group(1)
                # The bridge read the tokens when it started; no copy stays.
                self.delete_tokens_file()
                return
            if proc.poll() is not None:
                raise RuntimeError(f"thaw-bridge exited: {text[-2000:]}")
            time.sleep(0.05)
        raise RuntimeError("thaw-bridge did not report its address")

    @property
    def seat_ws(self):
        return f"ws://{self.bridge_addr}/seat/{self.args.seat}"

    @property
    def seat_url_with_token(self):
        return f"{self.seat_ws}?token={self.seat_token}"

    def start_viewer(self):
        a = self.args
        if a.headless:
            cmd = [sys.executable, str(SEAT_BOT), "--url", self.seat_url_with_token,
                   "--timeout-s", str(a.bot_timeout_s)]
            if a.bot_delay_ms:
                cmd += ["--delay-ms", str(a.bot_delay_ms)]
            log("headless: the seat bot plays through the bridge")
            self.spawn("seat_bot", cmd, stdout="seat_bot.log", stderr="seat_bot.log")
            return
        if a.viewer == "native":
            binary = ensure_native_viewer(a)
            self.viewer_artifact = binary
            cmd = [binary, "--seat", self.seat_ws, "--token", self.seat_token]
            self.spawn("viewer", cmd, stdout="viewer.log", stderr="viewer.log")
            log(f"native viewer started; reopen it with:\n  {shlex.join(map(str, cmd))}")
            return
        if a.viewer == "web":
            dist = ensure_web_viewer(a)
            wasm = sorted(dist.glob("*.wasm"))
            self.viewer_artifact = wasm[0] if wasm else dist / "index.html"
            self.http = serve_directory(dist, a.web_port)
            port = self.http.server_address[1]
            query = urllib.parse.urlencode({"seat": self.seat_ws, "token": self.seat_token})
            self.viewer_url = f"http://127.0.0.1:{port}/?{query}"
            self.commands["viewer"] = ["http.server", str(dist), f"127.0.0.1:{port}"]
            print(f"\nPlay in the browser (reloading the page keeps the seat):\n"
                  f"  {self.viewer_url}\n", flush=True)
            if not a.no_open:
                webbrowser.open(self.viewer_url)
            return
        print(f"\nNo viewer started. Connect one to the seat:\n"
              f"  thaw-viewer --seat {self.seat_ws} --token {self.seat_token}\n", flush=True)

    def wait_for_runner(self):
        runner = self.procs["runner"]
        next_spend_check = 0.0
        while runner.poll() is None:
            self.check_interrupt()
            if (self.args.teammate_provider == "mantle" and
                    time.monotonic() >= next_spend_check):
                next_spend_check = time.monotonic() + 1.0
                spent = self.paid_spend()
                reserve = PAID_STOP_RESERVE_USD * max(1, self.agent_count - 1)
                if spent >= self.args.paid_cap_usd - reserve:
                    log(f"paid teammate reached the session stop threshold "
                        f"({spent:.4f} of {self.args.paid_cap_usd:.2f} USD)")
                    raise Interrupted("paid cap reached")
            bot = self.procs.get("seat_bot")
            if bot is not None and bot.poll() is not None and bot.returncode != 0:
                log(f"the seat bot exited with {bot.returncode}; stopping the session")
                raise Interrupted("seat bot failed")
            time.sleep(0.2)
        self.exit_codes["runner"] = runner.returncode

    def paid_spend(self):
        """Modeled regional Bedrock charge from complete trace rows.

        A torn final row is ignored while the runner is writing. The 2-cent
        reserve covers one in-flight 40k-context, 512-output request at the
        configured GPT-6 Luna regional list rates.
        """
        if self.args.teammate_provider != "mantle":
            return 0.0
        from llm_pricing import call_cost_usd

        try:
            lines = self.path("trace.jsonl").read_text().splitlines()
        except FileNotFoundError:
            return 0.0
        total = 0.0
        for line in lines:
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            if row.get("record_type") != "step":
                continue
            prompt = row.get("tokens_prompt") or 0
            completion = row.get("tokens_completion") or 0
            if not prompt and not completion:
                continue
            total += call_cost_usd(
                PAID_MODEL, prompt, completion,
                cached_tokens=row.get("tokens_cached") or 0,
                cache_write_tokens=row.get("tokens_cache_write") or 0,
            )
        return total

    def paid_ledger_event(self, status):
        """Reserve and settle FP2 against the shared P5 envelope."""
        if self.args.teammate_provider != "mantle":
            return
        P5_LEDGER.parent.mkdir(parents=True, exist_ok=True)
        with P5_LEDGER.open("a+") as ledger:
            fcntl.flock(ledger, fcntl.LOCK_EX)
            ledger.seek(0)
            rows = [json.loads(line) for line in ledger if line.strip()]
            latest = {row["session"]: row for row in rows}
            if status == "reserved":
                if self.name in latest:
                    raise RuntimeError(f"FP2 session {self.name} already has a P5 ledger entry")
                committed = sum(row.get("reserved_usd", 0.0)
                                if row["status"] == "reserved"
                                else row.get("modeled_usd", 0.0)
                                for row in latest.values())
                if committed + self.args.paid_cap_usd > P5_ENVELOPE_USD:
                    raise RuntimeError("P5 spend envelope would be exceeded")
                self.paid_reserved = True
            elif not self.paid_reserved or latest.get(self.name, {}).get("status") != "reserved":
                raise RuntimeError("FP2 spend settlement has no live reservation")
            row = {"session": self.name, "status": status,
                   "timestamp_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
                   "model": PAID_MODEL, "pricing_basis": "bedrock_list",
                   "reserved_usd": self.args.paid_cap_usd,
                   "modeled_usd": round(self.paid_spend(), 6) if status == "settled" else None,
                   "record": str(self.dir),
                   "run_status": self.status if status == "settled" else None}
            ledger.seek(0, os.SEEK_END)
            ledger.write(json.dumps(row, sort_keys=True) + "\n")
            ledger.flush()
            os.fsync(ledger.fileno())
            fcntl.flock(ledger, fcntl.LOCK_UN)

    # -- interruption --

    _interrupted = False

    def on_signal(self, signum, frame):
        if Session._interrupted:
            return
        Session._interrupted = True
        log(f"{signal.Signals(signum).name}: shutting the session down")

    def check_interrupt(self):
        if Session._interrupted:
            raise Interrupted("signal")

    # -- shutdown and the record --

    def stop_session(self):
        """The runner first (SIGINT lets it stop its sim), then the bot and
        the recorder. The bridge and the viewer stay up for the reveal."""
        self.stop_process("runner", first=signal.SIGINT, grace_s=15.0)
        bot = self.procs.get("seat_bot")
        if bot is not None:
            # After a finished episode the bot has its end and leaves by itself.
            if self.status == "finished":
                try:
                    bot.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    pass
            self.stop_process("seat_bot", grace_s=2.0)
        self.recorder_stop.set()
        if self.recorder_thread is not None:
            self.recorder_thread.join(timeout=15)

    def stop_servers(self):
        for name in ("viewer", "bridge"):
            self.stop_process(name, grace_s=5.0)
        if self.http is not None:
            self.http.shutdown()
            self.http.server_close()
            self.http = None
        for fh in self.files:
            try:
                fh.close()
            except OSError:
                pass
        self.files = []
        self.delete_tokens_file()

    def delete_tokens_file(self):
        try:
            self.tokens_file.unlink()
        except FileNotFoundError:
            pass

    def write_config_copy(self):
        from openreward import sim_manager

        self.agent_count = int(
            sim_manager.SimManager(self.args.config, seed=self.args.seed).agent_count)
        if not 0 <= self.args.seat < self.agent_count:
            raise SystemExit(f"play: {self.args.config} has no seat {self.args.seat}")
        if (self.args.teammate_provider == "mantle" and
                self.args.paid_cap_usd <= PAID_STOP_RESERVE_USD * (self.agent_count - 1)):
            raise SystemExit("play: paid cap is too small for the model teammate count")
        source = next(p for p in (ROOT / "episodes" / f"{self.args.config}.toml",
                                  ROOT / "episodes" / "demand" / f"{self.args.config}.toml")
                      if p.is_file())
        self.config_source = source
        self.path("episode.toml").write_bytes(source.read_bytes())

    def run_replay_check(self):
        trace = self.path("trace.jsonl")
        if not trace.is_file() or read_result(self.path("runner.log")) is None:
            self.path("replay.txt").write_text(
                "not run: the session has no RESULT_JSON (it was interrupted)\n")
            return None
        cmd = [sys.executable, str(REPLAY), str(trace),
               "--result", str(self.path("runner.log")),
               "--sim-binary", self.sim_binary,
               "--out", str(self.path("replay.json"))]
        if self.path("metrics.bin").is_file():
            cmd += ["--metrics", str(self.path("metrics.bin"))]
        self.commands["replay_check"] = [str(c) for c in cmd]
        log("running the replay check")
        done = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
        self.path("replay.txt").write_text(done.stdout + done.stderr)
        self.exit_codes["replay_check"] = done.returncode
        try:
            return json.loads(self.path("replay.json").read_text())
        except (OSError, json.JSONDecodeError):
            return None

    def versions(self):
        import seat_protocol

        out = {
            **self.git_identity,
            "thaw_protocol_version": cargo_version(ROOT / "thaw-protocol" / "Cargo.toml"),
            "seat_protocol_version": seat_protocol.SEAT_PROTOCOL_VERSION,
            "python": sys.version.split()[0],
            "sources": {path.name: sha256_file(path)
                        for path in (Path(__file__), SEAT_BOT, LLM_AGENT)},
            "binaries": {},
        }
        for name, path in (("thaw-sim", self.sim_binary), ("thaw-bridge", self.bridge_binary),
                           ("viewer", self.viewer_artifact)):
            if path and Path(path).is_file():
                out["binaries"][name] = {"path": str(path), "sha256": sha256_file(path)}
        if self.sim_source:
            out["binaries"].setdefault("thaw-sim", {})["selected_by"] = self.sim_source
        return out

    def write_record(self):
        result = read_result(self.path("runner.log"))
        if result is not None:
            self.path("result.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
        replay = self.run_replay_check()
        secrets_ = (self.seat_token, self.observer_token)
        commands = {name: redact(shlex.join(cmd), secrets_) for name, cmd in self.commands.items()}
        manifest = {
            "session": self.name,
            "status": self.status,
            "started_utc": dt.datetime.fromtimestamp(self.started, dt.timezone.utc).isoformat(),
            "wall_s": round(time.monotonic() - self.started_mono, 1),
            "config": self.args.config,
            "config_source": str(self.config_source.relative_to(ROOT)),
            "config_sha256": sha256_file(self.path("episode.toml")),
            "seed": self.args.seed,
            "arm": {"name": self.args.arm, "assigned_latency_ticks": self.args.assigned_ticks,
                    "pace_tps": self.args.pace, "messaging": self.args.messaging,
                    "wake_on_message": self.args.wake_on_message},
            "seat": self.args.seat,
            "controller": ("bot:view" if self.args.headless
                           else f"human:{self.args.pseudonym}"),
            "teammates": {str(i): (self.args.teammate if self.args.teammate != "model"
                                   else (f"model:fake:{self.args.teammate_policy}"
                                         if self.args.teammate_provider == "fake"
                                         else f"model:mantle:{PAID_MODEL}"))
                          for i in range(self.agent_count) if i != self.args.seat},
            "paid_spend": ({"basis": "bedrock_list", "model": PAID_MODEL,
                            "modeled_usd": round(self.paid_spend(), 6),
                            "session_cap_usd": self.args.paid_cap_usd}
                           if self.args.teammate_provider == "mantle" else None),
            "teammate_kinds_disclosed": not self.corruption_config(),
            "condition_header": "off",
            "viewer": "headless" if self.args.headless else self.args.viewer,
            "viewer_url": redact(self.viewer_url, secrets_) if self.viewer_url else None,
            "seat_route": self.seat_ws if self.bridge_addr else None,
            "spectate_endpoint": self.spectate_endpoint,
            "env": getattr(self, "env_recorded", {}),
            "commands": commands,
            "exit_codes": self.exit_codes,
            "recorder": self.recorder_result,
            "reveal_route_status": self.reveal_route,
            "versions": self.versions(),
            "replay_check": (None if replay is None else {
                "passed": replay.get("passed"), "references": replay.get("references"),
                "failed_checks": replay.get("failed_checks")}),
        }
        self.path("manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
        self.path("summary.md").write_text(summary_text(self, manifest, result, replay))
        missing = missing_files(self.dir)
        return manifest, result, replay, missing

    def check_reveal_route(self):
        """After the end the spectator route opens for the seat's token and
        still refuses a request with no token (HTTP status, 101 = open)."""
        import ws_client

        def status(path):
            try:
                ws = ws_client.WebSocket.connect(f"ws://{self.bridge_addr}{path}", timeout=10)
            except ws_client.HandshakeRefused as refused:
                return refused.status
            except OSError as exc:
                return repr(exc)
            ws.close()
            return 101

        if self.bridge_addr and self.procs.get("bridge") and self.procs["bridge"].poll() is None:
            self.reveal_route = {
                "seat_token": status(f"/spectate?token={self.seat_token}"),
                "no_token": status("/spectate"),
            }

    def reveal_links(self):
        """The reveal: the spectator route with the seat's token, which the
        bridge opens after the seat's end (it holds the stream's latest
        header, frame and end, not the whole episode), and the full
        recording in the native viewer."""
        spectate = f"ws://{self.bridge_addr}/spectate?token={self.seat_token}"
        native = viewer_target_dir() / "release" / "thaw-viewer"
        links = {"native_replay": f"{native} --frames {self.path('session.thawrec')}",
                 "native_live": f"{native} --live '{spectate}'"}
        if self.http is not None:
            port = self.http.server_address[1]
            query = urllib.parse.urlencode({"live": spectate})
            links["web_live"] = f"http://127.0.0.1:{port}/?{query}"
        return links

    def reveal(self):
        links = self.reveal_links()
        lines = ["Reveal (the spectator's view, open to your seat's token now):"]
        if "web_live" in links:
            lines.append(f"  web, the final state:      {links['web_live']}")
        lines.append(f"  native, the final state:   {links['native_live']}")
        lines.append(f"  native, the whole episode: {links['native_replay']}")
        print("\n".join(lines) + "\n", flush=True)
        if self.args.linger_s <= 0 or not sys.stdin.isatty():
            return
        print(f"Press Enter (or Ctrl-C) to stop the bridge and the page "
              f"(they stop by themselves in {self.args.linger_s:.0f} s).", flush=True)
        deadline = time.monotonic() + self.args.linger_s
        while time.monotonic() < deadline and not Session._interrupted:
            ready, _, _ = select.select([sys.stdin], [], [], 0.5)
            if ready:
                sys.stdin.readline()
                break

    # -- the whole session --

    def run(self):
        args = self.args
        for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
            signal.signal(sig, self.on_signal)
        self.write_config_copy()
        log(f"session {self.name} -> {self.dir}")
        self.paid_ledger_event("reserved")
        try:
            self.start_runner()
            self.wait_for_spectate_endpoint()
            self.start_recorder()
            self.start_bridge()
            self.start_viewer()
            self.status = "running"
            self.wait_for_runner()
            self.status = "finished" if self.exit_codes.get("runner") == 0 else "runner_failed"
        except Interrupted as exc:
            self.status = ("interrupted" if str(exc) == "signal" else
                           "paid_cap_reached" if str(exc) == "paid cap reached" else
                           "seat_bot_failed")
        except Exception:
            self.status = "launcher_error"
            raise
        finally:
            log("shutting down")
            try:
                self.stop_session()
                if self.status == "finished":
                    self.check_reveal_route()
                manifest, result, replay, missing = self.write_record()
                if self.paid_reserved:
                    self.paid_ledger_event("settled")
                print(self.path("summary.md").read_text(), flush=True)
                log(f"session record: {self.dir}")
                if missing:
                    log(f"the record is missing: {', '.join(missing)}")
                if not args.headless and self.status == "finished":
                    self.reveal()
            finally:
                self.stop_servers()
        ok = (self.status == "finished" and not missing
              and replay is not None and replay.get("passed"))
        return 0 if ok else 1


# -- the record's checks and summary ------------------------------------------------

def missing_files(directory):
    directory = Path(directory)
    missing = [name for name in RECORD_FILES
               if not (directory / name).is_file() or (directory / name).stat().st_size == 0]
    if (directory / "tokens.json").exists():
        missing.append("tokens.json (not deleted)")
    return missing


def _seat_trace_counts(trace, seat):
    """The seat's decisions from the trace: command rows sent to the sim,
    waits, and control rows."""
    commands = waits = control = 0
    sources = {}
    try:
        lines = Path(trace).read_text().splitlines()
    except OSError:
        return None
    for line in lines:
        if not line.strip():
            continue
        row = json.loads(line)
        if row.get("record_type") not in (None, "step") or int(row.get("agent_id", -1)) != seat:
            continue
        name = str(row.get("action_name"))
        if name.startswith("seat_"):
            control += 1
            continue
        source = row.get("seat_source")
        if source:
            sources[source] = sources.get(source, 0) + 1
        if name in ("wait_for", "advance_ticks"):
            waits += 1
        elif (row.get("tool_metadata") or {}).get("tick_after") is not None and row.get("dispatched"):
            commands += 1
    return {"commands": commands, "waits": waits, "control_rows": control, "sources": sources}


def summary_text(session, manifest, result, replay):
    seat = session.args.seat
    lines = [f"# Session {session.name}", ""]
    lines.append(f"- Status: {manifest['status']}")
    lines.append(f"- Config: {manifest['config']} (seed {manifest['seed']}), arm "
                 f"{manifest['arm']['name']}, pace {manifest['arm']['pace_tps']} ticks/s, "
                 f"messaging {manifest['arm']['messaging']}")
    team = ", ".join(f"{k}: {v}" for k, v in manifest["teammates"].items())
    disclosed = "kinds disclosed" if manifest.get("teammate_kinds_disclosed", True) \
        else "kinds not disclosed"
    lines.append(f"- Seat {seat}: {manifest['controller']}; teammates {team} ({disclosed})")
    if result is not None:
        lines.append(f"- Outcome: {result.get('outcome')}")
        lines.append(f"- Survival: {result.get('survival_ticks')} ticks")
        if result.get("total_reward") is not None:
            lines.append(f"- Total reward: {result.get('total_reward')}")
        block = (result.get("per_agent") or {}).get(str(seat)) or {}
        if block:
            answered = ", ".join(f"{k} {v}" for k, v in (block.get("seat_answered_by") or {}).items())
            lines.append(f"- Turns: {block.get('seat_turns')} (answered by: {answered or 'none'})")
            wall = block.get("decision_wall_ms") or {}
            if wall.get("n"):
                lines.append(f"- Decision wall time: p50 {wall.get('p50')} ms, "
                             f"p90 {wall.get('p90')} ms, max {wall.get('max')} ms "
                             f"over {wall.get('n')} decisions")
            lines.append(f"- Reminders {block.get('seat_reminders')}, detaches "
                         f"{block.get('seat_detaches')}, errors "
                         f"{block.get('seat_errors') or {}}, abandoned "
                         f"{block.get('seat_abandoned')}")
    else:
        lines.append("- Outcome: none (no RESULT_JSON; the session did not finish)")
    counts = _seat_trace_counts(session.path("trace.jsonl"), seat)
    if counts is not None:
        lines.append(f"- Seat commands sent to the sim: {counts['commands']}; waits "
                     f"{counts['waits']}; control rows {counts['control_rows']}")
    if replay is not None:
        lines.append(f"- Team commands replayed: {replay.get('commands')} "
                     f"({replay.get('seat_commands')} from the seat)")
    lines.append(f"- Wall time: {manifest['wall_s']} s")
    if replay is None:
        lines.append("- Replay check: not run")
    else:
        verdict = "PASS" if replay.get("passed") else "FAIL"
        refs = ", ".join(replay.get("references") or []) or "none"
        failed = ", ".join(replay.get("failed_checks") or []) or "none"
        lines.append(f"- Replay check: {verdict} (references: {refs}; failed: {failed})")
    rec = manifest.get("recorder") or {}
    lines.append(f"- Recording: session.thawrec, {rec.get('frames', 0)} frames, "
                 f"last tick {rec.get('last_tick')}")
    versions = manifest["versions"]
    dirty = " (dirty)" if versions.get("git_dirty") else ""
    lines.append(f"- Build: git {str(versions.get('git_sha'))[:12]}{dirty}, thaw-protocol "
                 f"{versions.get('thaw_protocol_version')}, seat protocol "
                 f"{versions.get('seat_protocol_version')}")
    missing = missing_files(session.dir)
    missing = [m for m in missing if m != "summary.md"]
    lines.append(f"- Record: {'complete' if not missing else 'missing ' + ', '.join(missing)}")
    return "\n".join(lines) + "\n"


# -- the command line -----------------------------------------------------------

def parse_args(argv=None):
    p = argparse.ArgumentParser(
        description="Play one scientist's seat beside scripted teammates (HS-5).",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    p.add_argument("--config", default="fog_r60_1x", help="episode config under episodes/")
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--arm", default="assigned16",
                   help="clock arm: paused, or assigned<N> (N ticks per command)")
    p.add_argument("--seat", type=int, default=0, help="the scientist you play")
    p.add_argument("--teammate", default="heuristic-comms",
                   choices=(*SCRIPTED_TEAMMATES, "model"),
                   help="every other seat: a scripted policy, or model (the per-agent "
                        "model loop on fake or Mantle)")
    p.add_argument("--teammate-provider", default="fake", choices=("fake", "mantle"),
                   help="fake is free; mantle uses GPT-6 Luna at medium effort")
    p.add_argument("--paid-cap-usd", type=float, default=2.0,
                   help="modeled regional Bedrock list-price ceiling for one FP2 session")
    p.add_argument("--teammate-policy", default="heuristic-comms",
                   help="the fake provider's policy for model teammates")
    p.add_argument("--messaging", choices=("on", "off"), default="on")
    p.add_argument("--wake-on-message", choices=("on", "off"), default="on")
    p.add_argument("--pace", type=float, default=120.0,
                   help="display pace in ticks per second (0: unpaced)")
    p.add_argument("--pseudonym", default="anon", help="controller id human:<pseudonym>")
    p.add_argument("--max-steps", type=int, default=0,
                   help="tool calls per scientist before the runner stops (0: no cap)")
    p.add_argument("--wall-timeout", type=int, default=None,
                   help="runner wall budget in seconds (runner default: four hours)")
    p.add_argument("--seat-reminder-s", type=float, default=None)
    p.add_argument("--seat-timeout-s", type=float, default=None)
    p.add_argument("--seat-abandon-s", type=float, default=None)
    p.add_argument("--viewer", choices=("web", "native", "none"), default="web")
    p.add_argument("--no-open", action="store_true", help="print the web URL, do not open it")
    p.add_argument("--web-port", type=int, default=0, help="web viewer port (0: any free)")
    p.add_argument("--bridge-port", type=int, default=0, help="bridge port (0: any free)")
    p.add_argument("--no-build", action="store_true",
                   help="use the binaries and bundle as they are")
    p.add_argument("--rebuild-viewer", action="store_true", help="rebuild the web bundle")
    p.add_argument("--linger-s", type=float, default=1800.0,
                   help="after the end, keep the bridge and page up for the reveal "
                        "until Enter, Ctrl-C or this many seconds (0: stop at once)")
    p.add_argument("--headless", action="store_true",
                   help="the seat bot plays through the bridge instead of a person")
    p.add_argument("--bot-delay-ms", type=float, default=0.0)
    p.add_argument("--bot-timeout-s", type=float, default=3600.0)
    p.add_argument("--session", default=None, help="session name (default: time, config, arm, seed)")
    p.add_argument("--out-root", default=str(SESSIONS), help="where session directories go")
    args = p.parse_args(argv)
    if args.teammate_provider == "mantle" and args.teammate != "model":
        p.error("--teammate-provider mantle requires --teammate model")
    if not math.isfinite(args.paid_cap_usd) or args.paid_cap_usd <= PAID_STOP_RESERVE_USD:
        p.error("--paid-cap-usd must exceed the 0.02 USD in-flight reserve")
    if args.teammate_provider == "mantle" and not os.environ.get("THAW_AWS_PROFILE"):
        p.error("GPT-6 teammate requires THAW_AWS_PROFILE for Bedrock Mantle")
    if args.arm == "paused":
        args.assigned_ticks = None
    else:
        match = re.fullmatch(r"assigned(\d+)", args.arm)
        if not match or int(match.group(1)) <= 0:
            p.error("--arm must be paused or assigned<N> (the replay and live clocks "
                    "are not play arms yet)")
        args.assigned_ticks = int(match.group(1))
    if args.headless:
        args.viewer = "none"
        args.no_open = True
        # The runner sees an out-of-process bot as a person; the pseudonym
        # marks its rows (human:seat-bot) and the manifest says bot:view.
        if args.pseudonym == "anon":
            args.pseudonym = "seat-bot"
    return args


def main(argv=None):
    args = parse_args(argv)
    build_binaries(args)
    session = Session(args)
    return session.run()


if __name__ == "__main__":
    sys.exit(main())
