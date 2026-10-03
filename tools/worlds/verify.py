#!/usr/bin/env python3
"""Admit curated worlds with a winning human-tool run, repeat, and replay.

The launcher consumes this record to reject changed builds, configs, registries,
seeds, or action schedules. Creator seeds are never admitted by connectivity.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shlex
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from openreward.live_session import LiveSession
from openreward.live_record import check_inputs, digest, replay
from tools.worlds.collection import MISSIONS, extra_args
from tools.worlds.policy import decide

DEFAULT_RECORDS = ROOT / "target/play-missions"


def run(name, record):
    config = ROOT / f"episodes/play/{name}.toml"
    data = tomllib.loads(config.read_text())
    game = LiveSession({"player": list(range(data["agents"]["count"]))})
    requests = []
    try:
        game.reset(str(config), data["seed"], now=0., record=record)
        for index in range(1, data["max_ticks"] + 1):
            frame = game.observe("player")
            if frame["terminated"]:
                break
            call = decide(name, frame, game.episode_info)
            if call:
                game.submit("player", 0, *call, str(index))
                requests.append({"tick": frame["tick"], "scientist": 0, "tool": call[0], "arguments": call[1]})
            game.pump(now=index / 30. + .00001, max_ticks=1)
        frame = game.observe("player")
        if not frame["terminated"] or frame["result"]["outcome"] != "win":
            raise ValueError(f"{name} did not win: {frame['result']}")
        return requests, frame["result"]
    finally:
        game.close()


def verify(name, directory=DEFAULT_RECORDS):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    first, second = directory / f"{name}.jsonl", directory / f"{name}.repeat.jsonl"
    for path in (first, second):
        path.unlink(missing_ok=True)
    old = os.environ.get("THAW_SIM_EXTRA_ARGS")
    os.environ["THAW_SIM_EXTRA_ARGS"] = shlex.join(extra_args(name))
    try:
        requests, result = run(name, first)
        repeated_requests, repeated_result = run(name, second)
        if requests != repeated_requests or result != repeated_result:
            raise ValueError("winning repeat differs")
        checked = replay(first)
        header = json.loads(first.read_text().splitlines()[0])
        admission = {"mission": name, "inputs": header, "repeat": "passed", **checked,
                     "record_sha256": __import__("hashlib").sha256(first.read_bytes()).hexdigest(),
                     "requests": requests, "result": result}
        (directory / f"{name}.verified.json").write_text(json.dumps(admission, indent=2) + "\n")
        return admission
    finally:
        if old is None: os.environ.pop("THAW_SIM_EXTRA_ARGS", None)
        else: os.environ["THAW_SIM_EXTRA_ARGS"] = old


def admitted(name, directory=DEFAULT_RECORDS):
    path = Path(directory) / f"{name}.verified.json"
    if not path.is_file():
        raise ValueError(f"mission not admitted: run .venv/bin/python tools/worlds/verify.py --mission {name}")
    record = json.loads(path.read_text())
    config = ROOT / f"episodes/play/{name}.toml"
    check_inputs(record["inputs"], config, tomllib.loads(config.read_text())["seed"])
    schedule = Path(directory) / f"{name}.jsonl"
    if __import__("hashlib").sha256(schedule.read_bytes()).hexdigest() != record["record_sha256"]:
        raise ValueError("winning schedule changed; verify again")
    if record.get("outcome") != "win" or record.get("replay") != "passed" or record.get("repeat") != "passed":
        raise ValueError("mission has no complete winning witness")
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mission", choices=(*MISSIONS, "all"), default="all")
    parser.add_argument("--out", type=Path, default=DEFAULT_RECORDS)
    args = parser.parse_args()
    os.chdir(ROOT)
    for name in MISSIONS if args.mission == "all" else [args.mission]:
        record = verify(name, args.out)
        print(f"{MISSIONS[name][0]}: original-state win, repeat and exact replay passed ({record['tick']} ticks).", flush=True)


if __name__ == "__main__": main()
