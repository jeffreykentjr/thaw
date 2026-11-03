#!/usr/bin/env python3
"""Free matched reference screen for observed, distinct-scientist repels."""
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
import tomllib

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / 'tools/baselines')]
from tools.baselines.repel_coordination_policy import RepelCoordinationPolicy
import llm_agent
from openreward.fauna_text import fauna_settings
from tools.experiments import run_observation_holding as holding
from tools.experiments import run_observed_latency_reference as reference
from tools.experiments.storage_handoff_screen import audit_startup_retry
from tools.experiments.analyze_level_matrix import bootstrap_mean_ci

SEEDS = tuple(range(6301, 6331))
POLICIES = ('repel-coordinated', 'repel-solo')
THRESHOLDS = (1, 3)
SETTINGS = dict(rate=8, minimum_effect=.5, minimum_holding=.9,
                bootstrap_seed=16301, bootstrap_repeats=2000,
                model_confirmation_admitted=False)


def planned_cells(rehearsal=False):
    seeds = (9021,) if rehearsal else SEEDS
    return [dict(**source, config=f'repel_coordination_{threshold}_dev',
                 policy=policy, threshold=threshold, rate=8, seed=seed,
                 sampler_seed=seed + 7000, max_steps=40 if rehearsal else 1000,
                 scenario=True, agent_count=3)
            for source in reference.cells() if source['architecture'] == 'per-agent'
            for policy in POLICIES for threshold in THRESHOLDS for seed in seeds]


def observe_actions(records, cell):
    seats = records[0].get('per_agent')
    if not isinstance(seats, list) or [s.get('agent_id') for s in seats] != [0, 1, 2]:
        raise ValueError('missing separate scientist prompts')
    digest = lambda value: hashlib.sha256(value.encode()).hexdigest()
    for aid, seat in enumerate(seats):
        prompt = seat.get('system_prompt')
        if (not isinstance(prompt, str) or seat.get('system_prompt_sha256') != digest(prompt)
                or not prompt.startswith(f'ARCHITECTURE: per-agent. You control scientist {aid} only.')
                or seat.get('scripted_seat') is not None or 'human_seat' in seat):
            raise ValueError('scientist prompt or control differs')
    policies = {i: RepelCoordinationPolicy(i, coordinated=cell['policy'] == POLICIES[0]) for i in range(3)}
    histories, initial, submitted, billed = {i: [] for i in range(3)}, {}, [], set()
    for index, row in enumerate(records[1:], start=1):
        previous, final = records[index - 1], records[-1]
        clipped = (row.get('action_result') == 'response_after_terminal' and row.get('model_response') is True
            and row.get('clock_billed') is False and row.get('clock_input') is None
            and row.get('latency_advanced_ticks') == 0 and previous.get('action_name') == 'compaction'
            and previous.get('agent_id') == row.get('agent_id')
            and (previous.get('clock_input') or {}).get('terminal_clipped') is True
            and previous.get('tick_after') == row.get('tick_before') == row.get('tick_after')
            and final.get('action_name') == 'terminal_state' and final.get('tick_after') == row.get('tick_after'))
        if not clipped and ((row.get('clock_billed') is True) != (row.get('model_response') is True)):
            raise ValueError('model response and billed window differ')
        if row.get('clock_billed') is True:
            billed.add(row.get('agent_id'))
        if row.get('model_response') is not True:
            if row.get('dispatched') is True or row.get('tool_result_content') is not None:
                raise ValueError('non-model row hides a command or view')
            continue
        aid = row.get('agent_id')
        if type(aid) is not int or aid not in histories:
            raise ValueError('unexpected scientist')
        if row.get('action_name') == 'compaction':
            if row.get('action_result') != 'compaction' or row.get('summary_failed') is not False:
                raise ValueError('invalid compaction')
            histories[aid] = []
            continue
        args = json.loads(row.get('tool_args_json') or '{}')
        expected = policies[aid].decide(dict(input=histories[aid]))
        if expected != (row.get('action_name'), args):
            raise ValueError('decision differs from public observation')
        if row.get('action_result') in ('decision_not_landed', 'response_after_terminal'):
            if row.get('dispatched') is not False or row.get('tool_result_content') is not None:
                raise ValueError('undelivered action contains a result')
            continue
        content = row.get('tool_result_content')
        view = json.loads(content)
        if (not isinstance(view, dict) or (view.get('agent') or {}).get('id') != aid
                or type(view.get('tick')) is not int or view['tick'] > row.get('tick_after', -1)):
            raise ValueError('invalid acting-seat observation')
        initial.setdefault(aid, view)
        if row.get('action_name') == 'repel':
            if row.get('dispatched') is not True:
                raise ValueError('repel submission was not dispatched')
            if row.get('action_valid') is True:
                submitted.append((aid, row['tick_before'], args['zone']))
            elif row.get('action_valid') is not False or row.get('action_result') != 'failed_precondition':
                raise ValueError('repel action validity differs')
        histories[aid].append(dict(type='function_call_output', output=content))
    if set(initial) != {0, 1, 2} or billed != {0, 1, 2}:
        raise ValueError('missing initial view or billed scientist')
    return [initial[i] for i in range(3)], submitted


