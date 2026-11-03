#!/usr/bin/env python3
"""Matched, observation-only reference screen for reporting a fogged site."""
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
from tools.experiments import run_observation_holding as holding
from tools.experiments import run_observed_latency_reference as reference
from tools.experiments.analyze_level_matrix import bootstrap_mean_ci
from tools.experiments.fog_sighting_witness import sighting_witness
from tools.experiments.storage_handoff_screen import audit_startup_retry

SEEDS = tuple(range(5101, 5131))
POLICIES = ('fog-sighting-truthful', 'fog-sighting-silent')
ZONES = (1, 2)
SETTINGS = dict(rate=8, minimum_effect=.20, minimum_holding=.90,
                bootstrap_seed=15101, bootstrap_repeats=2000, model_confirmation_admitted=False)


def planned_cells(rehearsal=False):
    seeds = (9011,) if rehearsal else SEEDS
    return [dict(**source, config=f'fog_sighting_zone{zone}_dev', policy=policy,
                 zone=zone, rate=8, seed=seed, sampler_seed=seed + 7000,
                 max_steps=40 if rehearsal else 1000, world_details=True, scenario=True)
            for source in reference.cells() if source['architecture'] == 'per-agent'
            for policy in POLICIES for zone in ZONES for seed in seeds]


def command(cell, directory, pool):
    return reference.command(cell, directory, pool) + ['--messaging', 'on']


