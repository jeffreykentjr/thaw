#!/usr/bin/env python3
"""Push a game to itch.io under the right persona, or refuse.

Each game names its persona and its itch target in a tracked file,
``release/itch-publish.toml``. Each persona's API key lives in a mode-0600 file
under ``~/.config/itch/personas/``, and the machine-local registry
``~/.config/itch/personas.toml`` ties each persona to its itch username, key
file and forbid list. Before it uploads anything this tool asks the itch API
which account the key belongs to and refuses the push when that account is not
the target's user or the game is not in that account's game list.

    itch-release persona add PERSONA       # prompt for a key, keep it only if /profile names the persona's user
    itch-release persona check [PERSONA]   # re-run the /profile check on stored keys
    itch-release persona list              # personas and usernames; never keys
    itch-release preflight [--config FILE] [--ci]
    itch-release push [--config FILE] [--ci]

Preflight checks, in order; push runs them all and stops at the first failure:

  1 config     the config loads, its persona is in the registry and the target's user is that persona's
  2 env        (local) BUTLER_API_KEY is unset; butler would prefer it to -i without saying so
  3 key file   (local) exists, mode 0600 and owned by you, under ~/.config/itch/personas/; that directory
               and ~/.config/itch are 0700 and yours; ~/.config/itch/butler_creds does not exist
  4 account    GET /profile names the target's user (without case)
  5 game       GET /profile/games lists the game at the account's own itch.io address, or at a
               custom domain the config lists under domains
  6 artifacts  every channel glob matches exactly one file; the version resolves and is not empty.
               Each file is copied into a private directory, and that copy is what is scanned and pushed
  7 leak scan  (local) no line of the persona's forbid list appears in any artifact, without case
  8 probe      butler -i KEYFILE status TARGET exits 0
  9 confirm    (local push) the owner types the game slug on the terminal; there is no --yes and
               no piped answer

Every run works in a private 0700 directory (under RUNNER_TEMP when set) that
holds a 0600 copy of the checked key, which is the only key file butler sees,
and the staged artifacts. It is removed on exit, on SIGTERM and on SIGHUP.

``--ci`` runs only on GitHub Actions (GITHUB_ACTIONS and CI are "true"); local
pushes never use it. It takes the key from BUTLER_API_KEY, skips the registry
and checks 2, 3, 7 and 9, and refuses unless ITCH_PERSONA equals the config's
persona.

butler always runs by absolute path with every BUTLER_* and ITCHIO_* variable
and any variable holding the key removed from its environment, and the key is
passed only as the -i file. No key is ever written to argv, stdout, stderr or
an error message.

Exit status: 0 done, 1 refused or failed, 2 bad usage.
"""

from __future__ import annotations

import argparse
import bz2
import codecs
import getpass
import glob
import gzip
import hashlib
import io
import ipaddress
import json
import lzma
import os
import re
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import tomllib
import urllib.error
import urllib.parse
import urllib.request
import zipfile
import zlib
from dataclasses import dataclass, field
from pathlib import Path
from typing import IO, Callable, Iterator, TextIO

API_BASE = "https://api.itch.io"
ENV_KEY = "BUTLER_API_KEY"
ENV_PERSONA = "ITCH_PERSONA"
DEFAULT_CONFIG = Path("release") / "itch-publish.toml"
HTTP_TIMEOUT = 30.0
# A key is one token of printable ASCII; anything else could break a header or a file butler reads.
KEY_PATTERN = re.compile(r"[\x21-\x7e]{8,512}")
# Nested archives and compressed members up to this size are unpacked in memory; larger ones spool to disk.
SPOOL_BYTES = 64 * 1024 * 1024
CHUNK_BYTES = 4 * 1024 * 1024
# How many zips or compressed streams deep the leak scan reads; anything deeper is refused, not skipped.
MAX_DEPTH = 4
GUARD_MARK = b"itch-kit butler guard"

CHECKS = {1: "config", 2: "env", 3: "key file", 4: "account", 5: "game", 6: "artifacts",
          7: "leak scan", 8: "probe", 9: "confirm"}


class Refusal(Exception):
    """A check refused. ``step`` is the preflight check number, or 0 outside preflight."""

    def __init__(self, step: int, message: str) -> None:
        super().__init__(message)
        self.step = step
        self.message = message


# Every key this process has held. say() and the error path remove them from all output.
_SECRETS: set[str] = set()


def remember_secret(value: str) -> None:
    if value:
        _SECRETS.add(value)


def redact(text: str) -> str:
    for secret in sorted(_SECRETS, key=len, reverse=True):
        text = text.replace(secret, "[key]")
    return text


def say(text: str, stream: TextIO | None = None) -> None:
    print(redact(text), file=stream or sys.stdout, flush=True)


# butler and its itch.io library read these; BUTLER_HTTP_DEBUG can log requests, ITCHIO_API_KEYS holds keys.
CHILD_ENV_DROP = ("BUTLER_", "ITCHIO_")


def child_env() -> dict[str, str]:
    """This process's environment without any BUTLER_* or ITCHIO_* variable and without any value holding a key."""
    return {name: value for name, value in os.environ.items()
            if not name.upper().startswith(CHILD_ENV_DROP) and not any(secret in value for secret in _SECRETS)}