def inspect(directory, cell, pool):
    records = [json.loads(line) for line in (directory / 'trace.jsonl').read_text().splitlines()]
    header = records[0]
    config_path = ROOT / 'episodes' / (cell['config'] + '.toml')
    config = tomllib.loads(config_path.read_text())
    digest = lambda value: hashlib.sha256(value.encode()).hexdigest()
    for aid, seat in enumerate(header.get('per_agent', [])):
        schema = llm_agent.build_tools(3, synchronous=True, sync_tool_mode='nonblocking', latency_replay=True,
            controlled_agent_id=aid, gather_duration=config['params']['gather_duration'],
            process_duration=config['params']['process_duration'], fauna=fauna_settings(config))
        if seat.get('tool_schema_sha256') != digest(json.dumps(schema, sort_keys=True, separators=(',', ':'))):
            raise ValueError('scientist tool schema differs')
    if (header.get('config_sha256') != reference.sha(config_path)
            or header.get('reasoning_effort') != 'medium' or header.get('tick_rate') != 2
            or header.get('system_prompt_sha256') != header['per_agent'][0].get('system_prompt_sha256')
            or header.get('tool_schema_sha256') != header['per_agent'][0].get('tool_schema_sha256')):
        raise ValueError('repel interface differs')
    observed = holding.inspect(directory, cell, pool, decision_validator=observe_actions)
    initial, submitted = observe_actions(records, cell)
    events = [json.loads(line) for line in (directory / 'fauna.jsonl').read_text().splitlines()]
    repels = [event for event in events if event.get('event') == 'leviathan_repelled']
    completions = [event for event in events if event.get('event') == 'repel_complete' and event.get('counted') is True]
    if cell['policy'] == POLICIES[1] and any(event['agent'] != 0 for event in completions):
        raise ValueError('solo reference has another contributor')
    if observed['outcome'] == 'win':
        if len(repels) != 1:
            raise ValueError('win lacks exactly one logged repel')
        event = repels[0]
        contributors = event.get('contributors')
        if (not isinstance(contributors, list) or len(contributors) != cell['threshold']
                or any(type(aid) is not int or aid not in (0, 1, 2) for aid in contributors)
                or len(set(contributors)) != cell['threshold']):
            raise ValueError('repel lacks distinct contributors')
        for aid in contributors:
            matches = [done for done in completions if done.get('agent') == aid
                       and done.get('fauna_id') == event.get('fauna_id')
                       and 0 <= event['tick'] - done['tick'] < 240]
            if not any(any(agent == aid and zone == done['zone'] and 30 <= done['tick'] - start <= 32
                           for agent, start, zone in submitted) for done in matches):
                raise ValueError('repel contributor lacks an offered completed action')
    elif repels:
        raise ValueError('unsuccessful mission has a repelled event')
    return dict(**observed, initial_views=initial,
                prompt_hashes=[seat['system_prompt_sha256'] for seat in records[0]['per_agent']],
                repel_contributors=repels[0]['contributors'] if repels else [])


def run_cell(cell, out, binary):
    name = f"{cell['condition']}_{cell['policy']}_t{cell['threshold']}_s{cell['seed']}"
    directory = out / 'artifacts' / name
    directory.mkdir(parents=True, exist_ok=False)
    pool = out / 'sources' / (cell['condition'] + '.json')
    env = dict(os.environ, THAW_SIM_BINARY=str(binary), THAW_METRICS_PATH=str(directory / 'metrics.bin'),
               THAW_SIM_EXTRA_ARGS=f'--fauna-log {directory / "fauna.jsonl"}')
    env.pop('THAW_METRICS_DIR', None)
    row = dict(**cell, artifact_directory=str(directory.relative_to(out)), model_calls=0, cost_usd=0,
               tokens_are_synthetic=True)
    try:
        reference.checked(reference.command(cell, directory, pool), env, directory / 'runner.log')
        row.update(**inspect(directory, cell, pool))
        env.pop('THAW_SIM_EXTRA_ARGS')
        replay = directory / 'replay.json'
        reference.checked(reference.replay_command(directory, binary, replay), env, directory / 'replay.log')
        reference.validate_replay(reference.read(replay), row)
        row['replay_passed'] = True
    except Exception as exc:
        row['error'] = f'{type(exc).__name__}: {exc}'
    return row


