#!/usr/bin/env python3
"""Public-input checks for a commander and separate-scientist weather bridge."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / 'tools/baselines')]

import llm_agent
from tools.experiments import run_observed_latency_reference as reference


def validate_commander_decisions(records, cell):
    """Reconstruct each choice from the recorded public conversation.

    This checks the controller's information boundary and the input instrument;
    it does not authenticate unsigned rendered observations by itself.
    """
    header = records[0]
    config_path = llm_agent.config_path_of(cell['config'])
    with config_path.open('rb') as stream:
        params = tomllib.load(stream).get('params', {})
    tools = llm_agent.build_tools(2, synchronous=True, sync_tool_mode='nonblocking',
        latency_replay=True, gather_duration=params.get('gather_duration', 15),
        process_duration=params.get('process_duration', 30))
    digest = lambda text: hashlib.sha256(text.encode()).hexdigest()
    schema = json.dumps(tools, sort_keys=True, separators=(',', ':'))
    prompt = header.get('system_prompt')
    if (header.get('architecture') != 'centralized' or header.get('agent_count') != 2
            or header.get('reference_policy') != cell['policy']
            or header.get('reasoning_effort') != 'medium'
            or header.get('mechanics_in_system_prompt') is not True
            or header.get('compaction_mode') != 'tokens' or header.get('store') is not True
            or header.get('reasoning_replay') != 'by_id' or header.get('tick_rate') != 2
            or header.get('world_details') is not True
            or header.get('observation_char_limit') != llm_agent.PRIMARY_OBSERVATION_CHAR_LIMIT
            or header.get('observation_instrument_version') != llm_agent.OBSERVATION_INSTRUMENT_VERSION
            or header.get('tool_schema') != tools or header.get('tool_schema_sha256') != digest(schema)
            or header.get('config_sha256') != reference.sha(config_path)
            or not isinstance(prompt, str) or header.get('system_prompt_sha256') != digest(prompt)):
        raise ValueError('commander public interface differs')
    history = []
    stopped = False
    decisions = 0
    for index, row in enumerate(records[1:], start=1):
        # The combined request may return after its summary charge hits the
        # terminal tick. Its response has usage but no remaining clock to bill.
        previous = records[index - 1]
        following = records[index + 1] if index + 1 < len(records) else {}
        post_terminal = (row.get('action_result') == 'response_after_terminal'
            and row.get('model_response') is True and row.get('clock_billed') is False
            and row.get('clock_input') is None and row.get('latency_advanced_ticks') == 0
            and previous.get('action_name') == 'compaction'
            and (previous.get('clock_input') or {}).get('terminal_clipped') is True
            and previous.get('tick_after') == row.get('tick_before') == row.get('tick_after')
            and following.get('action_name') == 'terminal_state'
            and following.get('tick_after') == row.get('tick_after'))
        if not post_terminal and (row.get('clock_billed') is True) != (row.get('model_response') is True):
            raise ValueError('commander billed windows and responses disagree')
        if row.get('model_response') is not True:
            if row.get('dispatched') is True or row.get('tool_result_content') is not None:
                raise ValueError('commander non-model row contains a command or result')
            continue
        name, result = row.get('action_name'), row.get('action_result')
        if row.get('reasoning_effort') != 'medium':
            raise ValueError('commander reasoning effort differs')
        if name == 'compaction':
            if (result != 'compaction' or row.get('dispatched') is not False
                    or row.get('summary_failed') is not False or row.get('summary_status') != 'completed'
                    or row.get('summary_error') is not None
                    or not isinstance(row.get('summary_text'), str) or not row['summary_text'].strip()
                    or llm_agent.summary_failed(row, row['summary_text'])):
                raise ValueError('malformed commander summary boundary')
            history = []
            continue
        if stopped or row.get('max_output_tokens') != 1024:
            raise ValueError('commander decision follows a stopped controller or changes its cap')
        expected = llm_agent.build_fake_policy(cell['policy'], 2).decide(
            dict(instructions=prompt, input=history))
        try:
            args = json.loads(row.get('tool_args_json') or '{}')
        except (TypeError, ValueError) as exc:
            raise ValueError('invalid commander tool arguments') from exc
        undelivered = result in ('decision_not_landed', 'response_after_terminal')
        if (expected != (name, args) or row.get('action_valid') is not
                (False if undelivered else llm_agent.semantic_action_valid(result))):
            raise ValueError('commander decision differs from its visible inputs')
        decisions += 1
        if undelivered:
            if (row.get('dispatched') is not False or row.get('tool_metadata') is not None
                    or row.get('tool_result_content') is not None):
                raise ValueError('undelivered commander response contains a result')
            stopped = True
            continue
        aid = args.get('agent_id')
        metadata = row.get('tool_metadata')
        if (type(aid) is not int or aid not in (0, 1) or row.get('agent_id') != aid
                or not isinstance(metadata, dict) or row.get('dispatched') is not
                (not llm_agent.terminal_reply_without_dispatch(metadata, row['tick_before'], row['tick_after'], result))):
            raise ValueError('commander seat or dispatch label differs')
        content = row.get('tool_result_content')
        try:
            payload = json.loads(content)
        except (TypeError, ValueError) as exc:
            raise ValueError('commander visible tool result is not JSON') from exc
        if (not isinstance(payload, dict) or not isinstance(payload.get('agent'), dict)
                or payload['agent'].get('id') != aid or type(payload.get('tick')) is not int
                or payload['tick'] > row['tick_after'] or not isinstance(payload.get('available_actions'), dict)
                or not isinstance(payload.get('base'), dict) or row.get('tool_result_chars') != len(content)
                or row.get('json_char_limit') != llm_agent.PRIMARY_OBSERVATION_CHAR_LIMIT
                or row.get('observation_truncated') != payload.get('_truncated', [])):
            raise ValueError('commander rendered observation differs')
        history.append(dict(type='function_call_output', output=content))
    if not decisions:
        raise ValueError('commander trace has no model-visible decisions')

# This is a free scripted screen, not a model comparison. The fixed delays
# charge observations as well as actions; realized opportunities are measured.
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import os
import shutil
import statistics
import subprocess
import tempfile

from tools.experiments import run_observation_holding as holding
from tools.experiments import run_weather_supply as weather
from tools.experiments.analyze_level_matrix import bootstrap_mean_ci

SEEDS = tuple(range(3001, 3031))
SETTINGS = dict(rate=8, minimum_effect_ticks=1800, holding_min_ticks=16200,
                bootstrap_seed=10301, bootstrap_repeats=2000,
                model_confirmation_admitted=False)


def sources():
    practical = [dict(**c, regime='practical') for c in reference.cells()]
    controlled = [dict(**{**c, 'condition': 'fixed_' + c['condition']}, regime='controlled')
                  for c in reference.cells() if 'luna' in c['condition']]
    return practical + controlled


def planned_cells(rehearsal=False):
    seeds = (9008,) if rehearsal else SEEDS
    result = []
    for source in sources():
        names = (('surface-commander-weather', 'surface-commander-static')
                 if source['architecture'] == 'centralized' else ('surface-weather', 'surface-static'))
        for policy in names:
            for world in ('off', 'on'):
                for seed in seeds:
                    result.append(dict(**source, policy=policy, world=world,
                        config='weather_supply_level0_' + world, world_details=True,
                        rate=8, seed=seed, sampler_seed=seed + 7000,
                        max_steps=60 if rehearsal else 20000))
    return result


def fixed_pool(source):
    values = [1500.0 if source['architecture'] == 'centralized' else 3000.0]
    return dict(kind='injected_latency_draws', model=source['model'],
                source_architecture=source['architecture'], n=1, values_ms=values,
                values_sha256=hashlib.sha256(json.dumps(values, separators=(',', ':')).encode()).hexdigest())


def inspect(directory, cell, pool):
    validator = validate_commander_decisions if cell['architecture'] == 'centralized' else holding.validate_visible_decisions
    return dict(**holding.inspect(directory, cell, pool, decision_validator=validator),
                **weather.route_readouts(directory))


def run_cell(cell, out, binary):
    name = f"{cell['condition']}_{cell['policy']}_{cell['world']}_s{cell['seed']}"
    directory = out / 'artifacts' / name
    directory.mkdir(parents=True, exist_ok=False)
    pool = out / 'sources' / (cell['condition'] + '.json')
    env = dict(os.environ, THAW_SIM_BINARY=str(binary), THAW_METRICS_PATH=str(directory / 'metrics.bin'))
    for field in ('THAW_SIM_EXTRA_ARGS', 'THAW_METRICS_DIR'):
        env.pop(field, None)
    command = reference.command(cell, directory, pool)
    row = dict(**cell, command=command, artifact_directory=str(directory.relative_to(out)),
               model_calls=0, cost_usd=0, tokens_are_synthetic=True)
    try:
        reference.checked(command, env, directory / 'runner.log')
        observed = inspect(directory, cell, pool)
        reference.checked(reference.replay_command(directory, binary, directory / 'replay.json'), env, directory / 'replay.log')
        reference.validate_replay(reference.read(directory / 'replay.json'), observed)
        row.update(**observed, replay_passed=True)
    except Exception as exc:
        row['error'] = f'{type(exc).__name__}: {exc}'
    return row


def summarize(rows, rehearsal=False):
    cells = planned_cells(rehearsal)
    key = lambda r: (r['condition'], r['policy'], r['world'], r['seed'])
    wanted = {key(c): c for c in cells}
    keys = [key(r) for r in rows]
    if len(keys) != len(set(keys)) or set(keys) != set(wanted):
        raise ValueError('missing, duplicate or different bridge cells')
    for row in rows:
        if any(type(row.get(k)) is not type(v) or row[k] != v for k, v in wanted[key(row)].items()):
            raise ValueError('bridge cell metadata differs')
        if row.get('model_calls') != 0 or row.get('cost_usd') != 0 or row.get('tokens_are_synthetic') is not True:
            raise ValueError('bridge model cost or synthetic token label differs')
    if any('error' in r for r in rows):
        return dict(status='incomplete', episodes=len(rows), model_confirmation_admitted=False, groups=[])
    for row in rows:
        ticks, outcome, censored = row.get('survival_ticks'), row.get('outcome'), row.get('censored')
        if (row.get('replay_passed') is not True or type(ticks) is not int or not 0 <= ticks <= weather.HORIZON
                or type(censored) is not bool or outcome not in ('win', 'loss', 'max_steps_reached', 'action_budget_exhausted', 'wall_budget_exhausted')
                or censored != (outcome not in ('win', 'loss')) or (outcome == 'win' and ticks != weather.HORIZON)
                or row.get('survival_fraction') != ticks / weather.HORIZON):
            raise ValueError('bridge outcome, censoring or replay differs')
    indexed = {key(r): r for r in rows}
    groups = []
    for source in sources():
        condition = source['condition']
        policies = (('surface-commander-weather', 'surface-commander-static')
                    if source['architecture'] == 'centralized' else ('surface-weather', 'surface-static'))
        seeds = (9008,) if rehearsal else SEEDS
        arms = {(p, w): [indexed[condition, p, w, s] for s in seeds] for p in policies for w in ('off', 'on')}
        holding_arms = [arms[policies[0], 'on'], arms[policies[0], 'off'], arms[policies[1], 'off']]
        holds = all(statistics.median(r['survival_ticks'] for r in arm) >= SETTINGS['holding_min_ticks']
                    and any(r['outcome'] == 'win' for r in arm) for arm in holding_arms)
        complete = not any(r['censored'] for arm in arms.values() for r in arm)
        diffs = [indexed[condition, policies[0], 'on', s]['survival_ticks']
                 - indexed[condition, policies[1], 'on', s]['survival_ticks']
                 - indexed[condition, policies[0], 'off', s]['survival_ticks']
                 + indexed[condition, policies[1], 'off', s]['survival_ticks'] for s in seeds]
        effect = statistics.mean(diffs)
        interval = None
        if complete and len(diffs) >= 2:
            interval = ([effect, effect] if all(value == diffs[0] for value in diffs)
                        else bootstrap_mean_ci(diffs, .05, SETTINGS['bootstrap_seed'], repeats=SETTINGS['bootstrap_repeats']))
            if interval is None:
                raise ValueError('bridge bootstrap interval is missing')
        passed = (complete and holds and interval is not None
                  and effect >= SETTINGS['minimum_effect_ticks'] and interval[0] > 0)
        groups.append(dict(condition=condition, architecture=source['architecture'], regime=source['regime'],
            status='rehearsal_only' if rehearsal else 'reference_gate_passed' if passed else 'gated_out',
            complete_uncensored=complete, required_holding=holds,
            paired_mean_ticks=effect if complete else None, paired_interval_95_ticks=interval,
            arms=[dict(policy=p, world=w, n=len(arm), wins=sum(r['outcome'] == 'win' for r in arm),
                       median_survival_ticks=statistics.median(r['survival_ticks'] for r in arm),
                       median_team_commands=statistics.median(r['cadence']['team']['commands'] for r in arm))
                  for (p, w), arm in arms.items()]))
    return dict(status='rehearsal_complete' if rehearsal else 'reference_screen_complete', episodes=len(rows),
                model_calls=0, cost_usd=0, model_confirmation_admitted=False,
                all_reference_gates_passed=bool(groups) and all(g['status'] == 'reference_gate_passed' for g in groups), groups=groups)



def replay_for_audit(command_line, env, log):
    """Retry only a simulator info-handshake timeout; retain every failure."""
    for attempt in range(3):
        try:
            return reference.checked(command_line, env, log)
        except ValueError as exc:
            message = str(exc)
            if ('zmq.error.Again' not in message or 'request_info' not in message
                    or attempt == 2):
                raise
            print(f'audit replay startup attempt {attempt + 1} failed: {message}',
                  file=sys.stderr, flush=True)


def validate_interval_correction(data_dir, report):
    """Permit only explicit constant intervals, preserving all other results."""
    import copy
    original = reference.read(data_dir / 'report.json')
    restored = copy.deepcopy(report)
    if len(restored.get('groups', [])) != len(original.get('groups', [])):
        raise ValueError('bridge correction changes groups')
    for current, prior in zip(restored['groups'], original['groups']):
        if prior.get('paired_interval_95_ticks') is None:
            effect = current.get('paired_mean_ticks')
            if current.get('paired_interval_95_ticks') != [effect, effect]:
                raise ValueError('bridge correction changes a nonconstant interval')
            current['paired_interval_95_ticks'] = None
    if restored != original:
        raise ValueError('bridge correction changes outcomes or gates')


def correct_report(out):
    """Preserve the repaired report while reporting its constant intervals."""
    declaration = reference.read(out / 'declaration.json')
    if declaration.get('rehearsal') is not False:
        raise ValueError('bridge correction requires a complete screen')
    data_dir = out / 'repaired'
    rows = [json.loads(line) for line in (data_dir / 'rows.jsonl').read_text().splitlines()]
    report = summarize(rows)
    if report['status'] != 'reference_screen_complete':
        raise ValueError('bridge correction requires complete rows')
    validate_interval_correction(data_dir, report)
    destination = data_dir / 'corrected'
    destination.mkdir(exist_ok=False)
    (destination / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    record = dict(original_report_sha256=reference.sha(data_dir / 'report.json'),
                  rows_sha256=reference.sha(data_dir / 'rows.jsonl'),
                  correction_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                  reason='Report constant empirical bootstrap intervals explicitly.')
    (destination / 'correction.json').write_text(json.dumps(record, indent=2) + '\n')
    return report


def check(out, binary, source_binary, workers, repaired=False, corrected=False, source_batches=None):
    declaration = reference.read(out / 'declaration.json')
    rehearsal = declaration['rehearsal']
    cells = planned_cells(rehearsal)
    holding.validate_source_commit(declaration['runner_commit'])
    if (type(rehearsal) is not bool or declaration['cells'] != cells or declaration['settings'] != SETTINGS
            or declaration['binary_sha256'] != reference.sha(binary)
            or declaration['source_binary_sha256'] != reference.sha(source_binary)
            or declaration['configs'] != weather.config_hashes(cells)):
        raise ValueError('bridge declaration, binary or configuration differs')
    with tempfile.TemporaryDirectory(prefix='thaw-bridge-sources-') as temp:
        batches = (source_batches if source_batches is not None else
                   sorted({Path(i['source_batch']) for i in declaration['source_pools'].values()}))
        if not reference.source_identities_match(
                reference.prepare_sources(batches, Path(temp), source_binary), declaration['source_pools']):
            raise ValueError('bridge source identity differs')
    for source in sources():
        path = out / 'sources' / (source['condition'] + '.json')
        if source['regime'] == 'practical':
            if reference.sha(path) != declaration['source_pools'][source['condition']]['pool_sha256']:
                raise ValueError('bridge timing pool differs')
        elif reference.read(path) != fixed_pool(source):
            raise ValueError('bridge fixed timing pool differs')
    original = [json.loads(line) for line in (out / 'rows.jsonl').read_text().splitlines()]
    data_dir = out / 'repaired' if repaired else out
    rows = [json.loads(line) for line in (data_dir / 'rows.jsonl').read_text().splitlines()]
    if repaired:
        repair_record = reference.read(data_dir / 'repair.json')
        if (repair_record.get('original_rows_sha256') != reference.sha(out / 'rows.jsonl')
                or repair_record.get('original_report_sha256') != reference.sha(out / 'report.json')
                or summarize(original, rehearsal)['status'] != 'incomplete'):
            raise ValueError('bridge original failed screen or repair identity differs')
        key = lambda r: (r['condition'], r['policy'], r['world'], r['seed'])
        old = {key(r): r for r in original}
        for row in rows:
            before = old[key(row)]
            if 'error' not in before:
                if row != before:
                    raise ValueError('bridge repair changed a successful row')
            elif (before['error'] != 'ValueError: commander billed windows and responses disagree'
                  or any(row.get(k) != v for k, v in before.items() if k != 'error')
                  or 'error' in row):
                raise ValueError('bridge repair changed or hid a different failure')
    report = summarize(rows, rehearsal)
    if report['status'] == 'incomplete':
        raise ValueError('incomplete bridge cannot pass verification')
    report_path = data_dir / 'corrected' / 'report.json' if corrected else data_dir / 'report.json'
    if corrected:
        record = reference.read(data_dir / 'corrected' / 'correction.json')
        if (record.get('original_report_sha256') != reference.sha(data_dir / 'report.json')
                or record.get('rows_sha256') != reference.sha(data_dir / 'rows.jsonl')):
            raise ValueError('bridge interval correction identity differs')
        validate_interval_correction(data_dir, report)
    if report != reference.read(report_path):
        raise ValueError('bridge report differs from outcomes')
    expected = {(c['condition'], c['policy'], c['world'], c['seed']): c for c in cells}
    with tempfile.TemporaryDirectory(prefix='thaw-bridge-replay-') as temp:
        def verify(pair):
            i, row = pair
            cell = expected[row['condition'], row['policy'], row['world'], row['seed']]
            directory = (out / row['artifact_directory']).resolve()
            directory.relative_to(out)
            pool = out / 'sources' / (cell['condition'] + '.json')
            observed = inspect(directory, cell, pool)
            if (not reference.command_matches_relocated(row.get('command'), reference.command(cell, directory, pool))
                    or any(row.get(k) != v for k, v in observed.items())):
                raise ValueError('bridge row differs from raw evidence')
            saved_path = (data_dir / 'replays' / (directory.name + '.json')
                          if repaired and 'error' in old[row['condition'], row['policy'], row['world'], row['seed']]
                          else directory / 'replay.json')
            saved = reference.read(saved_path)
            reference.validate_replay(saved, observed)
            output = Path(temp) / f'{i}.json'
            replay_for_audit(reference.replay_command(directory, binary, output),
                             dict(os.environ, THAW_SIM_BINARY=str(binary)), output.with_suffix('.log'))
            fresh = reference.read(output)
            reference.validate_replay(fresh, observed)
            if any(saved.get(k) != fresh.get(k) for k in reference.REPLAY_FIELDS):
                raise ValueError('bridge fresh replay differs')
        with ThreadPoolExecutor(max_workers=workers) as executor:
            list(executor.map(verify, enumerate(rows)))
    return report



def repair(out, binary):
    """Revalidate failed rows in place without changing original results or rerunning decisions."""
    declaration = reference.read(out / 'declaration.json')
    if declaration['binary_sha256'] != reference.sha(binary):
        raise ValueError('bridge repair simulator differs')
    original = [json.loads(line) for line in (out / 'rows.jsonl').read_text().splitlines()]
    if summarize(original, declaration['rehearsal'])['status'] != 'incomplete':
        raise ValueError('bridge repair requires a complete-matrix failed instrument run')
    destination = out / 'repaired'
    if destination.exists():
        raise FileExistsError(destination)
    rows = []
    with tempfile.TemporaryDirectory(prefix='thaw-bridge-repair-', dir=out) as temp:
        staging = Path(temp)
        replay_dir = staging / 'replays'
        replay_dir.mkdir()
        for before in original:
            row = dict(before)
            if 'error' in row:
                if row['error'] != 'ValueError: commander billed windows and responses disagree':
                    raise ValueError('bridge repair refuses a different failure')
                directory = (out / row['artifact_directory']).resolve()
                directory.relative_to(out)
                pool = out / 'sources' / (row['condition'] + '.json')
                observed = inspect(directory, row, pool)
                replay = replay_dir / (directory.name + '.json')
                reference.checked(reference.replay_command(directory, binary, replay),
                                  dict(os.environ, THAW_SIM_BINARY=str(binary)), replay.with_suffix('.log'))
                reference.validate_replay(reference.read(replay), observed)
                del row['error']
                row.update(**observed, replay_passed=True)
            rows.append(row)
        report = summarize(rows, declaration['rehearsal'])
        (staging / 'rows.jsonl').write_text(''.join(json.dumps(row, sort_keys=True) + '\n' for row in rows))
        (staging / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
        record = dict(original_rows_sha256=reference.sha(out / 'rows.jsonl'),
                      original_report_sha256=reference.sha(out / 'report.json'),
                      repair_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                      reason='Allow an uncharged response after a terminal-clipped compaction; validate its raw trace and replay.')
        (staging / 'repair.json').write_text(json.dumps(record, indent=2) + '\n')
        staging.rename(destination)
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
    parser.add_argument('--repair', action='store_true')
    parser.add_argument('--repaired', action='store_true')
    parser.add_argument('--correct-report', action='store_true')
    parser.add_argument('--corrected', action='store_true')
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args(argv)
    if args.workers < 1:
        parser.error('workers must be positive')
    if args.plan_only:
        print(json.dumps(planned_cells(args.rehearsal), indent=2))
        return 0
    out, binary, source_binary = args.out_dir.resolve(), args.sim_binary.resolve(), args.source_sim_binary.resolve()
    if sum((args.check, args.repair, args.correct_report)) > 1:
        parser.error('--check, --repair and --correct-report are mutually exclusive')
    if args.corrected and not (args.check and args.repaired):
        parser.error('--corrected requires --check --repaired')
    if args.repaired and not args.check:
        parser.error('--repaired requires --check')
    if args.check:
        print(json.dumps(check(out, binary, source_binary, args.workers, repaired=args.repaired, corrected=args.corrected,
                               source_batches=[p.resolve() for p in args.source_batch]), indent=2))
        return 0
    if args.correct_report:
        print(json.dumps(correct_report(out), indent=2))
        return 0
    if args.repair:
        print(json.dumps(repair(out, binary), indent=2))
        return 0
    if out.exists():
        raise FileExistsError(out)
    with tempfile.TemporaryDirectory(prefix='thaw-bridge-prepare-') as temp:
        identities = reference.prepare_sources([p.resolve() for p in args.source_batch], Path(temp), source_binary)
        out.mkdir(parents=True, exist_ok=False)
        shutil.copytree(Path(temp) / 'sources', out / 'sources')
    for source in sources():
        if source['regime'] == 'controlled':
            (out / 'sources' / (source['condition'] + '.json')).write_text(json.dumps(fixed_pool(source)) + '\n')
    cells = planned_cells(args.rehearsal)
    declaration = dict(rehearsal=args.rehearsal, cells=cells, settings=SETTINGS, source_pools=identities,
        binary_sha256=reference.sha(binary), source_binary_sha256=reference.sha(source_binary),
        configs=weather.config_hashes(cells), runner_commit=subprocess.check_output(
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