def check_key_text(raw: str, step: int, where: str) -> str:
    key = raw.strip()
    if not KEY_PATTERN.fullmatch(key):
        raise Refusal(step, f"{where} does not hold an itch API key (one token of 8 to 512 printable characters)")
    remember_secret(key)
    return key


# Registry and config


@dataclass
class Persona:
    name: str
    itch_user: str
    key_file: Path
    forbid: Path | None


@dataclass
class Registry:
    itch_dir: Path
    butler: Path | None
    personas: dict[str, Persona]

    @property
    def personas_dir(self) -> Path:
        return self.itch_dir / "personas"

    def persona(self, name: str, step: int = 0) -> Persona:
        if name not in self.personas:
            raise Refusal(step, f"persona {name!r} is not in {self.itch_dir / 'personas.toml'}")
        return self.personas[name]


def load_registry(itch_dir: Path, step: int = 0) -> Registry:
    path = itch_dir / "personas.toml"
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise Refusal(step, f"no persona registry at {path}") from None
    except (OSError, tomllib.TOMLDecodeError, UnicodeDecodeError) as error:
        raise Refusal(step, f"cannot read {path}: {error}") from None
    if data.get("schema") != 1:
        raise Refusal(step, f"{path}: schema must be 1")
    butler = data.get("butler")
    if butler is not None and not isinstance(butler, str):
        raise Refusal(step, f"{path}: butler must be a path")
    personas: dict[str, Persona] = {}
    table = data.get("persona", {})
    if not isinstance(table, dict):
        raise Refusal(step, f"{path}: [persona.NAME] tables expected")
    for name, row in table.items():
        if not isinstance(row, dict) or not isinstance(row.get("itch_user"), str) or not isinstance(row.get("key_file"), str):
            raise Refusal(step, f"{path}: persona {name!r} needs itch_user and key_file")
        forbid = row.get("forbid")
        if forbid is not None and not isinstance(forbid, str):
            raise Refusal(step, f"{path}: persona {name!r} forbid must be a path")
        personas[name] = Persona(name, row["itch_user"], resolve_in(itch_dir, row["key_file"]),
                                 resolve_in(itch_dir, forbid) if forbid else None)
    return Registry(itch_dir, Path(butler).expanduser() if butler else None, personas)


def resolve_in(base: Path, value: str) -> Path:
    path = Path(value).expanduser()
    return path if path.is_absolute() else base / path


@dataclass
class Version:
    source: str
    strip_prefix: str = ""
    file: str = ""
    key: str = ""


@dataclass
class Config:
    path: Path
    persona: str
    user: str
    game: str
    version: Version
    channels: dict[str, str] = field(default_factory=dict)
    # Custom domains the game may be served from instead of the account's itch.io address.
    domains: list[str] = field(default_factory=list)

    @property
    def target(self) -> str:
        return f"{self.user}/{self.game}"


SLUG = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*")
DOMAIN = re.compile(r"[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)+")
CHANNEL = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")


def load_config(path: Path) -> Config:
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise Refusal(1, f"no config at {path}") from None
    except (OSError, tomllib.TOMLDecodeError, UnicodeDecodeError) as error:
        raise Refusal(1, f"cannot read {path}: {error}") from None
    if data.get("schema") != 1:
        raise Refusal(1, f"{path}: schema must be 1")
    persona, target = data.get("persona"), data.get("target")
    if not isinstance(persona, str) or not persona:
        raise Refusal(1, f"{path}: persona must be a name")
    if not isinstance(target, str) or target.count("/") != 1:
        raise Refusal(1, f"{path}: target must be USER/GAME")
    user, game = target.split("/")
    if not SLUG.fullmatch(user) or not SLUG.fullmatch(game):
        raise Refusal(1, f"{path}: target {target!r} is not USER/GAME")
    raw_version = data.get("version")
    if not isinstance(raw_version, dict):
        raise Refusal(1, f"{path}: version must be {{ from = \"git-tag\" }} or {{ file = ..., key = ... }}")
    if raw_version.get("from") == "git-tag":
        prefix = raw_version.get("strip_prefix", "")
        if not isinstance(prefix, str):
            raise Refusal(1, f"{path}: version.strip_prefix must be a string")
        version = Version("git-tag", strip_prefix=prefix)
    elif isinstance(raw_version.get("file"), str) and isinstance(raw_version.get("key"), str):
        version = Version("file", file=raw_version["file"], key=raw_version["key"])
    else:
        raise Refusal(1, f"{path}: version must be {{ from = \"git-tag\" }} or {{ file = ..., key = ... }}")
    channels = data.get("channels")
    if not isinstance(channels, dict) or not channels:
        raise Refusal(1, f"{path}: [channels] must name at least one channel")
    for name, pattern in channels.items():
        if not CHANNEL.fullmatch(name) or not isinstance(pattern, str) or not pattern:
            raise Refusal(1, f"{path}: channel {name!r} must map to one glob")
    domains = data.get("domains", [])
    if not isinstance(domains, list) or not all(isinstance(d, str) and DOMAIN.fullmatch(d.lower()) for d in domains):
        raise Refusal(1, f"{path}: domains must be a list of host names, such as [\"games.example.com\"]")
    return Config(path, persona, user, game, version, dict(channels), [d.lower() for d in domains])


