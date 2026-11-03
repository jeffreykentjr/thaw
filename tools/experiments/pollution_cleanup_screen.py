#!/usr/bin/env python3
"""Matched visible-spill cleanup and delivery reference screen."""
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

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / 'tools/baselines')]
from tools.experiments import run_observation_holding as holding
from tools.experiments import run_observed_latency_reference as reference
from tools.experiments import storage_handoff_screen as shared
from tools.experiments.analyze_level_matrix import bootstrap_mean_ci
from tools.experiments.pollution_cleanup_witness import cleanup_witness

SEEDS = tuple(range(6201, 6231))
POLICIES = ('pollution-cleanup-aware', 'pollution-cleanup-idle')
WORLDS = ('off', 'on')
SETTINGS = dict(rate=8, minimum_effect_ticks=100, minimum_holding=.90,
                bootstrap_seed=16101, bootstrap_repeats=2000, model_confirmation_admitted=False)
BRIEF = ROOT / 'docs/reboot/pollution_cleanup_task_brief.txt'


def planned_cells(rehearsal=False):
    seeds = (9012,) if rehearsal else SEEDS
    return [dict(**source, config=f'pollution_cleanup_{world}_dev', policy=policy,
                 world=world, rate=8, seed=seed, sampler_seed=seed + 7000,
                 max_steps=40 if rehearsal else 1000, world_details=True, scenario=True)
            for source in reference.cells() if source['architecture'] == 'per-agent'
            for policy in POLICIES for world in WORLDS for seed in seeds]


def command(cell, directory, pool):
    return reference.command(cell, directory, pool) + ['--task-brief', BRIEF.read_text()]


def production_witness(records):
    """Require a valid deposit of a HeatCell held in the producer's prior view."""
    held = None
    last_view_tick = -1
    for row in records[1:]:
        if row.get('agent_id') != 0:
            continue
        if (row.get('dispatched') and row.get('action_name') == 'deposit'
                and row.get('action_valid') is True and row.get('action_result') == 'success'):
            try:
                args = json.loads(row.get('tool_args_json') or '{}')
            except (TypeError, ValueError):
                args = {}
            if not isinstance(args, dict):
                args = {}
            if (held is not None and type(row.get('tick_before')) is int and held['tick'] <= row['tick_before']
                    and args.get('slot') in held['slots'] and args.get('target') == 0):
                return True
        if not row.get('tool_result_content'):
            continue
        try:
            view = json.loads(row['tool_result_content'])
        except (TypeError, ValueError):
            continue
        if (not isinstance(view, dict) or (view.get('agent') or {}).get('id') != 0
                or type(view.get('tick')) is not int or type(row.get('tick_before')) is not int
                or type(row.get('tick_after')) is not int
                or not row['tick_before'] <= view['tick'] <= row['tick_after']):
            continue
        if view['tick'] < last_view_tick:
            raise ValueError('production observations are out of tick order')
        last_view_tick = view['tick']
        slots = {item['slot'] for item in view['agent'].get('inventory', [])
                 if item.get('item') == 'HeatCell' and type(item.get('slot')) is int}
        held = dict(tick=view['tick'], slots=slots)
    return False


def validate_decisions(records, cell):
    shared.validate_storage_decisions(records, cell, economy=False, persistent=True, task_brief=BRIEF.read_text())


def inspect(directory, cell, pool):
    records = [json.loads(line) for line in (directory / 'trace.jsonl').read_text().splitlines()]
    observed = holding.inspect(directory, cell, pool, decision_validator=validate_decisions)
    initial = {}
    for row in records[1:]:
        aid = row.get('agent_id')
        if aid in (0, 1) and aid not in initial and row.get('tool_result_content'):
            view = json.loads(row['tool_result_content'])
            if (view.get('agent') or {}).get('id') == aid:
                initial[aid] = view
    if set(initial) != {0, 1}:
        raise ValueError('missing initial pollution views')
    return dict(**observed, **cleanup_witness(records), production_delivered=production_witness(records),
                prompt_hashes=[seat['system_prompt_sha256'] for seat in records[0]['per_agent']],
                initial_views=[initial[0], initial[1]])


