"""Replay archived flood-recovery episodes after relocating their episode files."""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path.cwd()
if not (ROOT / 'tools/seat/replay_session.py').is_file():
    raise SystemExit('run this command from the repository root')
sys.path.insert(0, str(ROOT))
from tools.seat import replay_session  # noqa: E402


def sha(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def replay_one(data, binary, row):
    condition, world, policy, seed = (row[k] for k in ('condition', 'world', 'policy', 'seed'))
    folder = data / f'seed_{seed}'
    stem = f'{condition}_{world}_{policy}'
    trace = folder / f'trace_stateless_explicit_8_{stem}.jsonl'
    session = replay_session.load_session(trace, result=folder / f'{stem}.log')
    # Preserve the recorded fingerprint; check_replayable rejects different bytes.
    config = data / 'flood_recovery_supply_dev.toml' if world == 'flood' else folder / 'no_flood.toml'
    session.header['config'] = str(config)
    report = replay_session.replay_session(session, sim_binary=binary, log=lambda *_: None)
    if not report['passed'] or 'score' not in report['references']:
        raise ValueError(f'{stem} seed {seed}: replay failed: {report}')
    return stem, seed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, required=True)
    parser.add_argument('--sim-binary', type=Path, required=True)
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--seed', type=int, help='limit a development check to one recorded seed')
    args = parser.parse_args()
    data, binary = args.data.resolve(), args.sim_binary.resolve()
    declaration = json.loads((data / 'declaration.json').read_text())
    if args.workers < 1 or sha(binary) != declaration['binary_sha256']:
        parser.error('invalid workers or simulator does not match the recorded binary')
    if sha(data / 'flood_recovery_supply_dev.toml') != declaration['config_sha256']:
        parser.error('archived episode differs from the recorded configuration')
    rows = json.loads((data / 'report.json').read_text())['rows']
    if args.seed is not None:
        if args.seed not in declaration['seeds']:
            parser.error('seed is not in the recorded screen')
        rows = [row for row in rows if row['seed'] == args.seed]
    seeds = [args.seed] if args.seed is not None else declaration['seeds']
    expected = {(condition, world, policy, seed)
                for condition in declaration['conditions']
                for world in declaration['worlds'] for policy in declaration['policies']
                for seed in seeds}
    actual = {(row['condition'], row['world'], row['policy'], row['seed']) for row in rows}
    if not rows or len(rows) != len(expected) or actual != expected:
        parser.error('recorded episodes are missing, duplicated or unexpected')
    failures = []
    with ProcessPoolExecutor(max_workers=args.workers) as executor:
        futures = {executor.submit(replay_one, data, binary, row): row for row in rows}
        for future in as_completed(futures):
            try:
                future.result()
            except Exception as exc:
                row = futures[future]
                failures.append(f"seed {row['seed']} {row['condition']} {row['world']} {row['policy']}: {exc}")
    print(json.dumps({'episodes': len(rows), 'failures': failures}, indent=2))
    return 1 if failures else 0


if __name__ == '__main__':
    raise SystemExit(main())