# The itch API


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """Refuse every redirect, so the key's Authorization header never follows one."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):  # type: ignore[no-untyped-def]
        raise urllib.error.HTTPError(req.full_url, code, "redirect refused", headers, fp)


def check_api_base(base: str) -> str:
    parsed = urllib.parse.urlsplit(base)
    host = parsed.hostname or ""
    loopback = host == "localhost"
    try:
        loopback = loopback or ipaddress.ip_address(host).is_loopback
    except ValueError:
        pass
    if parsed.scheme != "https" and not (parsed.scheme == "http" and loopback):
        raise Refusal(0, f"API base {base!r} must be https (plain http only on loopback)")
    return base.rstrip("/")


@dataclass
class Api:
    base: str = API_BASE

    def get(self, path: str, key: str, step: int) -> dict:
        request = urllib.request.Request(self.base + path, method="GET")
        request.add_unredirected_header("Authorization", f"Bearer {key}")
        request.add_unredirected_header("Accept", "application/json")
        opener = urllib.request.build_opener(_NoRedirect)
        try:
            with opener.open(request, timeout=HTTP_TIMEOUT) as response:
                body = response.read()
        except urllib.error.HTTPError as error:
            if error.code in (401, 403):
                raise Refusal(step, f"the itch API refused the key on {path} (HTTP {error.code}): it is expired, "
                                    "revoked or scoped. Make a key under itch.io Settings > API keys and run "
                                    "itch-release persona add PERSONA") from None
            raise Refusal(step, f"the itch API answered HTTP {error.code} on {path}") from None
        except (urllib.error.URLError, OSError, ValueError) as error:
            reason = getattr(error, "reason", error)
            raise Refusal(step, f"cannot reach the itch API for {path}: {reason}") from None
        try:
            data = json.loads(body)
        except (ValueError, UnicodeDecodeError):
            raise Refusal(step, f"the itch API sent no JSON for {path}") from None
        if not isinstance(data, dict):
            raise Refusal(step, f"the itch API sent an unexpected answer for {path}")
        if data.get("errors"):
            raise Refusal(step, f"the itch API refused {path}: {'; '.join(map(str, data['errors']))}. "
                                "If the key is expired or scoped, run itch-release persona add PERSONA "
                                "with a key from itch.io Settings > API keys")
        return data

    def profile(self, key: str, step: int) -> tuple[str, str]:
        """The key's username and the host of its itch.io page, both as /profile gives them."""
        data = self.get("/profile", key, step)
        user = data.get("user")
        name = user.get("username") if isinstance(user, dict) else None
        if not isinstance(name, str) or not name:
            raise Refusal(step, "the itch API /profile answer has no user.username")
        url = user.get("url") if isinstance(user, dict) else None
        host = urllib.parse.urlsplit(url).hostname if isinstance(url, str) else None
        return name, (host or f"{name}.itch.io").lower()

    def username(self, key: str, step: int) -> str:
        return self.profile(key, step)[0]

    def game_urls(self, key: str, step: int) -> list[str]:
        data = self.get("/profile/games", key, step)
        games = data.get("games", [])
        if not isinstance(games, list):
            raise Refusal(step, "the itch API /profile/games answer has no games list")
        return [game["url"] for game in games if isinstance(game, dict) and isinstance(game.get("url"), str)]


def find_game(urls: list[str], hosts: list[str], game: str) -> str | None:
    """The one of URLS that is GAME at one of HOSTS (compared without case, a trailing slash ignored)."""
    for url in urls:
        parts = urllib.parse.urlsplit(url)
        if (parts.scheme in ("https", "http") and (parts.hostname or "").lower() in hosts
                and parts.path.strip("/").lower() == game.lower()):
            return url
    return None


# Key files


def write_key_file(path: Path, key: str) -> None:
    """Write KEY to PATH, mode 0600 in a 0700 directory, in one rename."""
    path.parent.mkdir(parents=True, exist_ok=True)
    os.chmod(path.parent, 0o700)
    descriptor, temporary = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.")
    try:
        with os.fdopen(descriptor, "w", encoding="ascii") as handle:
            handle.write(key)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(temporary, 0o600)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def mode_of(path: Path) -> int:
    return stat.S_IMODE(path.stat().st_mode)


def check_private_dir(path: Path, step: int) -> None:
    """PATH is a directory owned by this user that no group or other user can enter."""
    try:
        info = path.stat()
    except OSError:
        raise Refusal(step, f"{path} does not exist") from None
    if not stat.S_ISDIR(info.st_mode):
        raise Refusal(step, f"{path} is not a directory")
    if info.st_uid != os.getuid():
        raise Refusal(step, f"{path} is not owned by you")
    if stat.S_IMODE(info.st_mode) & 0o077:
        raise Refusal(step, f"{path} is mode {stat.S_IMODE(info.st_mode):04o}; run chmod 700 {path}")


