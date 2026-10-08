#!/usr/bin/env python3
"""Exercise signal drafts, delivery and reconnect with an explicit creator config.

Uses real keys and pointer input. This is an input exercise, not a mission win
or a listening review. The config is copied before starting the local host.
"""
from __future__ import annotations

import argparse
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import tomllib
import uuid

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from openreward.server import pings_offered
from tools.viewer.cleanup import Teardown
from tools.viewer.selfplay import (Browser, Capture, Native, UIInput,
                                   exercise_pings, public_console_text,
                                   require_no_commands, stop)


def config_inputs(path):
    """Refuse an unavailable public signal tool before owning a display or host."""
    data = path.read_bytes()
    config = tomllib.loads(data.decode())
    if not pings_offered({'bandwidth_budget': config.get('agents', {}).get('bandwidth')}):
        raise ValueError('Config does not offer pings; set agents.bandwidth.ping_cost '
                         'or include Ping in agents.bandwidth.channels')
    count = config.get('agents', {}).get('count')
    if type(count) is not int or count < 2:
        raise ValueError('Signal delivery exercise requires at least two scientists')
    seed = config.get('seed')
    if type(seed) is not int or seed < 0:
        raise ValueError('Config must declare a nonnegative integer seed')
    return data, seed


def check_hello(hello, *, expected_session=None):
    session = hello.get('session_id')
    if not isinstance(session, str) or not session:
        raise RuntimeError('Live signal hello has no session identity')
    if expected_session is not None and session != expected_session:
        raise RuntimeError('Reconnect replaced the creator session')
    tools = hello.get('tools', [])
    message = next((t for t in tools if t.get('name') == 'send_message'), {})
    properties = message.get('parameters', {}).get('properties', {})
    if 'ping' not in properties.get('kind', {}).get('enum', []):
        raise RuntimeError('Live player hello does not offer the ping tool')
    if hello.get('seat') != 0 or not any(t.get('agent_id') == 1 and t.get('name') == 'Kepler'
                                      for t in hello.get('teammates', [])):
        raise RuntimeError('Live signal exercise requires Fourier and teammate Kepler')
    return session


def ready(driver, capture, *, reconnect_offset=None):
    if isinstance(driver, Native):
        driver.focus()
    else:
        offset = len(capture.refresh())
        if reconnect_offset is None:
            driver.focus_game()
        else:
            driver.focus_active_game()
        time.sleep(.4)
        if reconnect_offset is None:
            require_no_commands(capture, offset)
        else:
            check_reconnect_commands(capture, reconnect_offset)
    driver.displayed(capture.obs()['tick'])
    driver.framed()
    if isinstance(driver, Browser):
        driver.assert_viewport()


def check_reconnect_commands(capture, offset):
    """A retained receipt is not another submitted command."""
    rows = capture.refresh()
    known = {(r.get('turn_id'), r.get('tool'), json.dumps(r.get('arguments'), sort_keys=True))
             for r in rows[:offset] if r['type'] == 'result' and type(r.get('turn_id')) is int}
    for row in rows[offset:]:
        if row['type'] == 'error' and row.get('message_type') == 'command':
            raise RuntimeError('Reconnect produced a command error')
        identity = (row.get('turn_id'), row.get('tool'), json.dumps(row.get('arguments'), sort_keys=True))
        if row['type'] == 'result' and identity not in known:
            raise RuntimeError('Reconnect submitted a new command')


