#!/usr/bin/env python3
"""Compare a reporting team with a receiver that explores without messages."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import argparse
import hashlib
import json
import shutil
import statistics
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.experiments import fog_sighting_screen as fog

SEEDS = tuple(range(5201, 5231))
POLICIES = ('fog-sighting-truthful', 'fog-sighting-explore')
POOLS = {
    'luna6m': fog.ROOT / 'rebuttal/runs/arxiv_clock_source_context_v3/revalidation/luna6m_E133B50_replay_f1_peragentnocond.pool.json',
    'solm': fog.ROOT / 'rebuttal/runs/arxiv_clock_source_sol_coverage_v1/solm_E133B50_replay_f1_peragentnocond/latency_pool.json',
}
PRODUCER = ('tools/experiments/fog_exploration_control.py', 'tools/experiments/fog_sighting_screen.py',
            'tools/experiments/fog_sighting_witness.py', 'tools/experiments/run_observation_holding.py',
            'tools/experiments/run_observed_latency_reference.py', 'tools/baselines', 'openreward',
            'episodes/fog_sighting_zone1_dev.toml', 'episodes/fog_sighting_zone2_dev.toml',
            *(str(path.relative_to(fog.ROOT)) for path in POOLS.values()))


def cells():
    original = fog.SEEDS, fog.POLICIES
    try:
        fog.SEEDS, fog.POLICIES = SEEDS, POLICIES
        return fog.planned_cells()
    finally:
        fog.SEEDS, fog.POLICIES = original


def examine(row, root):
    if (row.get('error') or row.get('replay_passed') is not True or row.get('censored') is not False
            or row.get('model_calls') != 0 or row.get('cost_usd') != 0
            or row.get('tokens_are_synthetic') is not True):
        raise ValueError('episode failed, was censored or did not replay')
    if row['outcome'] not in ('win', 'partial', 'loss'):
        raise ValueError('unexpected scenario outcome')
    if row['policy'] == POLICIES[0]:
        if (row['outcome'] == 'win' and (row['sends'] != 1
                or row['seen_and_reported'] != [row['zone']]
                or row['zone'] not in row['received_and_used'])):
            raise ValueError('reporting lacks observed delivery and uptake')
    elif row['sends'] != 0:
        raise ValueError('exploration sent a message')
    trace = root / row['artifact_directory'] / 'trace.jsonl'
    seen, gathers, deposits = set(), [], []
    with trace.open() as stream:
        for line in stream:
            step = json.loads(line)
            if step.get('agent_id') != 1:
                continue
            if step.get('dispatched') and step.get('action_valid'):
                if step.get('action_name') == 'gather':
                    node = json.loads(step['tool_args_json'])['resource_node']
                    if row['policy'] == POLICIES[1] and node not in seen:
                        raise ValueError('explorer gathered without an earlier own sighting')
                    gathers.append(step['tick_after'])
                if step.get('action_name') == 'deposit' and step.get('action_result') == 'success':
                    deposits.append(step['tick_after'])
            if step.get('tool_result_content'):
                view = json.loads(step['tool_result_content'])
                for node in view.get('known_nodes') or []:
                    tick, known = view.get('tick'), node.get('known_at_tick')
                    if (node.get('source') == 'seen' and node.get('type') == 'GeothermalOre'
                            and type(tick) is int and type(known) is int and known <= tick
                            and tick <= step['tick_after']):
                        seen.add(node.get('node_id'))
    if row['outcome'] == 'win' and (not gathers or len(deposits) != 1):
        raise ValueError('winning mission lacks a receiver gather and delivery')
    return deposits[0] if deposits else None


def analyze(rows, plan, root):
    key = lambda r: (r['controller'], r['seed'], r['zone'], r['policy'])
    expected = {key(cell): cell for cell in plan}
    if len(rows) != len(expected) or {key(row) for row in rows} != set(expected):
        raise ValueError('missing, duplicate or unexpected cells')
    for row in rows:
        if any(type(row.get(field)) is not type(value) or row[field] != value
               for field, value in expected[key(row)].items()):
            raise ValueError('cell metadata differs from the declared plan')
    indexed = {key(row): row for row in rows}
    delivery = {key(row): examine(row, root) for row in rows}
    groups = []
    for model in ('luna6m', 'solm'):
        outcomes, differences = [], []
        for seed in SEEDS:
            four = [indexed[model, seed, zone, policy] for policy in POLICIES for zone in fog.ZONES]
            if len({json.dumps(row['prompt_hashes']) for row in four}) != 1:
                raise ValueError('controller prompts differ across matched arms')
            if len({json.dumps(row['initial_views'][1], sort_keys=True) for row in four}) != 1:
                raise ValueError('receiver initial view differs across matched arms')
            for policy in POLICIES:
                a, b = (indexed[model, seed, zone, policy] for zone in fog.ZONES)
                if a['initial_views'] != b['initial_views']:
                    raise ValueError('initial views distinguish hidden source location')
            for zone in fog.ZONES:
                report, explore = (indexed[model, seed, zone, policy] for policy in POLICIES)
                outcomes.append((int(report['outcome'] == 'win'), int(explore['outcome'] == 'win')))
                a, b = delivery[key(report)], delivery[key(explore)]
                if report['outcome'] == explore['outcome'] == 'win' and a is not None and b is not None:
                    differences.append(b - a)
        arms = []
        for policy in POLICIES:
            for zone in fog.ZONES:
                arm = [indexed[model, seed, zone, policy] for seed in SEEDS]
                ticks = [delivery[key(row)] for row in arm if row['outcome'] == 'win']
                arms.append({'policy': policy, 'zone': zone, 'wins': len(ticks),
                             'median_delivery_tick': statistics.median(ticks) if ticks else None})
        groups.append({'model': model, 'report_wins': sum(a for a, _ in outcomes),
                       'explore_wins': sum(b for _, b in outcomes), 'paired_cases': len(outcomes),
                       'paired_win_difference_explore_minus_report': statistics.mean(b - a for a, b in outcomes),
                       'paired_completed': len(differences),
                       'median_delivery_tick_difference_explore_minus_report': statistics.median(differences) if differences else None,
                       'arms': arms})
    return {'status': 'complete', 'episodes': len(rows), 'model_calls': 0, 'model_confirmation_admitted': False,
            'groups': groups}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out-dir', type=Path, required=True)
    parser.add_argument('--sim-binary', type=Path, required=True)
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--plan-only', action='store_true')
    args = parser.parse_args()
    if args.workers < 1:
        parser.error('workers must be positive')
    plan = cells()
    if args.plan_only:
        print(json.dumps(plan, indent=2)); return
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=fog.ROOT, text=True).strip()
    for path in PRODUCER:
        if subprocess.run(['git', 'cat-file', '-e', f'{head}:{path}'], cwd=fog.ROOT,
                          capture_output=True).returncode:
            raise ValueError(f'producer is not committed: {path}')
    if subprocess.run(['git', 'diff', '--quiet', head, '--', *PRODUCER], cwd=fog.ROOT).returncode:
        raise ValueError('producer has uncommitted changes')
    out = args.out_dir.resolve()
    out.mkdir(parents=True, exist_ok=False)
    (out / 'sources').mkdir()
    for cell in plan:
        destination = out / 'sources' / (cell['condition'] + '.json')
        if not destination.exists():
            shutil.copyfile(POOLS[cell['controller']], destination)
    declaration = {'seeds': SEEDS, 'cells': plan, 'source_commit': head,
                   'simulator_sha256': hashlib.sha256(args.sim_binary.read_bytes()).hexdigest(),
                   'config_sha256': fog.config_hashes(plan),
                   'pool_sha256': {model: fog.reference.sha(path) for model, path in POOLS.items()},
                   'model_calls': 0}
    (out / 'declaration.json').write_text(json.dumps(declaration, indent=2) + '\n')
    rows = []
    with (out / 'rows.jsonl').open('w') as stream, ThreadPoolExecutor(max_workers=args.workers) as executor:
        for future in as_completed([executor.submit(fog.run_cell, cell, out, args.sim_binary.resolve()) for cell in plan]):
            row = future.result(); rows.append(row)
            stream.write(json.dumps(row, sort_keys=True) + '\n'); stream.flush()
            print(row['controller'], row['seed'], row['zone'], row['policy'], row.get('outcome'), row.get('error', ''), flush=True)
    try:
        report = analyze(rows, plan, out)
    except (KeyError, TypeError, ValueError) as exc:
        report = {'status': 'incomplete', 'episodes': len(rows), 'reason': str(exc),
                  'model_calls': 0, 'model_confirmation_admitted': False}
        (out / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
        raise
    (out / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
