#!/usr/bin/env python3
"""Summarize the planned recovery pilot without treating mission failures as deaths.

This reads summary rows, including failed attempts and disclosed censoring. It
is not a replacement for auditing provider receipts, traces, clocks, replays,
or the actual simulator build before making a research claim.
"""
from __future__ import annotations

import argparse
import json
import math
from collections import defaultdict
from pathlib import Path

MODELS = ('luna6m', 'solm')
WORLDS = {
    'flood': ('RECOVERYON', 'flood_recovery_supply_dev',
              'd3c1bb7d1833f914c862b820206938debf3234b8f7bb8605af3c6c03d1d64faa'),
    'no_flood': ('RECOVERYOFF', 'flood_recovery_supply_control_dev',
                 '8184be33ece384f29a2e283b8459d480b86f07c3533e6e272b2f26957a3363b0'),
}
CLOCKS = {'measured': ('replay_f1', 'latency_replay'),
          'sampled': ('injected', 'injected_latency')}
POOL_DIGESTS = {'luna6m': '92d2b7d563f0ecc703219aab5e23d1fd3aae14a966f5739e9f9d5fe0b7e956f1',
                'solm': '3e03048f9b670a77db38e6377242556a7c66c8dff12e5dc58e12452273ef3bcc'}
POOL_SIZES = {'luna6m': 2463, 'solm': 1477}
SERVED_MODELS = {'luna6m': 'openai.gpt-6-luna', 'solm': 'openai.gpt-6-sol'}
PROMPT_SHA = '6ac0e9f145b234e8a100fd2c338581f772f83e784549d58b2a0f186ddeb0924c'
TOOLS_SHA = '771c2203001d7d8e80d7f50e93ecb28d63f75abcd770e3867548ef9010409f20'
CRITERION = 'DeliverItemQuantity { item: HeatCell, quantity: 1 }'
CENSORED = {'action_budget_exhausted': 'action_budget', 'wall_budget_exhausted': 'wall_budget',
            'seat_model_budget_exhausted': 'seat_model_budget'}


def expected_id(model, world, clock):
    return f'{model}_{WORLDS[world][0]}_{CLOCKS[clock][0]}_peragentnocondnofloodhint'


def outcome(row, model, world, clock):
    if row.get('infra_excluded') or row.get('outcome') in ('infrastructure_failure', 'provider_failure'):
        return 'invalid'
    if (row.get('config') != WORLDS[world][1] or row.get('config_sha256') != WORLDS[world][2]
            or row.get('served_model') != SERVED_MODELS[model]
            or row.get('architecture') != 'per-agent' or row.get('clock_mode') != CLOCKS[clock][1]
            or row.get('latency_replay_rate') != 8.0
            or row.get('system_prompt_sha256') != PROMPT_SHA or row.get('tool_schema_sha256') != TOOLS_SHA):
        return 'invalid'
    if clock == 'sampled':
        if (row.get('injected_latency_sha256') != POOL_DIGESTS[model]
                or row.get('injected_latency_n') != POOL_SIZES[model]
                or row.get('injected_latency_seed') != row.get('seed')):
            return 'invalid'
    elif row.get('injected_latency_sha256') is not None:
        return 'invalid'
    diagnostics = row.get('clock_diagnostics') or {}
    if (diagnostics.get('charges_match') is not True or diagnostics.get('precise_inputs_match') is not True
            or diagnostics.get('invalid_rows') != 0 or diagnostics.get('missing_clock_inputs') != 0
            or type(diagnostics.get('precise_input_rows')) is not int
            or diagnostics['precise_input_rows'] < 1):
        return 'invalid'
    result = row.get('outcome')
    if result in CENSORED:
        return 'censored' if (row.get('censored') is True
                              and row.get('censor_reason') == CENSORED[result]) else 'invalid'
    criteria = row.get('scenario_results')
    if (row.get('censored') is not False or row.get('mode') != 'scenario'
            or result not in ('win', 'partial', 'loss', 'timeout')
            or not isinstance(criteria, list) or len(criteria) != 1 or not isinstance(criteria[0], dict)
            or criteria[0].get('criterion') != CRITERION
            or type(criteria[0].get('met')) is not bool or criteria[0]['met'] != (result == 'win')):
        return 'invalid'
    return 'win' if result == 'win' else 'nonwin'


def cost_summary(rows):
    fields = ('tokens_prompt', 'tokens_completion', 'tokens_cached', 'tokens_cache_write')
    totals = {field: 0 for field in fields}
    total_cost, bases, verified = 0.0, set(), True
    for row in rows:
        basis = row.get('pricing_basis')
        bases.add(basis)
        if basis not in ('fake', 'bedrock_list'):
            verified = False
        if basis != 'fake' and row.get('request_allowance_accounting_verified') is not True:
            verified = False
        reconciliation = row.get('seat_usage_reconciliation')
        if basis != 'fake' and (not isinstance(reconciliation, dict)
                or any(reconciliation.get(k) is not True for k in
                       ('cost_reconciles', 'token_totals_match', 'cache_subclasses_within_prompt'))):
            verified = False
        if isinstance(reconciliation, dict) and any(reconciliation.get(k) is False
                for k in ('cost_reconciles', 'token_totals_match', 'cache_subclasses_within_prompt')):
            verified = False
        value = row.get('cost_usd')
        if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
            verified = False
        else:
            total_cost += value
        for field in fields:
            value = row.get(field)
            if type(value) is not int or value < 0:
                totals[field] = None
                verified = False
            elif totals[field] is not None:
                totals[field] += value
    if len(bases) != 1:
        verified = False
    return {'attempts': len(rows), 'pricing_bases': sorted(str(x) for x in bases),
            'tokens': totals, 'modeled_cost_usd': total_cost if verified and rows else None,
            'usage_verified': bool(rows) and verified}


