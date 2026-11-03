#!/usr/bin/env python3
"""Free, matched shared-cache spoilage calibration with public-input teams."""
from __future__ import annotations

import argparse
from copy import deepcopy
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import math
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

SEEDS = tuple(range(4001, 4031))
POLICIES = ('storage-handoff-watch', 'storage-handoff-delay')
WORLDS = ('off', 'on')
SETTINGS = dict(rate=8, minimum_effect=.20, minimum_holding=.90,
                bootstrap_seed=14001, bootstrap_repeats=2000,
                model_confirmation_admitted=False)

def validate_storage_decisions(records,cell, *, economy=True, persistent=False, task_brief=None):
    """Reconstruct every decision from the preceding rendered result.

    Provider compaction removes the old tool history: its first following
    decision has no JSON result and must pay for Observe again. This validates
    internal consistency and the frozen source/interface, not authenticity of
    unsigned raw observations.
    """
    header=records[0]
    config_path=llm_agent.config_path_of(cell['config'])
    with config_path.open('rb') as stream:
        config=tomllib.load(stream)
    params=config.get('params',{})
    tools=llm_agent.build_tools(2,synchronous=True,sync_tool_mode='nonblocking',latency_replay=True,
        controlled_agent_id=0,gather_duration=params.get('gather_duration',15),
        process_duration=params.get('process_duration',30),economy=economy)
    digest=lambda value:hashlib.sha256(value.encode()).hexdigest()
    tool_sha=digest(json.dumps(tools,sort_keys=True,separators=(',',':')))
    if (header.get('economy_tools', False) is not economy or header.get('reasoning_effort')!='medium'
            or header.get('mechanics_in_system_prompt') is not True
            or header.get('compaction_mode')!='tokens' or header.get('store') is not True
            or header.get('reasoning_replay')!='by_id' or header.get('tick_rate')!=2
            or header.get('observation_char_limit')!=llm_agent.PRIMARY_OBSERVATION_CHAR_LIMIT
            or header.get('observation_instrument_version')!=llm_agent.OBSERVATION_INSTRUMENT_VERSION
            or header.get('world_details',False) is not cell.get('world_details',False)
            or header.get('tool_schema')!=tools or header.get('tool_schema_sha256')!=tool_sha
            or header.get('config_sha256')!=reference.sha(config_path)
            or not isinstance(header.get('system_prompt'),str)
            or header.get('system_prompt_sha256')!=digest(header['system_prompt'])):
        raise ValueError('storage frozen model interface differs')
    seats=header.get('per_agent')
    scripted = cell.get('scripted_collector', False) is True
    if persistent and scripted:
        raise ValueError('persistent reference validation does not support a scripted collector')
    seat_tool_shas=[digest(json.dumps(llm_agent.build_tools(2,synchronous=True,sync_tool_mode='nonblocking',
        latency_replay=True,controlled_agent_id=aid,gather_duration=params.get('gather_duration',15),
        process_duration=params.get('process_duration',30),economy=economy),sort_keys=True,separators=(',',':'))) for aid in (0,1)]
    if (not isinstance(seats,list) or [s.get('agent_id') for s in seats]!=[0,1]
            or seats[0].get('system_prompt_sha256')!=header['system_prompt_sha256']
            or any(s.get('tool_schema_sha256')!=seat_tool_shas[i]
                   or s.get('scripted_seat') != ('storage-handoff-collector' if scripted and i == 0 else None)
                   or 'human_seat' in s
                   or not isinstance(s.get('system_prompt'),str)
                   or s.get('system_prompt_sha256')!=digest(s['system_prompt'])
                   or not s['system_prompt'].startswith(f'ARCHITECTURE: per-agent. You control scientist {i} only.')
                   for i,s in enumerate(seats))):
        raise ValueError('storage per-scientist interfaces differ')
    if task_brief is not None:
        block = llm_agent.task_brief_block(task_brief)
        if any(seat['system_prompt'].count(block) != 1 for seat in seats):
            raise ValueError('reference shared task brief differs')
    policies = ({aid: llm_agent.build_fake_policy(cell['policy'], 2, agent_id=aid) for aid in (0, 1)}
                if persistent else {})
    history={0:[],1:[]};stopped=set();decisions=0
    for index, row in enumerate(records[1:], start=1):
        previous = records[index - 1]
        final = records[-1]
        clipped_response = (row.get('action_result') == 'response_after_terminal'
            and row.get('model_response') is True and row.get('clock_billed') is False
            and row.get('clock_input') is None and row.get('latency_advanced_ticks') == 0
            and previous.get('action_name') == 'compaction'
            and previous.get('agent_id') == row.get('agent_id')
            and (previous.get('clock_input') or {}).get('terminal_clipped') is True
            and previous.get('tick_after') == row.get('tick_before') == row.get('tick_after')
            and final.get('action_name') == 'terminal_state'
            and final.get('tick_after') == row.get('tick_after'))
        scripted_response = (scripted and row.get('agent_id') == 0 and row.get('model_response') is True
            and row.get('clock_billed') is False and row.get('clock_input') is None
            and row.get('latency_advanced_ticks') == 0 and row.get('provider') == 'fake'
            and row.get('tokens_prompt') == 0 and row.get('tokens_completion') == 0
            and (row.get('tokens_cached') or 0) == 0 and (row.get('tokens_cache_write') or 0) == 0)
        if scripted and row.get('agent_id') == 0 and row.get('model_response') is True and not scripted_response:
            raise ValueError('scripted collector carries a model charge or usage')
        if not clipped_response and not scripted_response and ((row.get('clock_billed') is True)!=(row.get('model_response') is True)):
            raise ValueError('storage billed windows and model responses disagree')
        if row.get('model_response') is not True:
            if row.get('dispatched') is True or row.get('tool_result_content') is not None:
                raise ValueError('storage non-model row hides a command or visible result')
            continue
        aid=row.get('agent_id')
        if type(aid) is not int or aid not in history or row.get('reasoning_effort')!='medium':
            raise ValueError('storage decision seat or reasoning effort differs')
        name=row.get('action_name');result=row.get('action_result')
        if name=='compaction':
            if (result!='compaction' or row.get('dispatched') is not False
                    or row.get('summary_failed') is not False or row.get('summary_status')!='completed'
                    or row.get('summary_error') is not None
                    or not isinstance(row.get('summary_text'),str) or not row['summary_text'].strip()
                    or llm_agent.summary_failed(row,row['summary_text'])):
                raise ValueError('malformed storage summary boundary')
            history[aid]=[]
            continue
        if aid in stopped or row.get('max_output_tokens')!=1024:
            raise ValueError('storage decision follows a stopped seat or changes its output cap')
        inputs=history[aid]
        policy = 'storage-handoff-collector' if scripted and aid == 0 else cell['policy']
        actor = policies[aid] if persistent else llm_agent.build_fake_policy(policy,2,agent_id=aid)
        expected=actor.decide(
            dict(instructions=seats[aid]['system_prompt'],input=inputs))
        try:args=json.loads(row.get('tool_args_json') or '{}')
        except (TypeError,ValueError) as exc:raise ValueError('invalid storage tool arguments') from exc
        undelivered=result in ('decision_not_landed','response_after_terminal')
        if expected!=(name,args) or row.get('action_valid') is not (
                False if undelivered else llm_agent.semantic_action_valid(result)):
            raise ValueError('storage decision differs from its visible inputs or validity')
        decisions+=1
        if undelivered:
            if (row.get('dispatched') is not False or row.get('tool_metadata') is not None
                    or row.get('tool_result_content') is not None):
                raise ValueError('storage undelivered response contains a dispatch or result')
            stopped.add(aid)
            continue
        metadata=row.get('tool_metadata')
        if not isinstance(metadata,dict) or row.get('dispatched') is not (
                not llm_agent.terminal_reply_without_dispatch(metadata,row['tick_before'],row['tick_after'],result)):
            raise ValueError('storage dispatch label differs from its tool metadata')
        content=row.get('tool_result_content')
        try:payload=json.loads(content)
        except (TypeError,ValueError) as exc:raise ValueError('storage visible tool result is not JSON') from exc
        if (not isinstance(payload,dict) or not isinstance(payload.get('agent'),dict)
                or payload['agent'].get('id')!=aid or type(payload.get('tick')) is not int
                or payload['tick']>row['tick_after'] or not isinstance(payload.get('available_actions'),dict)
                or not isinstance(payload.get('base'),dict)
                or row.get('tool_result_chars')!=len(content)
                or row.get('json_char_limit')!=llm_agent.PRIMARY_OBSERVATION_CHAR_LIMIT
                or row.get('observation_truncated')!=payload.get('_truncated',[])):
            raise ValueError('storage rendered observation or render metadata differs')
        history[aid].append(dict(type='function_call_output',output=content))
    if not decisions:raise ValueError('storage trace has no model-visible decisions')



