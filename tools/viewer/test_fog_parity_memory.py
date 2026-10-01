"""The expected-memory fixture of the viewer's fog parity test is current,
and it says what SightingMemory does on the scripted path."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import fog_parity_memory as fpm  # noqa: E402


def load_fixture() -> dict:
    return json.loads(fpm.VISIBILITY.read_text())


def test_checked_in_memory_fixture_is_current():
    rendered = fpm.render(load_fixture())
    assert fpm.MEMORY.read_text() == rendered, (
        "thaw-viewer/tests/fixtures/fog_memory.json is stale; "
        "rerun .venv/bin/python tools/viewer/fog_parity_memory.py"
    )


def test_check_flag_reports_a_stale_file(tmp_path):
    out = tmp_path / "fog_memory.json"
    out.write_text("{}\n")
    assert fpm.main(["--out", str(out), "--check"]) == 1
    assert fpm.main(["--out", str(out)]) == 0
    assert fpm.main(["--out", str(out), "--check"]) == 0


def test_memory_follows_the_scripted_path():
    rows = {(r["tick"], r["agent"]): r for r in fpm.memory_rows(load_fixture())}
    # Nothing but the outpost in view at the start.
    assert rows[(1, 0)]["nodes"] == []
    assert rows[(1, 0)]["zones_seen"] == [0]
    # Zone 3's node was seen at 40 on tick 26, then dropped to 10 while power
    # was down (27-30): the memory keeps 40 until it is seen again on 31.
    node = next(n for n in rows[(30, 0)]["nodes"] if n["zone"] == 3)
    assert node["tick"] == 26
    assert abs(node["quantity"] - 40.0) < 0.1
    node = next(n for n in rows[(31, 0)]["nodes"] if n["zone"] == 3)
    assert node["tick"] == 31
    assert abs(node["quantity"] - 10.0) < 0.1
    # Zone 1's moved node was seen from 50 away, zone 1's center never at
    # that spot: the node is remembered before the zone is seen.
    r13 = rows[(13, 0)]
    assert any(n["zone"] == 1 for n in r13["nodes"])
    assert 1 not in r13["zones_seen"]
    # Predictions grow from the remembered quantity at the published rate.
    last = max(t for t, _ in rows)
    for n in rows[(last, 1)]["nodes"]:
        expected = min(n["quantity_max"], n["quantity"] + n["regen_rate"] * (last - n["tick"]))
        assert abs(n["predicted"] - expected) < 1e-9