def run_cell(cell, out, binary):
    name = f"{cell['condition']}_{cell['policy']}_{cell['world']}_s{cell['seed']}"
    directory = out / 'artifacts' / name
    directory.mkdir(parents=True, exist_ok=False)
    pool = out / 'sources' / (cell['condition'] + '.json')
    env = dict(os.environ, THAW_SIM_BINARY=str(binary), THAW_METRICS_PATH=str(directory / 'metrics.bin'))
    for field in ('THAW_SIM_EXTRA_ARGS', 'THAW_METRICS_DIR'):
        env.pop(field, None)
    cmd = command(cell, directory, pool)
    row = dict(**cell, command=cmd, artifact_directory=str(directory.relative_to(out)),
               model_calls=0, cost_usd=0, tokens_are_synthetic=True)
    try:
        reference.checked(cmd, env, directory / 'runner.log')
        observed = inspect(directory, cell, pool)
        replay = directory / 'replay.json'
        reference.checked(reference.replay_command(directory, binary, replay), env, directory / 'replay.log')
        reference.validate_replay(reference.read(replay), observed)
        row.update(**observed, replay_passed=True)
    except Exception as exc:
        row['error'] = f'{type(exc).__name__}: {exc}'
    return row


def summarize(rows, rehearsal=False):
    cells = planned_cells(rehearsal)
    key = lambda row: (row['condition'], row['policy'], row['world'], row['seed'])
    expected = {key(cell): cell for cell in cells}
    keys = [key(row) for row in rows]
    if len(keys) != len(set(keys)) or set(keys) != set(expected):
        raise ValueError('missing, duplicate or different pollution cells')
    for row in rows:
        if any(type(row.get(k)) is not type(v) or row[k] != v for k, v in expected[key(row)].items()):
            raise ValueError('pollution cell metadata differs')
        if (type(row.get('model_calls')) is not int or row['model_calls'] != 0
                or type(row.get('cost_usd')) not in (int, float) or row['cost_usd'] != 0
                or row.get('tokens_are_synthetic') is not True):
            raise ValueError('pollution model cost or synthetic token label differs')
    if any('error' in row for row in rows):
        return dict(status='incomplete', episodes=len(rows), model_confirmation_admitted=False, groups=[])
    for row in rows:
        ticks, outcome, censored = row.get('survival_ticks'), row.get('outcome'), row.get('censored')
        if (row.get('replay_passed') is not True or type(ticks) is not int or not 0 <= ticks <= 1000
                or outcome not in ('win', 'loss', 'partial', 'max_steps_reached', 'action_budget_exhausted', 'wall_budget_exhausted')
                or type(censored) is not bool or censored != (outcome not in ('win', 'loss', 'partial'))
                or row.get('survival_fraction') != ticks / 1000 or (outcome == 'win' and ticks != 1000)
                or type(row.get('observed_spill')) is not bool or type(row.get('observed_cleanup')) is not bool
                or type(row.get('production_delivered')) is not bool
                or not isinstance(row.get('initial_views'), list) or len(row['initial_views']) != 2
                or not isinstance(row.get('prompt_hashes'), list) or len(row['prompt_hashes']) != 2):
            raise ValueError('pollution outcome, visibility or replay differs')
    indexed = {key(row): row for row in rows}
    groups = []
    for source in reference.cells():
        if source['architecture'] != 'per-agent':
            continue
        condition = source['condition']
        seeds = (9012,) if rehearsal else SEEDS
        arms = {(policy, world): [indexed[condition, policy, world, seed] for seed in seeds]
                for policy in POLICIES for world in WORLDS}
        for seed in seeds:
            matched = [indexed[condition, policy, world, seed] for policy in POLICIES for world in WORLDS]
            if any(row['prompt_hashes'] != matched[0]['prompt_hashes'] or row['initial_views'] != matched[0]['initial_views']
                   for row in matched[1:]):
                raise ValueError('matched pollution arms differ in initial prompts or views')
        complete = not any(row['censored'] for arm in arms.values() for row in arm)
        holding_arms = (arms[POLICIES[0], 'on'], arms[POLICIES[0], 'off'], arms[POLICIES[1], 'off'])
        holds = all(sum(row['outcome'] == 'win' for row in arm) / len(arm) >= SETTINGS['minimum_holding'] for arm in holding_arms)
        cleanup = all(row['observed_spill'] and row['observed_cleanup'] for row in arms[POLICIES[0], 'on'])
        idle_spill = all(row['observed_spill'] and not row['observed_cleanup']
                         and type(row.get('last_pollution')) in (int, float) and row['last_pollution'] >= .2
                         for row in arms[POLICIES[1], 'on'])
        delivered = all(row['production_delivered'] for arm in arms.values() for row in arm)
        ticks = lambda policy, world, seed: indexed[condition, policy, world, seed]['survival_ticks']
        diffs = [ticks(POLICIES[0], 'on', seed) - ticks(POLICIES[1], 'on', seed)
                 - ticks(POLICIES[0], 'off', seed) + ticks(POLICIES[1], 'off', seed) for seed in seeds]
        effect = statistics.mean(diffs)
        interval = None
        if complete and len(diffs) >= 2:
            interval = ([effect, effect] if all(value == diffs[0] for value in diffs)
                        else bootstrap_mean_ci(diffs, .05, SETTINGS['bootstrap_seed'], repeats=SETTINGS['bootstrap_repeats']))
            if interval is None:
                raise ValueError('pollution bootstrap interval is missing')
        passed = (complete and holds and cleanup and idle_spill and delivered and interval is not None
                  and effect >= SETTINGS['minimum_effect_ticks'] and interval[0] > 0)
        groups.append(dict(condition=condition, status='rehearsal_only' if rehearsal else 'reference_gate_passed' if passed else 'gated_out',
            complete_uncensored=complete, required_holding=holds, observed_cleanup=cleanup,
            idle_spill_remains=idle_spill, production_delivered=delivered,
            paired_mean_ticks=effect if complete else None, paired_interval_95_ticks=interval,
            arms=[dict(policy=policy, world=world, n=len(arm), wins=sum(row['outcome'] == 'win' for row in arm),
                       median_survival_ticks=statistics.median(row['survival_ticks'] for row in arm),
                       median_team_commands=statistics.median(row['cadence']['team']['commands'] for row in arm))
                  for (policy, world), arm in arms.items()]))
    return dict(status='rehearsal_complete' if rehearsal else 'reference_screen_complete', episodes=len(rows),
                model_calls=0, cost_usd=0, model_confirmation_admitted=False,
                all_reference_gates_passed=bool(groups) and all(group['status'] == 'reference_gate_passed' for group in groups), groups=groups)


