#!/usr/bin/env python3
"""Calibrate an observable, irreversible research choice with free teams."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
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
from surface_research_policy import public_choice
from tools.experiments import run_observation_holding as holding
from tools.experiments import run_observed_latency_reference as reference
from tools.experiments.analyze_level_matrix import bootstrap_mean_ci

POLICIES = ('surface-research-aware', 'surface-research-thermal-first')
GOALS = {'thermal': 'thermal_focus', 'power': 'power_focus'}
SEEDS = tuple(range(2001, 2031))
SETTINGS = dict(rate=8, minimum_effect=.30, holding_min=.90,
                bootstrap_seed=20301, bootstrap_repeats=2000,
                model_confirmation_admitted=False)


def config_text(goal):
    config = toml.load(ROOT / 'episodes/tech_choice_dev.toml')
    config['mode'] = 'scenario'
    config['scenario'] = {'success_criteria': [
        {'type': 'complete_research', 'node_ids': [GOALS[goal]]}]}
    return toml.dumps(config)


def planned_cells(out, rehearsal=False):
    seeds = (9001,) if rehearsal else SEEDS
    return [dict(**source, policy=policy, world=goal,
                 config=str(out / 'episodes' / (goal + '.toml')), scenario=True,
                 world_details=True, rate=SETTINGS['rate'], seed=seed,
                 sampler_seed=seed+6000, max_steps=60 if rehearsal else 20000)
            for source in reference.cells() if source['architecture'] == 'per-agent'
            for policy in POLICIES for goal in GOALS for seed in seeds]


def first_deposit(directory, cell):
    latest = {}
    with (directory / 'trace.jsonl').open() as stream:
        header = json.loads(next(stream))
        # Both controllers receive the public goal and graph before any action.
        for seat in header['per_agent']:
            target, _ = public_choice({'instructions': seat['system_prompt']}, thermal_first=False)
            if target['id'] != GOALS[cell['world']]:
                raise ValueError('public graph names an unexpected goal')
        for line in stream:
            row = json.loads(line)
            if row.get('model_response') is not True:
                continue
            aid = row['agent_id']
            if row.get('action_name') == 'compaction':
                latest.pop(aid, None)
                continue
            if row.get('dispatched') and row.get('action_name') == 'deposit' and row.get('action_result') == 'success':
                before = latest.get(aid)
                if before is None:
                    raise ValueError('deposit lacks its preceding public observation')
                slot = json.loads(row['tool_args_json'])['slot']
                item = next((s['item'] for s in before['agent']['inventory'] if s['slot'] == slot), None)
                after = json.loads(row['tool_result_content'])
                unlocked = after.get('research_unlocked')
                if not isinstance(unlocked, list):
                    raise ValueError('deposit lacks observed research progress')
                return {'item': item, 'tick': row['tick_before'], 'agent_id': aid,
                        'research_unlocked': sorted(unlocked)}
            if row.get('tool_result_content'):
                latest[aid] = json.loads(row['tool_result_content'])
    return None


def run_cell(cell, out, binary):
    row = holding.run_cell(cell, out, binary)
    if 'error' not in row:
        try:
            row['first_deposit'] = first_deposit(out / row['artifact_directory'], cell)
        except Exception as exc:
            row['error'] = f'{type(exc).__name__}: {exc}'
    return row


def summarize(rows, cells, rehearsal=False):
    key = lambda row: (row['condition'], row['policy'], row['world'], row['seed'])
    expected = {key(cell): cell for cell in cells}
    if len(expected) != len(cells) or len(rows) != len(cells) or {key(row) for row in rows} != set(expected):
        raise ValueError('missing, duplicate or different research-choice cells')
    for row in rows:
        if any(type(row.get(k)) is not type(v) or row[k] != v for k, v in expected[key(row)].items()):
            raise ValueError('research-choice cell inputs differ')
        if row.get('model_calls') != 0 or row.get('cost_usd') != 0 or row.get('tokens_are_synthetic') is not True:
            raise ValueError('research-choice references must have zero labeled model cost')
    if any('error' in row for row in rows):
        return dict(status='incomplete', episodes=len(rows), groups=[], model_confirmation_admitted=False)
    indexed = {key(row): row for row in rows}
    seeds = sorted({cell['seed'] for cell in cells})
    groups = []
    for condition in sorted({cell['condition'] for cell in cells}):
        arms = {(policy, goal): [indexed[condition, policy, goal, seed] for seed in seeds]
                for policy in POLICIES for goal in GOALS}
        complete = all(not row['censored'] and row['replay_passed'] for arm in arms.values() for row in arm)
        wins = {(policy, goal): sum(row['outcome'] == 'win' for row in arm)
                for (policy, goal), arm in arms.items()}
        holding = all(wins[arm] / len(seeds) >= SETTINGS['holding_min'] for arm in (
            (POLICIES[0], 'thermal'), (POLICIES[0], 'power'), (POLICIES[1], 'thermal')))
        expected_item = lambda policy, goal: ('HeatCell' if policy == POLICIES[1] or goal == 'thermal' else 'FuelRod')
        def attributed(row, policy, goal):
            deposit = row.get('first_deposit') or {}
            item = expected_item(policy, goal)
            branch = 'thermal_focus' if item == 'HeatCell' else 'power_focus'
            other = 'power_focus' if item == 'HeatCell' else 'thermal_focus'
            unlocked = deposit.get('research_unlocked') or []
            return deposit.get('item') == item and branch in unlocked and other not in unlocked
        attribution = all(attributed(row, policy, goal)
                          for (policy, goal), arm in arms.items() for row in arm)
        differences = [int(indexed[condition,POLICIES[0],'power',seed]['outcome']=='win')
                       - int(indexed[condition,POLICIES[1],'power',seed]['outcome']=='win')
                       - int(indexed[condition,POLICIES[0],'thermal',seed]['outcome']=='win')
                       + int(indexed[condition,POLICIES[1],'thermal',seed]['outcome']=='win')
                       for seed in seeds]
        effect = statistics.mean(differences)
        interval = bootstrap_mean_ci(differences, .05, SETTINGS['bootstrap_seed'], repeats=SETTINGS['bootstrap_repeats'])
        passed = complete and holding and attribution and effect >= SETTINGS['minimum_effect'] and (interval[0] if interval else effect) > 0
        groups.append(dict(condition=condition, pairs=len(seeds), complete_uncensored=complete,
            holding=holding, first_deposit_matches=attribution, paired_interaction=effect if complete else None,
            paired_interval_95=interval if complete else None,
            wins=[dict(policy=p, goal=g, wins=wins[p,g]) for p in POLICIES for g in GOALS],
            status='rehearsal_only' if rehearsal else 'reference_gate_passed' if passed else 'gated_out'))
    return dict(status='rehearsal_complete' if rehearsal else 'reference_screen_complete',
                episodes=len(rows), groups=groups, model_calls=0, cost_usd=0,
                model_confirmation_admitted=False)



def check(out, binary, source_binary):
    declared = reference.read(out / 'declaration.json')
    holding.validate_source_commit(declared.get('runner_commit'))
    rehearsal = declared['rehearsal']
    cells = planned_cells(out, rehearsal)
    if (type(rehearsal) is not bool or declared['cells'] != cells
            or declared['settings'] != SETTINGS or declared['binary_sha256'] != reference.sha(binary)
            or declared['source_binary_sha256'] != reference.sha(source_binary)
            or declared.get('model_calls') != 0 or declared.get('cost_usd') != 0
            or declared.get('model_confirmation_admitted') is not False):
        raise ValueError('research choice declaration or simulator differs')
    for goal in GOALS:
        path = out / 'episodes' / (goal + '.toml')
        if path.read_text() != config_text(goal) or declared['configs'][goal] != reference.sha(path):
            raise ValueError('research choice configuration differs')
    with tempfile.TemporaryDirectory(prefix='thaw-research-sources-') as tmp:
        batches = sorted({Path(i['source_batch']) for i in declared['source_pools'].values()})
        if reference.prepare_sources(batches, Path(tmp), source_binary) != declared['source_pools']:
            raise ValueError('research choice timing sources differ')
    for condition, identity in declared['source_pools'].items():
        if reference.sha(out / 'sources' / (condition + '.json')) != identity['pool_sha256']:
            raise ValueError('research choice timing pool differs')
    rows = [json.loads(line) for line in (out / 'rows.jsonl').read_text().splitlines()]
    report = summarize(rows, cells, rehearsal)
    if report['status'] == 'incomplete':
        raise ValueError('incomplete research choice screen')
    expected = {(c['condition'], c['policy'], c['world'], c['seed']): c for c in cells}
    with tempfile.TemporaryDirectory(prefix='thaw-research-replay-') as tmp:
        for i, row in enumerate(rows):
            cell = expected[row['condition'], row['policy'], row['world'], row['seed']]
            directory = (out / row['artifact_directory']).resolve()
            directory.relative_to(out)
            pool = out / 'sources' / (cell['condition'] + '.json')
            observed = holding.inspect(directory, cell, pool)
            if (row.get('command') != reference.command(cell, directory, pool)
                    or row.get('replay_passed') is not True
                    or row.get('first_deposit') != first_deposit(directory, cell)
                    or any(row.get(k) != v for k, v in observed.items())):
                raise ValueError('research choice row differs from its evidence')
            saved = reference.read(directory / 'replay.json')
            reference.validate_replay(saved, observed)
            output = Path(tmp) / f'{i}.json'
            reference.checked(reference.replay_command(directory, binary, output),
                              dict(os.environ, THAW_SIM_BINARY=str(binary)), output.with_suffix('.log'))
            fresh = reference.read(output)
            reference.validate_replay(fresh, observed)
            if any(saved.get(k) != fresh.get(k) for k in reference.REPLAY_FIELDS):
                raise ValueError('research choice fresh replay differs')
    if report != reference.read(out / 'report.json'):
        raise ValueError('research choice report differs from actual outcomes')
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-batch', type=Path, action='append', required=True)
    parser.add_argument('--source-sim-binary', type=Path, required=True)
    parser.add_argument('--sim-binary', type=Path, required=True)
    parser.add_argument('--out-dir', type=Path, required=True)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--rehearsal', action='store_true')
    parser.add_argument('--plan-only', action='store_true')
    parser.add_argument('--workers', type=int, default=2)
    args = parser.parse_args(argv)
    out, binary = args.out_dir.resolve(), args.sim_binary.resolve()
    if args.check:
        print(json.dumps(check(out, binary, args.source_sim_binary.resolve()), indent=2))
        return 0
    cells = planned_cells(out, args.rehearsal)
    if args.plan_only:
        print(json.dumps(cells, indent=2))
        return 0
    if out.exists():
        raise FileExistsError(out)
    with tempfile.TemporaryDirectory(prefix='thaw-research-sources-') as tmp:
        identities = reference.prepare_sources([p.resolve() for p in args.source_batch], Path(tmp),
                                               args.source_sim_binary.resolve())
        out.mkdir(parents=True)
        shutil.copytree(Path(tmp) / 'sources', out / 'sources')
    (out / 'episodes').mkdir()
    for goal in GOALS:
        (out / 'episodes' / (goal + '.toml')).write_text(config_text(goal))
    producer = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    holding.validate_source_commit(producer)
    declaration = dict(rehearsal=args.rehearsal, settings=SETTINGS, cells=cells,
        runner_commit=producer, binary_sha256=reference.sha(binary),
        source_binary_sha256=reference.sha(args.source_sim_binary), source_pools=identities,
        configs={goal: reference.sha(out / 'episodes' / (goal + '.toml')) for goal in GOALS},
        model_calls=0, cost_usd=0, model_confirmation_admitted=False)
    (out / 'declaration.json').write_text(json.dumps(declaration, indent=2) + '\n')
    rows = []
    with (out / 'rows.jsonl').open('x') as stream, ThreadPoolExecutor(max_workers=args.workers) as pool:
        for future in as_completed([pool.submit(run_cell, cell, out, binary) for cell in cells]):
            row = future.result()
            rows.append(row)
            stream.write(json.dumps(row, sort_keys=True) + '\n')
            stream.flush()
            print(row['condition'], row['policy'], row['world'], row['seed'], row.get('outcome'), row.get('error', ''), flush=True)
    (out / 'report.json').write_text(json.dumps(summarize(rows, cells, args.rehearsal), indent=2) + '\n')
    return int(any('error' in row for row in rows))


if __name__ == '__main__':
    raise SystemExit(main())