def planned_cells(rehearsal=False):
    seeds = (9005,) if rehearsal else SEEDS
    return [dict(**source, config='cache_handoff_spoilage_' + world + '_dev',
                 policy=policy, world=world, world_details=True, scenario=True,
                 rate=8, seed=seed, sampler_seed=seed + 7000,
                 max_steps=40 if rehearsal else 1000)
            for source in reference.cells() if source['architecture'] == 'per-agent'
            for policy in POLICIES for world in WORLDS for seed in seeds]


def command(cell, directory, pool):
    return reference.command(cell, directory, pool) + ['--economy-tools']


def cache_witness(records):
    """A public quantity drop before taking stock demonstrates spoilage."""
    stores = [(index, row) for index, row in enumerate(records)
              if row.get('action_name') == 'store_raw'
              and row.get('action_result') == 'success' and row.get('dispatched') is True]
    observations = []
    prior_takes = []
    ordered = True
    for index, row in enumerate(records):
        if row.get('action_name') == 'take_raw' and row.get('dispatched') is True:
            if row.get('agent_id') == 1:
                break
            if row.get('action_result') == 'success':
                prior_takes.append(row)
        if len(stores) != 1 or index <= stores[0][0]:
            continue
        if row.get('agent_id') != 1 or not row.get('tool_result_content'):
            continue
        obs = json.loads(row['tool_result_content'])
        cache = obs.get('raw_cache')
        if not isinstance(cache, dict) or not isinstance(cache.get('slots'), list):
            continue
        slots = cache['slots']
        stock = next((slot for slot in slots if slot.get('item_type') == 'GeothermalOre'), None)
        if stock is not None:
            quantity = stock.get('quantity')
        elif observations and all(slot.get('item_type') is None for slot in slots):
            # An explicit empty cache after an observed stack is a zero;
            # an omitted cache is not an observation of its contents.
            quantity = 0
        else:
            continue
        tick = obs.get('tick')
        if (type(tick) is not int or type(stores[0][1].get('tick_after')) is not int
                or tick < stores[0][1]['tick_after']
                or type(quantity) is not int or quantity < 0
                or (observations and tick < observations[-1][0])
                or (observations and tick == observations[-1][0] and quantity != observations[-1][1])):
            ordered = False
        elif not observations or tick > observations[-1][0]:
            observations.append((tick, quantity))
    drop = next(((a, b) for a, b in zip(observations, observations[1:])
                 if b[1] < a[1]), None)
    valid = bool(drop and ordered and len(stores) == 1 and not prior_takes)
    return dict(observed_loss_before_take=valid,
                loss_readings=[list(a) for a in drop] if valid else None, successful_stores=len(stores))