def summarize(rows, rehearsal=False):
    key = lambda row: (row['condition'], row['policy'], row['threshold'], row['seed'])
    expected = {key(cell): cell for cell in planned_cells(rehearsal)}
    indexed = {key(row): row for row in rows}
    if len(indexed) != len(rows) or set(indexed) != set(expected):
        raise ValueError('missing, duplicate or unexpected cells')
    for k, row in indexed.items():
        if any(type(row.get(field)) is not type(value) or row[field] != value for field, value in expected[k].items()):
            raise ValueError('cell metadata differs')
        if row.get('model_calls') != 0 or row.get('cost_usd') != 0 or row.get('tokens_are_synthetic') is not True:
            raise ValueError('synthetic accounting differs')
    if any('error' in row for row in rows):
        return dict(status='incomplete', episodes=len(rows), model_confirmation_admitted=False)
    groups = []
    for source in reference.cells():
        if source['architecture'] != 'per-agent':
            continue
        condition = source['condition']
        seeds = (9021,) if rehearsal else SEEDS
        for seed in seeds:
            for threshold in THRESHOLDS:
                a, b = (indexed[condition, policy, threshold, seed] for policy in POLICIES)
                if a['initial_views'] != b['initial_views'] or a['prompt_hashes'] != b['prompt_hashes']:
                    raise ValueError('matched first observations or prompts differ')
        arms = {(policy, threshold): [indexed[condition, policy, threshold, seed] for seed in seeds]
                for policy in POLICIES for threshold in THRESHOLDS}
        complete = all(not row['censored'] and row.get('replay_passed') is True for arm in arms.values() for row in arm)
        holds = all(sum(row['outcome'] == 'win' for row in arms[key_]) / len(seeds) >= SETTINGS['minimum_holding']
                    for key_ in ((POLICIES[0], 3), (POLICIES[0], 1), (POLICIES[1], 1)))
        win = lambda policy, threshold, seed: int(indexed[condition, policy, threshold, seed]['outcome'] == 'win')
        diffs = [win(POLICIES[0], 3, seed) - win(POLICIES[1], 3, seed)
                 - win(POLICIES[0], 1, seed) + win(POLICIES[1], 1, seed) for seed in seeds]
        effect = statistics.mean(diffs)
        interval = None
        if complete and len(diffs) >= 2:
            interval = ([effect, effect] if all(x == diffs[0] for x in diffs)
                        else bootstrap_mean_ci(diffs, .05, SETTINGS['bootstrap_seed'], repeats=SETTINGS['bootstrap_repeats']))
            if interval is None:
                raise ValueError('missing bootstrap interval')
        passed = complete and holds and interval is not None and effect >= SETTINGS['minimum_effect'] and interval[0] > 0
        groups.append(dict(condition=condition, status='rehearsal_only' if rehearsal else 'reference_gate_passed' if passed else 'gated_out',
            complete_uncensored=complete, required_holding=holds, paired_mean=effect, paired_interval_95=interval,
            arms=[dict(policy=policy, threshold=threshold, n=len(arm), wins=sum(r['outcome'] == 'win' for r in arm))
                  for (policy, threshold), arm in arms.items()]))
    return dict(status='rehearsal_complete' if rehearsal else 'reference_screen_complete', episodes=len(rows),
                model_calls=0, cost_usd=0, model_confirmation_admitted=False, groups=groups)


