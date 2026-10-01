#!/usr/bin/env python3
"""For each finished block of this batch: write the P3 readouts
(tools/experiments/p3_readouts.py) to <block>/analysis/p3_readouts.json
while every metrics log is still there, then delete the sim metrics logs
other than seed 1 and gzip the traces (the readouts read .jsonl.gz).

A block is finished when its launch.log has an "end" line.

Usage: .venv/bin/python rebuttal/runs/reboot_p3_phaseB_v1/prune.py
"""
import gzip
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
freed = 0
for block in sorted(p for p in HERE.iterdir() if p.is_dir()):
    log = block / "launch.log"
    if not log.exists() or " end " not in log.read_text():
        continue
    out = block / "analysis" / "p3_readouts.json"
    if not out.exists():
        out.parent.mkdir(exist_ok=True)
        res = subprocess.run(
            [sys.executable, str(ROOT / "tools/experiments/p3_readouts.py"), "--json", str(block)],
            cwd=ROOT, capture_output=True, text=True)
        if res.returncode != 0:
            # A fauna-free block (the scalem3_1x twin) has no P3 readouts.
            print(f"{block.name}: no P3 readouts (exit {res.returncode})")
            out.write_text('{"p3_readouts": null, "reason": "no fauna condition"}\n')
        else:
            out.write_text(res.stdout)
    for f in block.glob("*/metrics/*.bin"):
        if "_s1_a" not in f.name:
            freed += f.stat().st_size
            f.unlink()
    for f in block.glob("*/traces/*.jsonl"):
        before = f.stat().st_size
        with open(f, "rb") as src, gzip.open(str(f) + ".gz", "wb") as dst:
            shutil.copyfileobj(src, dst)
        freed += before - Path(str(f) + ".gz").stat().st_size
        f.unlink()
print(f"freed {freed / 1e6:.0f} MB")
