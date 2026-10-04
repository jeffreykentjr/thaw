#!/usr/bin/env python3
"""Capture admitted scripted play through the same controller seat messages.

This produces presentation evidence. It is not a human playtest. It never
requests spectator state and uses only the controller's granted observations.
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
from tools.seat.continuous import ControllerSeat
from tools.worlds.collection import MISSIONS, extra_args
from tools.worlds.policy import decide
from tools.worlds.verify import admitted, DEFAULT_RECORDS


def capture(name, directory, verification=DEFAULT_RECORDS):
    os.environ["THAW_SIM_EXTRA_ARGS"] = shlex.join(extra_args(name))
    admitted(name, verification)
    config = ROOT / f"episodes/play/{name}.toml"
    settings = tomllib.loads(config.read_text())
    directory.mkdir(parents=True, exist_ok=False)
    game = LiveSession({"player": list(range(settings["agents"]["count"]))})
    seat = None
    try:
        game.reset(str(config), settings["seed"], now=0., record=directory / "actions.jsonl")
        seat = ControllerSeat(game)
        seat.capture = (directory / "seat.jsonl").open("x")
        # Record the same protocol output without opening an observer route.
        seat.server.send = lambda route, text: None
        seat.attached = True
        seat.hello()
        seat.refresh(force=True)
        reported_return = toured = False
        def command(tool, arguments):
            seat._command({"turn_id": seat.turn_id, "tool": tool,
                           "arguments": arguments, "source": "scripted winning controller"})
        for index in range(1, settings["max_ticks"] + 1):
            frame = game.observe("player")
            if frame["terminated"]: break
            call = decide(name, frame, game.episode_info)
            if (not reported_return and call == ("move_to", {"target_zone": game.episode_info["outpost"]["zone_id"]})
                    and frame["observations"][0]["self_state"]["current_zone"] != game.episode_info["outpost"]["zone_id"]):
                call = ("send_message", {"to": "all", "kind": "note", "note": "Returning with samples."})
                reported_return = True
            if not toured and frame["tick"] >= 1300 and len(frame["scientists"]) > 1:
                # Leave the mission scientist available for later repairs or
                # threats. Exploration uses another granted scientist and the
                # same offered-action validator as the mission controller.
                explorer = frame["scientists"][1]
                game.submit("player", explorer, "move_to",
                            {"target_zone": settings["map"]["zones"][-1]["zone_id"]},
                            "presentation-exploration")
                toured = True
            if call:
                if seat.selected != 0:
                    command("select_scientist", {"scientist": 0})
                command(*call)
            elif toured and seat.selected != explorer:
                # The view shows the scientist who explores, through
                # an ordinary granted selection. New mission work selects its
                # scientist again before submitting any command.
                command("select_scientist", {"scientist": explorer})
            game.pump(now=index / 30. + .00001, max_ticks=1)
            # Every action needs a new command slot, even between views.
            seat.refresh(force=True)
        frame = game.observe("player")
        if not frame["terminated"] or frame["result"]["outcome"] != "win":
            raise ValueError("capture did not complete its admitted mission")
        (directory / "README.txt").write_text(
            f"{MISSIONS[name][0]}: scripted legal-action winning play, not a human test.\n"
            f"Config: episodes/play/{name}.toml; seed {settings['seed']}; {frame['tick']} ticks.\n"
            "seat.jsonl contains only granted views and delivered radio.\n"
            "A second granted scientist explores the farthest public site while the mission scientist remains available.\n")
        return frame["result"]
    finally:
        if seat: seat.close()
        game.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mission", choices=(*MISSIONS, "all"), default="all")
    parser.add_argument("--out", type=Path, default=ROOT / "target/play-captures")
    parser.add_argument("--verification", type=Path, default=DEFAULT_RECORDS)
    args = parser.parse_args()
    os.chdir(ROOT)
    for name in MISSIONS if args.mission == "all" else [args.mission]:
        capture(name, args.out / name, args.verification)
        print(f"Captured {MISSIONS[name][0]} scripted win.", flush=True)


if __name__ == "__main__": main()
