"""A fake itch API and a throwaway world for the itch-kit tests and demo.

``FakeItch`` serves ``/profile`` and ``/profile/games`` on a loopback port,
answering by the Bearer key it receives, and records every request. ``World``
builds a home directory whose ``.config/itch`` holds two fake personas, their keys and
forbid lists, a fake butler, and a game repository with one channel. Nothing
here touches the real ``~/.config/itch`` or the network.

    with World(Path(tmp)) as world:
        world.run("preflight")
        code, output = world.run_tty("push", answer="pen-game\n")   # answers on a pseudo-terminal
"""

from __future__ import annotations

import io
import json
import os
import select
import shutil
import subprocess
import sys
import threading
import time
import zipfile
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Callable

KIT = Path(__file__).resolve().parents[1]
TOOL = KIT / "itch_release.py"
FAKE_BUTLER = Path(__file__).resolve().with_name("fake_butler.py")

# Two fake personas. The keys are canaries: no output may ever contain them.
PEN = "pen-name"
PEN_USER = "penname"
PEN_KEY = "pencanaryKEY0123456789abcdefABCDEF"
REAL = "real-name"
REAL_USER = "realname"
REAL_KEY = "realcanaryKEY9876543210fedcbaFEDCBA"
SCOPED_KEY = "scopedcanaryKEY000111222333444555"
FORBIDDEN = "Secret Other Name"


@dataclass
class Request:
    path: str
    authorization: str | None


@dataclass
class FakeItch:
    """Users by key, games by user, and what each request carried."""

    users: dict[str, str] = field(default_factory=lambda: {PEN_KEY: PEN_USER, REAL_KEY: REAL_USER})
    games: dict[str, list[str]] = field(default_factory=lambda: {
        PEN_USER: [f"https://{PEN_USER}.itch.io/pen-game"],
        REAL_USER: [f"https://{REAL_USER}.itch.io/real-game"]})
    scoped: set[str] = field(default_factory=lambda: {SCOPED_KEY})
    redirect: bool = False
    # The host /profile gives as the account's page, by username; {user}.itch.io when absent.
    hosts: dict[str, str] = field(default_factory=dict)
    requests: list[Request] = field(default_factory=list)

    def __enter__(self) -> "FakeItch":
        fake = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args: object) -> None:
                pass

            def do_GET(self) -> None:  # noqa: N802 - http.server's name
                auth = self.headers.get("Authorization")
                fake.requests.append(Request(self.path, auth))
                if fake.redirect and self.path != "/elsewhere":
                    self.send_response(302)
                    self.send_header("Location", "/elsewhere")
                    self.end_headers()
                    return
                key = auth[len("Bearer "):] if auth and auth.startswith("Bearer ") else ""
                if key in fake.scoped:
                    return self.reply(403, {"errors": ["invalid scope"]})
                user = fake.users.get(key)
                if user is None:
                    return self.reply(401, {"errors": ["invalid key"]})
                if self.path == "/profile":
                    host = fake.hosts.get(user, f"{user}.itch.io")
                    return self.reply(200, {"user": {"username": user, "url": f"https://{host}"}})
                if self.path == "/profile/games":
                    return self.reply(200, {"games": [{"url": url} for url in fake.games.get(user, [])]})
                return self.reply(404, {"errors": ["not found"]})

            def reply(self, code: int, body: dict) -> None:
                data = json.dumps(body).encode()
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, args=(0.05,), daemon=True)
        self.thread.start()
        return self

    @property
    def base(self) -> str:
        return f"http://127.0.0.1:{self.server.server_address[1]}"

    def __exit__(self, *exc: object) -> None:
        self.server.shutdown()
        self.server.server_close()


