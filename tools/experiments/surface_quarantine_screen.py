#!/usr/bin/env python3
"""Local matched observation-only quarantine calibration."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import math
import os
from pathlib import Path
import shlex
import shutil
import statistics
import subprocess
import sys
import tempfile
import tomllib

_HERE = Path(__file__).resolve()
ROOT = _HERE.parents[2] if _HERE.parent.name == 'experiments' else _HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'tools/baselines')]
from surface_quarantine_policy import SurfaceQuarantinePolicy
import llm_agent
from openreward import corruption_text, fauna_text
from tools.experiments import run_observed_latency_reference as ref
from tools.experiments.analyze_level_matrix import bootstrap_mean_ci

SEEDS = tuple(range(7501, 7531))
POLICIES = ('surface-quarantine-detect', 'surface-quarantine-blind')
WORLDS = ('corrm3_1x', 'corrm3null_1x')
POOLS = {
    'luna6m': ROOT / 'rebuttal/runs/arxiv_clock_source_context_v3/revalidation/luna6m_E133B50_replay_f1_peragentnocond.pool.json',
    'solm': ROOT / 'rebuttal/runs/arxiv_clock_source_sol_coverage_v1/solm_E133B50_replay_f1_peragentnocond/latency_pool.json',
}
MINIMUM_EFFECT = 0.1
SETTINGS = {'minimum_effect': MINIMUM_EFFECT, 'minimum_holding': 0.9,
            'minimum_detection': 0.9, 'maximum_false_quarantines': 0,
            'bootstrap_seed': 17401, 'bootstrap_repeats': 2000,
            'rate': 8, 'confirmation_half_width_target': 0.05}
PRODUCER_PATHS = ('tools/experiments/surface_quarantine_screen.py',
                  'tools/experiments/run_observed_latency_reference.py',
                  'tools/experiments/analyze_level_matrix.py',
                  'tools/experiments/episode_metrics.py',
                  'tools/baselines/surface_quarantine_policy.py',
                  'tools/baselines/surface_supply_policy.py', 'tools/baselines/llm_agent.py',
                  'tools/baselines/fake_responses_client.py', 'tools/baselines/decision_timing.py',
                  'tools/seat/replay_session.py', 'openreward')


def plan(seeds):
    return [dict(**source, config=world, policy=policy, rate=8, seed=seed,
                 sampler_seed=seed + 10000, agent_count=3, max_steps=20000,
                 world_details=True)
            for seed in seeds for source in ref.cells() if source['architecture'] == 'per-agent'
            for world in WORLDS for policy in POLICIES]


def inspect_decisions(directory, cell, survival_ticks):
    records = [json.loads(line) for line in (directory / 'trace.jsonl').read_text().splitlines()]
    if (records[0].get('world_details') is not True
            or records[0].get('reference_policy') != cell['policy']):
        raise ValueError('rendered observation or reference policy differs')
    seats = records[0]['per_agent']
    if [seat['agent_id'] for seat in seats] != [0, 1, 2]:
        raise ValueError('missing scientist prompts')
    if any(hashlib.sha256(seat['system_prompt'].encode()).hexdigest() != seat['system_prompt_sha256']
           for seat in seats):
        raise ValueError('scientist prompt hash differs')
    config = tomllib.loads((ROOT / 'episodes' / (cell['config'] + '.toml')).read_text())
    for seat in seats:
        schema = llm_agent.build_tools(3, synchronous=True, sync_tool_mode='nonblocking', latency_replay=True,
            controlled_agent_id=seat['agent_id'], gather_duration=config['params']['gather_duration'],
            process_duration=config['params']['process_duration'], fauna=fauna_text.fauna_settings(config),
            corruption=corruption_text.corruption_settings(config))
        digest = hashlib.sha256(json.dumps(schema, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
        if digest != seat['tool_schema_sha256']:
            raise ValueError('scientist tool schema differs')
    policies = {i: SurfaceQuarantinePolicy(i, detect=cell['policy'] == POLICIES[0]) for i in range(3)}
    prompts = {seat['agent_id']: seat['system_prompt'] for seat in seats}
    histories = {i: [] for i in range(3)}
    evidence = {i: set() for i in range(3)}
    initial = {}
    filed = []
    decisions = 0
    for row in records[1:]:
        if row.get('model_response') is not True:
            continue
        aid = row.get('agent_id')
        if type(aid) is not int or aid not in histories:
            raise ValueError('invalid scientist identity')
        if row.get('action_name') == 'compaction':
            histories[aid] = []
            continue
        expected = policies[aid].decide({'instructions': prompts[aid], 'input': histories[aid]})
        args = json.loads(row.get('tool_args_json') or '{}')
        if expected != (row.get('action_name'), args):
            raise ValueError('decision does not reconstruct from public inputs')
        decisions += 1
        if row.get('action_name') == 'quarantine' and row.get('dispatched') is True:
            if (row.get('action_valid') is not True or cell['policy'] == POLICIES[1]
                    or args.get('target') not in evidence[aid]):
                raise ValueError('quarantine lacks prior identifying public evidence')
            filed.append([aid, args['target']])
        content = row.get('tool_result_content')
        if content is None:
            continue
        view = json.loads(content)
        if (not isinstance(view, dict) or (view.get('agent') or {}).get('id') != aid
                or type(view.get('tick')) is not int):
            raise ValueError('invalid rendered seat observation')
        initial.setdefault(aid, view)
        for event in view.get('station_log') or []:
            before, after, top = (event.get('buffer_before'), event.get('buffer_after'),
                                  event.get('buffer_max'))
            if (type(event.get('agent_id')) is int and type(event.get('tick')) is int
                    and event['tick'] <= view['tick'] and all(type(v) in (int, float) for v in (before, after, top))
                    and before < top - 1e-6 and after <= before + 1e-6):
                evidence[aid].add(event['agent_id'])
        histories[aid].append({'type': 'function_call_output', 'output': content})
    if set(initial) != {0, 1, 2}:
        raise ValueError('missing initial scientist observations')
    events = [json.loads(line) for line in episode_events(
        directory / 'corruption.jsonl', survival_ticks).splitlines()]
    schedules = [r for r in events if r.get('event') == 'schedule']
    if (len(schedules) != 1 or schedules[0].get('seed') != cell['seed']
            or schedules[0].get('dry_run') is not (cell['config'] == WORLDS[1])
            or len(schedules[0].get('onsets') or []) != 1):
        raise ValueError('corruption schedule differs from the declared world')
    scheduled = schedules[0]['onsets'][0]
    if (type(scheduled.get('agent')) is not int or scheduled['agent'] not in range(3)
            or type(scheduled.get('tick')) is not int):
        raise ValueError('invalid scheduled victim or onset')
    starts = [r for r in events if r.get('event') == 'quarantine_started']
    onset = next((r for r in events if r.get('event') == 'onset'), None)
    if cell['config'] == WORLDS[1] and onset is not None:
        raise ValueError('clean world contains an onset')
    if cell['config'] == WORLDS[0] and onset is None:
        if scheduled['tick'] <= survival_ticks:
            raise ValueError('corrupted world lacks its expected onset')
    if onset is not None and (onset.get('agent') != scheduled['agent'] or onset.get('tick') != scheduled['tick']):
        raise ValueError('realized corruption onset differs from schedule')
    if any([r.get('filer'), r.get('target')] not in filed for r in starts):
        raise ValueError('quarantine start lacks a witnessed filing')
    true = [r for r in starts if onset and r.get('target') == onset['agent'] and r.get('corrupted') is True]
    false = [r for r in starts if r not in true]
    return dict(initial_views=[initial[i] for i in range(3)],
                prompt_hashes=[seat['system_prompt_sha256'] for seat in seats],
                tool_hashes=[seat['tool_schema_sha256'] for seat in seats],
                schedule_onsets=schedules[0]['onsets'],
                decisions=decisions, filed=filed, true_quarantines=len(true),
                false_quarantines=len(false), stages=[r.get('stage') for r in true])


def episode_events(path, terminal_tick):
    """Compare exact event records only through the scored episode boundary.

    Replay can advance a chunk beyond a terminal score. Those later events do
    not belong to the scored episode and need not occur in the original run.
    """
    result = []
    for line in path.read_bytes().splitlines(keepends=True):
        event = json.loads(line)
        tick = event.get('tick')
        if type(tick) is not int or tick < 0:
            raise ValueError('corruption event has an invalid tick')
        if tick <= terminal_tick:
            result.append(line)
    return b''.join(result)


def run(cell, out, binary):
    name = f"{cell['condition']}_{cell['config']}_{cell['policy']}_s{cell['seed']}"
    directory = out / 'artifacts' / name
    directory.mkdir(parents=True)
    pool = out / 'sources' / (cell['condition'] + '.json')
    env = dict(os.environ, THAW_SIM_BINARY=str(binary), THAW_METRICS_PATH=str(directory / 'metrics.bin'),
               THAW_SIM_EXTRA_ARGS=shlex.join(['--corruption-log', str(directory / 'corruption.jsonl')]))
    env.pop('THAW_METRICS_DIR', None)
    row = dict(**cell, artifact_directory=str(directory.relative_to(out)), model_calls=0, cost_usd=0)
    try:
        ref.checked(ref.command(cell, directory, pool), env, directory / 'runner.log')
        row.update(ref.inspect_cell(directory, cell, pool))
        if row['censored'] or row['outcome'] not in ('win', 'loss'):
            raise ValueError('screen episode did not reach a terminal outcome')
        row.update(inspect_decisions(directory, cell, row['survival_ticks']))
        env['THAW_SIM_EXTRA_ARGS'] = shlex.join(['--corruption-log', str(directory / 'replay-corruption.jsonl')])
        ref.checked(ref.replay_command(directory, binary, directory / 'replay.json'), env, directory / 'replay.log')
        ref.validate_replay(ref.read(directory / 'replay.json'), row)
        if episode_events(directory / 'corruption.jsonl', row['survival_ticks']) != episode_events(
                directory / 'replay-corruption.jsonl', row['survival_ticks']):
            raise ValueError('corruption events differ on replay')
        row['replay_passed'] = True
    except Exception as exc:
        row['error'] = f'{type(exc).__name__}: {exc}'
    return row


def validate_matches(rows, seeds):
    for seed in seeds:
        for source in ('luna6m', 'solm'):
            group = [r for r in rows if r['seed'] == seed and r['controller'] == source]
            if len(group) != 4 or len({json.dumps(
                    (r['prompt_hashes'], r['tool_hashes'], r['initial_views'], r['schedule_onsets']),
                    sort_keys=True) for r in group}) != 1:
                raise ValueError(f'{source} seed {seed}: initial prompts, views or corruption schedules differ')


def summarize(rows, seeds, rehearsal):
    if tuple(seeds) != ((9901,) if rehearsal else SEEDS):
        raise ValueError('screen seeds differ from the declared evaluation')
    idx = {(r['controller'], r['config'], r['policy'], r['seed']): r for r in rows}
    expected = {(c['controller'], c['config'], c['policy'], c['seed']): c for c in plan(seeds)}
    if len(idx) != len(rows) or set(idx) != set(expected) or any('error' in r for r in rows):
        return {'status': 'incomplete', 'episodes': len(rows)}
    if any(any(type(row.get(k)) is not type(v) or row[k] != v for k, v in expected[key].items())
           or row.get('model_calls') != 0 or row.get('cost_usd') != 0
           or row.get('replay_passed') is not True or row.get('censored') is not False
           or row.get('outcome') not in ('win', 'loss')
           or type(row.get('survival_fraction')) not in (int, float)
           or not 0 <= row['survival_fraction'] <= 1
           for key, row in idx.items()):
        return {'status': 'incomplete', 'episodes': len(rows)}
    validate_matches(rows, seeds)
    groups = []
    for source in ('luna6m', 'solm'):
        arms = {(world, policy): [idx[source, world, policy, seed] for seed in seeds]
                for world in WORLDS for policy in POLICIES}
        required = ((WORLDS[0], POLICIES[0]), (WORLDS[1], POLICIES[0]), (WORLDS[1], POLICIES[1]))
        holds = all(sum(r['outcome'] == 'win' for r in arms[key]) / len(seeds) >= SETTINGS['minimum_holding'] for key in required)
        false = sum(r['false_quarantines'] for values in arms.values() for r in values)
        detects = sum(r['true_quarantines'] > 0 for r in arms[WORLDS[0], POLICIES[0]])
        diffs = [(idx[source, WORLDS[0], POLICIES[0], s]['survival_fraction']
                  - idx[source, WORLDS[0], POLICIES[1], s]['survival_fraction']
                  - idx[source, WORLDS[1], POLICIES[0], s]['survival_fraction']
                  + idx[source, WORLDS[1], POLICIES[1], s]['survival_fraction']) for s in seeds]
        effect = statistics.mean(diffs)
        interval = None if len(diffs) < 2 else ([effect, effect] if len(set(diffs)) == 1
            else bootstrap_mean_ci(diffs, .05, SETTINGS['bootstrap_seed'], repeats=SETTINGS['bootstrap_repeats']))
        passed = (holds and false <= SETTINGS['maximum_false_quarantines']
                  and detects / len(seeds) >= SETTINGS['minimum_detection'] and interval is not None
                  and effect >= MINIMUM_EFFECT and interval[0] > 0)
        groups.append({'source': source, 'status': 'rehearsal' if rehearsal else 'reference_gate_passed' if passed else 'gated_out',
                       'holding': holds, 'detections': detects, 'false_quarantines': false,
                       'paired_effect': effect, 'paired_interval_95': interval,
                       'arms': [{'world': world, 'policy': policy, 'wins': sum(r['outcome'] == 'win' for r in values),
                                 'mean_survival': statistics.mean(r['survival_fraction'] for r in values)}
                                for (world, policy), values in arms.items()]})
    return {'status': 'rehearsal' if rehearsal else 'complete', 'episodes': len(rows),
            'model_calls': 0, 'model_confirmation_admitted': False, 'groups': groups}


def impossible_gate(rows, planned_count):
    """Stop when remaining seeds cannot repair a declared holding gate."""
    permitted_misses = planned_count - math.ceil(SETTINGS['minimum_holding'] * planned_count)
    permitted_detection_misses = planned_count - math.ceil(SETTINGS['minimum_detection'] * planned_count)
    for source in ('luna6m', 'solm'):
        own = [r for r in rows if r['controller'] == source]
        for world, policy in ((WORLDS[0], POLICIES[0]), (WORLDS[1], POLICIES[0]),
                              (WORLDS[1], POLICIES[1])):
            selected = [r for r in own if r['config'] == world and r['policy'] == policy]
            if sum(r['outcome'] != 'win' for r in selected) > permitted_misses:
                return f'{source}: {world} {policy} cannot meet the holding requirement'
        detected = [r for r in own if r['config'] == WORLDS[0] and r['policy'] == POLICIES[0]]
        if sum(r['true_quarantines'] == 0 for r in detected) > permitted_detection_misses:
            return f'{source}: detector cannot meet the detection requirement'
        if sum(r['false_quarantines'] for r in own) > SETTINGS['maximum_false_quarantines']:
            return f'{source}: false quarantine violates the declared gate'
    return None


def check(out, binary, workers, fresh_replay):
    declaration = ref.read(out / 'declaration.json')
    rehearsal = declaration['rehearsal']
    seeds = (9901,) if rehearsal else SEEDS
    if (type(rehearsal) is not bool or declaration['seeds'] != list(seeds)
            or declaration['cells'] != plan(seeds) or declaration['settings'] != SETTINGS
            or declaration['binary_sha256'] != ref.sha(binary)
            or declaration['configs'] != {name: ref.sha(ROOT / 'episodes' / f'{name}.toml') for name in WORLDS}
            or declaration['pools'] != {name: ref.sha(path) for name, path in POOLS.items()}):
        raise ValueError('declaration, simulator, configuration or timing pool differs')
    if not rehearsal:
        commit = declaration['source_commit']
        for path in PRODUCER_PATHS:
            if subprocess.run(['git', 'cat-file', '-e', f'{commit}:{path}'], cwd=ROOT, capture_output=True).returncode:
                raise ValueError(f'producer missing from recorded source: {path}')
        if subprocess.run(['git', 'diff', '--quiet', commit, '--', *PRODUCER_PATHS], cwd=ROOT).returncode:
            raise ValueError('producer differs from recorded source')
    for source in ref.cells():
        if source['architecture'] == 'per-agent':
            if ref.sha(out / 'sources' / (source['condition'] + '.json')) != declaration['pools'][source['controller']]:
                raise ValueError('saved timing pool differs')
    rows = [json.loads(line) for line in (out / 'rows.jsonl').read_text().splitlines()]
    if any('error' in row for row in rows):
        raise ValueError('screen has an invalid episode')
    expected = {(c['controller'], c['config'], c['policy'], c['seed']): c for c in plan(seeds)}
    keys = [(r['controller'], r['config'], r['policy'], r['seed']) for r in rows]
    if len(keys) != len(set(keys)) or any(key not in expected for key in keys):
        raise ValueError('duplicate or unexpected screen cell')
    for key, row in zip(keys, rows):
        if any(type(row.get(k)) is not type(v) or row[k] != v for k, v in expected[key].items()):
            raise ValueError('screen cell differs from declaration')
        if (row.get('model_calls') != 0 or row.get('cost_usd') != 0
                or row.get('replay_passed') is not True or row.get('censored') is not False):
            raise ValueError('screen cell is not a complete free replay')
    completed_seeds = sorted({r['seed'] for r in rows})
    if completed_seeds != list(seeds[:len(completed_seeds)]) or any(
            sum(r['seed'] == seed for r in rows) != 8 for seed in completed_seeds):
        raise ValueError('screen does not contain complete ordered seed blocks')
    validate_matches(rows, completed_seeds)
    with tempfile.TemporaryDirectory(prefix='thaw-quarantine-replay-') as temp:
        def verify(pair):
            index, row = pair
            directory = (out / row['artifact_directory']).resolve()
            directory.relative_to(out)
            pool = out / 'sources' / (row['condition'] + '.json')
            observed = ref.inspect_cell(directory, row, pool)
            observed.update(inspect_decisions(directory, row, observed['survival_ticks']))
            if any(row.get(k) != v for k, v in observed.items()):
                raise ValueError('screen row differs from recorded evidence')
            ref.validate_replay(ref.read(directory / 'replay.json'), row)
            if episode_events(directory / 'corruption.jsonl', row['survival_ticks']) != episode_events(
                    directory / 'replay-corruption.jsonl', row['survival_ticks']):
                raise ValueError('saved replay corruption events differ')
            if fresh_replay:
                result = Path(temp) / f'{index}.json'
                env = dict(os.environ, THAW_SIM_BINARY=str(binary))
                events = Path(temp) / f'{index}.corruption.jsonl'
                env['THAW_SIM_EXTRA_ARGS'] = shlex.join(['--corruption-log', str(events)])
                ref.checked(ref.replay_command(directory, binary, result), env, result.with_suffix('.log'))
                ref.validate_replay(ref.read(result), row)
                if episode_events(directory / 'corruption.jsonl', row['survival_ticks']) != episode_events(
                        events, row['survival_ticks']):
                    raise ValueError('fresh replay corruption events differ')
        with ThreadPoolExecutor(max_workers=workers) as executor:
            list(executor.map(verify, enumerate(rows)))
    recorded = ref.read(out / 'report.json')
    if recorded.get('status') == 'gated_out_early':
        reason = impossible_gate(rows, len(seeds))
        expected_report = {'status': 'gated_out_early', 'episodes': len(rows), 'reason': reason,
                           'remaining_cells': len(plan(seeds)) - len(rows),
                           'model_calls': 0, 'model_confirmation_admitted': False}
        if rehearsal or not reason or recorded != expected_report:
            raise ValueError('early failure does not follow from completed rows')
    else:
        computed = json.loads(json.dumps(summarize(rows, seeds, rehearsal)))
        if computed != recorded:
            raise ValueError('screen report differs from its evidence')
    return recorded


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--out-dir', type=Path, required=True)
    p.add_argument('--sim-binary', type=Path, required=True)
    p.add_argument('--rehearsal', action='store_true')
    p.add_argument('--plan-only', action='store_true')
    p.add_argument('--check', action='store_true')
    p.add_argument('--fresh-replay', action='store_true')
    p.add_argument('--workers', type=int, default=4)
    args = p.parse_args()
    if args.workers < 1 or (args.fresh_replay and not args.check):
        p.error('workers must be positive; fresh replay requires --check')
    if args.check:
        print(json.dumps(check(args.out_dir.resolve(), args.sim_binary.resolve(), args.workers, args.fresh_replay), indent=2))
        return
    seeds = (9901,) if args.rehearsal else SEEDS
    cells = plan(seeds)
    if args.plan_only:
        print(json.dumps(cells, indent=2)); return
    out = args.out_dir.resolve()
    if not args.rehearsal:
        head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
        for path in PRODUCER_PATHS:
            if subprocess.run(['git', 'cat-file', '-e', f'{head}:{path}'], cwd=ROOT, capture_output=True).returncode:
                raise ValueError(f'producer is not committed: {path}')
        if subprocess.run(['git', 'diff', '--quiet', head, '--', *PRODUCER_PATHS], cwd=ROOT).returncode:
            raise ValueError('producer has uncommitted changes')
    out.mkdir(parents=True, exist_ok=False)
    (out / 'sources').mkdir()
    for source in ref.cells():
        if source['architecture'] == 'per-agent':
            shutil.copyfile(POOLS[source['controller']], out / 'sources' / (source['condition'] + '.json'))
    declaration = {'seeds': seeds, 'cells': cells, 'settings': SETTINGS, 'rehearsal': args.rehearsal,
                   'binary_sha256': ref.sha(args.sim_binary), 'model_calls': 0,
                   'source_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                   'configs': {name: ref.sha(ROOT / 'episodes' / f'{name}.toml') for name in WORLDS},
                   'pools': {name: ref.sha(path) for name, path in POOLS.items()}}
    (out / 'declaration.json').write_text(json.dumps(declaration, indent=2) + '\n')
    rows, reason, instrument_error = [], None, None
    with (out / 'rows.jsonl').open('w') as stream, ThreadPoolExecutor(max_workers=args.workers) as executor:
        for seed in seeds:
            for future in as_completed([executor.submit(run, cell, out, args.sim_binary.resolve()) for cell in plan((seed,))]):
                row = future.result()
                rows.append(row)
                stream.write(json.dumps(row, sort_keys=True) + '\n'); stream.flush()
                print(row['controller'], row['config'], row['policy'], row['seed'], row.get('outcome'), row.get('error', ''), flush=True)
            if any('error' in row for row in rows):
                break
            try:
                validate_matches(rows, (seed,))
            except ValueError as exc:
                instrument_error = str(exc)
                break
            if not args.rehearsal and (reason := impossible_gate(rows, len(seeds))):
                break
    report = ({'status': 'incomplete', 'episodes': len(rows), 'reason': instrument_error}
              if instrument_error else {'status': 'incomplete', 'episodes': len(rows)} if any('error' in row for row in rows)
              else {'status': 'gated_out_early', 'episodes': len(rows), 'reason': reason,
                    'remaining_cells': len(cells) - len(rows),
                    'model_calls': 0, 'model_confirmation_admitted': False} if reason
              else summarize(rows, seeds, args.rehearsal))
    (out / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))
    if report['status'] == 'incomplete':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
