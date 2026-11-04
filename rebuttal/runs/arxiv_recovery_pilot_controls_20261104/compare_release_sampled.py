"""Compare debug and release sampled-control decisions and public tool results."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def records(path):
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    header = rows[0]
    steps = [row for row in rows[1:] if row.get('model_response') is True]
    return header, steps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--debug', type=Path, required=True)
    parser.add_argument('--release', type=Path, required=True)
    args = parser.parse_args()
    conditions = ('luna6m_E133B50_replay_f1_peragentnocond',
                  'solm_E133B50_replay_f1_peragentnocond')
    count = decisions = 0
    for seed in range(7401, 7406):
        for condition in conditions:
            for world in ('flood', 'no_flood'):
                for policy in ('aware', 'fixed', 'naive'):
                    stem = f'{condition}_{world}_{policy}'
                    folder = f'seed_{seed}'
                    name = f'trace_stateless_explicit_8_{stem}.jsonl'
                    left, ls = records(args.debug / folder / name)
                    right, rs = records(args.release / folder / name)
                    for key in ('system_prompt_sha256', 'tool_schema_sha256', 'architecture',
                                'agent_count', 'seed', 'conversation_mode', 'cache_mode'):
                        assert left.get(key) == right.get(key), (folder, stem, key)
                    assert len(ls) == len(rs), (folder, stem, len(ls), len(rs))
                    for index, (a, b) in enumerate(zip(ls, rs)):
                        for key in ('tick_before', 'tick_after', 'action_name', 'action_result',
                                    'action_valid', 'dispatched', 'tool_args_json', 'tool_result_content'):
                            assert a.get(key) == b.get(key), (folder, stem, index, key)
                        ac, bc = a.get('clock_input') or {}, b.get('clock_input') or {}
                        for key in ('applied_ms', 'rate_hz', 'carry_before', 'carry_after',
                                    'requested_ticks', 'charged_ticks', 'sampled', 'terminal_clipped'):
                            assert ac.get(key) == bc.get(key), (folder, stem, index, 'clock', key)
                        decisions += 1
                    result_name = stem + '.result.json'
                    a = json.loads((args.debug / folder / result_name).read_text())
                    b = json.loads((args.release / folder / result_name).read_text())
                    assert a['replay']['passed'] and b['replay']['passed']
                    for key in ('outcome', 'survival_ticks', 'scenario_results'):
                        assert a['result'].get(key) == b['result'].get(key), (folder, stem, key)
                    count += 1
    assert count == 60
    print(json.dumps({'status': 'passed', 'episodes': count, 'decision_rows': decisions}, indent=2))


if __name__ == '__main__':
    main()
