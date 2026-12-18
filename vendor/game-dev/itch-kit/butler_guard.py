#!/usr/bin/env python3
"""A guard installed as ``butler`` so a stray push cannot use whichever account logged in last.

tools/install_itch.py installs this file as ``~/.local/bin/butler`` and records
the real binary's path (the ``butler`` entry of ``~/.config/itch/personas.toml``)
in ``REAL_BUTLER`` and the absolute itch directory in ``ITCH_DIR``, so ``$HOME``
does not change what the installed guard trusts. Run under the name ``butler``
it decides and then runs the real binary with the same arguments:

- ``version``, ``help``, ``validate``, ``auditzip`` and ``diff``, and no
  command at all (``butler --version``), pass straight through;
- ``push``, ``push-preview``, ``login`` and ``logout`` are always refused.
  ``itch-release push`` runs the real binary itself after its checks, and
  ``itch-release persona add`` replaces login;
- every other command (``status``, ``fetch`` and any command this guard does
  not know) is refused unless ``BUTLER_API_KEY`` is unset and every ``-i``
  names the ``key_file`` of one persona registered in ``personas.toml``. For
  ``status`` and ``fetch`` the target's user must be that persona's
  ``itch_user``.

The command is found the way butler's flag parser (kingpin) finds it. Only
butler's global flags may come before it; any other flag there is refused, as
is an ``@file`` argument and a clustered short flag that could carry ``-i``.

Run under any other name it is a tool for checking a decision:

    python3 butler_guard.py check -- push build.zip user/game:html5
    python3 butler_guard.py --help

Exit status: the real butler's when it runs; 1 when the guard refuses; 2 when
the real butler is missing.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
import tomllib
from pathlib import Path

# Set by tools/install_itch.py in the installed copy. None reads personas.toml and $HOME at run time.
REAL_BUTLER: str | None = None
ITCH_DIR: str | None = None
GUARD_MARK = "itch-kit butler guard"

PASS_THROUGH = {"version", "help", "validate", "auditzip", "diff"}
ALWAYS_REFUSED = {"push", "push-preview", "login", "logout"}
TARGETED = {"status", "fetch"}
# butler's global flags, from its --help and its hidden flags. Nothing else may come before the command.
BOOL_LONG = {"--help", "--help-long", "--help-man", "--verbose", "--version", "--assume-yes",
             "--json", "--quiet", "--no-progress"}
VALUE_LONG = {"--identity", "--context-timeout", "--ignore", "--address", "--compression", "--dbpath",
              "--user-agent"}
BOOL_SHORT = {"h", "v", "V"}
VALUE_SHORT = {"i"}
ENV_KEY = "BUTLER_API_KEY"
TARGET = re.compile(r"([^/:\s]+)/[^/:\s]+(:[^/:\s]+)?")


class Refused(Exception):
    pass


def itch_dir() -> Path:
    if ITCH_DIR:
        return Path(ITCH_DIR)
    return Path.home() / ".config" / "itch"


def _long(word: str) -> tuple[str, str | None]:
    name, equals, value = word.partition("=")
    return name, value if equals else None


def parse(argv: list[str]) -> tuple[str | None, list[str], list[str]]:
    """The command in butler's ARGV (None when there is none), every -i value and the words after the command.

    Raises Refused when the words before the command hold anything but butler's
    global flags, or anywhere hold a word butler's parser could read another way.
    """
    identities: list[str] = []
    index = 0
    command: str | None = None
    while index < len(argv):
        word = argv[index]
        if word.startswith("@"):
            raise Refused(f"{word} would make butler read its arguments from a file")
        if word == "--":
            if index + 1 < len(argv):
                command = argv[index + 1]
                index += 2
            break
        if word.startswith("--"):
            name, value = _long(word)
            if name in VALUE_LONG:
                if value is None:
                    if index + 1 >= len(argv):
                        raise Refused(f"{name} has no value")
                    index += 1
                    value = argv[index]
                if name == "--identity":
                    identities.append(value)
            elif value is None and (name in BOOL_LONG or (name.startswith("--no-") and "--" + name[5:] in BOOL_LONG)):
                pass
            else:
                raise Refused(f"{word} is not one of butler's global flags")
        elif word.startswith("-") and len(word) > 1:
            # A cluster such as -vi: each letter is a flag, and a value flag takes the rest or the next word.
            letters = word[1:]
            position = 0
            while position < len(letters):
                letter = letters[position]
                if letter in VALUE_SHORT:
                    value = letters[position + 1:]
                    if not value:
                        if index + 1 >= len(argv):
                            raise Refused(f"-{letter} has no value")
                        index += 1
                        value = argv[index]
                    identities.append(value)
                    break
                if letter not in BOOL_SHORT:
                    raise Refused(f"-{letter} in {word} is not one of butler's global flags")
                position += 1
        else:
            command = word
            index += 1
            break
        index += 1
    rest = argv[index:]
    identities.extend(_identities_after(rest))
    return command, identities, rest


def _identities_after(words: list[str]) -> list[str]:
    """The -i values among the words after the command, where butler's own command flags may also appear."""
    found: list[str] = []
    index = 0
    while index < len(words):
        word = words[index]
        if word.startswith("@"):
            raise Refused(f"{word} would make butler read its arguments from a file")
        if word == "--":
            break
        if word.startswith("--"):
            name, value = _long(word)
            if name == "--identity":
                if value is None:
                    index += 1
                    value = words[index] if index < len(words) else ""
                found.append(value)
        elif word.startswith("-") and len(word) > 1:
            if word == "-i":
                index += 1
                found.append(words[index] if index < len(words) else "")
            elif word.startswith("-i"):
                found.append(word[2:])
            elif "i" in word[2:]:
                raise Refused(f"{word} is a clustered short flag that may carry -i; write each flag on its own")
        index += 1
    return found


