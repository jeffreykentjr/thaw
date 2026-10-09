#!/usr/bin/env python3
"""Record the preserved free crowd fixture through a bounded owned recorder."""
import argparse
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.viewer import producer, record_spectator, web_check


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--sim', type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    if output.exists():
        parser.error('Output already exists')
    output.parent.mkdir(parents=True, exist_ok=True)
    source = producer.source_revision(ROOT)
    fixture = ROOT / 'tools/viewer/fixtures/crowd48.toml'
    inputs = {'source_commit': source, 'config_sha256': producer.digest(fixture),
              'sim_sha256': producer.digest(args.sim), 'seed': 1,
              'controller': 'tools/baselines/heuristic_agent.py',
              'controller_sha256': producer.digest(ROOT / 'tools/baselines/heuristic_agent.py'),
              'action_interval_ticks': 1, 'spectate_every': 1, 'trim_every': 4,
              'status': 'failed'}
    try:
        with tempfile.TemporaryDirectory(prefix='thaw-crowd-fixture-') as work:
            work = Path(work)
            config = work / 'crowd48.toml'
            shutil.copyfile(fixture, config)
            full = work / 'full.thawrec'
            endpoint = f'tcp://127.0.0.1:{web_check.free_port()}'
            stop, errors, result = threading.Event(), [], []
            def record():
                try:
                    result.append(record_spectator.record(endpoint, full, idle_timeout=30, max_seconds=600, stop=stop))
                except Exception as error:
                    errors.append(error)
            thread = threading.Thread(target=record, name='crowd-fixture-recorder')
            thread.start()
            try:
                time.sleep(1)
                command = [sys.executable, str(ROOT / 'tools/baselines/heuristic_agent.py'),
                           '--config', str(config), '--seed', '1', '--synchronous',
                           '--no-realtime', '--action-interval-ticks', '1']
                inputs['command'] = command
                env = {**os.environ, 'THAW_SIM_BINARY': str(args.sim.resolve()),
                       'THAW_SIM_EXTRA_ARGS': f'--zmq-spectate {endpoint} --spectate-name stress_crowd48 --spectate-every 1'}
                with output.with_suffix('.controller.log').open('w') as log:
                    process = subprocess.Popen(command, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
                    try:
                        code = process.wait(timeout=600)
                        if code:
                            raise subprocess.CalledProcessError(code, command)
                    finally:
                        # The new session belongs only to this controller and its sim.
                        try:
                            os.killpg(process.pid, signal.SIGINT)
                        except ProcessLookupError:
                            pass
                        try:
                            process.wait(timeout=5)
                        except subprocess.TimeoutExpired:
                            os.killpg(process.pid, signal.SIGKILL)
                            process.wait(timeout=5)
                        # Reap the controller, and kill any remaining owned descendants.
                        try:
                            os.killpg(process.pid, signal.SIGKILL)
                        except ProcessLookupError:
                            pass
            finally:
                stop.set()
                thread.join(timeout=5)
                if thread.is_alive():
                    raise RuntimeError('Owned recorder did not stop within five seconds')
            if errors:
                raise errors[0]
            if not result or not result[0].ended or not result[0].frames:
                raise RuntimeError('Fixture recording did not include frames and final end')
            subprocess.run([sys.executable, str(ROOT / 'tools/viewer/trim_recording.py'), str(full), str(output), '--every', '4'], check=True, timeout=60)
            inputs.update(status='completed', fixture_sha256=producer.digest(output), identity=record_spectator.header_identity(output))
    except Exception as error:
        inputs['error'] = str(error)
        raise
    finally:
        output.with_suffix('.inputs.json').write_text(json.dumps(inputs, indent=2) + '\n')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
