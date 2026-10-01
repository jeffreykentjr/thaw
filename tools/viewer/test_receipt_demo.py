"""tools/viewer/receipt_demo.py records every receipt status (UI-5).

Runs the demo against the built sim (skipped without one) and checks that
the sidecar holds the four statuses the message layer draws, and that its
bandwidth rows are the metrics log's complement at every tick.
"""

from __future__ import annotations

import bisect
import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for path in (HERE, ROOT, ROOT / "tools" / "experiments"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

import receipt_demo  # noqa: E402


def _sim_binary_available() -> bool:
    try:
        from openreward import sim_manager

        sim_manager._find_thaw_sim_binary()
        return True
    except Exception:
        return False


@pytest.mark.skipif(not _sim_binary_available(), reason="thaw-sim binary not built")
def test_demo_records_every_receipt_status(tmp_path, monkeypatch):
    monkeypatch.chdir(ROOT)
    for var in ("THAW_METRICS_PATH", "THAW_SIM_EXTRA_ARGS"):
        monkeypatch.setenv(var, "")
    assert receipt_demo.main(["--out-dir", str(tmp_path)]) == 0
    rows = [json.loads(line)
            for line in (tmp_path / "receipts.sidecar.jsonl").read_text().splitlines()]
    assert rows[0]["kind"] == "header" and rows[0]["config"] == "fog_r60_1x"
    sends = [r for r in rows if r["kind"] == "message"]
    statuses = {r["status"] for r in sends}
    assert {"delivered", "out_of_range", "too_long", "no_bandwidth"} <= statuses
    # Refused sends are not charged; the out-of-range note is.
    for r in sends:
        if r["status"] in ("too_long", "no_bandwidth"):
            assert r["cost"] == 0, r
    assert next(r for r in sends if r["status"] == "out_of_range")["cost"] >= 1
    # The note from 1 to 0 back at the outpost is delivered and rendered.
    last = sends[-1]
    assert (last["agent"], last["delivered_to"]) == (1, [0])
    inbox = [r for r in rows if r["kind"] == "inbox"]
    assert [last["agent"], last["tick"], last["seq"]] in inbox[-1]["keys"]
    # Bandwidth rows: max minus the metrics log's bandwidth_used, per tick.
    import fog_readouts as fr

    bw = [r for r in rows if r["kind"] == "bandwidth"]
    cap = bw[0]["max"]
    tracks = fr.agent_tracks(fr.read_metrics(tmp_path / "receipts.bin"))
    assert tracks
    for agent, track in tracks.items():
        mine = [(r["tick"], r["remaining"]) for r in bw if r["agent"] == agent]
        ticks = [t for t, _ in mine]
        for row in track:
            i = bisect.bisect_right(ticks, row["tick"]) - 1
            assert i >= 0 and mine[i][1] == cap - row["used"], (agent, row["tick"])