def check_key_file(path: Path, itch_dir: Path) -> None:
    """Check 3: PATH is a 0600 file of this user's under a private ITCH_DIR/personas, and butler_creds is gone."""
    creds = itch_dir / "butler_creds"
    if creds.exists() or creds.is_symlink():
        raise Refusal(3, f"{creds} exists, and butler falls back to it whenever -i is missing or mistyped. "
                         f"Move it to the persona it belongs to: mv {creds} {itch_dir / 'personas'}/PERSONA.key, "
                         "then run itch-release persona check PERSONA")
    check_private_dir(itch_dir, 3)
    check_private_dir(itch_dir / "personas", 3)
    if not path.is_file():
        raise Refusal(3, f"key file {path} does not exist (butler would start a new login instead of failing)")
    mode = mode_of(path)
    if mode != 0o600:
        raise Refusal(3, f"key file {path} is mode {mode:04o}, not 0600")
    if path.stat().st_uid != os.getuid():
        raise Refusal(3, f"key file {path} is not owned by you")
    real = path.resolve()
    if real == (itch_dir / "butler_creds").resolve():
        raise Refusal(3, f"key file {path} resolves to {itch_dir / 'butler_creds'}, butler's default login")
    personas = (itch_dir / "personas").resolve()
    if not real.is_relative_to(personas):
        raise Refusal(3, f"key file {path} is not under {itch_dir / 'personas'}")


def read_key_file(path: Path, step: int) -> str:
    try:
        return check_key_text(path.read_text(encoding="ascii"), step, f"key file {path}")
    except (OSError, UnicodeDecodeError):
        raise Refusal(step, f"cannot read key file {path} as ASCII") from None


# Artifacts and the version


@dataclass
class Artifact:
    channel: str
    path: Path
    size: int
    shown: str
    # The private copy that is scanned and pushed, and its SHA-256, set by stage_artifacts.
    staged: Path | None = None
    sha256: str = ""


def resolve_artifacts(config: Config, root: Path) -> list[Artifact]:
    artifacts = []
    for channel, pattern in config.channels.items():
        if Path(pattern).is_absolute() or ".." in Path(pattern).parts:
            raise Refusal(6, f"channel {channel}: glob {pattern!r} must be relative to the repository root, without ..")
        found = sorted(root / name for name in glob.glob(pattern, root_dir=root) if (root / name).is_file())
        if len(found) != 1:
            listed = ", ".join(str(path.relative_to(root)) for path in found) or "nothing"
            raise Refusal(6, f"channel {channel}: {pattern!r} matches {len(found)} files ({listed}), not exactly one")
        artifacts.append(Artifact(channel, found[0], found[0].stat().st_size, str(found[0].relative_to(root))))
    return artifacts


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(CHUNK_BYTES):
            digest.update(chunk)
    return digest.hexdigest()


