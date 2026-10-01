"""A numeric catalog policy must deliver through the unchanged supply verifier."""

from __future__ import annotations

import os
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools import g3_catalog_supply as catalog  # noqa: E402
from tools import g3_verify_supply as supply  # noqa: E402


def test_catalog_delivery_and_passive_control(tmp_path):
    binary = Path(os.environ.get("THAW_SIM_BINARY", ROOT / "target/debug/thaw-sim"))
    if not binary.is_file():
        pytest.skip("no matching thaw-sim binary; run cargo build")
    binary = binary.resolve()
    claim, attempt = catalog.record_catalog_attempt(
        "supply-train-04", binary, tmp_path / "catalog")
    assert attempt == {"phase": "done", "stop_tick": 585}
    assert [next(iter(row["action"])) for row in claim["actions"] if row["seat"] == 0] == [
        "Gather", "Move", "Move", "Process", "Deposit",
    ]
    report = supply.verify(claim, binary, tmp_path / "verified")
    assert report["status"] == "accepted"
    assert report["reason"] == "authoritative_delivery"
    assert report["actual_result"]["deposit_tick"] == 585

    config, _ = supply.build_task("supply-train-04")
    passive = {**claim, "actions": [
        {"tick": 1, "seat": seat, "action": "Noop"}
        for seat in range(config["agents"]["count"])]}
    control = supply.verify(passive, binary, tmp_path / "passive")
    assert control["status"] == "rejected"
    assert control["reason"] == "authoritative_non_delivery"
    assert control["actual_result"]["deposit_tick"] is None
