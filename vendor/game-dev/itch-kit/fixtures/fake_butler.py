#!/usr/bin/env python3
"""A stand-in for butler that records each call and touches no network.

Each call appends one JSON line to the file named by FAKE_BUTLER_LOG: the
argv, whether BUTLER_API_KEY was in the environment, and for the -i file its
path, whether it existed, its mode and the SHA-256 of its text, and for a push
the SHA-256 of the file it was given. Set
FAKE_BUTLER_FAIL to a comma-separated list of commands (status, push) that
should exit 1, and FAKE_BUTLER_SLEEP to a command that should sleep for a
minute after it is logged.

    FAKE_BUTLER_LOG=calls.jsonl python3 fake_butler.py -i KEYFILE status user/game
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import stat
import sys
import time
from pathlib import Path


def main(argv: list[str]) -> int:
    if argv[:1] in (["--help"], ["-h"]) and len(argv) == 1:
        argparse.ArgumentParser(prog="fake_butler.py", description=__doc__).print_help()
        return 0
    identity = None
    if "-i" in argv and argv.index("-i") + 1 < len(argv):
        identity = Path(argv[argv.index("-i") + 1])
    record: dict = {"argv": argv, "env_has_key": "BUTLER_API_KEY" in os.environ, "env_names": sorted(os.environ)}
    if identity is not None:
        record["identity"] = str(identity)
        record["identity_exists"] = identity.is_file()
        if identity.is_file():
            record["identity_mode"] = stat.S_IMODE(identity.stat().st_mode)
            record["identity_sha256"] = hashlib.sha256(identity.read_bytes()).hexdigest()
    words = [word for word in argv if not word.startswith("-")]
    if identity is not None:
        words.remove(str(identity))
    command = words[0] if words else ""
    record["command"] = command
    if command == "push" and len(words) > 1 and Path(words[1]).is_file():
        record["src_sha256"] = hashlib.sha256(Path(words[1]).read_bytes()).hexdigest()
    log = os.environ.get("FAKE_BUTLER_LOG")
    if log:
        with open(log, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(record) + "\n")
    if command == os.environ.get("FAKE_BUTLER_SLEEP"):
        time.sleep(60)
    if command in {word for word in os.environ.get("FAKE_BUTLER_FAIL", "").split(",") if word}:
        print(f"fake butler: {command} failed", file=sys.stderr)
        return 1
    if command == "status":
        print("| CHANNEL | UPLOAD | BUILD | VERSION |")
        print("| html5   | 101    | 2001  | 1.2.3   |")
    elif command == "push":
        print(f"fake butler: pushed {words[1]} to {words[2]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
