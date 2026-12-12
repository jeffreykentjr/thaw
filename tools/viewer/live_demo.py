#!/usr/bin/env python3
"""Live spectator demo: the scripted heuristic plays while thaw-viewer follows.

    tools/viewer/live_demo.py                 # realtime, latstress_1x, seed 42
    MODE=sync tools/viewer/live_demo.py       # as fast as the heuristic steps
    VIEWER=1 tools/viewer/live_demo.py        # also launch the native viewer
    RECORD=run.thawrec tools/viewer/live_demo.py   # and record the stream

Environment:
  CONFIG (latstress_1x)   episode config name under episodes/
  CONTROLLER (heuristic)  heuristic, or chatty: the same heuristic plus a team
                          message per trip (tools/viewer/chatty_heuristic.py)
  SEED (42)               episode seed
  MODE (realtime)         realtime: the sim runs at TICK_RATE ticks/s and the
                          heuristic acts asynchronously; sync: manual-step,
                          one heuristic step per tick
  TICK_RATE (60)          sim tick rate in realtime mode
  EVERY (1)               publish a spectator frame every N ticks
  SPECTATE_PORT (9110)    sim spectate PUB port (fixed: the bridge starts
                          before the sim; runners with parallel sims write
                          {spectate_port} in THAW_SIM_EXTRA_ARGS instead, see
                          thaw-viewer/README.md)
  WS_PORT (9111)          bridge WebSocket port
  PYTHON                  Python with pyzmq and msgpack (default: .venv)
  VIEWER (0)              1 starts the native viewer against the bridge
  RECORD                  path of a .thawrec to record alongside
  START_DELAY (3)         seconds between the bridge start and the episode,
                          time to open a viewer before the first tick
  THAW_METRICS_PATH       sim metrics log (default /tmp/thaw-live-demo-metrics.bin)

Builds the sim and the bridge (release), starts the bridge, prints the viewer
commands, runs the episode (printing only its RESULT_JSON line) and stops the
bridge, recorder and viewer when the controller finishes.
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import subprocess
import sys
import time
from typing import Sequence

ROOT = Path(__file__).resolve().parents[2]
AGENTS = {'heuristic': 'tools/baselines/heuristic_agent.py',
          'chatty': 'tools/viewer/chatty_heuristic.py'}


def env(name: str, default: str) -> str:
    return os.environ.get(name) or default


def repo_python() -> str:
    if os.environ.get('PYTHON'):
        return os.environ['PYTHON']
    venv = ROOT / '.venv/bin/python'
    return str(venv) if os.access(venv, os.X_OK) else 'python3'


def say(text: str) -> None:
    print(text, flush=True)


def main(argv: Sequence[str] | None = None) -> int:
    argparse.ArgumentParser(description=__doc__.split('\n\n')[0],
                            formatter_class=argparse.RawDescriptionHelpFormatter,
                            epilog=__doc__.split('\n\n', 1)[1]).parse_args(argv)
    config, seed = env('CONFIG', 'latstress_1x'), env('SEED', '42')
    mode, controller = env('MODE', 'realtime'), env('CONTROLLER', 'heuristic')
    spectate = f"tcp://127.0.0.1:{env('SPECTATE_PORT', '9110')}"
    ws_port = env('WS_PORT', '9111')
    ws = f'ws://127.0.0.1:{ws_port}'
    record = os.environ.get('RECORD', '')
    python = repo_python()
    if mode == 'realtime':
        agent_args = ['--tick-rate', env('TICK_RATE', '60')]
    elif mode == 'sync':
        agent_args = ['--synchronous', '--no-realtime', '--action-interval-ticks', '1']
    else:
        print('MODE must be realtime or sync', file=sys.stderr)
        return 2
    if controller not in AGENTS:
        print('CONTROLLER must be heuristic or chatty', file=sys.stderr)
        return 2

    say('== building thaw-sim and thaw-bridge (release)')
    subprocess.run(['cargo', 'build', '--release', '-p', 'thaw-sim', '-p', 'thaw-bridge'],
                   cwd=ROOT, check=True)
    children: list[subprocess.Popen] = []
    try:
        say(f'== starting thaw-bridge: {spectate} -> {ws}')
        children.append(subprocess.Popen([str(ROOT / 'target/release/thaw-bridge'), '--spectate',
                                          spectate, '--listen', f'127.0.0.1:{ws_port}']))
        recorder = None
        if record:
            recorder = subprocess.Popen([python, str(ROOT / 'tools/viewer/record_spectator.py'),
                                         spectate, '-o', record, '--idle-timeout', '30'])
            children.append(recorder)
        say(f'\n== watch it\n'
            f'native:  (cd {ROOT}/thaw-viewer && cargo run --release -- --live {ws})\n'
            f'web:     (cd {ROOT}/thaw-viewer && trunk serve)\n'
            f'         then open http://127.0.0.1:8080/?live={ws}\n')
        if env('VIEWER', '0') == '1':
            subprocess.run(['cargo', 'build', '--release'], cwd=ROOT / 'thaw-viewer', check=True)
            children.append(subprocess.Popen(
                [str(ROOT / 'thaw-viewer/target/release/thaw-viewer'), '--live', ws]))
        time.sleep(float(env('START_DELAY', '3')))

        say(f'== running the {controller} controller on {config} (seed {seed}, {mode})')
        run_env = dict(os.environ, THAW_SIM_BINARY=str(ROOT / 'target/release/thaw-sim'),
                       THAW_METRICS_PATH=env('THAW_METRICS_PATH', '/tmp/thaw-live-demo-metrics.bin'),
                       THAW_SIM_EXTRA_ARGS=f'--zmq-spectate {spectate} --spectate-name {config} '
                                           f"--spectate-every {env('EVERY', '1')}")
        with subprocess.Popen([python, AGENTS[controller], '--config', config, '--seed', seed,
                               *agent_args], cwd=ROOT, env=run_env, stdout=subprocess.PIPE,
                              text=True, errors='replace') as agent:
            for line in agent.stdout:
                if line.startswith('RESULT_JSON'):
                    say(line.rstrip('\n'))
        # Give the bridge and any viewer a moment to deliver the end message,
        # and the recorder time to see it and close its file.
        time.sleep(2)
        if recorder is not None:
            try:
                recorder.wait(timeout=10)
            except subprocess.TimeoutExpired:
                pass
        say('== done')
    finally:
        for child in children:
            if child.poll() is None:
                child.terminate()
        for child in children:
            try:
                child.wait(timeout=5)
            except subprocess.TimeoutExpired:
                child.kill()
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except subprocess.CalledProcessError as error:
        sys.exit(error.returncode)
    except KeyboardInterrupt:
        sys.exit(130)
