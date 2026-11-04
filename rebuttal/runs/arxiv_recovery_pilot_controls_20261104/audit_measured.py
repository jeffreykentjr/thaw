"""Audit public decisions and charged wall time in the measured fake controls."""
from __future__ import annotations

import argparse
from collections import Counter
import json
import math
from pathlib import Path
import statistics

CONDITIONS = {
    'luna': 'luna6m_E133B50_replay_f1_peragentnocond',
    'sol': 'solm_E133B50_replay_f1_peragentnocond',
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out-dir', type=Path, required=True)
    parser.add_argument('--sampled-dir', type=Path, required=True)
    args = parser.parse_args()
    expected = {(seed, model, world, policy) for seed in range(7401, 7406)
                for model in ('luna', 'sol') for world in ('flood', 'no_flood')
                for policy in ('aware', 'fixed', 'naive')}
    seen, counts, wins, initial, prompt_hashes, tool_hashes = set(), Counter(), {}, {}, set(), set()
    first_ticks = []
    for path in args.out_dir.glob('*/case.json'):
        case = json.loads(path.read_text())
        seed, model, world, policy = (case[k] for k in ('seed', 'model', 'world', 'policy'))
        key = seed, model, world, policy
        assert key in expected and key not in seen
        seen.add(key)
        result = case['result']
        assert result['seed'] == seed and result['model'] == f'openai.gpt-6-{model}'
        assert result['provider'] == 'fake' and result['clock_mode'] == 'latency_replay'
        assert result['outcome'] in ('win', 'partial', 'loss') and result['mode'] == 'scenario'
        assert result['scenario_results'][0]['met'] == (result['outcome'] == 'win')
        assert case['replay']['passed'] and 'score' in case['replay']['references']
        diagnostics = result['clock_diagnostics']
        assert diagnostics['charges_match'] and diagnostics['precise_inputs_match']
        wins[key] = int(result['outcome'] == 'win')
        records = [json.loads(line) for line in (path.parent / 'trace_stateless_explicit_8.jsonl').read_text().splitlines()]
        header, previous, first, carry = records[0], None, None, 0.0
        assert header['seed'] == seed and header['architecture'] == 'per-agent' and header['agent_count'] == 1
        prompt_hashes.add(header['system_prompt_sha256'])
        tool_hashes.add(header['tool_schema_sha256'])
        failed = recovered = False
        commands = []
        for event in records[1:]:
            if event.get('model_response') is not True:
                continue
            assert event['clock_billed'] is True
            clock = event['clock_input']
            assert clock['sampled'] is False and clock['measured_ms'] == clock['applied_ms']
            assert clock['rate_hz'] == 8.0 and clock['carry_before'] == carry
            total = carry + (clock['applied_ms'] + clock['added_delay_ms']) * 8.0 / 1000.0
            requested = math.floor(total + 1e-12)
            assert clock['requested_ticks'] == requested and 0 <= clock['charged_ticks'] <= requested
            assert clock['charged_ticks'] == event['latency_advanced_ticks']
            assert clock['charged_ticks'] == requested or clock['terminal_clipped'] is True
            assert math.isclose(clock['carry_after'], total - requested, rel_tol=0, abs_tol=1e-10)
            carry = clock['carry_after']
            counts['billed_windows'] += 1
            name = event['action_name']
            if name in ('move_to', 'gather', 'process', 'deposit'):
                assert event['dispatched'] and policy != 'naive'
                arguments = json.loads(event['tool_args_json'])
                commands.append((name, arguments))
                if name == 'move_to' and arguments['target_zone'] == 1 and world == 'flood':
                    assert previous is not None and previous['agent']['zone'] == 4
                    routes = {r['route_id']: r['traversable'] for r in previous['visible_routes']}
                    assert routes[1] is False and routes[2] is False
                    assert event['action_result'] == 'failed_precondition'
                    failed = True
                    counts['blocked_waypoints'] += 1
                elif name == 'move_to' and arguments['target_zone'] == 3 and world == 'flood':
                    assert policy == 'aware' and failed and previous is not None
                    assert previous['agent']['last_action_outcome']['result'] == 'failed_precondition'
                    routes = {r['route_id']: r['traversable'] for r in previous['visible_routes']}
                    assert routes[3] and routes[4]
                    recovered = True
                    counts['recovery_commands'] += 1
                counts['actions'] += 1
            if event.get('tool_result_content'):
                previous = json.loads(event['tool_result_content'])
                if first is None:
                    first = previous
        assert first is not None and first['tick'] < 120
        first_ticks.append(first['tick'])
        state = {name: first[name] for name in ('agent', 'visible_routes', 'scenario_item_progress', 'available_actions')}
        group = seed, model
        if group in initial:
            assert initial[group] == state
            counts['matched_initial_task_views'] += 1
        else:
            initial[group] = state
        if policy == 'naive':
            assert not commands
        else:
            assert commands and commands[0] == ('move_to', {'target_zone': 4})
        if world == 'flood' and wins[key]:
            assert policy == 'aware' and failed and recovered
        if world == 'flood' and policy == 'fixed' and failed:
            assert not recovered and commands[-1] == ('move_to', {'target_zone': 1})
        counts['episodes'] += 1
    assert seen == expected and len(prompt_hashes) == len(tool_hashes) == 1
    for (seed, model), state in initial.items():
        stem = f'{CONDITIONS[model]}_flood_aware'
        trace = args.sampled_dir / f'seed_{seed}' / f'trace_stateless_explicit_8_{stem}.jsonl'
        rows = [json.loads(line) for line in trace.read_text().splitlines()]
        assert rows[0]['system_prompt_sha256'] in prompt_hashes
        assert rows[0]['tool_schema_sha256'] in tool_hashes
        first = next(json.loads(row['tool_result_content']) for row in rows
                     if row.get('action_name') == 'observe' and row.get('tool_result_content'))
        sampled_state = {name: first[name] for name in
                         ('agent', 'visible_routes', 'scenario_item_progress', 'available_actions')}
        assert first['tick'] < 120 and sampled_state == state
        counts['matched_sampled_task_views'] += 1
    groups = []
    for model in ('luna', 'sol'):
        values = {f'{world}_{policy}': sum(wins[seed, model, world, policy] for seed in range(7401, 7406))
                  for world in ('flood', 'no_flood') for policy in ('aware', 'fixed', 'naive')}
        effects = [wins[seed, model, 'flood', 'aware'] - wins[seed, model, 'flood', 'fixed']
                   - wins[seed, model, 'no_flood', 'aware'] + wins[seed, model, 'no_flood', 'fixed']
                   for seed in range(7401, 7406)]
        mean = statistics.mean(effects)
        passed = (all(values[k] == 5 for k in ('flood_aware', 'no_flood_aware', 'no_flood_fixed'))
                  and all(values[k] == 0 for k in ('flood_naive', 'no_flood_naive')) and mean >= .5)
        groups.append({'model': model, 'wins': values, 'paired_mean': mean,
                       'status': 'passed' if passed else 'gated_out'})
    print(json.dumps({'status': 'passed' if all(g['status'] == 'passed' for g in groups) else 'gated_out',
                      'counts': dict(counts), 'first_tick_range': [min(first_ticks), max(first_ticks)],
                      'groups': groups}, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
