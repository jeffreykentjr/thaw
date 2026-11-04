"""Audit timing and public evidence behind each recovery command."""
from __future__ import annotations

import argparse
from collections import Counter
import json
import math
from pathlib import Path
import random


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out-dir', type=Path, required=True)
    parser.add_argument('--sources', type=Path, required=True)
    args = parser.parse_args()
    report = json.loads((args.out_dir / 'report.json').read_text())
    declaration = json.loads((args.out_dir / 'declaration.json').read_text())
    expected = {(c, w, p, s) for c in declaration['conditions']
                for w in declaration['worlds'] for p in declaration['policies']
                for s in declaration['seeds']}
    seen, initial, counts = set(), {}, Counter()
    for row in report['rows']:
        condition, world, policy, seed = (row[k] for k in ('condition', 'world', 'policy', 'seed'))
        key = condition, world, policy, seed
        assert key in expected and key not in seen
        seen.add(key)
        folder = args.out_dir / f'seed_{seed}'
        stem = f'{condition}_{world}_{policy}'
        evidence = json.loads((folder / f'{stem}.result.json').read_text())
        assert evidence['result']['outcome'] == row['outcome']
        assert row['win'] == (row['outcome'] == 'win')
        assert evidence['result']['provider'] == 'fake' and evidence['replay']['passed']
        assert 'score' in evidence['replay']['references']
        records = [json.loads(line) for line in (folder / f'trace_stateless_explicit_8_{stem}.jsonl').read_text().splitlines()]
        header = records[0]
        assert header['seed'] == seed and header['agent_count'] == 1 and header['architecture'] == 'per-agent'
        pool = json.loads((args.sources / f'{condition}.json').read_text())['values_ms']
        rng, carry = random.Random(f'{seed}:0'), 0.0
        first = previous = None
        failed_waypoint = recovered = False
        commands = []
        for event in records[1:]:
            if event.get('model_response') is not True:
                continue
            clock = event['clock_input']
            sample = rng.choice(pool)
            assert event['clock_billed'] is True and clock['applied_ms'] == sample and clock['sampled'] is True
            assert clock['rate_hz'] == 8.0 and clock['carry_before'] == carry
            total = sample / 1000.0 * 8.0 + carry
            ticks = math.floor(total)
            assert clock['requested_ticks'] == clock['charged_ticks'] == event['latency_advanced_ticks'] == ticks
            assert math.isclose(clock['carry_after'], total - ticks, rel_tol=0, abs_tol=1e-10)
            carry = clock['carry_after']
            counts['billed_windows'] += 1
            name = event['action_name']
            if name in ('move_to', 'gather', 'process', 'deposit'):
                assert event['dispatched'] is True and policy != 'naive'
                arguments = json.loads(event['tool_args_json'])
                commands.append((name, arguments, event['tick_before'], event['action_result']))
                if name == 'move_to' and arguments['target_zone'] == 1 and world == 'flood':
                    assert previous is not None and previous['agent']['zone'] == 4
                    routes = {r['route_id']: r['traversable'] for r in previous['visible_routes']}
                    assert routes[1] is False and routes[2] is False
                    assert event['action_result'] == 'failed_precondition'
                    failed_waypoint = True
                    counts['blocked_waypoints'] += 1
                elif name == 'move_to' and arguments['target_zone'] == 3 and world == 'flood':
                    assert policy == 'aware' and failed_waypoint and previous is not None
                    assert previous['agent']['last_action_outcome']['result'] == 'failed_precondition'
                    assert previous['agent']['zone'] == 4
                    routes = {r['route_id']: r['traversable'] for r in previous['visible_routes']}
                    assert routes[3] is True and routes[4] is True
                    recovered = True
                    counts['recovery_commands'] += 1
                counts['actions'] += 1
            content = event.get('tool_result_content')
            if content:
                previous = json.loads(content)
                assert previous['agent']['id'] == 0
                if first is None:
                    first = previous
        assert first is not None and first['tick'] < 120
        pair, initial_key = (header['system_prompt'], first), (condition, seed)
        if initial_key in initial:
            assert initial[initial_key] == pair
            counts['matched_first_views'] += 1
        else:
            initial[initial_key] = pair
        if policy == 'naive':
            assert not commands
        else:
            assert commands and commands[0][0:2] == ('move_to', {'target_zone': 4})
            assert commands[0][2] < 120
        if world == 'flood' and row['win']:
            assert policy == 'aware' and failed_waypoint and recovered
        if world == 'flood' and policy == 'fixed' and failed_waypoint:
            assert not recovered and commands[-1][1] == {'target_zone': 1}
        counts['episodes'] += 1
    assert seen == expected and counts['episodes'] == len(expected)
    assert counts['matched_first_views'] == len(expected) - len(initial)
    print(json.dumps({'counts': dict(counts)}, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