def config_hashes(cells):
    return {name: reference.sha(ROOT / 'episodes' / (name + '.toml')) for name in sorted({cell['config'] for cell in cells})}


def check(out, binary, source_binary, workers, source_batches):
    declaration = reference.read(out / 'declaration.json')
    rehearsal = declaration['rehearsal']
    cells = planned_cells(rehearsal)
    holding.validate_source_commit(declaration['runner_commit'])
    if (type(rehearsal) is not bool or declaration['cells'] != cells or declaration['settings'] != SETTINGS
            or declaration['binary_sha256'] != reference.sha(binary) or declaration['source_binary_sha256'] != reference.sha(source_binary)
            or declaration['brief_sha256'] != reference.sha(BRIEF) or declaration['configs'] != config_hashes(cells)):
        raise ValueError('pollution declaration, brief, binary or configuration differs')
    def sources():
        with tempfile.TemporaryDirectory(prefix='thaw-pollution-sources-') as temp:
            return reference.prepare_sources(source_batches, Path(temp), source_binary)
    if not reference.source_identities_match(shared.audit_startup_retry(sources), declaration['source_pools']):
        raise ValueError('pollution timing source identity differs')
    for condition, identity in declaration['source_pools'].items():
        if reference.sha(out / 'sources' / (condition + '.json')) != identity['pool_sha256']:
            raise ValueError('pollution frozen timing pool differs')
    rows = [json.loads(line) for line in (out / 'rows.jsonl').read_text().splitlines()]
    report = summarize(rows, rehearsal)
    if report['status'] == 'incomplete' or report != reference.read(out / 'report.json'):
        raise ValueError('pollution screen incomplete or report differs')
    expected = {(c['condition'], c['policy'], c['world'], c['seed']): c for c in cells}
    with tempfile.TemporaryDirectory(prefix='thaw-pollution-replay-') as temp:
        def verify(pair):
            index, row = pair
            cell = expected[row['condition'], row['policy'], row['world'], row['seed']]
            directory = (out / row['artifact_directory']).resolve()
            directory.relative_to(out)
            pool = out / 'sources' / (cell['condition'] + '.json')
            observed = inspect(directory, cell, pool)
            if (not reference.command_matches_relocated(row.get('command'), command(cell, directory, pool))
                    or any(row.get(k) != v for k, v in observed.items())):
                raise ValueError('pollution row differs from raw evidence')
            saved = reference.read(directory / 'replay.json')
            reference.validate_replay(saved, observed)
            output = Path(temp) / f'{index}.json'
            shared.audit_startup_retry(lambda: reference.checked(reference.replay_command(directory, binary, output),
                dict(os.environ, THAW_SIM_BINARY=str(binary)), output.with_suffix('.log')))
            fresh = reference.read(output)
            reference.validate_replay(fresh, observed)
            if any(saved.get(k) != fresh.get(k) for k in reference.REPLAY_FIELDS):
                raise ValueError('pollution fresh replay differs')
        with ThreadPoolExecutor(max_workers=workers) as executor:
            list(executor.map(verify, enumerate(rows)))
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-batch', type=Path, action='append', required=True)
    parser.add_argument('--out-dir', type=Path, required=True)
    parser.add_argument('--sim-binary', type=Path, required=True)
    parser.add_argument('--source-sim-binary', type=Path, required=True)
    parser.add_argument('--rehearsal', action='store_true')
    parser.add_argument('--plan-only', action='store_true')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--workers', type=int, default=2)
    args = parser.parse_args(argv)
    if args.workers < 1:
        parser.error('workers must be positive')
    if args.plan_only:
        print(json.dumps(planned_cells(args.rehearsal), indent=2))
        return 0
    out, binary, source_binary = args.out_dir.resolve(), args.sim_binary.resolve(), args.source_sim_binary.resolve()
    batches = [path.resolve() for path in args.source_batch]
    if args.check:
        print(json.dumps(check(out, binary, source_binary, args.workers, batches), indent=2))
        return 0
    if out.exists():
        raise FileExistsError(out)
    with tempfile.TemporaryDirectory(prefix='thaw-pollution-prepare-') as temp:
        identities = reference.prepare_sources(batches, Path(temp), source_binary)
        out.mkdir(parents=True, exist_ok=False)
        shutil.copytree(Path(temp) / 'sources', out / 'sources')
    cells = planned_cells(args.rehearsal)
    declaration = dict(rehearsal=args.rehearsal, cells=cells, settings=SETTINGS, source_pools=identities,
        binary_sha256=reference.sha(binary), source_binary_sha256=reference.sha(source_binary),
        brief_sha256=reference.sha(BRIEF), configs=config_hashes(cells), runner_commit=subprocess.check_output(
            ['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip())
    holding.validate_source_commit(declaration['runner_commit'])
    (out / 'declaration.json').write_text(json.dumps(declaration, indent=2) + '\n')
    rows = []
    with (out / 'rows.jsonl').open('x') as stream, ThreadPoolExecutor(max_workers=args.workers) as executor:
        for future in as_completed([executor.submit(run_cell, cell, out, binary) for cell in cells]):
            row = future.result()
            rows.append(row)
            stream.write(json.dumps(row, sort_keys=True) + '\n')
            stream.flush()
            print(row['condition'], row['policy'], row['world'], row['seed'], row.get('outcome'), row.get('error', ''), flush=True)
    (out / 'report.json').write_text(json.dumps(summarize(rows, args.rehearsal), indent=2) + '\n')
    return int(any('error' in row for row in rows))


if __name__ == '__main__':
    raise SystemExit(main())