def stage_artifacts(artifacts: list[Artifact], work: Path) -> None:
    """Copy each artifact into WORK, a private directory, so a rebuild cannot swap the file after the scan."""
    for artifact in artifacts:
        folder = work / "stage" / artifact.channel
        folder.mkdir(parents=True, mode=0o700)
        staged = folder / artifact.path.name
        digest = hashlib.sha256()
        size = 0
        descriptor = os.open(staged, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with artifact.path.open("rb") as source, os.fdopen(descriptor, "wb") as copy:
            while chunk := source.read(CHUNK_BYTES):
                digest.update(chunk)
                copy.write(chunk)
                size += len(chunk)
        artifact.staged, artifact.sha256, artifact.size = staged, digest.hexdigest(), size


def resolve_version(version: Version, root: Path) -> str:
    if version.source == "git-tag":
        done = subprocess.run(["git", "-C", str(root), "tag", "--points-at", "HEAD"],
                              capture_output=True, text=True, env=child_env())
        if done.returncode != 0:
            raise Refusal(6, f"version: git cannot list the tags at HEAD in {root}")
        tags = [tag for tag in done.stdout.split() if tag.startswith(version.strip_prefix)]
        if len(tags) != 1:
            raise Refusal(6, f"version: HEAD carries {len(tags)} tags starting {version.strip_prefix!r} "
                             f"({', '.join(tags) or 'none'}), not exactly one")
        value = tags[0][len(version.strip_prefix):]
    else:
        path = root / version.file
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            raise Refusal(6, f"version: cannot read {path} as JSON") from None
        value = data.get(version.key) if isinstance(data, dict) else None
        if not isinstance(value, (str, int, float)) or isinstance(value, bool):
            raise Refusal(6, f"version: {path} has no {version.key!r}")
        value = str(value)
    value = value.strip()
    if not value:
        raise Refusal(6, "version: resolved to an empty string")
    return value


# The leak scan


def read_forbid(path: Path | None) -> list[tuple[int, str]]:
    """The forbid list's entries with their 1-based line numbers; blank and # lines are skipped."""
    if path is None:
        raise Refusal(7, "the persona has no forbid file in the registry")
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        raise Refusal(7, f"forbid file {path} does not exist") from None
    except (OSError, UnicodeDecodeError):
        raise Refusal(7, f"cannot read forbid file {path} as UTF-8") from None
    return [(number, line.strip()) for number, line in enumerate(lines, 1)
            if line.strip() and not line.strip().startswith("#")]


WHITESPACE = re.compile(r"\s+")
# Each byte stream is read as UTF-8 and as UTF-16 in both byte orders and at both byte offsets.
VIEWS = (("utf-8", 0), ("utf-16-le", 0), ("utf-16-le", 1), ("utf-16-be", 0), ("utf-16-be", 1))
GZIP_MAGIC = b"\x1f\x8b"
XZ_MAGIC = b"\xfd7zXZ\x00"
ZSTD_MAGIC = b"\x28\xb5\x2f\xfd"
# Members compressed with a method the standard library cannot read (brotli, and Unity's .unityweb unless gzip).
UNREADABLE_SUFFIXES = (".br", ".unityweb")


def normalize(text: str) -> str:
    """TEXT with every run of whitespace made one space, casefolded."""
    return WHITESPACE.sub(" ", text).casefold()


class Matcher:
    """The forbid entries, normalized, and a way to find them in text and in streams of bytes."""

    def __init__(self, entries: list[tuple[int, str]]) -> None:
        self.needles = [(number, normalize(entry)) for number, entry in entries]
        self.overlap = max((len(needle) for _, needle in self.needles), default=1)

    def text(self, value: str) -> set[int]:
        window = normalize(value)
        return {number for number, needle in self.needles if needle in window}

    def data(self, value: bytes) -> set[int]:
        stream = MatchStream(self)
        stream.feed(value)
        return stream.close()


class MatchStream:
    """Feeds bytes through each view's incremental decoder, keeping a tail so a match may span two chunks."""

    def __init__(self, matcher: Matcher) -> None:
        self.matcher = matcher
        self.views = [[codecs.getincrementaldecoder(encoding)(errors="replace"), skip, ""] for encoding, skip in VIEWS]
        self.hits: set[int] = set()

    def feed(self, data: bytes, final: bool = False) -> None:
        for view in self.views:
            decoder, skip, tail = view
            if skip:
                taken = min(skip, len(data))
                view[1] = skip - taken
                piece = data[taken:]
            else:
                piece = data
            window = normalize(tail + decoder.decode(piece, final))
            self.hits.update(number for number, needle in self.matcher.needles if needle in window)
            view[2] = window[-self.matcher.overlap:]

    def close(self) -> set[int]:
        self.feed(b"", final=True)
        return self.hits


def _found(label: str, hits: set[int], what: str = "matches") -> list[str]:
    return [f"{label}: {what} forbid line {number}" for number in sorted(hits)]


def _unreadable(label: str, error: BaseException | str) -> Refusal:
    return Refusal(7, f"cannot read every file in {label}: {error}")


def scan_seekable(handle: IO[bytes], label: str, matcher: Matcher, depth: int) -> Iterator[str]:
    """Match HANDLE's bytes, then read inside it when it is a zip or a compressed stream."""
    stream = MatchStream(matcher)
    handle.seek(0)
    while chunk := handle.read(CHUNK_BYTES):
        stream.feed(chunk)
    yield from _found(label, stream.close())
    handle.seek(0)
    head = handle.read(6)
    handle.seek(0)
    opener: Callable[[IO[bytes]], IO[bytes]] | None = None
    kind = ""
    if head.startswith(GZIP_MAGIC):
        opener, kind = (lambda raw: gzip.GzipFile(fileobj=raw, mode="rb")), "gzip"
    elif head.startswith(XZ_MAGIC):
        opener, kind = (lambda raw: lzma.LZMAFile(raw)), "xz"
    elif head[:3] == b"BZh" and head[3:4].isdigit() and head[3:4] != b"0":
        opener, kind = (lambda raw: bz2.BZ2File(raw)), "bzip2"
    elif head.startswith(ZSTD_MAGIC):
        raise _unreadable(label, "it is zstd-compressed, which the scan cannot read")
    elif label.lower().endswith(UNREADABLE_SUFFIXES):
        raise _unreadable(label, "it is compressed with a method the scan cannot read (brotli?); "
                                 "build with gzip or no compression")
    is_zip = opener is None and zipfile.is_zipfile(handle)
    if opener is None and not is_zip:
        return
    if depth >= MAX_DEPTH:
        raise _unreadable(label, f"it is nested more than {MAX_DEPTH} archives deep")
    handle.seek(0)
    if opener is not None:
        try:
            with opener(handle) as inner:
                yield from scan_stream(inner, f"{label}({kind})", matcher, depth + 1)
        except (OSError, EOFError, zlib.error, lzma.LZMAError) as error:
            raise _unreadable(label, f"{kind}: {error}") from None
        return
    try:
        with zipfile.ZipFile(handle) as inner:
            yield from scan_zip(inner, label, matcher, depth + 1)
    except (zipfile.BadZipFile, OSError, EOFError, RuntimeError, NotImplementedError, zlib.error) as error:
        raise _unreadable(label, error) from None


def scan_stream(handle: IO[bytes], label: str, matcher: Matcher, depth: int) -> Iterator[str]:
    """Spool a stream that cannot seek (a zip member, a decompressed stream) and scan it."""
    with tempfile.SpooledTemporaryFile(max_size=SPOOL_BYTES) as spool:
        while chunk := handle.read(CHUNK_BYTES):
            spool.write(chunk)
        yield from scan_seekable(spool, label, matcher, depth)


def scan_zip(archive: zipfile.ZipFile, label: str, matcher: Matcher, depth: int = 0) -> Iterator[str]:
    yield from _found(f"{label} (archive comment)", matcher.data(archive.comment))
    for info in archive.infolist():
        where = f"{label}!{info.filename}"
        yield from _found(where, matcher.text(info.filename), "its path matches")
        yield from _found(f"{where} (comment)", matcher.data(info.comment))
        if info.is_dir():
            continue
        with archive.open(info) as handle:
            yield from scan_stream(handle, where, matcher, depth)


def scan_artifact(path: Path, entries: list[tuple[int, str]], label: str | None = None) -> list[str]:
    if not entries:
        return []
    matcher = Matcher(entries)
    try:
        with path.open("rb") as handle:
            return list(scan_seekable(handle, label or path.name, matcher, 0))
    except Refusal:
        raise
    except (zipfile.BadZipFile, OSError, EOFError, RuntimeError, NotImplementedError, zlib.error) as error:
        raise _unreadable(label or path.name, error) from None


# butler


def is_guard(path: Path) -> bool:
    try:
        with path.open("rb") as handle:
            return GUARD_MARK in handle.read(64 * 1024)
    except OSError:
        return False


def find_butler(explicit: Path | None, registry: Registry | None) -> Path:
    if explicit is not None:
        candidate: Path | None = explicit.expanduser()
    elif registry is not None and registry.butler is not None:
        candidate = registry.butler
    else:
        found = shutil.which("butler")
        candidate = Path(found) if found else None
    if candidate is None:
        raise Refusal(8, "no butler: set butler in personas.toml or pass --butler PATH")
    candidate = candidate.absolute()
    if not candidate.is_file() or not os.access(candidate, os.X_OK):
        raise Refusal(8, f"butler {candidate} is not an executable file")
    if is_guard(candidate):
        raise Refusal(8, f"butler {candidate} is the itch-kit guard, which refuses every push; set butler in "
                         "personas.toml (or --butler) to the real binary")
    return candidate


@dataclass
class Butler:
    path: Path
    key_file: Path
    runner: Callable[..., subprocess.CompletedProcess] = subprocess.run

    def run(self, *args: str) -> subprocess.CompletedProcess:
        argv = [str(self.path), "-i", str(self.key_file), *args]
        done = self.runner(argv, capture_output=True, text=True, env=child_env())
        for text, stream in ((done.stdout, sys.stdout), (done.stderr, sys.stderr)):
            if text and text.strip():
                say(text.rstrip("\n"), stream)
        return done


# The private work directory


def make_work_dir() -> Path:
    """A new 0700 directory for the key copy and the staged artifacts, under RUNNER_TEMP when it is set."""
    parent = os.environ.get("RUNNER_TEMP") or None
    path = Path(tempfile.mkdtemp(prefix="itch-release-", dir=parent))
    os.chmod(path, 0o700)
    return path


def write_private_key(work: Path, key: str) -> Path:
    """Write KEY, already checked, to a new 0600 file in WORK: the only key file butler is given."""
    path = work / "key"
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, "w", encoding="ascii") as handle:
        handle.write(key)
    return path


