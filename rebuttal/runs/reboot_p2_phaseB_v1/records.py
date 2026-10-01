#!/usr/bin/env python3
"""Print the small record files of phase B for git add -f: per block the
summary, manifests, run status, batch id, checksums, launch and runner logs,
and analysis; never traces, metrics or per-episode logs."""
import sys
from pathlib import Path

HERE = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
KEEP = {"summary.jsonl", "manifest.json", "run_status.json", "batch_id", "SHA256SUMS",
        "launch.log", "runner.log"}
for block in sorted(p for p in HERE.iterdir() if p.is_dir()):
    for f in sorted(block.rglob("*")):
        if not f.is_file():
            continue
        rel = f.relative_to(block)
        top = rel.parts[0]
        if (len(rel.parts) == 1 and (f.name in KEEP or f.suffix in (".json", ".log", ".sh")
                                     and block.name.startswith("b0_legibility"))) \
                or top in ("manifests", "analysis"):
            if f.stat().st_size < 2_000_000:
                print(f.relative_to(ROOT))