def inspect(directory, cell, pool):
    records = [json.loads(line) for line in (directory / 'trace.jsonl').read_text().splitlines()]
    return dict(**holding.inspect(directory, cell, pool, decision_validator=validate_storage_decisions),
                **cache_witness(records))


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
    wanted = {key(c): c for c in cells}
    keys = [key(row) for row in rows]
    if len(keys) != len(set(keys)) or set(keys) != set(wanted):
        raise ValueError('missing, duplicate or different storage cells')
    for row in rows:
        if any(type(row.get(k)) is not type(v) or row[k] != v for k, v in wanted[key(row)].items()):
            raise ValueError('storage cell metadata differs')
        if (type(row.get('model_calls')) is not int or row['model_calls'] != 0
                or type(row.get('cost_usd')) not in (int, float) or not math.isfinite(row['cost_usd'])
                or row['cost_usd'] != 0 or row.get('tokens_are_synthetic') is not True):
            raise ValueError('storage cost or synthetic token label differs')
    if any('error' in row for row in rows):
        return dict(status='incomplete', episodes=len(rows), model_confirmation_admitted=False, groups=[])
    for row in rows:
        if (row.get('replay_passed') is not True or type(row.get('observed_loss_before_take')) is not bool
                or row.get('outcome') not in
                ('win', 'loss', 'partial', 'max_steps_reached', 'action_budget_exhausted', 'wall_budget_exhausted')
                or type(row.get('survival_ticks')) is not int or not 0 <= row['survival_ticks'] <= 1000
                or type(row.get('survival_fraction')) not in (int, float)
                or not math.isfinite(row['survival_fraction'])
                or row['survival_fraction'] != row['survival_ticks'] / 1000
                or (row['outcome'] == 'win' and row['survival_ticks'] != 1000)
                or type(row.get('censored')) is not bool
                or row['censored'] != (row['outcome'] not in ('win', 'loss', 'partial'))):
            raise ValueError('storage outcome, censoring or replay differs')
    indexed = {key(row): row for row in rows}
    groups = []
    for source in reference.cells():
        if source['architecture'] != 'per-agent':
            continue
        condition = source['condition']
        seeds = (9005,) if rehearsal else SEEDS
        arms = {(p, w): [indexed[condition, p, w, s] for s in seeds] for p in POLICIES for w in WORLDS}
        complete = not any(r['censored'] for arm in arms.values() for r in arm)
        holding_arms = [arms[POLICIES[0], 'on'], arms[POLICIES[0], 'off'], arms[POLICIES[1], 'off']]
        holds = all(sum(r['outcome'] == 'win' for r in arm) / len(arm) >= SETTINGS['minimum_holding']
                    for arm in holding_arms)
        witnesses = all(r['observed_loss_before_take'] for p in POLICIES for r in arms[p, 'on'])
        success = lambda p, w, seed: int(indexed[condition, p, w, seed]['outcome'] == 'win')
        differences = [success(POLICIES[0], 'on', s) - success(POLICIES[1], 'on', s)
                       - success(POLICIES[0], 'off', s) + success(POLICIES[1], 'off', s) for s in seeds]
        effect = statistics.mean(differences)
        interval = None
        if complete and len(differences) >= 2:
            if all(value == differences[0] for value in differences):
                interval = [effect, effect]
            else:
                interval = bootstrap_mean_ci(differences, .05, SETTINGS['bootstrap_seed'],
                                             repeats=SETTINGS['bootstrap_repeats'])
                if interval is None:
                    raise ValueError('storage bootstrap interval is missing')
        passed = (complete and holds and witnesses and interval is not None
                  and effect >= SETTINGS['minimum_effect'] and interval[0] > 0)
        groups.append(dict(condition=condition,
            status='rehearsal_only' if rehearsal else 'reference_gate_passed' if passed else 'gated_out',
            complete_uncensored=complete, required_holding=holds, public_loss_witnesses=witnesses,
            paired_mean=effect if complete else None, paired_interval_95=interval,
            arms=[dict(policy=p, world=w, n=len(arm), wins=sum(r['outcome'] == 'win' for r in arm),
                       witnessed_loss=sum(r['observed_loss_before_take'] for r in arm),
                       median_team_commands=statistics.median(r['cadence']['team']['commands'] for r in arm))
                  for (p, w), arm in arms.items()]))
    return dict(status='rehearsal_complete' if rehearsal else 'reference_screen_complete', episodes=len(rows),
                model_calls=0, cost_usd=0, model_confirmation_admitted=False,
                all_reference_gates_passed=bool(groups) and all(g['status'] == 'reference_gate_passed' for g in groups), groups=groups)