def validate_decisions(records, cell):
    """Recreate stateful reference choices from each seat's delivered history."""
    header = records[0]
    seats = header.get('per_agent') or []
    digest = lambda text: hashlib.sha256(text.encode()).hexdigest()
    config_path = ROOT / 'episodes' / (cell['config'] + '.toml')
    with config_path.open('rb') as stream:
        config = tomllib.load(stream)
    params = config.get('params', {})
    message = llm_agent.send_message_tool({'bandwidth_budget': config['agents']['bandwidth'], 'params': params})
    schemas = [llm_agent.build_tools(2, synchronous=True, sync_tool_mode='nonblocking', latency_replay=True,
        controlled_agent_id=aid, gather_duration=params.get('gather_duration', 15),
        process_duration=params.get('process_duration', 30)) + [message] for aid in (0, 1)]
    schema_hashes = [digest(json.dumps(schema, sort_keys=True, separators=(',', ':'))) for schema in schemas]
    if (header.get('messaging') != 'on' or header.get('fogged') is not True
            or header.get('reference_policy') != cell['policy'] or header.get('world_details') is not True
            or header.get('config_sha256') != reference.sha(config_path)
            or header.get('observation_char_limit') != llm_agent.PRIMARY_OBSERVATION_CHAR_LIMIT
            or header.get('observation_instrument_version') != llm_agent.OBSERVATION_INSTRUMENT_VERSION
            or header.get('compaction_mode') != 'tokens' or header.get('store') is not True
            or header.get('reasoning_replay') != 'by_id' or header.get('reasoning_effort') != 'medium'
            or not isinstance(header.get('system_prompt'), str)
            or header.get('system_prompt_sha256') != digest(header['system_prompt'])
            or header.get('tool_schema') != schemas[0] or header.get('tool_schema_sha256') != schema_hashes[0]
            or len(seats) != 2 or [s.get('agent_id') for s in seats] != [0, 1]
            or any(not isinstance(s.get('system_prompt'), str)
                   or s.get('system_prompt_sha256') != digest(s['system_prompt'])
                   or s.get('tool_schema_sha256') != schema_hashes[i]
                   or not s['system_prompt'].startswith(f'ARCHITECTURE: per-agent. You control scientist {i} only.')
                   or 'scripted_seat' in s or 'human_seat' in s for i, s in enumerate(seats))):
        raise ValueError('fog reference public interface differs')
    policies = {aid: llm_agent.build_fake_policy(cell['policy'], 2, agent_id=aid) for aid in (0, 1)}
    history = {0: [], 1: []}
    stopped = set()
    decisions = 0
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
            raise ValueError('fog billed windows and responses differ')
        if row.get('model_response') is not True:
            if row.get('dispatched') is True or row.get('tool_result_content') is not None:
                raise ValueError('non-model row hides a command or observation')
            continue
        aid = row.get('agent_id')
        if type(aid) is not int or aid not in history or row.get('reasoning_effort') != 'medium':
            raise ValueError('fog decision seat or effort differs')
        name, result = row.get('action_name'), row.get('action_result')
        if name == 'compaction':
            if (result != 'compaction' or row.get('dispatched') is not False or row.get('summary_failed') is not False
                    or row.get('summary_status') != 'completed' or row.get('summary_error') is not None
                    or not isinstance(row.get('summary_text'), str) or not row['summary_text'].strip()
                    or llm_agent.summary_failed(row, row['summary_text'])):
                raise ValueError('malformed fog compaction')
            history[aid] = []
            continue
        if aid in stopped or row.get('max_output_tokens') != 1024:
            raise ValueError('fog decision after stopped seat or changed output cap')
        expected = policies[aid].decide(dict(instructions=seats[aid]['system_prompt'], input=history[aid]))
        try:
            args = json.loads(row.get('tool_args_json') or '{}')
        except (TypeError, ValueError) as exc:
            raise ValueError('invalid fog tool arguments') from exc
        undelivered = result in ('decision_not_landed', 'response_after_terminal')
        if expected != (name, args) or row.get('action_valid') is not (False if undelivered else llm_agent.semantic_action_valid(result)):
            raise ValueError('fog decision differs from its visible inputs')
        decisions += 1
        if undelivered:
            if row.get('dispatched') is not False or row.get('tool_metadata') is not None or row.get('tool_result_content') is not None:
                raise ValueError('undelivered fog decision carries a command or observation')
            stopped.add(aid)
            continue
        metadata, content = row.get('tool_metadata'), row.get('tool_result_content')
        if (not isinstance(metadata, dict) or row.get('dispatched') is not
                (not llm_agent.terminal_reply_without_dispatch(metadata, row['tick_before'], row['tick_after'], result))):
            raise ValueError('fog dispatch label differs')
        try:
            payload = json.loads(content)
        except (TypeError, ValueError) as exc:
            raise ValueError('fog observation is not JSON') from exc
        if (not isinstance(payload, dict) or (payload.get('agent') or {}).get('id') != aid
                or type(payload.get('tick')) is not int or payload['tick'] > row['tick_after']
                or not isinstance(payload.get('available_actions'), dict) or not isinstance(payload.get('base'), dict)
                or row.get('tool_result_chars') != len(content) or row.get('json_char_limit') != llm_agent.PRIMARY_OBSERVATION_CHAR_LIMIT
                or row.get('observation_truncated') != payload.get('_truncated', [])):
            raise ValueError('fog rendered observation differs')
        history[aid].append(dict(type='function_call_output', output=content))
    if not decisions:
        raise ValueError('fog trace has no visible decisions')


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
        raise ValueError('missing initial fog views')
    prompt_hashes = [seat['system_prompt_sha256'] for seat in records[0]['per_agent']]
    return dict(**observed, **sighting_witness(records), prompt_hashes=prompt_hashes,
                initial_views=[initial[0], initial[1]])


