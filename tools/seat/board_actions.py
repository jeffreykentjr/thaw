#!/usr/bin/env python3
"""One live seat session that plays every storage, handoff and team board
action through the seat route, and checks the sim applied each one.

The seat's command set is the model's. Seven of its tools follow opt-in
mechanics: store_raw and take_raw (the station's raw cache), give_raw (direct
raw handoff), set_team_marker, claim_team_task and release_team_task (the team
note board) and publish_route (the team route board). This module holds what
the runner test (tools/baselines/test_human_seat_actions.py) and the live
check below share: a small episode with all four mechanics on, an idle
teammate, and a seat client's brain that plays each action once, as soon as
the seat's own view offers it.

Run as a script it is the end-to-end check: tools/seat/play.py starts a live
sim, the per-agent runner with a human seat and thaw-bridge, and this process
is the seat, connected to the bridge's WebSocket seat route as a browser is.
It then reads the session's trace and reports, per action, the sim's result
and the effect the seat's later views showed, and writes the runner's
messages to the seat as seat_capture.jsonl, which the viewer plays back
(tools/seat/board_shots.sh takes the command bar's screenshots from it).

  .venv/bin/python tools/seat/board_actions.py --out-root DIR

Free: the teammate is a scripted policy on the fake provider.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASELINES = ROOT / "tools" / "baselines"
for _path in (str(ROOT), str(BASELINES)):
    if _path not in sys.path:
        sys.path.insert(0, _path)

BOARD_TOOLS = (
    "store_raw", "take_raw", "give_raw", "set_team_marker",
    "claim_team_task", "release_team_task", "publish_route",
)
RAW_ITEMS = ("GeothermalOre", "CryoCrystal", "XenofloraSample")
NOTE = "ore at camp"
EFFECTS = ("note", "claimed", "released", "route", "gave", "stored", "taken")


def episode_config():
    """level0_1x with the raw cache, direct handoff and both team boards on.
    The scientists start at a resource site, so the seat has cargo in two
    turns and a teammate in reach."""
    import toml

    config = toml.load(ROOT / "episodes" / "level0_1x.toml")
    config["max_ticks"] = 2000
    config["agents"]["spawn_zone"] = 1
    config["params"]["gather_duration"] = 1
    config["params"]["direct_raw_handoff"] = True
    config["outpost"]["raw_cache_slots"] = 1
    config["team_markers"] = {"ttl_ticks": 1500}
    config["shared_routes"] = {"ttl_ticks": 1500, "max_entries": 4}
    return config


def idle_teammates(agent_count, seat=0, turns=400):
    """A scripted fake policy: every other scientist stands still."""
    from fake_responses_client import function_call_item

    idle = [{"output": [function_call_item(f"idle-{i}", "advance_ticks", {"ticks": 5})]}
            for i in range(turns)]
    return {"agents": {str(k): idle for k in range(agent_count) if k != seat}}


class BoardBrain:
    """A seat client's brain (seat_bot.SeatBot): plays each board action
    once, from the seat's view alone, and records in `evidence` the effect
    the later views showed."""

    def __init__(self):
        self.done = []
        self.evidence = {}
        self.moved = False

    @staticmethod
    def _note(view, me):
        return next((m for m in view.get("team_markers") or [] if m["owner"] == me), None)

    def observe(self, view, me):
        note = self._note(view, me)
        if note is not None:
            self.evidence.setdefault("note", note["text"])
            if note.get("claimed_by") == me:
                self.evidence["claimed"] = True
            elif self.evidence.get("claimed") and "release_team_task" in self.done:
                self.evidence["released"] = True
        for entry in view.get("shared_routes") or []:
            if entry["owner"] == me:
                self.evidence["route"] = entry["route"]["route_id"]
        stored = [s for s in (view.get("raw_cache") or {}).get("slots") or []
                  if s.get("item_type")]
        if stored:
            self.evidence["stored"] = stored[0]["item_type"]
        elif "stored" in self.evidence and "take_raw" in self.done:
            self.evidence["taken"] = True
        cargo = [s for s in (view.get("agent") or {}).get("inventory") or [] if s.get("item")]
        if "give_raw" in self.done and "gave" not in self.evidence:
            self.evidence["gave"] = not cargo

    def decide(self, turn, state):
        view = (state.get("view") or {}).get("obs") or {}
        hello = state.get("hello") or {}
        me = int(hello.get("seat", 0))
        agent = view.get("agent") or {}
        actions = view.get("available_actions") or {}
        self.observe(view, me)
        if (agent.get("last_action_outcome") or {}).get("result") in ("started", "pending"):
            return "wait_for", {"max_ticks": 400}

        def once(tool, arguments):
            self.done.append(tool)
            return tool, arguments

        def gather():
            return "gather", {"resource_node": actions["can_gather"][0]["node_id"]}

        note = self._note(view, me)
        if "set_team_marker" not in self.done and actions.get("can_set_team_marker"):
            return once("set_team_marker", {"text": NOTE})
        if "claim_team_task" not in self.done and note and note.get("claimed_by") is None:
            return once("claim_team_task", {
                "owner": me, "updated_tick": note["updated_tick"], "text": note["text"]})
        if "release_team_task" not in self.done and note and note.get("claimed_by") == me:
            return once("release_team_task", {
                "owner": me, "updated_tick": note["updated_tick"]})
        if "publish_route" not in self.done and actions.get("can_publish_route"):
            return once("publish_route", {"route_id": actions["can_publish_route"][0]})
        raw = [s for s in agent.get("inventory") or [] if s.get("item") in RAW_ITEMS]
        if "give_raw" not in self.done:
            offers = actions.get("can_give_raw") or []
            if raw and offers:
                return once("give_raw", {
                    "target": offers[0]["agent_id"],
                    "slot": offers[0]["raw_inventory_slots"][0]})
            if not raw and actions.get("can_gather"):
                return gather()
        elif "store_raw" not in self.done:
            if raw and actions.get("can_store_raw"):
                return once("store_raw", {"slot": actions["can_store_raw"][0]})
            if not raw and actions.get("can_gather"):
                return gather()
            if raw and not self.moved:
                self.moved = True
                return "move_to", {"target_zone": int(hello["episode"]["outpost"]["zone_id"])}
        elif "take_raw" not in self.done and actions.get("can_take_raw"):
            return once("take_raw", {"cache_slot": actions["can_take_raw"][0]})
        return "advance_ticks", {"ticks": 5}


def write_capture(seat_io, out):
    """The runner's messages to the seat, one a line: the file the viewer
    plays with --seat-capture (tools/seat/board_shots.sh)."""
    rows = [json.loads(line) for line in Path(seat_io).read_text().splitlines() if line.strip()]
    Path(out).write_text("".join(
        json.dumps(row["msg"], separators=(",", ":")) + "\n"
        for row in rows if row.get("dir") == "out"))
    return out


def seat_rows(trace, seat=0):
    """The seat's rows for the board tools, by tool (the first of each)."""
    out = {}
    for line in Path(trace).read_text().splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if (row.get("record_type") == "step" and row.get("agent_id") == seat
                and row.get("action_name") in BOARD_TOOLS):
            out.setdefault(row["action_name"], row)
    return out