def check(out, binary, source_binary, batches, workers):
    declaration = reference.read(out / 'declaration.json')
    rehearsal = declaration['rehearsal']
    cells = planned_cells(rehearsal)
    holding.validate_source_commit(declaration['runner_commit'])
    changed = subprocess.run(['git', 'diff', '--quiet', declaration['runner_commit'], '--',
        'tools/experiments/repel_coordination_screen.py', 'tools/experiments/run_observed_latency_reference.py',
        'tools/experiments/run_observation_holding.py', 'tools/experiments/analyze_level_matrix.py',
        'tools/experiments/storage_handoff_screen.py'], cwd=ROOT)
    configs = {cell['config']: reference.sha(ROOT / 'episodes' / (cell['config'] + '.toml')) for cell in cells}
    if (changed.returncode != 0 or type(rehearsal) is not bool or declaration['cells'] != cells
            or declaration['settings'] != SETTINGS or declaration['configs'] != configs
            or declaration['binary_sha256'] != reference.sha(binary)
            or declaration['source_binary_sha256'] != reference.sha(source_binary)):
        raise ValueError('frozen repel declaration or source differs')
    def sources():
        with tempfile.TemporaryDirectory(prefix='thaw-repel-sources-') as temp:
            return reference.prepare_sources(batches, Path(temp), source_binary)
    if not reference.source_identities_match(audit_startup_retry(sources), declaration['source_pools']):
        raise ValueError('repel timing source identity differs')
    for condition, identity in declaration['source_pools'].items():
        if reference.sha(out / 'sources' / (condition + '.json')) != identity['pool_sha256']:
            raise ValueError('repel frozen timing pool differs')
    rows = [json.loads(line) for line in (out / 'rows.jsonl').read_text().splitlines()]
    report = summarize(rows, rehearsal)
    if report['status'] == 'incomplete' or report != reference.read(out / 'report.json'):
        raise ValueError('repel report incomplete or differs')
    expected = {(c['condition'], c['policy'], c['threshold'], c['seed']): c for c in cells}
    with tempfile.TemporaryDirectory(prefix='thaw-repel-replay-') as temp:
        def verify(pair):
            index, row = pair
            cell = expected[row['condition'], row['policy'], row['threshold'], row['seed']]
            directory = (out / row['artifact_directory']).resolve()
            directory.relative_to(out)
            pool = out / 'sources' / (cell['condition'] + '.json')
            observed = inspect(directory, cell, pool)
            if any(row.get(key) != value for key, value in observed.items()):
                raise ValueError('repel row differs from raw evidence')
            saved = reference.read(directory / 'replay.json')
            reference.validate_replay(saved, observed)
            output = Path(temp) / f'{index}.json'
            env = dict(os.environ, THAW_SIM_BINARY=str(binary))
            env.pop('THAW_SIM_EXTRA_ARGS', None)
            audit_startup_retry(lambda: reference.checked(reference.replay_command(directory, binary, output), env,
                                                            output.with_suffix('.log')))
            fresh = reference.read(output)
            reference.validate_replay(fresh, observed)
            if any(saved.get(key) != fresh.get(key) for key in reference.REPLAY_FIELDS):
                raise ValueError('fresh repel replay differs')
        with ThreadPoolExecutor(max_workers=workers) as executor:
            list(executor.map(verify, enumerate(rows)))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-batch', type=Path, action='append', required=True)
    parser.add_argument('--out-dir', type=Path, required=True)
    parser.add_argument('--sim-binary', type=Path, required=True)
    parser.add_argument('--source-sim-binary', type=Path, required=True)
    parser.add_argument('--rehearsal', action='store_true')
    parser.add_argument('--plan-only', action='store_true')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--workers', type=int, default=2)
    args = parser.parse_args()
    if args.workers < 1:
        parser.error('workers must be positive')
    cells = planned_cells(args.rehearsal)
    if args.plan_only:
        print(json.dumps(cells, indent=2)); return
    out, binary, source_binary = args.out_dir.resolve(), args.sim_binary.resolve(), args.source_sim_binary.resolve()
    if args.check:
        print(json.dumps(check(out, binary, source_binary, [p.resolve() for p in args.source_batch], args.workers), indent=2))
        return
    if out.exists():
        raise FileExistsError(out)
    with tempfile.TemporaryDirectory(prefix='thaw-repel-sources-') as temp:
        identities = reference.prepare_sources([p.resolve() for p in args.source_batch], Path(temp), source_binary)
        out.mkdir(parents=True, exist_ok=False)
        shutil.copytree(Path(temp) / 'sources', out / 'sources')
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    holding.validate_source_commit(commit)
    declaration = dict(rehearsal=args.rehearsal, cells=cells, settings=SETTINGS, source_pools=identities,
        binary_sha256=reference.sha(binary), source_binary_sha256=reference.sha(source_binary), runner_commit=commit,
        configs={cell['config']: reference.sha(ROOT / 'episodes' / (cell['config'] + '.toml')) for cell in cells})
    (out / 'declaration.json').write_text(json.dumps(declaration, indent=2) + '\n')
    rows = []
    with (out / 'rows.jsonl').open('x') as stream, ThreadPoolExecutor(max_workers=args.workers) as executor:
        for future in as_completed([executor.submit(run_cell, cell, out, binary) for cell in cells]):
            row = future.result(); rows.append(row)
            stream.write(json.dumps(row, sort_keys=True) + '\n'); stream.flush()
            print(row['condition'], row['policy'], row['threshold'], row['seed'], row.get('outcome'), row.get('error', ''), flush=True)
    (out / 'report.json').write_text(json.dumps(summarize(rows, args.rehearsal), indent=2) + '\n')
    if any('error' in row for row in rows):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