def write_secret(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8")
    path.chmod(0o600)


def make_zip(path: Path, members: dict[str, str | bytes], comment: bytes = b"") -> None:
    """A deflated zip, as real builds are, so a scan of the raw zip bytes would find nothing."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, data in members.items():
            archive.writestr(name, data)
        archive.comment = comment


def zip_bytes(members: dict[str, str | bytes]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, data in members.items():
            archive.writestr(name, data)
    return buffer.getvalue()


# Run under a new session, this makes its stdin the controlling terminal and then runs the tool.
TTY_HELPER = ("import fcntl, os, sys, termios; fcntl.ioctl(0, termios.TIOCSCTTY, 0); "
              "os.execv(sys.argv[1], sys.argv[1:])")
# Variables a CI runner or the caller's shell sets that would change what the tool does.
AMBIENT = ("BUTLER_API_KEY", "ITCH_PERSONA", "GITHUB_ACTIONS", "CI", "RUNNER_TEMP", "TMPDIR")


class World:
    """A throwaway itch directory, fake butler, fake API and game repository under ROOT."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.home = root / "home"
        self.itch = self.home / ".config" / "itch"
        self.personas = self.itch / "personas"
        self.personas.mkdir(parents=True)
        self.itch.chmod(0o700)
        self.personas.chmod(0o700)
        self.bin = root / "bin"
        self.bin.mkdir()
        self.butler = self.bin / "real-butler"
        shutil.copyfile(FAKE_BUTLER, self.butler)
        self.butler.chmod(0o755)
        self.log = root / "butler.jsonl"
        self.registry = {
            PEN: {"itch_user": PEN_USER, "key_file": f"personas/{PEN}.key", "forbid": f"personas/{PEN}.forbid"},
            REAL: {"itch_user": REAL_USER, "key_file": f"personas/{REAL}.key", "forbid": f"personas/{REAL}.forbid"},
        }
        self.write_registry()
        write_secret(self.personas / f"{PEN}.key", PEN_KEY + "\n")
        write_secret(self.personas / f"{REAL}.key", REAL_KEY)
        write_secret(self.personas / f"{PEN}.forbid", f"# names that never ship as {PEN}\n\n{FORBIDDEN}\nreal-name\n")
        write_secret(self.personas / f"{REAL}.forbid", "pen-name\n")
        self.game = root / "game"
        (self.game / "release").mkdir(parents=True)
        self.write_config()
        (self.game / "release.json").write_text(json.dumps({"version": "1.2.3"}), encoding="utf-8")
        make_zip(self.game / "dist" / "pen-game-1.2.3-html5.zip",
                 {"index.html": "<title>Pen Game</title>", "assets/data.bin": bytes(range(256))})
        self.api = FakeItch()
        # The first PATH entry; tests put a guard named butler here.
        self.path_dir = root / "path"
        self.path_dir.mkdir()

    def write_registry(self, butler: str | None = None, extra: str = "") -> None:
        lines = ["schema = 1", f"butler = {json.dumps(butler or str(self.butler))}", extra]
        for name, row in self.registry.items():
            lines.append(f"[persona.{name}]")
            lines.extend(f"{key} = {json.dumps(value)}" for key, value in row.items())
        (self.itch / "personas.toml").write_text("\n".join(lines) + "\n", encoding="utf-8")

    def write_config(self, persona: str = PEN, target: str = f"{PEN_USER}/pen-game",
                     version: str = '{ file = "release.json", key = "version" }',
                     channels: dict[str, str] | None = None, extra: str = "") -> None:
        channels = channels or {"html5": "dist/pen-game-*-html5.zip"}
        rows = "\n".join(f"{name} = {json.dumps(pattern)}" for name, pattern in channels.items())
        (self.game / "release" / "itch-publish.toml").write_text(
            f'schema = 1\npersona = "{persona}"\ntarget = "{target}"\nversion = {version}\n{extra}\n'
            f'[channels]\n{rows}\n',
            encoding="utf-8")

    def __enter__(self) -> "World":
        self.api.__enter__()
        return self

    def __exit__(self, *exc: object) -> None:
        self.api.__exit__(*exc)

    def env(self, **extra: str) -> dict[str, str]:
        env = {name: value for name, value in os.environ.items()
               if name not in AMBIENT and not name.startswith(("BUTLER_", "ITCHIO_"))}
        # PATH holds python3 for the fake butler's shebang and the system tools, never a real butler.
        self.tmpdir = self.root / "tmp"
        self.tmpdir.mkdir(exist_ok=True)
        env.update({"FAKE_BUTLER_LOG": str(self.log), "HOME": str(self.home), "PYTHONDONTWRITEBYTECODE": "1",
                    "PATH": os.pathsep.join([str(self.path_dir), str(Path(sys.executable).parent), os.defpath]),
                    "TMPDIR": str(self.tmpdir)})
        env.update(extra)
        return env

    def argv(self, args: tuple[str, ...], butler: bool) -> list[str]:
        common = ["--itch-dir", str(self.itch), "--api-base", self.api.base]
        if butler:
            common += ["--butler", str(self.butler)]
        words = list(args)
        # Common options go after the leaf command: persona ACTION, or preflight/push.
        split = 2 if words[:1] == ["persona"] else 1
        return [sys.executable, "-I", str(TOOL), *words[:split], *common, *words[split:]]

    def run(self, *args: str, stdin: str = "", env: dict[str, str] | None = None,
            butler: bool = False) -> subprocess.CompletedProcess:
        """Run itch_release.py ARGS in the game repository against the fake API and butler, stdin piped."""
        return subprocess.run(self.argv(args, butler), cwd=self.game, input=stdin, capture_output=True, text=True,
                              env=env if env is not None else self.env(), start_new_session=True, timeout=60)

    def run_tty(self, *args: str, answer: str | None, env: dict[str, str] | None = None, butler: bool = False,
                on_prompt: Callable[[], None] | None = None) -> tuple[int, str]:
        """Run ARGS on a new pseudo-terminal, typing ANSWER at the confirmation prompt (None: end of input).

        ON_PROMPT runs once the prompt shows, before the answer is typed.

        Returns the exit status and everything written to the terminal.
        """
        master, slave = os.openpty()
        process = subprocess.Popen([sys.executable, "-I", "-c", TTY_HELPER, *self.argv(args, butler)],
                                   stdin=slave, stdout=slave, stderr=slave, cwd=self.game,
                                   env=env if env is not None else self.env(), start_new_session=True)
        os.close(slave)
        output = b""
        answered = False
        deadline = time.monotonic() + 60
        try:
            while time.monotonic() < deadline:
                ready, _, _ = select.select([master], [], [], 0.2)
                if not ready:
                    if process.poll() is not None:
                        break
                    continue
                try:
                    data = os.read(master, 65536)
                except OSError:  # EIO once the child has closed the terminal
                    break
                if not data:
                    break
                output += data
                if not answered and b"Type the game slug" in output:
                    if on_prompt is not None:
                        on_prompt()
                    os.write(master, b"\x04" if answer is None else answer.encode())
                    answered = True
            else:
                process.kill()
                raise TimeoutError("the tool did not finish on its terminal")
            process.wait(timeout=30)
        finally:
            os.close(master)
        return process.returncode, output.decode("utf-8", "replace").replace("\r\n", "\n")

    def calls(self) -> list[dict]:
        if not self.log.exists():
            return []
        return [json.loads(line) for line in self.log.read_text(encoding="utf-8").splitlines()]
