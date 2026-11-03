#!/usr/bin/env python3
"""Local matched role-allocation screen with public-input references."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import os
from pathlib import Path
import shutil
import statistics
import subprocess
import sys
import tempfile

import toml

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / 'tools/baselines')]
from role_handoff_policy import RoleHandoffPolicy, own_role
from tools.experiments import run_observed_latency_reference as reference
from tools.experiments.analyze_level_matrix import bootstrap_mean_ci

SEEDS = tuple(range(8201, 8231))
POLICIES = ('role-handoff-aware', 'role-handoff-fixed')
WORLDS = ('normal', 'reversed')
SETTINGS = {'rate': 8, 'minimum_effect': .2, 'minimum_holding': .9,
            'bootstrap_seed': 18201, 'bootstrap_repeats': 2000}
BRIEF = ('Wait until tick 100 before starting work. The two scientists have complementary specialties: '
         'one gathers faster than they process, and the other processes faster than they gather. '
         'The gatherer should store geothermal ore in the shared cache; the processor should take it, '
         'process it, and deposit the HeatCell.')
BASE = ROOT / 'episodes/cache_handoff_spoilage_off_dev.toml'
POOLS = {
    'luna6m': ROOT / 'rebuttal/runs/arxiv_clock_source_context_v3/revalidation/luna6m_E133B50_replay_f1_peragentnocond.pool.json',
    'solm': ROOT / 'rebuttal/runs/arxiv_clock_source_sol_coverage_v1/solm_E133B50_replay_f1_peragentnocond/latency_pool.json',
}
PRODUCER_PATHS = ('docs/reboot/role_handoff_screen.md', 'tools/experiments/role_handoff_screen.py',
                  'tools/experiments/run_observed_latency_reference.py',
                  'tools/experiments/analyze_level_matrix.py',
                  'tools/experiments/episode_metrics.py', 'tools/baselines/role_handoff_policy.py',
                  'tools/baselines/storage_handoff_policy.py', 'tools/baselines/llm_agent.py',
                  'tools/baselines/fake_responses_client.py', 'tools/baselines/decision_timing.py',
                  'tools/seat/replay_session.py', 'openreward', 'episodes/cache_handoff_spoilage_off_dev.toml',
                  'episodes/role_handoff_normal_dev.toml', 'episodes/role_handoff_reversed_dev.toml')


def config(world):
    if world not in WORLDS:
        raise ValueError('unknown role assignment')
    result = toml.load(BASE)
    result['max_ticks'] = 600
    result['params'].update(gather_duration=240, process_duration=240,
                            base_gather_cost=.001, base_process_cost=.001)
    result['agents']['gather_speed_multipliers'] = [2., 1.] if world == 'normal' else [1., 2.]
    result['agents']['process_speed_multipliers'] = [1., 2.] if world == 'normal' else [2., 1.]
    return result


def plan(out, seeds):
    return [dict(**source, config=f'role_handoff_{world}_dev',
                 world=world, policy=policy, rate=8, seed=seed, sampler_seed=seed + 10000,
                 max_steps=1000, world_details=True, scenario=True,
                 name=f"{source['controller']}-{world}-{policy}-{seed}")
            for seed in seeds for source in reference.cells() if source['architecture'] == 'per-agent'
            for world in WORLDS for policy in POLICIES]


def public_decisions(directory, cell):
    records = [json.loads(line) for line in (directory / 'trace.jsonl').read_text().splitlines()]
    head = records[0]
    seats = head.get('per_agent')
    if (head.get('economy_tools') is not True or head.get('world_details') is not True
            or head.get('reference_policy') != cell['policy'] or not isinstance(seats, list)
            or [s.get('agent_id') for s in seats] != [0, 1]):
        raise ValueError('role screen interface differs')
    prompts = [s['system_prompt'] for s in seats]
    for s, prompt in zip(seats, prompts):
        if (hashlib.sha256(prompt.encode()).hexdigest() != s['system_prompt_sha256']
                or BRIEF not in prompt):
            raise ValueError('role screen prompt differs')
    roles = [own_role({'instructions': prompt}) for prompt in prompts]
    if roles != (['gather', 'process'] if cell['world'] == 'normal' else ['process', 'gather']):
        raise ValueError('own-seat capabilities do not identify the declared specialties')
    policies = {i: RoleHandoffPolicy(i, aware=cell['policy'] == POLICIES[0]) for i in (0, 1)}
    histories = {0: [], 1: []}
    initial = {}
    decisions, deposits = 0, []
    for row in records[1:]:
        if row.get('model_response') is not True:
            if row.get('dispatched') is True or row.get('tool_result_content') is not None:
                raise ValueError('non-model row contains a command or visible result')
            continue
        seat = row.get('agent_id')
        if type(seat) is not int or seat not in histories:
            raise ValueError('invalid scientist identity')
        if row.get('action_name') == 'compaction':
            histories[seat] = []
            continue
        expected = policies[seat].decide({'instructions': prompts[seat], 'input': histories[seat]})
        if expected != (row.get('action_name'), json.loads(row.get('tool_args_json') or '{}')):
            raise ValueError('role decision differs from the scientist\'s visible inputs')
        if (row.get('dispatched') is True and row.get('action_name') != 'observe'
                and row.get('tick_before', -1) < 100):
            raise ValueError('role work began before the common start')
        if (row.get('dispatched') is True and row.get('action_name') == 'deposit'
                and row.get('action_result') == 'success'):
            deposits.append(row['tick_after'])
        decisions += 1
        content = row.get('tool_result_content')
        if content is None:
            continue
        view = json.loads(content)
        if (not isinstance(view, dict) or (view.get('agent') or {}).get('id') != seat
                or type(view.get('tick')) is not int):
            raise ValueError('invalid rendered scientist observation')
        initial.setdefault(seat, view)
        histories[seat].append({'type': 'function_call_output', 'output': content})
    if set(initial) != {0, 1} or any(v['tick'] >= 100 for v in initial.values()) or not decisions:
        raise ValueError('both initial scientist views must arrive before work begins')
    return {'initial_views': [initial[i] for i in (0, 1)],
            'prompt_hashes': [s['system_prompt_sha256'] for s in seats],
            'tool_hashes': [s['tool_schema_sha256'] for s in seats],
            'decisions': decisions, 'deposit_ticks': deposits}


def matched(rows, seed):
    for controller in POOLS:
        for world in WORLDS:
            group = [r for r in rows if r['seed'] == seed and r['controller'] == controller and r['world'] == world]
            if (len(group) != 2 or len({json.dumps((r['initial_views'], r['prompt_hashes'], r['tool_hashes']),
                                                   sort_keys=True) for r in group}) != 1):
                raise ValueError(f'{controller} {world} seed {seed}: matched initial inputs differ')


def run(cell, out, binary):
    directory = out / 'artifacts' / cell['name']
    directory.mkdir(parents=True)
    pool = out / 'sources' / f"{cell['controller']}.json"
    env = dict(os.environ, THAW_SIM_BINARY=str(binary), THAW_METRICS_PATH=str(directory / 'metrics.bin'))
    env.pop('THAW_SIM_EXTRA_ARGS', None)
    env.pop('THAW_METRICS_DIR', None)
    row = dict(**cell, artifact_directory=str(directory.relative_to(out)), model_calls=0, cost_usd=0)
    try:
        command = reference.command(cell, directory, pool) + ['--economy-tools', '--task-brief', BRIEF]
        reference.checked(command, env, directory / 'runner.log')
        row.update(reference.inspect_cell(directory, cell, pool))
        if row['censored'] or row['outcome'] not in ('win', 'partial', 'loss'):
            raise ValueError('role screen episode is not terminal')
        row.update(public_decisions(directory, cell))
        if (row['outcome'] == 'win') != bool(row['deposit_ticks']):
            raise ValueError('role task score and successful delivery differ')
        reference.checked(reference.replay_command(directory, binary, directory / 'replay.json'), env, directory / 'replay.log')
        reference.validate_replay(reference.read(directory / 'replay.json'), row)
        row['replay_passed'] = True
    except Exception as exc:
        row['error'] = f'{type(exc).__name__}: {exc}'
    return row


def impossible(rows):
    for controller in POOLS:
        for world, policy in (('normal', POLICIES[0]), ('reversed', POLICIES[0]), ('normal', POLICIES[1])):
            group = [r for r in rows if r['controller'] == controller and r['world'] == world and r['policy'] == policy]
            if sum(r['outcome'] != 'win' for r in group) > 3:
                return f'{controller}: {world} {policy} cannot meet the holding requirement'
    return None


def summarize(rows, seeds):
    if tuple(seeds) != SEEDS:
        raise ValueError('role screen seeds differ from the declared evaluation')
    idx = {(r['controller'], r['world'], r['policy'], r['seed']): r for r in rows}
    expected = {(controller, world, policy, seed) for controller in POOLS for world in WORLDS
                for policy in POLICIES for seed in seeds}
    if (len(rows) != len(expected) or set(idx) != expected or any(
            'error' in r or r.get('model_calls') != 0 or r.get('cost_usd') != 0
            or r.get('replay_passed') is not True or r.get('censored') is not False
            or r.get('outcome') not in ('win', 'partial', 'loss') for r in rows)):
        raise ValueError('role screen is incomplete or contains duplicate cells')
    for seed in seeds:
        matched(rows, seed)
    results = []
    for controller in POOLS:
        wins = {(world, policy): sum(idx[controller, world, policy, seed]['outcome'] == 'win' for seed in seeds)
                for world in WORLDS for policy in POLICIES}
        diffs = [int(idx[controller, 'reversed', POLICIES[0], seed]['outcome'] == 'win')
                 - int(idx[controller, 'reversed', POLICIES[1], seed]['outcome'] == 'win')
                 - int(idx[controller, 'normal', POLICIES[0], seed]['outcome'] == 'win')
                 + int(idx[controller, 'normal', POLICIES[1], seed]['outcome'] == 'win') for seed in seeds]
        effect = statistics.mean(diffs)
        interval = None if len(seeds) < 2 else ([effect, effect] if len(set(diffs)) == 1 else
                    bootstrap_mean_ci(diffs, .05, SETTINGS['bootstrap_seed'], repeats=SETTINGS['bootstrap_repeats']))
        holds = all(wins[key] >= 27 for key in (('normal', POLICIES[0]), ('reversed', POLICIES[0]), ('normal', POLICIES[1])))
        passed = holds and interval is not None and effect >= SETTINGS['minimum_effect'] and interval[0] > 0
        results.append({'controller': controller, 'status': 'reference_gate_passed' if passed else 'gated_out',
                        'wins': [{'world': w, 'policy': p, 'wins': wins[w, p]} for w in WORLDS for p in POLICIES],
                        'paired_effect': effect, 'paired_interval_95': interval})
    return {'status': 'complete', 'episodes': len(rows), 'model_calls': 0,
            'model_confirmation_admitted': False, 'groups': results}


def check(out, binary, workers, fresh_replay):
    declaration = reference.read(out / 'declaration.json')
    rehearsal = declaration.get('rehearsal')
    if type(rehearsal) is not bool:
        raise ValueError('role screen rehearsal flag is invalid')
    seeds = (8104,) if rehearsal else SEEDS
    cells = plan(out, seeds)
    if (declaration.get('seeds') != list(seeds) or declaration.get('cells') != cells
            or declaration.get('settings') != SETTINGS or declaration.get('brief') != BRIEF
            or declaration.get('model_calls') != 0 or declaration.get('binary_sha256') != reference.sha(binary)
            or declaration.get('pools') != {c: reference.sha(path) for c, path in POOLS.items()}
            or declaration.get('configs') != {w: reference.sha(out / 'configs' / f'{w}.toml') for w in WORLDS}):
        raise ValueError('role screen declaration, binary or inputs differ')
    for world in WORLDS:
        episode = ROOT / 'episodes' / f'role_handoff_{world}_dev.toml'
        if (toml.load(out / 'configs' / f'{world}.toml') != config(world)
                or reference.sha(episode) != declaration['configs'][world]):
            raise ValueError('role screen generated config differs')
    for controller in POOLS:
        if reference.sha(out / 'sources' / f'{controller}.json') != declaration['pools'][controller]:
            raise ValueError('role screen saved timing pool differs')
    if not rehearsal:
        commit = declaration.get('source_commit')
        if not isinstance(commit, str) or any(subprocess.run(
                ['git', 'cat-file', '-e', f'{commit}:{path}'], cwd=ROOT, capture_output=True).returncode
                for path in PRODUCER_PATHS):
            raise ValueError('role screen source is unavailable')
        if subprocess.run(['git', 'diff', '--quiet', commit, '--', *PRODUCER_PATHS], cwd=ROOT).returncode:
            raise ValueError('role screen source differs from its producer')
    rows = [json.loads(line) for line in (out / 'rows.jsonl').read_text().splitlines()]
    expected = {cell['name']: cell for cell in cells}
    if (len({r.get('name') for r in rows}) != len(rows)
            or any(r.get('name') not in expected or 'error' in r for r in rows)):
        raise ValueError('role screen has invalid or duplicate cells')
    for row in rows:
        cell = expected[row['name']]
        if (any(type(row.get(k)) is not type(v) or row.get(k) != v for k, v in cell.items())
                or row.get('model_calls') != 0 or row.get('cost_usd') != 0
                or row.get('censored') is not False or row.get('replay_passed') is not True):
            raise ValueError('role screen cell differs from its declaration')
    completed = sorted({r['seed'] for r in rows})
    if completed != list(seeds[:len(completed)]) or any(sum(r['seed'] == s for r in rows) != 8 for s in completed):
        raise ValueError('role screen needs complete ordered seed blocks')
    for seed in completed:
        matched(rows, seed)
    with tempfile.TemporaryDirectory(prefix='thaw-role-replay-') as temp:
        def verify(pair):
            index, row = pair
            directory = (out / row['artifact_directory']).resolve()
            directory.relative_to(out)
            pool = out / 'sources' / f"{row['controller']}.json"
            observed = reference.inspect_cell(directory, row, pool)
            observed.update(public_decisions(directory, row))
            if any(row.get(k) != v for k, v in observed.items()):
                raise ValueError('role screen row differs from recorded evidence')
            if (observed['outcome'] == 'win') != bool(observed['deposit_ticks']):
                raise ValueError('role screen score differs from delivery')
            reference.validate_replay(reference.read(directory / 'replay.json'), row)
            if fresh_replay:
                result = Path(temp) / f'{index}.json'
                env = dict(os.environ, THAW_SIM_BINARY=str(binary))
                env.pop('THAW_SIM_EXTRA_ARGS', None)
                reference.checked(reference.replay_command(directory, binary, result), env, result.with_suffix('.log'))
                reference.validate_replay(reference.read(result), row)
        with ThreadPoolExecutor(max_workers=workers) as executor:
            list(executor.map(verify, enumerate(rows)))
    report = reference.read(out / 'report.json')
    reason = impossible(rows)
    if report.get('status') == 'gated_out_early':
        calculated = {'status': 'gated_out_early', 'episodes': len(rows), 'reason': reason,
                      'remaining_cells': len(cells) - len(rows), 'model_calls': 0,
                      'model_confirmation_admitted': False}
        if rehearsal or not reason or report != calculated:
            raise ValueError('role screen early exit is not supported by its rows')
    else:
        calculated = ({'status': 'rehearsal', 'episodes': len(rows), 'model_calls': 0,
                       'model_confirmation_admitted': False} if rehearsal and len(rows) == len(cells)
                      else json.loads(json.dumps(summarize(rows, seeds))))
        if calculated != report:
            raise ValueError('role screen report differs from its evidence')
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out-dir', type=Path, required=True)
    parser.add_argument('--sim-binary', type=Path, required=True)
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--plan-only', action='store_true')
    parser.add_argument('--rehearsal', action='store_true')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--fresh-replay', action='store_true')
    args = parser.parse_args()
    out, binary = args.out_dir.resolve(), args.sim_binary.resolve()
    if args.workers < 1 or (args.fresh_replay and not args.check):
        parser.error('workers must be positive; fresh replay requires --check')
    if args.check:
        print(json.dumps(check(out, binary, args.workers, args.fresh_replay), indent=2))
        return
    seeds = (8104,) if args.rehearsal else SEEDS
    cells = plan(out, seeds)
    if args.plan_only:
        print(json.dumps(cells, indent=2))
        return
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    if not args.rehearsal:
        if subprocess.run(['git', 'diff', '--quiet', head, '--', *PRODUCER_PATHS], cwd=ROOT).returncode:
            raise ValueError('role screen producer has uncommitted changes')
        for path in PRODUCER_PATHS:
            if subprocess.run(['git', 'cat-file', '-e', f'{head}:{path}'], cwd=ROOT, capture_output=True).returncode:
                raise ValueError(f'role screen producer is not committed: {path}')
    out.mkdir(parents=True, exist_ok=False)
    (out / 'configs').mkdir()
    (out / 'sources').mkdir()
    for world in WORLDS:
        episode = ROOT / 'episodes' / f'role_handoff_{world}_dev.toml'
        if toml.load(episode) != config(world):
            raise ValueError(f'{world} role config differs from the declared task')
        shutil.copyfile(episode, out / 'configs' / f'{world}.toml')
    for controller, path in POOLS.items():
        shutil.copyfile(path, out / 'sources' / f'{controller}.json')
    declaration = {'seeds': seeds, 'cells': cells, 'settings': SETTINGS, 'brief': BRIEF, 'rehearsal': args.rehearsal,
                   'source_commit': head, 'binary_sha256': reference.sha(binary),
                   'configs': {w: reference.sha(out / 'configs' / f'{w}.toml') for w in WORLDS},
                   'pools': {c: reference.sha(path) for c, path in POOLS.items()}, 'model_calls': 0}
    (out / 'declaration.json').write_text(json.dumps(declaration, indent=2) + '\n')
    rows, reason, error = [], None, None
    with (out / 'rows.jsonl').open('w') as stream, ThreadPoolExecutor(max_workers=args.workers) as executor:
        for seed in seeds:
            for future in as_completed([executor.submit(run, cell, out, binary) for cell in cells if cell['seed'] == seed]):
                row = future.result()
                rows.append(row)
                stream.write(json.dumps(row, sort_keys=True) + '\n')
                stream.flush()
                print(row['name'], row.get('outcome'), row.get('error', ''), flush=True)
            if any('error' in row for row in rows):
                error = 'one or more episodes failed instrument or replay checks'
                break
            try:
                matched(rows, seed)
            except ValueError as exc:
                error = str(exc)
                break
            if not args.rehearsal and (reason := impossible(rows)):
                break
    report = ({'status': 'incomplete', 'episodes': len(rows), 'reason': error} if error else
              {'status': 'gated_out_early', 'episodes': len(rows), 'reason': reason,
               'remaining_cells': len(cells) - len(rows), 'model_calls': 0,
              'model_confirmation_admitted': False} if reason else
              {'status': 'rehearsal', 'episodes': len(rows), 'model_calls': 0,
               'model_confirmation_admitted': False} if args.rehearsal else summarize(rows, seeds))
    (out / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2), flush=True)
    if error:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
