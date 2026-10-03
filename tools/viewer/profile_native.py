#!/usr/bin/env python3
"""Run the viewer's frame profiler and sample Linux DRM memory allocations.

Usage: .venv/bin/python tools/viewer/profile_native.py -- VIEWER [ARGS...]
Pass --frame-stats SECONDS to the viewer. Memory totals include all GPU
resources, not just textures. Integrated GPUs can place most resources in
GTT; the requested VRAM pool alone is not a useful resident-memory measure.
"""
from __future__ import annotations

from pathlib import Path
import re
import subprocess
import sys
import time


def memory(pid):
    clients = {}
    for path in Path(f"/proc/{pid}/fdinfo").glob("*"):
        try:
            fields = dict(line.split(":", 1) for line in path.read_text().splitlines()
                          if ":" in line)
        except OSError:
            continue
        client = fields.get("drm-client-id")
        if client is None:
            continue
        key = (fields.get("drm-pdev"), client)
        values = {}
        for name in ("drm-total-vram", "drm-total-gtt", "drm-resident-vram", "drm-resident-gtt"):
            value = fields.get(name, "")
            match = re.fullmatch(r"\s*(\d+) KiB\s*", value)
            if match:
                values[name] = int(match[1]) * 1024
        clients[key] = values
    return {name: sum(row.get(name, 0) for row in clients.values())
            for name in {name for row in clients.values() for name in row}}


def main():
    args = sys.argv[1:]
    if args[:1] == ["--"]:
        args = args[1:]
    if not args:
        raise SystemExit(__doc__)
    process = subprocess.Popen(args)
    peaks = {}
    while process.poll() is None:
        for name, value in memory(process.pid).items():
            peaks[name] = max(peaks.get(name, 0), value)
        time.sleep(.05)
    for name, value in sorted(peaks.items()):
        print(f"memory-profile: peak {name} {value / 2**20:.2f} MiB")
    if not peaks:
        print("memory-profile: DRM accounting unavailable on this device")
    raise SystemExit(process.returncode)


if __name__ == "__main__":
    main()
