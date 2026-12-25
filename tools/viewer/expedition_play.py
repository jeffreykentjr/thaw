#!/usr/bin/env python3
"""Play the desktop game by hand, one command at a time, from screenshots.

`serve` opens the game muted in a private window with an empty profile and
waits. `do` sends it real keys and mouse input, takes a screenshot and prints
its path. The game is frozen between commands, so a slow player, such as a
language model reading screenshots, loses no time to thinking. Everything the
player sees is in the screenshot; nothing is read out of the game.

    tools/viewer/expedition_play.py serve /tmp/cold --binary PATH &
    tools/viewer/expedition_play.py do /tmp/cold 'wait 3'
    tools/viewer/expedition_play.py do /tmp/cold 'key m; type 107; key Enter; wait 4'
    tools/viewer/expedition_play.py do /tmp/cold quit

Steps, separated by semicolons:

    key NAME        press a key: a letter, a digit, Enter, Escape, Tab, Left
    type TEXT       press each letter or digit in turn
    hold NAME SECS  keep a key down
    click X Y       click at a pixel of the screenshot
    drag X Y X Y    drag between two pixels
    scroll X Y N    turn the wheel over a pixel
    wait SECS       let the game run
    quit            close the game

Every `do` ends with a short run, then the screenshot. All steps and the time
they took are kept in OUT/steps.jsonl.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import signal
import socket
import subprocess
import sys
import time
from typing import Any, Callable, Sequence

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

# How long the game runs after the last step, so the screenshot shows its result.
SETTLE = 0.6
# The private display draws a title bar above the game.
TITLE_BAR = 39
# Seconds between checks that the game is still there while no steps come.
CHECK_GAME = 5.0
ARGUMENTS = {"key": 1, "type": 1, "hold": 2, "click": 2, "drag": 4, "scroll": 3,
             "wait": 1, "quit": 0}
LONGEST = 120.0


def parse_steps(text: str) -> list[tuple[str, list[str]]]:
    """Read a command, refusing anything that isn't a complete step."""
    steps = []
    for part in filter(None, (p.strip() for p in text.split(";"))):
        name, *rest = part.split()
        if ARGUMENTS.get(name) != len(rest):
            raise ValueError(f"can't read step {part!r}")
        numbers = {"key": (), "type": (), "quit": ()}.get(name, rest)
        for value in numbers[1:] if name == "hold" else numbers:
            if not 0 <= abs(float(value)) < 10_000:
                raise ValueError(f"{value} is out of range in {part!r}")
        if name in ("hold", "wait") and not 0 <= float(rest[-1]) <= LONGEST:
            raise ValueError(f"{part!r} is longer than {LONGEST:g} seconds")
        steps.append((name, rest))
    if not steps:
        raise ValueError("no steps")
    return steps


def open_game(out: Path, binary: Path, size: str) -> Any:
    from tools.viewer import selfplay

    width, height = map(int, size.split("x"))
    monitor = f"{width}x{height + TITLE_BAR}"

    class Game(selfplay.Native):
        """The same private display and input, with the game in place of a seat."""

        def open(self, *given: Any) -> None:
            real = subprocess.Popen

            def popen(command: list[str], *args: Any, **kwargs: Any) -> Any:
                if "--seat" in command:
                    command = [command[0], "--expedition", "--mute", "--screenshot-size", size]
                elif "mutter" in command:
                    command = [monitor if c == "1280x800" else c for c in command]
                return real(command, *args, **kwargs)

            selfplay.subprocess.Popen = popen
            try:
                super().open(*given)
            finally:
                selfplay.subprocess.Popen = real

    os.environ["XDG_DATA_HOME"] = str(out / "profile")
    return Game(argparse.Namespace(out=out, viewer_binary=binary), None, out)


