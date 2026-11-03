#!/usr/bin/env python3
"""Matched visible-damage and repair reference screen."""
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
import llm_agent
from quake_repair_policy import QuakeRepairPolicy
from tools.experiments import run_observation_holding as holding
from tools.experiments import run_observed_latency_reference as reference
from tools.experiments.analyze_level_matrix import bootstrap_mean_ci
from tools.experiments.storage_handoff_screen import audit_startup_retry

SEEDS = tuple(range(6401, 6431))
POLICIES = ('quake-repair-aware', 'quake-repair-ignore')
WORLDS = ('off', 'on')
SETTINGS = dict(rate=8, minimum_effect=.5, minimum_holding=.9,
                bootstrap_seed=16401, bootstrap_repeats=2000, model_confirmation_admitted=False)
PRODUCER_PATHS = ('tools/experiments/quake_repair_screen.py',
                  'tools/baselines/quake_repair_policy.py',
                  'tools/baselines/llm_agent.py',
                  'tools/experiments/run_observed_latency_reference.py',
                  'tools/experiments/run_observation_holding.py',
                  'tools/experiments/analyze_level_matrix.py',
                  'tools/experiments/storage_handoff_screen.py')


def validate_producer(commit):
    holding.validate_source_commit(commit)
    for path in PRODUCER_PATHS:
        exists = subprocess.run(['git', 'cat-file', '-e', f'{commit}:{path}'], cwd=ROOT, capture_output=True)
        if exists.returncode:
            raise ValueError(f'repair producer is absent from the declared commit: {path}')
    changed = subprocess.run(['git', 'diff', '--quiet', commit, '--', *PRODUCER_PATHS], cwd=ROOT)
    if changed.returncode:
        raise ValueError('repair producer differs from the declared commit')


def planned_cells(rehearsal=False):
    seeds = (9024,) if rehearsal else SEEDS
    return [dict(**source, config=f'quake_repair_screen_{world}_dev', policy=policy,
                 world=world, rate=8, seed=seed, sampler_seed=seed + 7000,
                 max_steps=40 if rehearsal else 1000, scenario=True, world_details=True)
            for source in reference.cells() if source['architecture'] == 'per-agent'
            for policy in POLICIES for world in WORLDS for seed in seeds]


def command(cell, directory, pool):
    return reference.command(cell, directory, pool) + ['--infrastructure-tools']


