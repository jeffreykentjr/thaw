#!/usr/bin/env python3
"""Run the existing two-choice checker on the expanded public seed set."""
import argparse
import importlib.util
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[3]
source = root / 'rebuttal/runs/arxiv_generated_branches_fixed_20261103/run.py'
spec = importlib.util.spec_from_file_location('generated_choice_check', source)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
module.SEEDS = tuple(range(10000, 10030))
parser = argparse.ArgumentParser()
parser.add_argument('--sim-binary', required=True)
parser.add_argument('--out', required=True)
args = parser.parse_args()
sys.argv = [str(source), '--sim-binary', args.sim_binary, '--out', args.out]
raise SystemExit(module.main())
