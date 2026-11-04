"""Independently audit visible choices, timing draws, ecology and scores."""
from __future__ import annotations

import argparse
from collections import Counter
import json
import math
from pathlib import Path
import random
import statistics


def offered_choice(view, policy):
    """Reconstruct one decision from the preceding public observation."""
    if view is None:
        return 'observe', {}
    offers = view.get('available_actions') or {}
    progress = view.get('scenario_item_progress') or []
    complete = any(item.get('item') == 'FilterCompound'
                   and item.get('delivered', 0) >= item.get('required', 1)
                   for item in progress)
    pending = (view['agent'].get('last_action_outcome') or {}).get('result') in ('started', 'pending')
    if complete or pending or (policy == 'delayed' and view['tick'] < 400):
        return 'observe', {}
    for item in offers.get('can_deposit', []):
        if item.get('depositable_inventory_slots'):
            return 'deposit', {'target': item['target_id'], 'slot': item['depositable_inventory_slots'][0]}
    for item in offers.get('can_process', []):
        if item.get('processable_inventory_slots'):
            return 'process', {'station': item['station_id'], 'input_slot': item['processable_inventory_slots'][0]}
    for item in offers.get('can_gather', []):
        if item.get('resource_type') == 'XenofloraSample':
            return 'gather', {'resource_node': item['node_id']}
    return 'observe', {}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out-dir', type=Path, required=True)
    parser.add_argument('--sources', type=Path, required=True)
    args = parser.parse_args()
    report = json.loads((args.out_dir / 'report.json').read_text())
    counts = Counter()
    outcomes = Counter()
    cadence = {}
    initial = {}
    keys = set()
    for row in report['rows']:
        seed, condition, world, policy = (row[k] for k in ('seed', 'condition', 'world', 'policy'))
        key = (condition, seed, world, policy)
        assert key not in keys, key
        keys.add(key)
        folder = args.out_dir / f'seed_{seed}'
        stem = f'{condition}_{world}_{policy}'
        evidence = json.loads((folder / f'{stem}.result.json').read_text())
        scored, replay = evidence['result'], evidence['replay']
        assert scored['outcome'] == row['outcome'] and row['win'] == (scored['outcome'] == 'win')
        assert scored['provider'] == 'fake' and replay['passed'] and 'score' in replay['references']
        outcomes[(condition, world, policy, scored['outcome'])] += 1
        path = folder / f'trace_stateless_explicit_8_{stem}.jsonl'
        records = [json.loads(line) for line in path.read_text().splitlines()]
        header = records[0]
        pool = json.loads((args.sources / f'{condition}.json').read_text())['values_ms']
        rng = random.Random(f'{seed}:0')
        carry = 0.0
        previous = first = None
        seen = set()
        after_400 = None
        observation_ticks = []
        action_count = 0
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
            expected, arguments = offered_choice(previous, policy)
            assert name == expected and json.loads(event.get('tool_args_json') or '{}') == arguments
            if name in ('gather', 'process', 'deposit'):
                assert event['action_valid'] is True and event['dispatched'] is True
                counts['offered_actions'] += 1
                action_count += 1
            elif name == 'observe' and event.get('dispatched') is True:
                observation_ticks.append(event['tick_before'])
            content = event.get('tool_result_content')
            if not content:
                continue
            previous = json.loads(content)
            assert previous['agent']['id'] == 0
            if first is None:
                first = previous
            seen.update(item['fauna_type'] for item in previous.get('visible_fauna', []))
            if policy == 'delayed' and previous['tick'] >= 400 and after_400 is None:
                zone = next(item for item in previous['world'] if item['zone_id'] == 1)
                after_400 = next(item for item in zone['resources']
                                 if item['type'] == 'XenofloraSample')['quantity']
        assert first is not None and first['tick'] < 120
        pair = (header['system_prompt'], first)
        initial_key = (condition, seed)
        if initial_key not in initial:
            initial[initial_key] = pair
        else:
            assert initial[initial_key] == pair
            counts['matched_first_view_comparisons'] += 1
        assert ('patch_consumer' in seen) == (world == 'forager')
        if policy == 'delayed':
            assert after_400 is not None
            if world == 'forager':
                assert after_400 == 0.0
                counts['empty_forager_views'] += 1
            else:
                assert after_400 > 0.0
                counts['stocked_control_views'] += 1
        counts['episodes'] += 1
        gaps = [b - a for a, b in zip(observation_ticks, observation_ticks[1:])]
        cadence.setdefault((condition, world, policy), []).append(
            (len(observation_ticks), statistics.median(gaps) if gaps else None, action_count))
    assert counts['episodes'] == 240 and counts['matched_first_view_comparisons'] == 180
    assert counts['empty_forager_views'] == 60 and counts['stocked_control_views'] == 60
    for group in report['groups']:
        condition = group['condition']
        for world in ('forager', 'no_forager'):
            for policy in ('prompt', 'delayed'):
                key = f'{world}_{policy}'
                assert outcomes[(condition, world, policy, 'win')] == group['wins'][key]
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
