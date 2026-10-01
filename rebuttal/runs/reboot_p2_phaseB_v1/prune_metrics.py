#!/usr/bin/env python3
"""Delete sim metrics logs other than seed 1 in finished phase B blocks, and
gzip their traces (the readouts read .jsonl.gz).

A block is finished when its launch.log has an "end" line. Run after
behavioral_readouts.py has written the block's analysis/.

Usage: .venv/bin/python rebuttal/runs/reboot_p2_phaseB_v1/prune_metrics.py
"""
import gzip
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
freed = 0
for block in sorted(p for p in HERE.iterdir() if p.is_dir()):
    log = block / "launch.log"
    if not log.exists() or " end " not in log.read_text():
        continue
    if not (block / "analysis" / "behavioral_readouts.json").exists():
        print(f"skip {block.name}: no readouts yet")
        continue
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