def run(args):
    data, seed = config_inputs(args.config.resolve())
    if not math.isfinite(args.pace) or args.pace <= 0:
        raise ValueError('Pace must be finite and positive')
    out = args.out.resolve() / f'{args.renderer}-pings-{uuid.uuid4().hex[:8]}'
    out.mkdir(parents=True)
    config = out / 'config.toml'
    config.write_bytes(data)
    args.record_video = False
    args.enable_sound = False
    host_log = out / 'host.private.log'
    stream = host = driver = None
    error = None
    result = None
    try:
        host_log.touch(mode=0o600)
        stream = host_log.open('w')
        # No inherited mission modifiers may silently change this config.
        env = os.environ.copy()
        env.pop('THAW_SIM_EXTRA_ARGS', None)
        host_args = [sys.executable, 'tools/seat/continuous.py', '--config', str(config),
                     '--seed', str(seed), '--pace', str(args.pace), '--viewer', 'none',
                     '--bridge-binary', str(args.bridge_binary.resolve()),
                     '--out', str(out / 'session')]
        host = subprocess.Popen(host_args, cwd=ROOT, env=env, stdout=stream, stderr=stream)
        capture = Capture(out / 'session/seat.jsonl')
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            match = re.search(r'Local player route: (\S+)', host_log.read_text())
            if match:
                break
            if host.poll() is not None:
                raise RuntimeError('Creator host stopped before publishing its route')
            time.sleep(.1)
        else:
            raise RuntimeError('Creator host did not publish its route within 30 seconds')
        driver = Native(args, match[1], out) if args.renderer == 'native' else Browser(args, match[1], out)
        capture.wait(lambda: capture.latest('turn'), 'connected UI turn', timeout=30)
        session = check_hello(capture.latest('hello') or {})
        time.sleep(2)
        ready(driver, capture)
        driver.checked_screenshot(out / 'ready.png')
        offset = len(capture.refresh())
        UIInput.press(driver, driver.button('Start'))
        capture.single_receipt(offset, 'start_game')
        capture.wait(lambda: capture.obs().get('tick', 0) > 1, 'creator clock to start')
        exercise_pings(driver, capture, out, lambda ego: driver.set_view(ego, capture))
        before = capture.obs()['tick']
        offset = len(capture.refresh())
        driver.reconnect()
        capture.wait(lambda: any(r['type'] == 'hello' and r.get('seat') == 0
                                for r in capture.rows[offset:])
                     and capture.obs().get('tick', 0) > before + 15,
                     'reconnected advancing creator world', timeout=30)
        check_hello(capture.latest('hello') or {}, expected_session=session)
        ready(driver, capture, reconnect_offset=offset)
        driver.checked_screenshot(out / 'reconnected.png')
        check_reconnect_commands(capture, offset)
        result = {'status': 'passed', 'scope': 'creator signal input exercise',
                  'renderer': args.renderer, 'config_source': str(args.config.resolve()),
                  'config_copy': str(config), 'seed': seed, 'pace_tps': args.pace,
                  'last_tick': capture.obs()['tick'],
                  'checks': ['six signal kinds and matching delivered receipts',
                             'explicit teammate and visible point placement',
                             'draft cancellation in both cameras without commands',
                             'reconnect without commands or clock reset']}
    except BaseException as exc:
        error = exc
    finally:
        teardown = Teardown(first=error)
        if driver is not None:
            teardown.attempt('Close signal player', driver.close)
        teardown.attempt('Stop creator host', lambda: stop(host))
        if stream is not None:
            teardown.attempt('Close private host stream', stream.close, timeout=2)
        teardown.attempt('Remove private route log', lambda: host_log.unlink(missing_ok=True))
        if teardown.errors:
            teardown.attempt('Record cleanup errors', lambda: (out / 'cleanup-error.log').write_text(
                '\n'.join(public_console_text(e) for e in teardown.errors) + '\n'))
        if teardown.first is not None:
            teardown.attempt('Record signal failure', lambda: (out / 'failure.json').write_text(
                json.dumps({'status': 'failed', 'error': type(teardown.first).__name__,
                            'message': public_console_text(str(teardown.first)),
                            'cleanup_errors': [public_console_text(e) for e in teardown.errors]},
                           indent=2) + '\n'), timeout=2)
        teardown.raise_first()
    (out / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
    print(f'{args.renderer}: creator signal input exercise passed. {out}', flush=True)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, default=ROOT / 'episodes/ping_latshort_1x.toml')
    parser.add_argument('--renderer', choices=('native', 'webgpu', 'webgl2'), default='native')
    parser.add_argument('--viewer-binary', type=Path, default=ROOT / 'thaw-viewer/target/release/thaw-viewer')
    parser.add_argument('--bridge-binary', type=Path, default=ROOT / 'target/debug/thaw-bridge')
    parser.add_argument('--web-dist', type=Path, default=ROOT / 'thaw-viewer/dist')
    parser.add_argument('--chromium', default=shutil.which('chromium-browser') or shutil.which('chromium') or 'chromium-browser')
    parser.add_argument('--browser-size', default='1280x720')
    parser.add_argument('--out', type=Path, default=ROOT / 'target/ping-selfplay')
    parser.add_argument('--pace', type=float, default=10, help='Engineering ticks per second; this is not normal-speed listening')
    args = parser.parse_args()
    if not re.fullmatch(r'[1-9][0-9]*x[1-9][0-9]*', args.browser_size):
        parser.error('--browser-size must be positive WIDTHxHEIGHT')
    os.chdir(ROOT)
    run(args)


if __name__ == '__main__':
    main()
