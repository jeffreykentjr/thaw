"""Run the frozen free forager supply-window calibration."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import math
import os
from pathlib import Path
import statistics
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
import toml  # noqa: E402
from tools.experiments.analyze_level_matrix import bootstrap_mean_ci  # noqa: E402

SEEDS = range(7101, 7131)
CONDITIONS = {
    'luna6m_E133B50_replay_f1_peragentnocond': '738a9f05b0c19c62457302a73195b2ece1c529dab707617d591a3d6fc2750ad2',
    'solm_E133B50_replay_f1_peragentnocond': '269eddde53f71da6079ed1139c6dc5cf083792f6aa3fb1f9d94762b9633170e8',
}
BINARY_SHA = 'ae181887c56226dc9538688b8a7fb84066bc6643a97171365da5cc2f7aab60ec'
CONFIG_SHA = '2f2b5d3f0dc2a2169c24d01521a27a126f786b26f893843a0700e85e7342c200'
PROBE = ROOT / 'rebuttal/runs/arxiv_forager_carrier_probe_20261104/probe.py'
CONFIG = ROOT / 'episodes/forager_carrier_supply_dev.toml'
WORLDS = ('forager', 'no_forager')
POLICIES = ('prompt', 'delayed')


def sha(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def summarize(rows, failures):
    expected = {(condition, world, policy, seed) for condition in CONDITIONS
                for world in WORLDS for policy in POLICIES for seed in SEEDS}
    index = {(r['condition'], r['world'], r['policy'], r['seed']): r for r in rows}
    groups = []
    if not failures and len(rows) == len(expected) and set(index) == expected:
        for condition in CONDITIONS:
            wins = lambda world, policy, seed: int(index[condition, world, policy, seed]['win'])
            effects = [wins('forager', 'prompt', seed) - wins('forager', 'delayed', seed)
                       - wins('no_forager', 'prompt', seed) + wins('no_forager', 'delayed', seed)
                       for seed in SEEDS]
            mean = statistics.mean(effects)
            interval = ([mean, mean] if len(set(effects)) == 1 else
                        bootstrap_mean_ci(effects, .05, 17101, repeats=2000))
            counts = {f'{world}_{policy}': sum(wins(world, policy, seed) for seed in SEEDS)
                      for world in WORLDS for policy in POLICIES}
            threshold = math.ceil(.9 * len(SEEDS))
            holds = all(counts[key] >= threshold for key in
                        ('forager_prompt', 'no_forager_prompt', 'no_forager_delayed'))
            passed = holds and mean >= .5 and interval is not None and interval[0] > 0
            groups.append({'condition': condition, 'status': 'passed' if passed else 'gated_out',
                           'wins': counts, 'paired_mean': mean, 'interval_95': interval,
                           'constant_effect': len(set(effects)) == 1})
    status = 'incomplete' if failures or len(groups) != len(CONDITIONS) else (
        'passed' if all(group['status'] == 'passed' for group in groups) else 'gated_out')
    return {'status': status, 'model_confirmation_admitted': False, 'model_calls': 0,
            'episodes': len(rows), 'failures': failures, 'groups': groups, 'rows': rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources', type=Path, required=True)
    parser.add_argument('--out-dir', type=Path, required=True)
    parser.add_argument('--sim-binary', type=Path, required=True)
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    sources = args.sources.resolve()
    binary = args.sim_binary.resolve()
    out = args.out_dir.resolve()
    if args.workers < 1 or not binary.is_file() or not os.access(binary, os.X_OK):
        parser.error('workers must be positive and sim binary executable')
    if sha(binary) != BINARY_SHA or sha(CONFIG) != CONFIG_SHA:
        parser.error('binary or frozen episode does not match the screen')
    for condition, digest in CONDITIONS.items():
        path = sources / (condition + '.json')
        if not path.is_file() or sha(path) != digest:
            parser.error(f'timing source differs: {condition}')
    changed = subprocess.run(
        ['git', 'diff', '--quiet', 'HEAD', '--', str(CONFIG), str(PROBE), str(Path(__file__).resolve())],
        cwd=ROOT, check=False)
    if changed.returncode:
        parser.error('screen producer has uncommitted changes')
    out.mkdir(parents=True, exist_ok=False)
    declaration = {
        'seeds': list(SEEDS), 'conditions': CONDITIONS, 'worlds': WORLDS,
        'policies': POLICIES, 'binary_sha256': BINARY_SHA, 'config_sha256': CONFIG_SHA,
        'producer_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        'probe_sha256': sha(PROBE), 'model_calls': 0,
    }
    (out / 'declaration.json').write_text(json.dumps(declaration, indent=2) + '\n')

    def run_seed(seed):
        folder = out / f'seed_{seed}'
        command = [sys.executable, str(PROBE), '--sources', str(sources), '--out-dir', str(folder),
                   '--sim-binary', str(binary), '--seed', str(seed)]
        with (out / f'seed_{seed}.log').open('w') as log:
            result = subprocess.run(command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT,
                                    text=True, timeout=600)
        return seed, result.returncode

    failures = []
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = {executor.submit(run_seed, seed): seed for seed in SEEDS}
        for future in as_completed(futures):
            try:
                seed, code = future.result()
                print(f'seed {seed}: exit {code}', flush=True)
                if code:
                    failures.append(f'seed {seed}: instrument or replay check failed')
            except Exception as exc:
                failures.append(f'seed {futures[future]}: {type(exc).__name__}: {exc}')

    rows = []
    expected_control = toml.load(CONFIG)
    expected_control['fauna']['schedule'] = [entry for entry in expected_control['fauna']['schedule']
                                             if entry['kind'] != 'forager']
    for seed in SEEDS:
        folder = out / f'seed_{seed}'
        try:
            if toml.load(folder / 'no_forager.toml') != expected_control:
                raise ValueError('control differs beyond the forager schedule')
            for condition in CONDITIONS:
                for world in WORLDS:
                    for policy in POLICIES:
                        path = folder / f'{condition}_{world}_{policy}.result.json'
                        data = json.loads(path.read_text())
                        result, replay = data['result'], data['replay']
                        criteria = result.get('scenario_results')
                        if (result.get('seed') != seed or result.get('injected_latency_seed') != seed
                                or result.get('provider') != 'fake' or not replay.get('passed')
                                or 'score' not in replay.get('references', [])
                                or not isinstance(criteria, list) or len(criteria) != 1
                                or type(criteria[0].get('met')) is not bool
                                or criteria[0]['met'] != (result['outcome'] == 'win')):
                            raise ValueError(f'invalid scored result or replay: {path.name}')
                        rows.append({'seed': seed, 'condition': condition, 'world': world,
                                     'policy': policy, 'outcome': result['outcome'],
                                     'win': result['outcome'] == 'win', 'actions': data['actions']})
        except (OSError, ValueError, KeyError, TypeError) as exc:
            failures.append(f'seed {seed}: {exc}')

    report = summarize(rows, failures)
    (out / 'report.json').write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps({key: report[key] for key in ('status', 'episodes', 'failures', 'groups')}, indent=2))
    return 1 if report['status'] == 'incomplete' else 0


if __name__ == '__main__':
    raise SystemExit(main())