def first_positional(words: list[str]) -> str | None:
    for word in words:
        if word == "--":
            continue
        if not word.startswith("-"):
            return word
    return None


def registered_keys(home: Path) -> dict[Path, tuple[str, str]]:
    """Each registered key file, resolved, with its persona name and itch user."""
    try:
        data = tomllib.loads((home / "personas.toml").read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError, UnicodeDecodeError):
        raise Refused(f"cannot read {home / 'personas.toml'}") from None
    keys: dict[Path, tuple[str, str]] = {}
    table = data.get("persona", {})
    if not isinstance(table, dict):
        return keys
    for name, row in table.items():
        if isinstance(row, dict) and isinstance(row.get("key_file"), str) and isinstance(row.get("itch_user"), str):
            path = Path(row["key_file"]).expanduser()
            path = path if path.is_absolute() else home / path
            keys[path.resolve()] = (name, row["itch_user"])
    return keys


def decide(argv: list[str], env: dict[str, str], home: Path) -> str | None:
    """None to run the real butler with ARGV, else the reason it is refused."""
    try:
        return _decide(argv, env, home)
    except Refused as refusal:
        return str(refusal)


def _decide(argv: list[str], env: dict[str, str], home: Path) -> str | None:
    command, identities, rest = parse(argv)
    if command is None or command in PASS_THROUGH:
        return None
    if command in ("login", "logout"):
        return (f"butler {command} would write or delete a key under whichever account the browser has open; "
                "add a persona's key with `itch-release persona add PERSONA`")
    if command in ALWAYS_REFUSED:
        return f"butler {command} runs only through itch-release, which checks the persona and the build first"
    if env.get(ENV_KEY) is not None:
        return f"{ENV_KEY} is set; butler would use it instead of a persona's key file"
    if not identities:
        return f"butler {command} without -i would fall back to {home / 'butler_creds'} or start a login"
    keys = registered_keys(home)
    personas: set[tuple[str, str]] = set()
    for identity in identities:
        path = Path(identity).expanduser() if identity else None
        if path is None or not path.is_file():
            return f"-i {identity or '(empty)'} is not an existing file"
        owner = keys.get(path.resolve())
        if owner is None:
            return f"-i {identity} is not a persona's key_file in {home / 'personas.toml'}"
        personas.add(owner)
    if len(personas) != 1:
        return "the -i flags name more than one persona's key"
    name, user = personas.pop()
    if command in TARGETED:
        target = first_positional(rest)
        match = TARGET.fullmatch(target or "")
        if match is None:
            return f"butler {command} needs a USER/GAME target as its first argument"
        if match.group(1).casefold() != user.casefold():
            return f"target {target} is not persona {name}'s itch user {user}"
    return None


def real_butler(home: Path) -> Path | None:
    if REAL_BUTLER:
        return Path(REAL_BUTLER)
    try:
        value = tomllib.loads((home / "personas.toml").read_text(encoding="utf-8")).get("butler")
    except (OSError, tomllib.TOMLDecodeError, UnicodeDecodeError):
        return None
    return Path(value).expanduser() if isinstance(value, str) else None


def guard(argv: list[str]) -> int:
    home = itch_dir()
    reason = decide(argv, dict(os.environ), home)
    if reason is not None:
        print(f"butler (guard): refused: {reason}.\n"
              "Push with `itch-release push` from the game's repository root; it checks the persona first.",
              file=sys.stderr)
        return 1
    binary = real_butler(home)
    me = Path(sys.argv[0]).resolve()
    if binary is None or not binary.is_file() or binary.resolve() == me:
        print(f"butler (guard): no real butler (REAL_BUTLER or butler in {home / 'personas.toml'})", file=sys.stderr)
        return 2
    os.execv(str(binary), [str(binary), *argv])
    return 2  # not reached


def tool(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="butler_guard.py", description=__doc__.split("\n\n")[0],
                                     formatter_class=argparse.RawDescriptionHelpFormatter,
                                     epilog=__doc__.split("\n\n", 1)[1])
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("check", help="print whether the guard would run butler with ARGS")
    check.add_argument("args", nargs=argparse.REMAINDER, help="butler's arguments, after --")
    args = parser.parse_args(argv)
    words = args.args[1:] if args.args[:1] == ["--"] else args.args
    reason = decide(words, dict(os.environ), itch_dir())
    print("pass" if reason is None else f"refuse: {reason}")
    return 0 if reason is None else 1


def main(argv: list[str] | None = None) -> int:
    words = sys.argv[1:] if argv is None else argv
    if Path(sys.argv[0]).name == "butler":
        return guard(words)
    return tool(words)


if __name__ == "__main__":
    sys.exit(main())