def problems(rows, evidence):
    """Why the session does not show every action applied; empty when it does."""
    out = []
    for tool in BOARD_TOOLS:
        row = rows.get(tool)
        if row is None:
            out.append(f"{tool}: never sent")
        elif not row.get("action_valid") or row.get("action_result") != "success":
            out.append(f"{tool}: {row.get('action_result')}")
    for effect in EFFECTS:
        if effect not in evidence or evidence[effect] is False:
            out.append(f"no later view showed: {effect}")
    if evidence.get("note") not in (None, NOTE):
        out.append(f"the board shows another note: {evidence['note']!r}")
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out-root", required=True, help="where the session directory goes")
    parser.add_argument("--seed", type=int, default=3)
    parser.add_argument("--max-steps", type=int, default=60)
    parser.add_argument("--timeout-s", type=float, default=300.0)
    args = parser.parse_args(argv)

    import toml

    import seat_bot

    out_root = Path(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    name = f"zz_test_seat_actions_{uuid.uuid4().hex[:8]}"
    config_path = ROOT / "episodes" / f"{name}.toml"
    config = episode_config()
    script = out_root / f"{name}_teammates.json"
    script.write_text(json.dumps(idle_teammates(int(config["agents"]["count"]))))
    config_path.write_text(toml.dumps(config))
    session = out_root / name
    play = None
    try:
        play = subprocess.Popen(
            [sys.executable, str(ROOT / "tools" / "seat" / "play.py"),
             "--config", name, "--seed", str(args.seed), "--arm", "paused",
             "--teammate", "model", "--teammate-provider", "fake",
             "--teammate-policy", f"scripted:{script}", "--messaging", "off",
             "--pace", "0", "--max-steps", str(args.max_steps), "--viewer", "none",
             "--no-build", "--linger-s", "0", "--session", name,
             "--out-root", str(out_root)],
            cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
            env=dict(os.environ, PYTHONUNBUFFERED="1"),
        )
        url = None
        printed = []
        deadline = time.monotonic() + args.timeout_s
        for line in play.stdout:
            printed.append(line)
            match = re.search(r"--seat (ws://\S+) --token (\S+)", line)
            if match:
                url = f"{match.group(1)}?token={match.group(2)}"
                break
            if time.monotonic() > deadline:
                break
        if url is None:
            print("".join(printed)[-3000:], file=sys.stderr)
            print("board_actions: the launcher gave no seat route", file=sys.stderr)
            return 2
        brain = BoardBrain()
        bot = seat_bot.SeatBot.over_websocket(url, 0, brain).start()
        ended = bot.ended.wait(args.timeout_s)
        bot.stop()
        printed.extend(play.stdout)
        play.wait(timeout=120)
        if not ended or bot.error is not None:
            print("".join(printed)[-3000:], file=sys.stderr)
            print(f"board_actions: the seat did not end (error {bot.error!r})", file=sys.stderr)
            return 2
        rows = seat_rows(session / "trace.jsonl")
        capture = write_capture(session / "seat_io.jsonl", session / "seat_capture.jsonl")
        report = {
            "session": str(session),
            "launcher_exit": play.returncode,
            "seat_route": url.split("?", 1)[0],
            "seat_capture": str(capture),
            "actions": {
                tool: {
                    "arguments": json.loads(row["tool_args_json"]),
                    "result": row.get("action_result"),
                    "source": row.get("seat_source"),
                    "tick": row.get("tick_before"),
                } for tool, row in rows.items()
            },
            "effects_seen_in_later_views": brain.evidence,
            "problems": problems(rows, brain.evidence),
        }
        (out_root / f"{name}_report.json").write_text(json.dumps(report, indent=2) + "\n")
        print(json.dumps(report, indent=2))
        return 0 if not report["problems"] else 1
    finally:
        if play is not None and play.poll() is None:
            play.terminate()
            try:
                play.wait(timeout=30)
            except subprocess.TimeoutExpired:
                play.kill()
        config_path.unlink(missing_ok=True)


if __name__ == "__main__":
    sys.exit(main())