def config_hashes(cells):
    return {name: reference.sha(ROOT / 'episodes' / (name + '.toml'))
            for name in sorted({cell['config'] for cell in cells})}



def audit_startup_retry(operation):
    """Retain and retry only an info-handshake timeout during verification."""
    for attempt in range(3):
        try:
            return operation()
        except ValueError as exc:
            message = str(exc)
            if ('zmq.error.Again' not in message or 'request_info' not in message
                    or attempt == 2):
                raise
            print(f'audit startup attempt {attempt + 1} failed: {message}', file=sys.stderr, flush=True)



def validate_interval_correction(out, report):
    """Only expose constant bootstrap intervals; do not alter outcomes or gates."""
    original = reference.read(out / 'report.json')
    restored = deepcopy(report)
    if len(restored.get('groups', [])) != len(original.get('groups', [])):
        raise ValueError('storage correction changes groups')
    for current, prior in zip(restored['groups'], original['groups']):
        if prior.get('paired_interval_95') is None:
            effect = current.get('paired_mean')
            if current.get('paired_interval_95') != [effect, effect]:
                raise ValueError('storage correction changes a nonconstant interval')
            current['paired_interval_95'] = None
    if restored != original:
        raise ValueError('storage correction changes outcomes or gates')


def correct_report(out):
    """Retain the original report and explicitly write its degenerate intervals."""
    declaration = reference.read(out / 'declaration.json')
    if declaration.get('rehearsal') is not False:
        raise ValueError('interval correction requires the completed screen')
    rows = [json.loads(line) for line in (out / 'rows.jsonl').read_text().splitlines()]
    report = summarize(rows)
    if report['status'] != 'reference_screen_complete':
        raise ValueError('interval correction requires a complete screen')
    validate_interval_correction(out, report)
    destination = out / 'corrected'
    destination.mkdir(exist_ok=False)
    (destination / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    record = dict(original_report_sha256=reference.sha(out / 'report.json'),
                  rows_sha256=reference.sha(out / 'rows.jsonl'),
                  correction_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                  reason='Report the degenerate percentile bootstrap interval explicitly.')
    (destination / 'correction.json').write_text(json.dumps(record, indent=2) + '\n')
    return report


def check(out, binary, source_binary, workers, corrected=False, source_batches=None):
    declaration = reference.read(out / 'declaration.json')
    rehearsal = declaration['rehearsal']
    cells = planned_cells(rehearsal)
    holding.validate_source_commit(declaration['runner_commit'])
    if (type(rehearsal) is not bool or declaration['cells'] != cells or declaration['settings'] != SETTINGS
            or declaration['binary_sha256'] != reference.sha(binary)
            or declaration['source_binary_sha256'] != reference.sha(source_binary)
            or declaration['configs'] != config_hashes(cells)):
        raise ValueError('storage declaration, binary or configurations differ')
    batches = (source_batches if source_batches is not None else
               sorted({Path(identity['source_batch']) for identity in declaration['source_pools'].values()}))
    def verify_sources():
        with tempfile.TemporaryDirectory(prefix='thaw-storage-sources-') as temp:
            return reference.prepare_sources(batches, Path(temp), source_binary)
    if not reference.source_identities_match(audit_startup_retry(verify_sources), declaration['source_pools']):
        raise ValueError('storage timing source identity differs')
    for condition, identity in declaration['source_pools'].items():
        if reference.sha(out / 'sources' / (condition + '.json')) != identity['pool_sha256']:
            raise ValueError('storage frozen timing pool differs')
    rows = [json.loads(line) for line in (out / 'rows.jsonl').read_text().splitlines()]
    report = summarize(rows, rehearsal)
    report_path = out / 'corrected' / 'report.json' if corrected else out / 'report.json'
    if corrected:
        record = reference.read(out / 'corrected' / 'correction.json')
        if (record.get('original_report_sha256') != reference.sha(out / 'report.json')
                or record.get('rows_sha256') != reference.sha(out / 'rows.jsonl')):
            raise ValueError('storage correction identity differs')
        validate_interval_correction(out, report)
    if report['status'] == 'incomplete' or report != reference.read(report_path):
        raise ValueError('storage screen incomplete or report differs')
    expected = {(c['condition'], c['policy'], c['world'], c['seed']): c for c in cells}
    with tempfile.TemporaryDirectory(prefix='thaw-storage-replay-') as temp:
        def verify(pair):
            index, row = pair
            cell = expected[row['condition'], row['policy'], row['world'], row['seed']]
            directory = (out / row['artifact_directory']).resolve()
            directory.relative_to(out)
            pool = out / 'sources' / (cell['condition'] + '.json')
            observed = inspect(directory, cell, pool)
            if (not reference.command_matches_relocated(row.get('command'), command(cell, directory, pool))
                    or any(row.get(k) != v for k, v in observed.items())):
                raise ValueError('storage row differs from raw evidence')
            saved = reference.read(directory / 'replay.json')
            reference.validate_replay(saved, observed)
            output = Path(temp) / f'{index}.json'
            audit_startup_retry(lambda: reference.checked(reference.replay_command(directory, binary, output),
                dict(os.environ, THAW_SIM_BINARY=str(binary)), output.with_suffix('.log')))
            fresh = reference.read(output)
            reference.validate_replay(fresh, observed)
            if any(saved.get(k) != fresh.get(k) for k in reference.REPLAY_FIELDS):
                raise ValueError('storage fresh replay differs')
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
    parser.add_argument('--correct-report', action='store_true')
    parser.add_argument('--corrected', action='store_true')
    parser.add_argument('--workers', type=int, default=2)
    args = parser.parse_args(argv)
    if args.workers < 1:
        parser.error('workers must be positive')
    if args.plan_only:
        print(json.dumps(planned_cells(args.rehearsal), indent=2))
        return 0
    out, binary, source_binary = args.out_dir.resolve(), args.sim_binary.resolve(), args.source_sim_binary.resolve()
    if args.check and args.correct_report:
        parser.error('--check and --correct-report are mutually exclusive')
    if args.corrected and not args.check:
        parser.error('--corrected requires --check')
    if args.correct_report:
        print(json.dumps(correct_report(out), indent=2))
        return 0
    if args.check:
        print(json.dumps(check(out, binary, source_binary, args.workers, corrected=args.corrected,
                               source_batches=[p.resolve() for p in args.source_batch]), indent=2))
        return 0
    if out.exists():
        raise FileExistsError(out)
    with tempfile.TemporaryDirectory(prefix='thaw-storage-prepare-') as temp:
        identities = reference.prepare_sources([p.resolve() for p in args.source_batch], Path(temp), source_binary)
        out.mkdir(parents=True, exist_ok=False)
        shutil.copytree(Path(temp) / 'sources', out / 'sources')
    cells = planned_cells(args.rehearsal)
    declaration = dict(rehearsal=args.rehearsal, cells=cells, settings=SETTINGS, source_pools=identities,
        binary_sha256=reference.sha(binary), source_binary_sha256=reference.sha(source_binary),
        configs=config_hashes(cells), runner_commit=subprocess.check_output(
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
