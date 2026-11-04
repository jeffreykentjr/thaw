"""Independently audit visible route decisions, timing draws and scores."""
from __future__ import annotations

import argparse
from collections import Counter
import json
import math
from pathlib import Path
import random
import statistics


class DecisionAudit:
    def __init__(self, aware):
        self.aware = aware
        self.target = None

    def choose(self, view):
        if view is None:
            return 'observe', {}
        own = view['agent']
        offers = view.get('available_actions') or {}
        outcome = own.get('last_action_outcome') or {}
        complete = any(item.get('item') == 'HeatCell'
                       and item.get('delivered', 0) >= item.get('required', 1)
                       for item in view.get('scenario_item_progress', []))
        location = own.get('location') or {}
        if (complete or outcome.get('result') in ('started', 'pending')
                or location.get('kind') != 'in_zone'):
            return 'observe', {}
        zone = own['zone']
        if zone == 0:
            for item in offers.get('can_deposit', []):
                if item.get('depositable_inventory_slots'):
                    return 'deposit', {'target': item['target_id'], 'slot': item['depositable_inventory_slots'][0]}
            for item in offers.get('can_process', []):
                if item.get('processable_inventory_slots'):
                    return 'process', {'station': item['station_id'], 'input_slot': item['processable_inventory_slots'][0]}
            if self.target is None and view['tick'] >= 140:
                routes = {item['route_id']: item['traversable'] for item in view.get('visible_routes', [])}
                assert set(routes) == {0, 1} and offers['can_move'] is True
                self.target = 2 if self.aware and routes[0] is False else 1
                return 'move_to', {'target_zone': self.target}
        elif any(item.get('item') == 'GeothermalOre' for item in own.get('inventory', [])):
            assert offers['can_move'] is True
            return 'move_to', {'target_zone': 0}
        elif zone == self.target:
            for item in offers.get('can_gather', []):
                if item.get('resource_type') == 'GeothermalOre':
                    return 'gather', {'resource_node': item['node_id']}
        return 'observe', {}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out-dir', type=Path, required=True)
    parser.add_argument('--sources', type=Path, required=True)
    args = parser.parse_args()
    report = json.loads((args.out_dir / 'report.json').read_text())
    counts, outcomes = Counter(), Counter()
    initial, cadence, keys = {}, {}, set()
    for row in report['rows']:
        seed, condition, world, policy = (row[k] for k in ('seed', 'condition', 'world', 'policy'))
        key = (condition, seed, world, policy)
        assert key not in keys
        keys.add(key)
        folder = args.out_dir / f'seed_{seed}'
        stem = f'{condition}_{world}_{policy}'
        evidence = json.loads((folder / f'{stem}.result.json').read_text())
        scored, replay = evidence['result'], evidence['replay']
        assert scored['outcome'] == row['outcome'] and row['win'] == (scored['outcome'] == 'win')
        assert scored['provider'] == 'fake' and replay['passed'] and 'score' in replay['references']
        outcomes[(condition, world, policy, scored['outcome'])] += 1
        trace = folder / f'trace_stateless_explicit_8_{stem}.jsonl'
        records = [json.loads(line) for line in trace.read_text().splitlines()]
        header = records[0]
        pool = json.loads((args.sources / f'{condition}.json').read_text())['values_ms']
        rng = random.Random(f'{seed}:0')
        carry = 0.0
        previous = first = None
        choice = None
        blocked = False
        observation_ticks = []
        action_count = 0
        decision = DecisionAudit(policy == 'aware')
        assert header['seed'] == seed and header['agent_count'] == 1
        assert header['architecture'] == 'per-agent'
        for event in records[1:]:
            if event.get('model_response') is not True:
                continue
            assert event.get('clock_billed') is True
            clock = event['clock_input']
            sample = rng.choice(pool)
            assert clock['applied_ms'] == sample and clock['sampled'] is True
            assert clock['rate_hz'] == 8.0 and clock['carry_before'] == carry
            total = sample / 1000.0 * 8.0 + carry
            expected_ticks = math.floor(total)
            assert clock['requested_ticks'] == clock['charged_ticks'] == expected_ticks
            assert event['latency_advanced_ticks'] == expected_ticks
            assert math.isclose(clock['carry_after'], total - expected_ticks, rel_tol=0, abs_tol=1e-10)
            carry = clock['carry_after']
            counts['billed_windows'] += 1
            name = event['action_name']
            expected, arguments = decision.choose(previous)
            assert name == expected and json.loads(event.get('tool_args_json') or '{}') == arguments
            if name == 'move_to' and choice is None:
                routes = {item['route_id']: item['traversable'] for item in previous['visible_routes']}
                assert routes == {0: world == 'no_flood', 1: True}
                choice = arguments['target_zone']
                assert choice == (2 if world == 'flood' and policy == 'aware' else 1)
                if world == 'flood' and policy == 'fixed':
                    assert event['action_result'] == 'failed_precondition'
                    blocked = True
                    counts['blocked_fixed_moves'] += 1
            if name in ('move_to', 'gather', 'process', 'deposit'):
                assert event['dispatched'] is True
                if not (world == 'flood' and policy == 'fixed' and blocked):
                    assert event['action_valid'] is True
                action_count += 1
                counts['actions'] += 1
            elif name == 'observe' and event.get('dispatched') is True:
                observation_ticks.append(event['tick_before'])
            content = event.get('tool_result_content')
            if content:
                previous = json.loads(content)
                assert previous['agent']['id'] == 0
                if first is None:
                    first = previous
        assert first is not None and first['tick'] < 120 and choice is not None
        initial_key = (condition, seed)
        pair = (header['system_prompt'], first)
        if initial_key not in initial:
            initial[initial_key] = pair
        else:
            assert initial[initial_key] == pair
            counts['matched_first_view_comparisons'] += 1
        assert blocked == (world == 'flood' and policy == 'fixed')
        gaps = [b - a for a, b in zip(observation_ticks, observation_ticks[1:])]
        cadence.setdefault((condition, world, policy), []).append(
            (len(observation_ticks), statistics.median(gaps) if gaps else None, action_count))
        counts['episodes'] += 1
    assert counts['episodes'] == 240 and counts['matched_first_view_comparisons'] == 180
    assert counts['blocked_fixed_moves'] == 60
    for group in report['groups']:
        condition = group['condition']
        for world in ('flood', 'no_flood'):
            for policy in ('aware', 'fixed'):
                assert outcomes[(condition, world, policy, 'win')] == group['wins'][f'{world}_{policy}']
    summary = []
    for (condition, world, policy), values in sorted(cadence.items()):
        gaps = [value[1] for value in values if value[1] is not None]
        summary.append({'condition': condition, 'world': world, 'policy': policy,
                        'median_observations': statistics.median(value[0] for value in values),
                        'median_observation_gap_ticks': statistics.median(gaps) if gaps else None,
                        'median_actions': statistics.median(value[2] for value in values)})
    print(json.dumps({'counts': dict(counts), 'cadence': summary}, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