def verify_decisions(records, cell):
    header = records[0]
    seats = header.get('per_agent')
    if not isinstance(seats, list) or [s.get('agent_id') for s in seats] != [0, 1]:
        raise ValueError('missing separate scientist prompts')
    config_path = ROOT / 'episodes' / (cell['config'] + '.toml')
    config = tomllib.loads(config_path.read_text())
    digest = lambda value: hashlib.sha256(value.encode()).hexdigest()
    if (header.get('config_sha256') != reference.sha(config_path)
            or header.get('infrastructure_tools') is not True or header.get('world_details') is not True
            or header.get('reasoning_effort') != 'medium' or header.get('tick_rate') != 2):
        raise ValueError('repair interface differs')
    for aid, seat in enumerate(seats):
        prompt = seat.get('system_prompt')
        schema = llm_agent.build_tools(2, synchronous=True, sync_tool_mode='nonblocking', latency_replay=True,
            controlled_agent_id=aid, gather_duration=config['params']['gather_duration'],
            process_duration=config['params']['process_duration'], infrastructure=True)
        if (not isinstance(prompt, str) or seat.get('system_prompt_sha256') != digest(prompt)
                or not prompt.startswith(f'ARCHITECTURE: per-agent. You control scientist {aid} only.')
                or seat.get('tool_schema_sha256') != digest(json.dumps(schema, sort_keys=True, separators=(',', ':')))
                or seat.get('scripted_seat') is not None or 'human_seat' in seat):
            raise ValueError('repair scientist prompt or tool schema differs')
    if (header.get('system_prompt_sha256') != seats[0]['system_prompt_sha256']
            or header.get('tool_schema_sha256') != seats[0]['tool_schema_sha256']):
        raise ValueError('repair primary interface differs')
    policies = {i: QuakeRepairPolicy(i, repair=cell['policy'] == POLICIES[0]) for i in (0, 1)}
    histories, initial, latest, billed = {i: [] for i in (0, 1)}, {}, {}, set()
    build_started = None
    built = False
    saw_damage = False
    repair_started = None
    repair_completed = False
    repair_calls = 0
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
            raise ValueError('repair response and billed window differ')
        if row.get('clock_billed') is True:
            billed.add(row.get('agent_id'))
        if row.get('model_response') is not True:
            if row.get('dispatched') is True or row.get('tool_result_content') is not None:
                raise ValueError('non-model row hides an action or view')
            continue
        aid = row.get('agent_id')
        if type(aid) is not int or aid not in histories:
            raise ValueError('unexpected repair scientist')
        if row.get('action_name') == 'compaction':
            if row.get('action_result') != 'compaction' or row.get('summary_failed') is not False:
                raise ValueError('invalid repair compaction')
            histories[aid] = []
            continue
        args = json.loads(row.get('tool_args_json') or '{}')
        if policies[aid].decide(dict(input=histories[aid])) != (row.get('action_name'), args):
            raise ValueError('repair decision differs from public observation')
        if row.get('action_result') in ('decision_not_landed', 'response_after_terminal'):
            if row.get('dispatched') is not False or row.get('tool_result_content') is not None:
                raise ValueError('undelivered repair response contains a result')
            continue
        if row.get('action_valid') is not llm_agent.semantic_action_valid(row.get('action_result')):
            raise ValueError('repair action validity differs')
        previous_view = latest.get(aid)
        name = row.get('action_name')
        if row.get('dispatched') is True and row.get('action_valid') is True and name == 'build':
            if aid != 0 or not previous_view:
                raise ValueError('build lacks its prior public view')
            build_started = row['tick_before']
        if row.get('dispatched') is True and name == 'repair':
            repair_calls += 1
            if row.get('action_valid') is True:
                offers = (previous_view or {}).get('available_actions', {}).get('can_repair') or []
                health = (previous_view or {}).get('scenario_structure_health_progress') or []
                visible = (previous_view or {}).get('visible_structures') or []
                if (aid != 0 or not any(x.get('structure_id') == args.get('target') for x in offers)
                        or not any(x.get('structure_id') == args.get('target')
                                   and x.get('structure_type') == 'CommRelay'
                                   and x.get('health_fraction', 1) < .8 for x in visible)
                        or not any(x.get('present') and x.get('health_fraction', 1) < x.get('required_fraction', 0)
                                   for x in health)):
                    raise ValueError('repair lacks a visible damaged target and offer')
                repair_started = (row['tick_before'], args['target'])
        content = row.get('tool_result_content')
        view = json.loads(content)
        if (not isinstance(view, dict) or (view.get('agent') or {}).get('id') != aid
                or type(view.get('tick')) is not int or type(row.get('tick_before')) is not int
                or not row['tick_before'] <= view['tick'] <= row.get('tick_after', -1)
                or (aid in latest and view['tick'] < latest[aid]['tick'])):
            raise ValueError('invalid repair observation')
        initial.setdefault(aid, view)
        if aid == 0:
            goals = view.get('scenario_structure_progress') or []
            health = view.get('scenario_structure_health_progress') or []
            if (build_started is not None and view['tick'] >= build_started + config['params']['build_duration_comm_relay']
                    and any(x.get('built') for x in goals)):
                built = True
            if any(x.get('present') and x.get('health_fraction', 1) < x.get('required_fraction', 0) for x in health):
                saw_damage = True
            if (repair_started is not None and view['tick'] >= repair_started[0] + config['params']['repair_duration']
                    and any(x.get('structure_id') == repair_started[1] and x.get('health_fraction', 0) >= .8
                            for x in view.get('visible_structures', []))
                    and any(x.get('present') and x.get('health_fraction', 0) >= x.get('required_fraction', 1) for x in health)):
                repair_completed = True
        latest[aid] = view
        histories[aid].append(dict(type='function_call_output', output=content))
    if set(initial) != {0, 1} or billed != {0, 1}:
        raise ValueError('missing initial view or billed scientist')
    return dict(initial_views=[initial[i] for i in (0, 1)],
                prompt_hashes=[s['system_prompt_sha256'] for s in seats], built=built,
                saw_damage=saw_damage, repair_completed=repair_completed, repair_calls=repair_calls)


def inspect(directory, cell, pool):
    records = [json.loads(line) for line in (directory / 'trace.jsonl').read_text().splitlines()]
    observed = holding.inspect(directory, cell, pool, decision_validator=verify_decisions)
    return dict(**observed, **verify_decisions(records, cell))