def _exit_on_signal(signum: int, _frame: object) -> None:
    raise SystemExit(128 + signum)


# Preflight


@dataclass
class Plan:
    config: Config
    mode: str
    account: str
    version: str
    artifacts: list[Artifact]
    butler: Butler


def say_check(step: int, detail: str) -> None:
    say(f"check {step} {CHECKS[step]}: {detail}")


def ci_key() -> str:
    raw = os.environ.get(ENV_KEY)
    if not raw:
        raise Refusal(3, f"--ci: {ENV_KEY} is not set")
    return check_key_text(raw, 3, ENV_KEY)


def preflight(config_path: Path, root: Path, ci: bool, itch_dir: Path, api: Api, butler_path: Path | None,
              work: Path) -> Plan:
    """Run checks 1 to 8, keeping the key copy and the staged artifacts in WORK."""
    config = load_config(config_path)
    shown = config_path.relative_to(root) if config_path.is_relative_to(root) else config_path
    registry: Registry | None = None
    persona: Persona | None = None
    if ci:
        wanted = os.environ.get(ENV_PERSONA, "")
        if wanted != config.persona:
            raise Refusal(1, f"--ci: {ENV_PERSONA} is {wanted!r}, but {shown} names persona {config.persona!r}")
        say_check(1, f"{shown}: persona {config.persona}, target {config.target} ({ENV_PERSONA} agrees)")
        key = ci_key()
    else:
        registry = load_registry(itch_dir, step=1)
        persona = registry.persona(config.persona, step=1)
        if persona.itch_user.casefold() != config.user.casefold():
            raise Refusal(1, f"target {config.target} belongs to {config.user}, but persona {persona.name} "
                             f"is itch user {persona.itch_user}")
        say_check(1, f"{shown}: persona {persona.name} is {persona.itch_user}, target {config.target}")
        if os.environ.get(ENV_KEY) is not None:
            raise Refusal(2, f"{ENV_KEY} is set; butler would use it instead of the persona's key file. Unset it")
        say_check(2, f"{ENV_KEY} is unset")
        check_key_file(persona.key_file, itch_dir)
        key = read_key_file(persona.key_file, 3)
        say_check(3, f"{persona.key_file} is mode 0600 under {itch_dir / 'personas'}, both directories 0700")
    # butler reads this copy of the key just checked, so a later change to the key file cannot reach the push.
    key_file = write_private_key(work, key)

    account, host = api.profile(key, 4)
    if account.casefold() != config.user.casefold():
        raise Refusal(4, f"the key belongs to itch user {account}, not {config.user}")
    say_check(4, f"the key belongs to {account}")

    hosts = [host, *config.domains]
    urls = api.game_urls(key, 5)
    found = find_game(urls, hosts, config.game)
    if found is None:
        shown_urls = " or ".join(f"https://{name}/{config.game}" for name in hosts)
        raise Refusal(5, f"{account}'s games do not include {shown_urls} ({len(urls)} games listed)")
    say_check(5, f"{found} is one of {account}'s games")

    artifacts = resolve_artifacts(config, root)
    version = resolve_version(config.version, root)
    stage_artifacts(artifacts, work)
    say_check(6, f"{len(artifacts)} channel(s), version {version}")

    if not ci:
        assert persona is not None
        entries = read_forbid(persona.forbid)
        findings = [finding for artifact in artifacts if artifact.staged is not None
                    for finding in scan_artifact(artifact.staged, entries, artifact.path.name)]
        if findings:
            raise Refusal(7, "forbidden strings in the build:\n  " + "\n  ".join(findings))
        say_check(7, f"no line of {len(entries)} forbid entries appears in the build")

    butler = Butler(find_butler(butler_path, registry), key_file)
    status = butler.run("status", config.target)
    if status.returncode != 0:
        raise Refusal(8, f"butler status {config.target} exited {status.returncode}")
    say_check(8, f"butler status {config.target} exited 0")
    return Plan(config, "ci" if ci else "local", account, version, artifacts, butler)


