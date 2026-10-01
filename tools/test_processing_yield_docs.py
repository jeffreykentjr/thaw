"""The processing-yield rule stated to agents and agent authors matches the sim.

#283: docs/rulebook.md once said floor() while the sim rounds. These checks read
the sim source and every copy of the rule a reader can reach (the author
rulebook, the served thaw-rules.json, the generated SOP rulebook and the LLM
mechanics block) so the two cannot drift apart silently again.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))


def _yield_fn_body() -> str:
    src = (ROOT / "thaw-sim" / "src" / "systems" / "simulation.rs").read_text()
    match = re.search(
        r"fn processed_yield_amount\([^)]*\)\s*->\s*u32\s*\{(.*?)\n\}", src, re.S
    )
    assert match, "processed_yield_amount not found in simulation.rs"
    return match.group(1)


def test_sim_rounds_and_floors_at_one():
    body = _yield_fn_body()
    assert "quantity as f32" in body and "quality" in body and "yield_factor" in body
    assert ".round()" in body
    assert ".max(1.0)" in body
    assert ".floor()" not in body and ".trunc()" not in body


def test_author_rulebook_states_round_not_floor():
    text = (ROOT / "docs" / "rulebook.md").read_text()
    assert "round(input_quantity * quality * yield_factor), minimum 1" in text
    assert not re.search(r"floor\(\s*input_quantity", text)


def _find_key(node, key):
    if isinstance(node, dict):
        if key in node:
            return node
        for value in node.values():
            found = _find_key(value, key)
            if found is not None:
                return found
    elif isinstance(node, list):
        for value in node:
            found = _find_key(value, key)
            if found is not None:
                return found
    return None


def test_served_rules_state_round():
    rules = json.loads((ROOT / "thaw-rules.json").read_text())
    process = _find_key(rules, "yield_formula")
    assert process is not None, "thaw-rules.json has no yield_formula"
    assert process["yield_formula"].startswith(
        "round(input_quantity * quality * yield_factor), minimum 1"
    )
    assert "exactly once" in process["quality_effect"]


def test_generated_sop_rulebook_states_round():
    from generate_rulebook import build_rulebook

    text = build_rulebook(ROOT / "episodes" / "route_phased.toml")
    assert "round(input quantity * quality * yield factor), minimum 1" in text
    assert "floor(" not in text


def test_llm_mechanics_state_round():
    from openreward.observation import _mechanics_json

    mech = _mechanics_json({"params": {}})
    assert mech["processing_yield_formula"].startswith("round(")
    assert "round(" in mech["resource_quality_effect"]


def test_issue_283_table_under_rust_rounding():
    """Buffer units per full 5-unit gather on the 1x map, per the sim."""

    def rust_round(v: float) -> int:
        return int(v + 0.5)  # f32::round for non-negative values

    rows = {  # node: (quality, yield_factor, expected)
        10: (0.9, 0.6, 3),
        11: (0.8, 0.6, 2),
        7: (0.7, 0.8, 3),
        9: (0.5, 0.8, 2),
        8: (0.7, 0.7, 2),
    }
    for node, (quality, factor, expected) in rows.items():
        assert max(1, rust_round(5 * quality * factor)) == expected, node