def run_cell(cell, out, binary):
    name = f"{cell['condition']}_{cell['policy']}_{cell['world']}_s{cell['seed']}"
    directory = out / 'artifacts' / name
    directory.mkdir(parents=True, exist_ok=False)
    pool = out / 'sources' / (cell['condition'] + '.json')
    env = dict(os.environ, THAW_SIM_BINARY=str(binary), THAW_METRICS_PATH=str(directory / 'metrics.bin'))
    for field in ('THAW_SIM_EXTRA_ARGS', 'THAW_METRICS_DIR'):
        env.pop(field, None)
    row = dict(**cell, command=command(cell, directory, pool), artifact_directory=str(directory.relative_to(out)),
               model_calls=0, cost_usd=0, tokens_are_synthetic=True)
    try:
        reference.checked(row['command'], env, directory / 'runner.log')
        row.update(**inspect(directory, cell, pool))
        replay = directory / 'replay.json'
        reference.checked(reference.replay_command(directory, binary, replay), env, directory / 'replay.log')
        reference.validate_replay(reference.read(replay), row)
        row['replay_passed'] = True
    except Exception as exc:
        row['error'] = f'{type(exc).__name__}: {exc}'
    return row


def summarize(rows, rehearsal=False):
    key = lambda row: (row['condition'], row['policy'], row['world'], row['seed'])
    expected = {key(cell): cell for cell in planned_cells(rehearsal)}
    indexed = {key(row): row for row in rows}
    if len(indexed) != len(rows) or set(indexed) != set(expected):
        raise ValueError('missing, duplicate or unexpected repair cells')
    for k, row in indexed.items():
        if any(type(row.get(field)) is not type(value) or row[field] != value for field, value in expected[k].items()):
            raise ValueError('repair cell metadata differs')
        if row.get('model_calls') != 0 or row.get('cost_usd') != 0 or row.get('tokens_are_synthetic') is not True:
            raise ValueError('repair synthetic accounting differs')
    if any('error' in row for row in rows):
        return dict(status='incomplete', episodes=len(rows), model_confirmation_admitted=False)
    groups = []
    for source in reference.cells():
        if source['architecture'] != 'per-agent':
            continue
        condition = source['condition']
        seeds = (9024,) if rehearsal else SEEDS
        for seed in seeds:
            matched = [indexed[condition, policy, world, seed] for policy in POLICIES for world in WORLDS]
            if any(row['initial_views'] != matched[0]['initial_views'] or row['prompt_hashes'] != matched[0]['prompt_hashes'] for row in matched[1:]):
                raise ValueError('matched repair first views or prompts differ')
        arms = {(policy, world): [indexed[condition, policy, world, seed] for seed in seeds]
                for policy in POLICIES for world in WORLDS}
        complete = all(not row['censored'] and row.get('replay_passed') is True for arm in arms.values() for row in arm)
        holds = all(sum(row['outcome'] == 'win' for row in arms[key_]) / len(seeds) >= SETTINGS['minimum_holding']
                    for key_ in ((POLICIES[0], 'on'), (POLICIES[0], 'off'), (POLICIES[1], 'off')))
        witnessed = (all(row['built'] for arm in arms.values() for row in arm)
                     and all(row['saw_damage'] and row['repair_completed'] for row in arms[POLICIES[0], 'on'])
                     and all(row['saw_damage'] and row['repair_calls'] == 0 for row in arms[POLICIES[1], 'on'])
                     and all(not row['saw_damage'] and row['repair_calls'] == 0
                             for policy in POLICIES for row in arms[policy, 'off']))
        win = lambda policy, world, seed: int(indexed[condition, policy, world, seed]['outcome'] == 'win')
        diffs = [win(POLICIES[0], 'on', seed) - win(POLICIES[1], 'on', seed)
                 - win(POLICIES[0], 'off', seed) + win(POLICIES[1], 'off', seed) for seed in seeds]
        effect = statistics.mean(diffs)
        interval = None
        if complete and len(diffs) >= 2:
            interval = ([effect, effect] if all(x == diffs[0] for x in diffs)
                        else bootstrap_mean_ci(diffs, .05, SETTINGS['bootstrap_seed'], repeats=SETTINGS['bootstrap_repeats']))
            if interval is None:
                raise ValueError('missing repair bootstrap interval')
        passed = complete and holds and witnessed and interval is not None and effect >= SETTINGS['minimum_effect'] and interval[0] > 0
        groups.append(dict(condition=condition, status='rehearsal_only' if rehearsal else 'reference_gate_passed' if passed else 'gated_out',
            complete_uncensored=complete, required_holding=holds, witnessed=witnessed, paired_mean=effect,
            paired_interval_95=interval, arms=[dict(policy=policy, world=world, n=len(arm),
                wins=sum(r['outcome'] == 'win' for r in arm)) for (policy, world), arm in arms.items()]))
    return dict(status='rehearsal_complete' if rehearsal else 'reference_screen_complete', episodes=len(rows),
                model_calls=0, cost_usd=0, model_confirmation_admitted=False, groups=groups)