def perform(game: Any, name: str, rest: list[str]) -> None:
    if name == "key":
        game.key(rest[0])
    elif name == "type":
        for letter in rest[0]:
            game.key(letter)
    elif name == "hold":
        game.key(rest[0], delay=float(rest[1]))
    elif name == "click":
        game.click(*map(float, rest))
    elif name == "drag":
        x, y, to_x, to_y = map(float, rest)
        game.move_pointer(x, y)
        game.native_input.button(True)
        time.sleep(0.15)
        for part in range(1, 11):
            game.move_pointer(x + (to_x - x) * part / 10, y + (to_y - y) * part / 10)
        game.native_input.button(False)
    elif name == "scroll":
        game.scroll(float(rest[0]), float(rest[1]), float(rest[2]))
    elif name == "wait":
        time.sleep(float(rest[0]))


def next_command(listener: socket.socket, game_ended: Callable[[], bool]) -> socket.socket | None:
    """Wait for the next `do`, or return None once the game has gone, so a
    crashed game does not leave its display running."""
    listener.settimeout(CHECK_GAME)
    while True:
        try:
            connection, _ = listener.accept()
        except TimeoutError:
            if game_ended():
                return None
            continue
        connection.settimeout(None)
        return connection


def serve(args: argparse.Namespace) -> int:
    out = args.out.resolve()
    out.mkdir(parents=True)
    game = open_game(out, args.binary.resolve(), args.size)
    log = (out / "steps.jsonl").open("w", encoding="utf-8")
    listener = socket.socket(socket.AF_UNIX)
    count, played = 0, 0.0
    try:
        game.focus()
        time.sleep(args.load)
        game.process.send_signal(signal.SIGSTOP)
        listener.bind(str(out / "control"))
        listener.listen(1)
        print("ready", flush=True)
        while True:
            connection = next_command(listener, lambda: game.process.poll() is not None)
            if connection is None:
                print(f"the game exited with {game.process.returncode}", flush=True)
                return 1
            with connection, connection.makefile("rw", encoding="utf-8") as stream:
                text = stream.readline()
                try:
                    steps = parse_steps(text)
                except ValueError as error:
                    stream.write(f"error: {error}\n")
                    continue
                if game.process.poll() is not None:
                    stream.write(f"error: the game exited with {game.process.returncode}\n")
                    return 1
                game.process.send_signal(signal.SIGCONT)
                began, failure = time.monotonic(), None
                try:
                    for name, rest in steps:
                        if name == "quit":
                            stream.write("closed\n")
                            return 0
                        perform(game, name, rest)
                    time.sleep(SETTLE)
                    count += 1
                    shot = out / f"shot{count:03}.png"
                    game.screenshot(shot)
                except RuntimeError as error:
                    failure = str(error)
                finally:
                    if game.process.poll() is None:
                        game.process.send_signal(signal.SIGSTOP)
                played += time.monotonic() - began
                log.write(json.dumps({"steps": text.strip(), "shot": count,
                                      "played": round(played, 1), "error": failure}) + "\n")
                log.flush()
                stream.write(f"error: {failure}\n" if failure else f"{shot}\n")
    finally:
        if game.process.poll() is None:
            game.process.send_signal(signal.SIGCONT)
        listener.close()
        log.close()
        game.close()


def do(args: argparse.Namespace) -> int:
    with socket.socket(socket.AF_UNIX) as link:
        link.connect(str(args.out.resolve() / "control"))
        with link.makefile("rw", encoding="utf-8") as stream:
            stream.write(args.steps.replace("\n", " ") + "\n")
            stream.flush()
            reply = stream.readline().strip()
    print(reply)
    return int(reply.startswith("error"))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(required=True)
    server = commands.add_parser("serve", help="open the game and wait for commands")
    server.add_argument("out", type=Path, help="new folder for screenshots and the log")
    server.add_argument("--binary", type=Path,
                        default=ROOT / "thaw-viewer/target/debug/thaw-viewer")
    server.add_argument("--size", default="1280x720")
    server.add_argument("--load", type=float, default=12, help="seconds to let the game load")
    server.set_defaults(run=serve)
    client = commands.add_parser("do", help="send steps and get a screenshot")
    client.add_argument("out", type=Path)
    client.add_argument("steps")
    client.set_defaults(run=do)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.run(args)


if __name__ == "__main__":
    sys.exit(main())
