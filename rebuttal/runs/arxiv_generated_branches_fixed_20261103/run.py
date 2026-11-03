#!/usr/bin/env python3
"""Local paired playthroughs of both generated training choices."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools import evaluate_generated_research as evaluation  # noqa: E402
from tools.generated_research_policy import BRANCHES, play  # noqa: E402

SEEDS = tuple(range(201, 211))
BUDGET_TICK = 2000


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--sim-binary', required=True, type=Path)
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    binary = args.sim_binary.resolve()
    if not binary.is_file() or not os.access(binary, os.X_OK):
        parser.error('sim binary must be executable')
    os.environ['THAW_SIM_BINARY'] = str(binary)
    rows, failures = [], []
    for seed in SEEDS:
        try:
            passive = play(seed, passive=True, config=BRANCHES)
            choices = [play(seed, config=BRANCHES, goal_node=f'r2_{i}') for i in (0, 1)]
            for index, choice in enumerate(choices):
                failures.extend(evaluation.validate_pair(choice, passive, BUDGET_TICK))
                selected = {n for n in choice['unlocked'] if n.startswith('r1_')}
                if selected != {f'r1_{index}'} or f'r2_{index}' not in choice['unlocked']:
                    failures.append(f'seed {seed}: choice {index} did not unlock its own branch')
            rows.append({'seed': seed, 'passive': passive, 'choices': choices})
            print(f'seed {seed}: completed', flush=True)
        except Exception as exc:
            failures.append(f'seed {seed}: {type(exc).__name__}: {exc}')
            rows.append({'seed': seed, 'error': str(exc)})
            print(f'seed {seed}: failed: {exc}', flush=True)
    report = {'status': 'passed' if not failures else 'failed', 'seeds': SEEDS,
              'goal_budget_tick': BUDGET_TICK, 'model_calls': 0,
              'benchmark_admitted': False, 'failures': failures, 'rows': rows}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps({'status': report['status'], 'failures': failures}), flush=True)
    return 0 if not failures else 1


if __name__ == '__main__':
    raise SystemExit(main())
