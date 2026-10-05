"""The message cost rules stated to agent authors match thaw-protocol.

The base cost per payload kind and the two text constants (TEXT_FREE_BYTES,
TEXT_MAX_BYTES) live in thaw-protocol/src/types.rs. docs/api.md and the
served thaw-rules.json repeat them; these checks read all three so the copies
cannot drift apart.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TYPES = ROOT / "thaw-protocol" / "src" / "types.rs"


def _rust_source() -> str:
    return TYPES.read_text()


def rust_constants() -> dict[str, int]:
    found = dict(re.findall(r"pub const (TEXT_\w+): usize = (\d+);", _rust_source()))
    return {name: int(value) for name, value in found.items()}


def rust_base_costs() -> dict[str, int]:
    source = _rust_source()
    body = source[source.index("pub fn base_cost"):]
    body = body[:body.index("\n    }\n")]
    return {kind: int(cost) for kind, cost in
            re.findall(r"MessagePayload::(\w+) \{ \.\. \} => (\d+),", body)}


def test_the_rust_source_parses():
    assert rust_constants() == {"TEXT_FREE_BYTES": 16, "TEXT_MAX_BYTES": 120}
    costs = rust_base_costs()
    assert len(costs) == 14, costs
    assert costs["Intent"] == 1 and costs["Note"] == 1
    assert costs["FaunaAlert"] == 1 and costs["Rally"] == 2
    assert costs["Suspect"] == 1
    assert costs["Ping"] == 1


def test_rules_json_mirrors_the_protocol():
    rules = json.loads((ROOT / "thaw-rules.json").read_text())
    send = rules["actions"]["send_message"]
    assert {kind: entry["bandwidth_cost"]
            for kind, entry in send["message_types"].items()} == rust_base_costs()
    constants = rust_constants()
    assert send["text_free_bytes"] == constants["TEXT_FREE_BYTES"]
    assert send["text_max_bytes"] == constants["TEXT_MAX_BYTES"]
    assert set(send["receipt"]["statuses"]) == {
        "delivered", "out_of_range", "dropped", "queued", "no_bandwidth",
        "too_long", "invalid_target", "quarantined", "channel_closed"}


def test_api_doc_mirrors_the_protocol():
    doc = (ROOT / "docs" / "api.md").read_text()
    table = dict(re.findall(r"^\| `(\w+)` \| (\d+) \|$", doc, flags=re.MULTILINE))
    assert {kind: int(cost) for kind, cost in table.items()} == rust_base_costs()
    constants = rust_constants()
    assert f"TEXT_FREE_BYTES = {constants['TEXT_FREE_BYTES']}" in doc
    assert f"TEXT_MAX_BYTES = {constants['TEXT_MAX_BYTES']}" in doc
    assert f"over {constants['TEXT_MAX_BYTES']} bytes" in doc