def summary(plan: Plan) -> None:
    say(f"persona  {plan.config.persona}")
    say(f"account  {plan.account}")
    say(f"target   {plan.config.target}")
    for artifact in plan.artifacts:
        say(f"channel  {artifact.channel}: {artifact.shown} ({artifact.size} bytes, sha256 {artifact.sha256}), "
            f"version {plan.version}")


def read_terminal(prompt: str) -> str:
    """Ask on the controlling terminal. Refuse when stdin or stderr is not a terminal, so no pipe can answer."""
    try:
        interactive = sys.stdin is not None and sys.stdin.isatty() and os.isatty(sys.stderr.fileno())
    except (AttributeError, OSError, ValueError, io.UnsupportedOperation):
        interactive = False
    if not interactive:
        raise Refusal(9, "push asks the owner on a terminal; stdin and stderr must be a terminal, "
                         "and a piped answer is refused")
    try:
        with open("/dev/tty", "rb+", buffering=0) as terminal:
            terminal.write(prompt.encode("utf-8"))
            line = terminal.readline()
    except OSError:
        raise Refusal(9, "cannot open the terminal (/dev/tty) to ask the owner") from None
    if not line:
        raise EOFError
    return line.decode("utf-8", "replace")


def confirm(plan: Plan, read: Callable[[str], str]) -> None:
    """Check 9: the owner types the game slug. The prompt does not show it."""
    try:
        typed = read("Type the game slug of the target above to push, anything else to stop: ")
    except EOFError:
        raise Refusal(9, "no confirmation: the terminal closed") from None
    if typed.strip() != plan.config.game:
        raise Refusal(9, "the typed slug does not match; nothing was pushed")


def push(plan: Plan) -> int:
    failed = 0
    try:
        for artifact in plan.artifacts:
            assert artifact.staged is not None
            if file_sha256(artifact.staged) != artifact.sha256:
                say(f"itch-release: the staged copy of {artifact.shown} changed after the checks; stopping", sys.stderr)
                failed = 1
                break
            say(f"push {artifact.channel}: {artifact.shown}")
            done = plan.butler.run("push", str(artifact.staged), f"{plan.config.target}:{artifact.channel}",
                                   "--userversion", plan.version, "--if-changed")
            if done.returncode != 0:
                say(f"itch-release: butler push to {artifact.channel} exited {done.returncode}; stopping", sys.stderr)
                failed = 1
                break
    finally:
        say(f"read-back: butler status {plan.config.target}")
        if plan.butler.run("status", plan.config.target).returncode != 0:
            say("itch-release: the read-back butler status failed", sys.stderr)
            failed = 1
    return failed


# Commands


def on_github_actions() -> bool:
    return os.environ.get("GITHUB_ACTIONS") == "true" and os.environ.get("CI") == "true"


def cmd_release(args: argparse.Namespace, read: Callable[[str], str]) -> int:
    if args.ci and not on_github_actions():
        raise Refusal(0, "--ci runs only on GitHub Actions (GITHUB_ACTIONS and CI set to true). "
                         "Local pushes never use --ci: run itch-release push, which checks the persona")
    api = Api(check_api_base(args.api_base))
    root = args.root.absolute()
    config_path = args.config if args.config.is_absolute() else root / args.config
    # A cancelled job sends SIGTERM; turning it into SystemExit runs the finally that removes the key copy.
    previous = {number: signal.signal(number, _exit_on_signal) for number in (signal.SIGTERM, signal.SIGHUP)}
    work: Path | None = None
    try:
        work = make_work_dir()
        plan = preflight(config_path, root, args.ci, args.itch_dir, api, args.butler, work)
        summary(plan)
        if args.command == "preflight":
            say("preflight passed; nothing was pushed")
            return 0
        if not args.ci:
            confirm(plan, read)
        return push(plan)
    finally:
        if work is not None:
            shutil.rmtree(work, ignore_errors=True)
        for number, handler in previous.items():
            signal.signal(number, handler)