def analyze(rows, seeds):
    seeds = tuple(seeds)
    if not seeds or len(set(seeds)) != len(seeds) or any(type(seed) is not int or seed < 0 for seed in seeds):
        raise ValueError('seeds must be distinct non-negative integers')
    bases = {row.get('pricing_basis') for row in rows}
    if len(bases) > 1:
        raise ValueError('cannot combine different pricing or instrument bases')
    expected = {(model, world, clock, seed) for model in MODELS for world in WORLDS
                for clock in CLOCKS for seed in seeds}
    ids = {expected_id(model, world, clock): (model, world, clock)
           for model in MODELS for world in WORLDS for clock in CLOCKS}
    attempts = defaultdict(list)
    for row in rows:
        identity = ids.get(row.get('condition_id'))
        seed, attempt = row.get('seed'), row.get('attempt')
        if (identity is None or seed not in seeds or type(seed) is not int
                or type(attempt) is not int or attempt < 1
                or row.get('controller') != identity[0] or row.get('stratum') != 'llm'):
            raise ValueError('unexpected condition, seed, controller, stratum or attempt')
        key = (*identity, seed)
        if any(old['attempt'] == attempt for old in attempts[key]):
            raise ValueError(f'duplicate attempt for {key}')
        attempts[key].append(row)
    states = {}
    for key in expected:
        entries = attempts.get(key, [])
        if not entries:
            states[key] = 'missing'
            continue
        entries.sort(key=lambda r: r['attempt'])
        # Retried infrastructure failures remain in the costs. Never select
        # between two valid outcomes or hide a failed later attempt.
        if sum(outcome(r, *key[:3]) in ('win', 'nonwin', 'censored') for r in entries) > 1:
            raise ValueError(f'multiple valid attempts for {key}')
        states[key] = outcome(entries[-1], *key[:3])
    cells, contrasts, team_costs = [], [], {}
    for model in MODELS:
        model_rows = [row for key, group in attempts.items() if key[0] == model for row in group]
        team_costs[model] = cost_summary(model_rows)
        for clock in CLOCKS:
            for world in WORLDS:
                values = [states[model, world, clock, seed] for seed in seeds]
                group_rows = [row for seed in seeds for row in attempts.get((model, world, clock, seed), [])]
                count = {kind: values.count(kind) for kind in ('win', 'nonwin', 'censored', 'invalid', 'missing')}
                cells.append({'model': model, 'world': world, 'clock': clock, **count,
                              'success_bounds': [count['win'] / len(seeds),
                                                 (len(seeds) - count['nonwin']) / len(seeds)],
                              'cost': cost_summary(group_rows)})
            pairs = [(states[model, 'flood', clock, seed], states[model, 'no_flood', clock, seed])
                     for seed in seeds]
            complete_pairs = [(a, b) for a, b in pairs if a in ('win', 'nonwin') and b in ('win', 'nonwin')]
            lower = sum((1 if a == 'win' else 0) - (0 if b == 'nonwin' else 1) for a, b in pairs) / len(seeds)
            upper = sum((0 if a == 'nonwin' else 1) - (1 if b == 'win' else 0) for a, b in pairs) / len(seeds)
            contrasts.append({'model': model, 'clock': clock, 'paired_terminal': len(complete_pairs),
                              'paired_terminal_mean': (sum((a == 'win') - (b == 'win') for a, b in complete_pairs)
                                                       / len(complete_pairs) if complete_pairs else None),
                              'paired_difference_bounds': [lower, upper]})
    complete = (all(state in ('win', 'nonwin') for state in states.values())
                and all(value['usage_verified'] for value in team_costs.values()))
    basis = next(iter(bases)) if bases else None
    status = ('rehearsal_complete' if basis == 'fake' else 'complete') if complete else 'incomplete'
    return {'status': status, 'pricing_basis': basis,
            'seeds': list(seeds), 'cells': cells, 'contrasts': contrasts, 'team_costs': team_costs,
            'note': ('Mission success, not survival. Fake usage is synthetic. '
                     'Audit receipts, clocks, replay and build separately.')}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--summary', type=Path, action='append', required=True)
    parser.add_argument('--seeds', default='7401,7402,7403,7404,7405',
                        help='comma-separated seeds, defaulting to the proposed pilot')
    args = parser.parse_args()
    try:
        seeds = [int(value) for value in args.seeds.split(',')]
        rows = [json.loads(line) for path in args.summary for line in path.read_text().splitlines() if line.strip()]
        result = analyze(rows, seeds)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
