#!/usr/bin/env python3
"""Free cache-rule identification and handoff screen with a shared task brief."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import math
import os
from pathlib import Path
import shutil
import statistics
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / 'tools/baselines')]
import llm_agent
from storage_handoff_policy import consistent_cache_rules, public_spoilage_period, visible_cache_samples
from tools.experiments import run_observation_holding as holding
from tools.experiments import run_observed_latency_reference as reference
from tools.experiments import storage_handoff_screen as base
from tools.experiments.analyze_level_matrix import bootstrap_mean_ci

SEEDS = tuple(range(4101, 4131))
POLICIES = ('storage-handoff-infer', 'storage-handoff-delay')
WORLDS = ('off', 'on')
SETTINGS = dict(rate=8, minimum_effect=.20, minimum_holding=.90,
                bootstrap_seed=14101, bootstrap_repeats=2000,
                model_confirmation_admitted=False)
BRIEF = ROOT / 'docs/reboot/storage_handoff_task_brief.txt'


def planned_cells(rehearsal=False):
    seeds = (9013,) if rehearsal else SEEDS
    return [dict(**source, config='cache_handoff_spoilage_' + world + '_dev',
                 policy=policy, world=world, world_details=True, scenario=True, scripted_collector=True,
                 rate=8, seed=seed, sampler_seed=seed + 7000,
                 max_steps=40 if rehearsal else 1000)
            for source in reference.cells() if source['architecture'] == 'per-agent'
            for policy in POLICIES for world in WORLDS for seed in seeds]


def command(cell, directory, pool):
    return reference.command(cell, directory, pool) + [
        '--economy-tools', '--task-brief', BRIEF.read_text(),
        '--scripted-seat', '0:storage-handoff-collector']


def inference_witness(records):
    """Derive the remaining stated rules from delivered views before withdrawal."""
    prompt = records[0]['per_agent'][1]['system_prompt']
    period = public_spoilage_period(prompt)
    history = []
    stores = []
    other_takes = []
    prestore_sample = False
    for row in records[1:]:
        if (row.get('action_name') == 'store_raw' and row.get('action_result') == 'success'
                and row.get('dispatched') is True):
            stores.append(row)
        if (row.get('action_name') == 'take_raw' and row.get('agent_id') != 1
                and row.get('action_result') == 'success' and row.get('dispatched') is True):
            other_takes.append(row)
        if row.get('agent_id') != 1 or row.get('model_response') is not True:
            continue
        if row.get('action_name') == 'compaction':
            history = []
            continue
        if row.get('action_name') == 'take_raw' and row.get('dispatched') is True:
            samples = visible_cache_samples(history, 1)
            unconfounded = (len(stores) == 1 and not other_takes and not prestore_sample and len(samples) >= 2
                            and type(stores[0].get('tick_after')) is int
                            and all(sample[0] >= stores[0]['tick_after'] for sample in samples))
            return dict(rules_before_take=sorted(consistent_cache_rules(samples, period)),
                        inference_samples=[list(sample) for sample in samples],
                        unconfounded_before_take=unconfounded, withdrawal_tick=row['tick_before'])
        if row.get('tool_result_content'):
            item = dict(type='function_call_output', output=row['tool_result_content'])
            if len(stores) != 1 and visible_cache_samples([item], 1):
                prestore_sample = True
            history.append(item)
    return dict(rules_before_take=None, inference_samples=[],
                unconfounded_before_take=False, withdrawal_tick=None)


def inspect(directory, cell, pool):
    records = [json.loads(line) for line in (directory / 'trace.jsonl').read_text().splitlines()]
    header = records[0]
    block = llm_agent.task_brief_block(BRIEF.read_text())
    seats = header.get('per_agent') or []
    if (len(seats) != 2 or any(not isinstance(seat.get('system_prompt'), str)
                               or seat['system_prompt'].count(block) != 1 for seat in seats)):
        raise ValueError('shared task brief differs from the stated public hypotheses')
    observed = holding.inspect(directory, cell, pool, decision_validator=base.validate_storage_decisions)
    return dict(**observed, **base.cache_witness(records), **inference_witness(records),
                prompt_hashes=[seat['system_prompt_sha256'] for seat in seats])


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
    wanted = {key(cell): cell for cell in cells}
    keys = [key(row) for row in rows]
    if len(keys) != len(set(keys)) or set(keys) != set(wanted):
        raise ValueError('missing, duplicate or different inference cells')
    for row in rows:
        if any(type(row.get(k)) is not type(v) or row[k] != v for k, v in wanted[key(row)].items()):
            raise ValueError('inference cell metadata differs')
        if (type(row.get('model_calls')) is not int or row['model_calls'] != 0
                or type(row.get('cost_usd')) not in (int, float) or not math.isfinite(row['cost_usd'])
                or row['cost_usd'] != 0 or row.get('tokens_are_synthetic') is not True):
            raise ValueError('inference model cost or synthetic token label differs')
    if any('error' in row for row in rows):
        return dict(status='incomplete', episodes=len(rows), model_confirmation_admitted=False, groups=[])
    for row in rows:
        if (row.get('replay_passed') is not True or type(row.get('observed_loss_before_take')) is not bool
                or row.get('outcome') not in ('win', 'loss', 'partial', 'max_steps_reached',
                                              'action_budget_exhausted', 'wall_budget_exhausted')
                or type(row.get('survival_ticks')) is not int or not 0 <= row['survival_ticks'] <= 1000
                or type(row.get('survival_fraction')) not in (int, float)
                or not math.isfinite(row['survival_fraction'])
                or row['survival_fraction'] != row['survival_ticks'] / 1000
                or (row['outcome'] == 'win' and row['survival_ticks'] != 1000)
                or type(row.get('censored')) is not bool
                or row['censored'] != (row['outcome'] not in ('win', 'loss', 'partial'))
                or not isinstance(row.get('prompt_hashes'), list) or len(row['prompt_hashes']) != 2):
            raise ValueError('inference outcome, information or replay differs')
    indexed = {key(row): row for row in rows}
    groups = []
    for source in reference.cells():
        if source['architecture'] != 'per-agent':
            continue
        condition = source['condition']
        seeds = (9013,) if rehearsal else SEEDS
        arms = {(p, w): [indexed[condition, p, w, seed] for seed in seeds] for p in POLICIES for w in WORLDS}
        for seed in seeds:
            if len({tuple(indexed[condition, p, w, seed]['prompt_hashes']) for p in POLICIES for w in WORLDS}) != 1:
                raise ValueError('matched worlds or references receive different system prompts')
        complete = not any(row['censored'] for arm in arms.values() for row in arm)
        required = [arms[POLICIES[0], 'on'], arms[POLICIES[0], 'off'], arms[POLICIES[1], 'off']]
        holds = all(sum(row['outcome'] == 'win' for row in arm) / len(arm) >= SETTINGS['minimum_holding']
                    for arm in required)
        identified = all(row.get('rules_before_take') == [expected]
                         and row.get('unconfounded_before_take') is True
                         for world, expected in (('off', 'stable'), ('on', 'periodic'))
                         for row in arms[POLICIES[0], world])
        losses = all(row['observed_loss_before_take'] for row in arms[POLICIES[1], 'on'])
        success = lambda policy, world, seed: int(indexed[condition, policy, world, seed]['outcome'] == 'win')
        diffs = [success(POLICIES[0], 'on', seed) - success(POLICIES[1], 'on', seed)
                 - success(POLICIES[0], 'off', seed) + success(POLICIES[1], 'off', seed) for seed in seeds]
        effect = statistics.mean(diffs)
        interval = None
        if complete and len(diffs) >= 2:
            interval = ([effect, effect] if all(value == diffs[0] for value in diffs)
                        else bootstrap_mean_ci(diffs, .05, SETTINGS['bootstrap_seed'], repeats=SETTINGS['bootstrap_repeats']))
            if interval is None:
                raise ValueError('inference bootstrap interval is missing')
        passed = (complete and holds and identified and losses and interval is not None
                  and effect >= SETTINGS['minimum_effect'] and interval[0] > 0)
        groups.append(dict(condition=condition,
            status='rehearsal_only' if rehearsal else 'reference_gate_passed' if passed else 'gated_out',
            complete_uncensored=complete, required_holding=holds, public_rule_identification=identified,
            delayed_on_loss_witness=losses, paired_mean=effect if complete else None, paired_interval_95=interval,
            arms=[dict(policy=p, world=w, n=len(arm), wins=sum(row['outcome'] == 'win' for row in arm),
                       identified_before_take=sum(row.get('rules_before_take') == [expected]
                           for row in arm), expected_rule=expected,
                       median_team_commands=statistics.median(row['cadence']['team']['commands'] for row in arm))
                  for (p, w), arm in arms.items() for expected in [('stable' if w == 'off' else 'periodic')]]))
    return dict(status='rehearsal_complete' if rehearsal else 'reference_screen_complete', episodes=len(rows),
                model_calls=0, cost_usd=0, model_confirmation_admitted=False,
                all_reference_gates_passed=bool(groups) and all(g['status'] == 'reference_gate_passed' for g in groups), groups=groups)


def config_hashes(cells):
    return {name: reference.sha(ROOT / 'episodes' / (name + '.toml'))
            for name in sorted({cell['config'] for cell in cells})}


def check(out, binary, source_binary, workers, source_batches=None):
    declaration = reference.read(out / 'declaration.json')
    rehearsal = declaration['rehearsal']
    cells = planned_cells(rehearsal)
    holding.validate_source_commit(declaration['runner_commit'])
    if (type(rehearsal) is not bool or declaration['cells'] != cells or declaration['settings'] != SETTINGS
            or declaration['binary_sha256'] != reference.sha(binary)
            or declaration['source_binary_sha256'] != reference.sha(source_binary)
            or declaration['brief_sha256'] != reference.sha(BRIEF)
            or declaration['configs'] != config_hashes(cells)):
        raise ValueError('inference declaration, brief, binary or configurations differ')
    batches = (source_batches if source_batches is not None else
               sorted({Path(identity['source_batch']) for identity in declaration['source_pools'].values()}))
    def verify_sources():
        with tempfile.TemporaryDirectory(prefix='thaw-inference-sources-') as temp:
            return reference.prepare_sources(batches, Path(temp), source_binary)
    if not reference.source_identities_match(base.audit_startup_retry(verify_sources), declaration['source_pools']):
        raise ValueError('inference timing source identity differs')
    for condition, identity in declaration['source_pools'].items():
        if reference.sha(out / 'sources' / (condition + '.json')) != identity['pool_sha256']:
            raise ValueError('inference frozen timing pool differs')
    rows = [json.loads(line) for line in (out / 'rows.jsonl').read_text().splitlines()]
    report = summarize(rows, rehearsal)
    if report['status'] == 'incomplete' or report != reference.read(out / 'report.json'):
        raise ValueError('inference screen incomplete or report differs')
    expected = {(c['condition'], c['policy'], c['world'], c['seed']): c for c in cells}
    with tempfile.TemporaryDirectory(prefix='thaw-inference-replay-') as temp:
        def verify(pair):
            index, row = pair
            cell = expected[row['condition'], row['policy'], row['world'], row['seed']]
            directory = (out / row['artifact_directory']).resolve()
            directory.relative_to(out)
            pool = out / 'sources' / (cell['condition'] + '.json')
            observed = inspect(directory, cell, pool)
            if (not reference.command_matches_relocated(row.get('command'), command(cell, directory, pool))
                    or any(row.get(k) != v for k, v in observed.items())):
                raise ValueError('inference row differs from raw evidence')
            saved = reference.read(directory / 'replay.json')
            reference.validate_replay(saved, observed)
            output = Path(temp) / f'{index}.json'
            base.audit_startup_retry(lambda: reference.checked(reference.replay_command(directory, binary, output),
                dict(os.environ, THAW_SIM_BINARY=str(binary)), output.with_suffix('.log')))
            fresh = reference.read(output)
            reference.validate_replay(fresh, observed)
            if any(saved.get(k) != fresh.get(k) for k in reference.REPLAY_FIELDS):
                raise ValueError('inference fresh replay differs')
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
    if args.check:
        print(json.dumps(check(out, binary, source_binary, args.workers,
                               source_batches=[p.resolve() for p in args.source_batch]), indent=2))
        return 0
    if out.exists():
        raise FileExistsError(out)
    with tempfile.TemporaryDirectory(prefix='thaw-inference-prepare-') as temp:
        identities = reference.prepare_sources([p.resolve() for p in args.source_batch], Path(temp), source_binary)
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
