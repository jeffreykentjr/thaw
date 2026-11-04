#!/usr/bin/env python3
"""Reconstruct and freshly replay the recorded fog exploration diagnostic."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse
import json
import os
import subprocess
import sys
import tempfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--checkout', type=Path, required=True, help='checkout of the recorded producer')
parser.add_argument('--out-dir', type=Path, required=True)
parser.add_argument('--sim-binary', type=Path, required=True)
parser.add_argument('--workers', type=int, default=4)
args = parser.parse_args()
if args.workers < 1:
    parser.error('workers must be positive')
root, out, binary = args.checkout.resolve(), args.out_dir.resolve(), args.sim_binary.resolve()
sys.path.insert(0, str(root))
from tools.experiments import fog_exploration_control as control  # noqa: E402
from tools.experiments import fog_sighting_screen as fog  # noqa: E402

declaration = json.loads((out / 'declaration.json').read_text())
plan = control.cells()
if (declaration['cells'] != plan or declaration['source_commit'] != subprocess.check_output(
        ['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip()
        or declaration['simulator_sha256'] != fog.reference.sha(binary)
        or declaration['config_sha256'] != fog.config_hashes(plan)
        or declaration['pool_sha256'] != {model: fog.reference.sha(path) for model, path in control.POOLS.items()}
        or subprocess.run(['git', 'diff', '--quiet', declaration['source_commit'], '--', *control.PRODUCER], cwd=root).returncode):
    raise ValueError('source, plan, simulator, configs or timing pools differ')
rows = [json.loads(line) for line in (out / 'rows.jsonl').read_text().splitlines()]
if control.analyze(rows, plan, out) != json.loads((out / 'report.json').read_text()):
    raise ValueError('report differs from raw traces')
with tempfile.TemporaryDirectory(prefix='thaw-fog-explore-replay-') as temp:
    def verify(pair):
        index, row = pair
        directory = (out / row['artifact_directory']).resolve()
        directory.relative_to(out)
        pool = out / 'sources' / (row['condition'] + '.json')
        if fog.reference.sha(pool) != declaration['pool_sha256'][row['controller']]:
            raise ValueError('saved timing pool differs')
        observed = fog.inspect(directory, row, pool)
        if (not fog.reference.command_matches_relocated(row['command'], fog.command(row, directory, pool))
                or any(row.get(key) != value for key, value in observed.items())):
            raise ValueError('recorded row differs from evidence')
        saved = fog.reference.read(directory / 'replay.json')
        fog.reference.validate_replay(saved, observed)
        output = Path(temp) / f'{index}.json'
        env = dict(os.environ, THAW_SIM_BINARY=str(binary))
        for field in ('THAW_SIM_EXTRA_ARGS', 'THAW_METRICS_PATH', 'THAW_METRICS_DIR'):
            env.pop(field, None)
        fog.audit_startup_retry(lambda: fog.reference.checked(
            fog.reference.replay_command(directory, binary, output), env, output.with_suffix('.log')))
        fresh = fog.reference.read(output)
        fog.reference.validate_replay(fresh, observed)
        if any(saved.get(key) != fresh.get(key) for key in fog.reference.REPLAY_FIELDS):
            raise ValueError('fresh replay differs')
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        list(executor.map(verify, enumerate(rows)))
print(json.dumps({'status': 'passed', 'episodes': len(rows), 'model_calls': 0}))
