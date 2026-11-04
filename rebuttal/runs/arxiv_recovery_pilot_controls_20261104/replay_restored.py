"""Replay every archived pilot reference after relocating episode files."""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path.cwd()
if not (ROOT / 'tools/seat/replay_session.py').is_file():
    raise SystemExit('run from the repository root')
sys.path.insert(0, str(ROOT))
from tools.seat import replay_session  # noqa: E402

MODELS = {
    'luna': 'luna6m_E133B50_replay_f1_peragentnocond',
    'sol': 'solm_E133B50_replay_f1_peragentnocond',
}
SIM_SHA = 'ae181887c56226dc9538688b8a7fb84066bc6643a97171365da5cc2f7aab60ec'


def sha(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def replay_one(data, binary, cell):
    clock, seed, model, world, policy = cell
    if clock == 'sampled':
        folder = data / 'sampled' / f'seed_{seed}'
        stem = f'{MODELS[model]}_{world}_{policy}'
        trace = folder / f'trace_stateless_explicit_8_{stem}.jsonl'
        result = folder / f'{stem}.log'
        config = (data / 'config/flood_recovery_supply_dev.toml' if world == 'flood'
                  else folder / 'no_flood.toml')
    else:
        folder = data / 'measured' / f'{seed}_{model}_{world}_{policy}'
        trace = folder / 'trace_stateless_explicit_8.jsonl'
        result = folder / 'result.log'
        config = data / ('config/flood_recovery_supply_dev.toml' if world == 'flood'
                         else 'config/flood_recovery_supply_control_dev.toml')
    session = replay_session.load_session(trace, result=result)
    # The replay checker retains and verifies the original config fingerprint.
    session.header['config'] = str(config)
    report = replay_session.replay_session(session, sim_binary=binary, log=lambda *_: None)
    if not report['passed'] or 'score' not in report['references']:
        raise ValueError(f'replay failed: {report}')
    return cell


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, required=True)
    parser.add_argument('--sim-binary', type=Path, required=True)
    parser.add_argument('--workers', type=int, default=6)
    parser.add_argument('--seed', type=int, choices=range(7401, 7406))
    args = parser.parse_args()
    data, binary = args.data.resolve(), args.sim_binary.resolve()
    if args.workers < 1 or sha(binary) != SIM_SHA:
        parser.error('invalid workers or simulator differs from the calibrated build')
    seeds = [args.seed] if args.seed is not None else range(7401, 7406)
    cells = [(clock, seed, model, world, policy) for clock in ('sampled', 'measured')
             for seed in seeds for model in MODELS for world in ('flood', 'no_flood')
             for policy in ('aware', 'fixed', 'naive')]
    failures = []
    with ProcessPoolExecutor(max_workers=args.workers) as executor:
        futures = {executor.submit(replay_one, data, binary, cell): cell for cell in cells}
        for future in as_completed(futures):
            try:
                future.result()
            except Exception as exc:
                failures.append(f'{futures[future]}: {exc}')
    print(json.dumps({'episodes': len(cells), 'failures': failures}, indent=2))
    return 1 if failures else 0


if __name__ == '__main__':
    raise SystemExit(main())
