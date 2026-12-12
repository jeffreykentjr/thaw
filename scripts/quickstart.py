#!/usr/bin/env python3
"""One command from a clone to an episode you can watch.

    scripts/quickstart.py                 # build, play, record, print how to watch
    VIEWER=1 scripts/quickstart.py        # also open the native viewer, live
    scripts/quickstart.py --smoke [N]     # only the bounded smoke run (N steps)

The default run builds thaw-sim and thaw-bridge (release) and plays one episode
of the viewer fixture (episodes/test_viewer_fauna.toml: named zones, a thaw
front, fauna and two floods) with the scripted heuristic, which also sends a
team message at the start of each trip. It runs in real time at TICK_RATE
ticks/s (about 30 s at the default 120) through tools/viewer/live_demo.py, so
the bridge serves it live while it plays, records the spectator stream, and
prints the result and the commands to replay the recording in the native
viewer or watch the next run on the web.

--smoke keeps the older, faster check: the heuristic for N action steps
(default 40) on route_phased, then a RESULT_JSON line. No bridge, no recording.

Environment (default run):
  CONFIG (test_viewer_fauna)  episode config under episodes/
  CONTROLLER (chatty)         chatty or heuristic (no messages)
  TICK_RATE (120)             sim ticks per second
  OUT (target/quickstart)     where the recording and the result go
  SHOT                        also save a native viewer screenshot of the
                              recording at SHOT_TICK (default 1900) here;
                              builds the viewer, which takes a few minutes the
                              first time
  VIEWER (0), SPECTATE_PORT (9110), WS_PORT (9111), PYTHON: as for
                              tools/viewer/live_demo.py
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from typing import Sequence

ROOT = Path(__file__).resolve().parents[1]


def repo_python() -> str:
    if os.environ.get('PYTHON'):
        return os.environ['PYTHON']
    venv = ROOT / '.venv/bin/python'
    return str(venv) if os.access(venv, os.X_OK) else 'python3'


def say(text: str = '') -> None:
    print(text, flush=True)


def smoke(python: str, steps: str) -> int:
    say('quickstart: building thaw-sim (release)...')
    subprocess.run(['cargo', 'build', '--release', '--bin', 'thaw-sim'], cwd=ROOT, check=True)
    say(f'quickstart: running the centralized heuristic for {steps} action steps...')
    return subprocess.run([python, 'tools/baselines/heuristic_agent.py', '--config', 'route_phased',
                           '--tick-rate', '60', '--no-realtime', '--synchronous',
                           '--max-steps', steps, '--seed', '0'], cwd=ROOT).returncode


def play(python: str) -> int:
    if subprocess.run([python, '-c', 'import zmq, msgpack, toml'], cwd=ROOT,
                      stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode != 0:
        print(f'quickstart: {python} needs pyzmq, msgpack and toml:\n'
              '    pip install pyzmq msgpack toml', file=sys.stderr)
        return 1
    config = os.environ.get('CONFIG') or 'test_viewer_fauna'
    out = Path(os.environ.get('OUT') or ROOT / 'target/quickstart')
    out.mkdir(parents=True, exist_ok=True)
    out = out.resolve()
    rec, result_path, log_path = (out / f'{config}.thawrec', out / f'{config}.result.json',
                                  out / f'{config}.log')
    rec.unlink(missing_ok=True)
    result_path.unlink(missing_ok=True)

    demo_env = dict(os.environ, PYTHON=python, CONFIG=config,
                    CONTROLLER=os.environ.get('CONTROLLER') or 'chatty',
                    TICK_RATE=os.environ.get('TICK_RATE') or '120', MODE='realtime',
                    RECORD=str(rec), THAW_METRICS_PATH=str(out / f'{config}.metrics.bin'))
    result_line = ''
    with open(log_path, 'w') as log, subprocess.Popen(
            [sys.executable, str(ROOT / 'tools/viewer/live_demo.py')], cwd=ROOT, env=demo_env,
            stdout=subprocess.PIPE, text=True, errors='replace') as demo:
        for line in demo.stdout:
            sys.stdout.write(line)
            sys.stdout.flush()
            log.write(line)
            if line.startswith('RESULT_JSON'):
                result_line = line.rstrip('\n').removeprefix('RESULT_JSON: ')
    if result_line:
        result_path.write_text(result_line + '\n')
    if not result_line:
        print(f'quickstart: the episode produced no RESULT_JSON; see {log_path}', file=sys.stderr)
        return 1
    if not rec.exists() or rec.stat().st_size == 0:
        print(f'quickstart: no recording at {rec}', file=sys.stderr)
        return 1

    result = json.loads(result_line)
    say()
    say('== result')
    say(f"config {result.get('config')}, seed {result.get('seed')}: {result.get('outcome')} "
        f"after {result.get('survival_ticks')} ticks, "
        f"{result.get('total_messages_sent', 0)} team messages")
    say(f'recording: {rec} ({rec.stat().st_size / 1e6:.1f} MB)')

    shot = os.environ.get('SHOT')
    if shot:
        tick = os.environ.get('SHOT_TICK') or '1900'
        say(f'== screenshot of the recording at tick {tick}')
        subprocess.run(['cargo', 'build', '--release'], cwd=ROOT / 'thaw-viewer', check=True)
        subprocess.run([str(ROOT / 'thaw-viewer/target/release/thaw-viewer'), '--frames', str(rec),
                        '--at-tick', tick, '--classic', '--screenshot', shot], cwd=ROOT, check=True)
        say(f'saved {shot}')

    ws_port = os.environ.get('WS_PORT') or '9111'
    say(f'''
== watch it
replay (native):  (cd {ROOT}/thaw-viewer && cargo run --release -- --frames {rec})
live (native):    VIEWER=1 scripts/quickstart.py
live (web):       (cd {ROOT}/thaw-viewer && trunk serve), open
                  http://127.0.0.1:8080/?live=ws://127.0.0.1:{ws_port}
                  and run scripts/quickstart.py again; the page reconnects
                  on its own and follows the new episode''')
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0],
                                     formatter_class=argparse.RawDescriptionHelpFormatter,
                                     epilog=__doc__.split('\n\n', 1)[1])
    parser.add_argument('--smoke', nargs='?', const='40', metavar='N',
                        help='only the bounded smoke run, N action steps (default 40)')
    args = parser.parse_args(argv)
    python = repo_python()
    os.environ['PYTHON'] = python
    if args.smoke is not None:
        return smoke(python, args.smoke)
    return play(python)


if __name__ == '__main__':
    try:
        sys.exit(main())
    except subprocess.CalledProcessError as error:
        sys.exit(error.returncode)
    except KeyboardInterrupt:
        sys.exit(130)