def check(out, binary, source_binary, batches, workers):
    declaration = reference.read(out / 'declaration.json')
    rehearsal = declaration['rehearsal']
    cells = planned_cells(rehearsal)
    validate_producer(declaration['runner_commit'])
    configs = {cell['config']: reference.sha(ROOT / 'episodes' / (cell['config'] + '.toml')) for cell in cells}
    if (type(rehearsal) is not bool or declaration['cells'] != cells
            or declaration['settings'] != SETTINGS or declaration['configs'] != configs
            or declaration['binary_sha256'] != reference.sha(binary)
            or declaration['source_binary_sha256'] != reference.sha(source_binary)):
        raise ValueError('frozen repair declaration or source differs')
    def sources():
        with tempfile.TemporaryDirectory(prefix='thaw-quake-sources-') as temp:
            return reference.prepare_sources(batches, Path(temp), source_binary)
    if not reference.source_identities_match(audit_startup_retry(sources), declaration['source_pools']):
        raise ValueError('repair timing source identity differs')
    for condition, identity in declaration['source_pools'].items():
        if reference.sha(out / 'sources' / (condition + '.json')) != identity['pool_sha256']:
            raise ValueError('repair frozen timing pool differs')
    rows = [json.loads(line) for line in (out / 'rows.jsonl').read_text().splitlines()]
    report = summarize(rows, rehearsal)
    if report['status'] == 'incomplete' or report != reference.read(out / 'report.json'):
        raise ValueError('repair report incomplete or differs')
    expected = {(c['condition'], c['policy'], c['world'], c['seed']): c for c in cells}
    with tempfile.TemporaryDirectory(prefix='thaw-quake-replay-') as temp:
        def verify(pair):
            index, row = pair
            cell = expected[row['condition'], row['policy'], row['world'], row['seed']]
            directory = (out / row['artifact_directory']).resolve(); directory.relative_to(out)
            pool = out / 'sources' / (cell['condition'] + '.json')
            observed = inspect(directory, cell, pool)
            if (not reference.command_matches_relocated(row.get('command'), command(cell, directory, pool))
                    or any(row.get(key) != value for key, value in observed.items())):
                raise ValueError('repair row differs from raw evidence')
            saved = reference.read(directory / 'replay.json'); reference.validate_replay(saved, observed)
            output = Path(temp) / f'{index}.json'
            env = dict(os.environ, THAW_SIM_BINARY=str(binary))
            for field in ('THAW_SIM_EXTRA_ARGS', 'THAW_METRICS_DIR'):
                env.pop(field, None)
            audit_startup_retry(lambda: reference.checked(reference.replay_command(directory, binary, output), env,
                                                            output.with_suffix('.log')))
            fresh = reference.read(output); reference.validate_replay(fresh, observed)
            if any(saved.get(key) != fresh.get(key) for key in reference.REPLAY_FIELDS):
                raise ValueError('fresh repair replay differs')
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
    batches = [p.resolve() for p in args.source_batch]
    if args.check:
        print(json.dumps(check(out, binary, source_binary, batches, args.workers), indent=2)); return
    if out.exists():
        raise FileExistsError(out)
    with tempfile.TemporaryDirectory(prefix='thaw-quake-sources-') as temp:
        identities = reference.prepare_sources(batches, Path(temp), source_binary)
        out.mkdir(parents=True, exist_ok=False)
        shutil.copytree(Path(temp) / 'sources', out / 'sources')
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    validate_producer(commit)
    declaration = dict(rehearsal=args.rehearsal, cells=cells, settings=SETTINGS, source_pools=identities,
        binary_sha256=reference.sha(binary), source_binary_sha256=reference.sha(source_binary), runner_commit=commit,
        configs={cell['config']: reference.sha(ROOT / 'episodes' / (cell['config'] + '.toml')) for cell in cells})
    (out / 'declaration.json').write_text(json.dumps(declaration, indent=2) + '\n')
    rows = []
    with (out / 'rows.jsonl').open('x') as stream, ThreadPoolExecutor(max_workers=args.workers) as executor:
        for future in as_completed([executor.submit(run_cell, cell, out, binary) for cell in cells]):
            row = future.result(); rows.append(row)
            stream.write(json.dumps(row, sort_keys=True) + '\n'); stream.flush()
            print(row['condition'], row['policy'], row['world'], row['seed'], row.get('outcome'), row.get('error', ''), flush=True)
    (out / 'report.json').write_text(json.dumps(summarize(rows, args.rehearsal), indent=2) + '\n')
    if any('error' in row for row in rows):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