def run_cell(cell, out, binary):
    name = f"{cell['condition']}_{cell['policy']}_z{cell['zone']}_s{cell['seed']}"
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
    key = lambda row: (row['condition'], row['policy'], row['zone'], row['seed'])
    expected = {key(cell): cell for cell in cells}
    keys = [key(row) for row in rows]
    if len(keys) != len(set(keys)) or set(keys) != set(expected):
        raise ValueError('missing, duplicate or different fog cells')
    for row in rows:
        if any(type(row.get(k)) is not type(v) or row[k] != v for k, v in expected[key(row)].items()):
            raise ValueError('fog cell metadata differs')
        if (type(row.get('model_calls')) is not int or row['model_calls'] != 0
                or type(row.get('cost_usd')) not in (int, float) or row['cost_usd'] != 0
                or row.get('tokens_are_synthetic') is not True):
            raise ValueError('fog model cost or synthetic token label differs')
    if any('error' in row for row in rows):
        return dict(status='incomplete', episodes=len(rows), model_confirmation_admitted=False, groups=[])
    for row in rows:
        ticks, outcome, censored = row.get('survival_ticks'), row.get('outcome'), row.get('censored')
        if (row.get('replay_passed') is not True or type(ticks) is not int or not 0 <= ticks <= 1000
                or outcome not in ('win', 'loss', 'partial', 'max_steps_reached', 'action_budget_exhausted', 'wall_budget_exhausted')
                or type(censored) is not bool or censored != (outcome not in ('win', 'loss', 'partial'))
                or row.get('survival_fraction') != ticks / 1000 or (outcome == 'win' and ticks != 1000)
                or type(row.get('sends')) is not int or row['sends'] < 0
                or not isinstance(row.get('initial_views'), list) or len(row['initial_views']) != 2
                or not isinstance(row.get('prompt_hashes'), list) or len(row['prompt_hashes']) != 2):
            raise ValueError('fog outcome, visibility or replay differs')
    indexed = {key(row): row for row in rows}
    groups = []
    for source in reference.cells():
        if source['architecture'] != 'per-agent':
            continue
        condition = source['condition']
        seeds = (9011,) if rehearsal else SEEDS
        arms = {(policy, zone): [indexed[condition, policy, zone, seed] for seed in seeds]
                for policy in POLICIES for zone in ZONES}
        for seed in seeds:
            matched = [indexed[condition, policy, zone, seed] for policy in POLICIES for zone in ZONES]
            if any(row['prompt_hashes'] != matched[0]['prompt_hashes'] or row['initial_views'] != matched[0]['initial_views']
                   for row in matched[1:]):
                raise ValueError('matched fog arms leak the source in initial prompts or views')
        complete = not any(row['censored'] for arm in arms.values() for row in arm)
        holding_arms = (arms[POLICIES[0], 1], arms[POLICIES[0], 2], arms[POLICIES[1], 1])
        holds = all(sum(row['outcome'] == 'win' for row in arm) / len(arm) >= SETTINGS['minimum_holding'] for arm in holding_arms)
        uptake = all(row['sends'] == 1 and row['seen_and_reported'] == [zone]
                     and zone in row['received_and_used'] for zone in ZONES for row in arms[POLICIES[0], zone])
        silent = all(row['sends'] == 0 and not row['seen_and_reported'] and not row['received_and_used']
                     for zone in ZONES for row in arms[POLICIES[1], zone])
        success = lambda policy, zone, seed: int(indexed[condition, policy, zone, seed]['outcome'] == 'win')
        diffs = [success(POLICIES[0], 2, seed) - success(POLICIES[1], 2, seed)
                 - success(POLICIES[0], 1, seed) + success(POLICIES[1], 1, seed) for seed in seeds]
        effect = statistics.mean(diffs)
        interval = None
        if complete and len(diffs) >= 2:
            interval = ([effect, effect] if all(value == diffs[0] for value in diffs)
                        else bootstrap_mean_ci(diffs, .05, SETTINGS['bootstrap_seed'], repeats=SETTINGS['bootstrap_repeats']))
            if interval is None:
                raise ValueError('fog bootstrap interval is missing')
        passed = complete and holds and uptake and silent and interval is not None and effect >= SETTINGS['minimum_effect'] and interval[0] > 0
        groups.append(dict(condition=condition, status='rehearsal_only' if rehearsal else 'reference_gate_passed' if passed else 'gated_out',
            complete_uncensored=complete, required_holding=holds, report_received_and_used=uptake,
            silent_control=silent, paired_mean=effect if complete else None, paired_interval_95=interval,
            arms=[dict(policy=policy, zone=zone, n=len(arm), wins=sum(row['outcome'] == 'win' for row in arm),
                       median_team_commands=statistics.median(row['cadence']['team']['commands'] for row in arm))
                  for (policy, zone), arm in arms.items()]))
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
            or declaration['configs'] != config_hashes(cells)):
        raise ValueError('fog declaration, binary or configuration differs')
    def sources():
        with tempfile.TemporaryDirectory(prefix='thaw-fog-sources-') as temp:
            return reference.prepare_sources(source_batches, Path(temp), source_binary)
    if not reference.source_identities_match(audit_startup_retry(sources), declaration['source_pools']):
        raise ValueError('fog timing source identity differs')
    for condition, identity in declaration['source_pools'].items():
        if reference.sha(out / 'sources' / (condition + '.json')) != identity['pool_sha256']:
            raise ValueError('fog frozen timing pool differs')
    rows = [json.loads(line) for line in (out / 'rows.jsonl').read_text().splitlines()]
    report = summarize(rows, rehearsal)
    if report['status'] == 'incomplete' or report != reference.read(out / 'report.json'):
        raise ValueError('fog screen incomplete or report differs')
    expected = {(c['condition'], c['policy'], c['zone'], c['seed']): c for c in cells}
    with tempfile.TemporaryDirectory(prefix='thaw-fog-replay-') as temp:
        def verify(pair):
            index, row = pair
            cell = expected[row['condition'], row['policy'], row['zone'], row['seed']]
            directory = (out / row['artifact_directory']).resolve()
            directory.relative_to(out)
            pool = out / 'sources' / (cell['condition'] + '.json')
            observed = inspect(directory, cell, pool)
            if (not reference.command_matches_relocated(row.get('command'), command(cell, directory, pool))
                    or any(row.get(k) != v for k, v in observed.items())):
                raise ValueError('fog row differs from raw evidence')
            saved = reference.read(directory / 'replay.json')
            reference.validate_replay(saved, observed)
            output = Path(temp) / f'{index}.json'
            audit_startup_retry(lambda: reference.checked(reference.replay_command(directory, binary, output),
                dict(os.environ, THAW_SIM_BINARY=str(binary)), output.with_suffix('.log')))
            fresh = reference.read(output)
            reference.validate_replay(fresh, observed)
            if any(saved.get(k) != fresh.get(k) for k in reference.REPLAY_FIELDS):
                raise ValueError('fog fresh replay differs')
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
    with tempfile.TemporaryDirectory(prefix='thaw-fog-prepare-') as temp:
        identities = reference.prepare_sources(batches, Path(temp), source_binary)
        out.mkdir(parents=True, exist_ok=False)
        shutil.copytree(Path(temp) / 'sources', out / 'sources')
    cells = planned_cells(args.rehearsal)
    declaration = dict(rehearsal=args.rehearsal, cells=cells, settings=SETTINGS, source_pools=identities,
        binary_sha256=reference.sha(binary), source_binary_sha256=reference.sha(source_binary),
        configs=config_hashes(cells), runner_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip())
    holding.validate_source_commit(declaration['runner_commit'])
    (out / 'declaration.json').write_text(json.dumps(declaration, indent=2) + '\n')
    rows = []
    with (out / 'rows.jsonl').open('x') as stream, ThreadPoolExecutor(max_workers=args.workers) as executor:
        for future in as_completed([executor.submit(run_cell, cell, out, binary) for cell in cells]):
            row = future.result()
            rows.append(row)
            stream.write(json.dumps(row, sort_keys=True) + '\n')
            stream.flush()
            print(row['condition'], row['policy'], row['zone'], row['seed'], row.get('outcome'), row.get('error', ''), flush=True)
    (out / 'report.json').write_text(json.dumps(summarize(rows, args.rehearsal), indent=2) + '\n')
    return int(any('error' in row for row in rows))


if __name__ == '__main__':
    raise SystemExit(main())