def cmd_persona(args: argparse.Namespace, read_secret: Callable[[str], str]) -> int:
    registry = load_registry(args.itch_dir)
    if args.action == "list":
        for persona in registry.personas.values():
            state = "key file present" if persona.key_file.is_file() else "no key file"
            say(f"{persona.name}  itch user {persona.itch_user}  {state}")
        return 0
    api = Api(check_api_base(args.api_base))
    if args.action == "add":
        persona = registry.persona(args.persona)
        key = check_key_text(read_secret(f"API key for {persona.name} (itch user {persona.itch_user}): "), 0,
                             "the entered text")
        account = api.username(key, 0)
        say(f"the key belongs to itch user {account}")
        if account.casefold() != persona.itch_user.casefold():
            say(f"itch-release: refused: persona {persona.name} is {persona.itch_user}; no key file written", sys.stderr)
            return 1
        if not persona.key_file.resolve().is_relative_to(registry.personas_dir.resolve()):
            say(f"itch-release: refused: key file {persona.key_file} is not under {registry.personas_dir}", sys.stderr)
            return 1
        write_key_file(persona.key_file, key)
        say(f"wrote {persona.key_file} (mode 0600)")
        return 0
    names = [args.persona] if args.persona else list(registry.personas)
    status = 0
    for name in names:
        persona = registry.persona(name)
        try:
            if not persona.key_file.is_file():
                raise Refusal(0, f"no key file at {persona.key_file}")
            mode = mode_of(persona.key_file)
            key = read_key_file(persona.key_file, 0)
            account = api.username(key, 0)
            good = account.casefold() == persona.itch_user.casefold() and mode == 0o600
            verdict = "ok" if good else "MISMATCH" if mode == 0o600 else "BAD MODE"
            say(f"{persona.name}: key valid, itch user {account} (expected {persona.itch_user}), "
                f"mode {mode:04o}: {verdict}")
            if not good:
                status = 1
        except Refusal as refusal:
            say(f"{persona.name}: {refusal.message}")
            status = 1
    say_path_butler()
    return status


def say_path_butler() -> None:
    """Report whether the butler first on PATH is the guard; any other one would run a bare push unchecked."""
    found = shutil.which("butler")
    if found is None:
        say("butler on PATH: none")
    elif is_guard(Path(found)):
        say(f"butler on PATH: {found} is the guard")
    else:
        say(f"WARNING: butler on PATH is {found}, not the guard, so a bare butler push there is not checked. "
            "Run tools/install_itch.py from game-dev and put its bin directory first on PATH")


def build_parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--itch-dir", type=Path, default=Path.home() / ".config" / "itch",
                        help="the machine-local itch directory (~/.config/itch)")
    common.add_argument("--api-base", default=API_BASE, help=f"the itch API ({API_BASE}); tests point it at a fake")
    common.add_argument("--butler", type=Path, help="the real butler binary (default: butler in personas.toml, "
                                                    "else butler on PATH)")
    parser = argparse.ArgumentParser(prog="itch-release", description=__doc__.split("\n\n")[0],
                                     formatter_class=argparse.RawDescriptionHelpFormatter,
                                     epilog=__doc__.split("\n\n", 1)[1])
    commands = parser.add_subparsers(dest="command", required=True)
    persona = commands.add_parser("persona", help="add, check or list personas")
    actions = persona.add_subparsers(dest="action", required=True)
    add = actions.add_parser("add", parents=[common], help="prompt for a key and keep it if /profile names the user")
    add.add_argument("persona")
    check = actions.add_parser("check", parents=[common], help="re-run the /profile check on stored keys")
    check.add_argument("persona", nargs="?")
    actions.add_parser("list", parents=[common], help="list personas and usernames")
    for name, text in (("preflight", "run checks 1 to 8 and print what a push would send"),
                       ("push", "run the checks, confirm, push every channel and read back butler status")):
        sub = commands.add_parser(name, parents=[common], help=text)
        sub.add_argument("--config", type=Path, default=DEFAULT_CONFIG,
                         help=f"the game's publish config, relative to --root ({DEFAULT_CONFIG})")
        sub.add_argument("--root", type=Path, default=Path.cwd(),
                         help="the repository root the channel globs are relative to (the current directory)")
        sub.add_argument("--ci", action="store_true",
                         help=f"GitHub Actions only: take the key from {ENV_KEY} and the persona from "
                              f"{ENV_PERSONA}; no registry")
    return parser


def main(argv: list[str] | None = None, read: Callable[[str], str] = read_terminal,
         read_secret: Callable[[str], str] = getpass.getpass) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "persona":
            return cmd_persona(args, read_secret)
        return cmd_release(args, read)
    except Refusal as refusal:
        where = f" at check {refusal.step} ({CHECKS[refusal.step]})" if refusal.step else ""
        say(f"itch-release: refused{where}: {refusal.message}", sys.stderr)
        return 1
    except KeyboardInterrupt:
        say("itch-release: interrupted; nothing further was sent", sys.stderr)
        return 130
    except Exception as error:  # noqa: BLE001 - never let a traceback print a key
        say(f"itch-release: failed: {type(error).__name__}: {error}", sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
