#!/usr/bin/env python3
"""Generate the SOP rulebook text from the current or_standard config."""

from __future__ import annotations

import argparse
import tomllib
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG = PROJECT_ROOT / "episodes" / "or_standard.toml"
DEFAULT_OUTPUT = PROJECT_ROOT / "rulebook.txt"

YIELD_FACTORS = {
    "GeothermalOre": 0.8,
    "CryoCrystal": 0.6,
    "XenofloraSample": 0.7,
}

RESOURCE_LABELS = {
    "geothermal_ore": "GeothermalOre",
    "cryo_crystal": "CryoCrystal",
    "xenoflora_sample": "XenofloraSample",
}

CHAIN_LINES = [
    "- Ore -> Heat Cell -> Thermal",
    "- Crystal -> Fuel Rod -> Power",
    "- Xenoflora -> Filter Compound -> Biofilter",
]


def _availability_lines(raw: dict) -> list[str]:
    resources = raw.get("resources", [])
    first_rows = {}
    for resource in resources:
        resource_type = resource.get("resource_type")
        if resource_type and resource_type not in first_rows:
            first_rows[resource_type] = resource

    if first_rows and all(float(row.get("requires_thaw_level", 0.0) or 0.0) <= 0.0 for row in first_rows.values()):
        return [
            "- On the current compact or_standard map, ore, crystal, and xenoflora nodes are available from episode start.",
            "- Cryo crystal supply is fragile under plague/disaster pressure; do not rely on only one crystal lane.",
        ]

    lines = []
    for resource_type in ("geothermal_ore", "cryo_crystal", "xenoflora_sample"):
        row = first_rows.get(resource_type)
        if not row:
            continue
        label = RESOURCE_LABELS[resource_type]
        requires = float(row.get("requires_thaw_level", 0.0) or 0.0)
        line = f"- {label} appears at thaw >= {requires:.2f}"
        degrade_at = row.get("degrade_at_thaw_level")
        if degrade_at is not None:
            line += f" and degrades above thaw {float(degrade_at):.2f}"
        line += "."
        lines.append(line)
    return lines


def build_rulebook(config_path: Path) -> str:
    raw = tomllib.loads(config_path.read_text())
    outpost = raw.get("outpost", {})
    thermal = float(outpost.get("thermal", {}).get("drain_rate", 0.0) or 0.0)
    power = float(outpost.get("power", {}).get("drain_rate", 0.0) or 0.0)
    biofilter = float(outpost.get("biofilter", {}).get("drain_rate", 0.0) or 0.0)

    lines = [
        "THAW SOP RULEBOOK",
        "",
        "Supply chains:",
        *CHAIN_LINES,
        "",
        "Processing yield factors:",
        f"- GeothermalOre -> HeatCell: {YIELD_FACTORS['GeothermalOre']}",
        f"- CryoCrystal -> FuelRod: {YIELD_FACTORS['CryoCrystal']}",
        f"- XenofloraSample -> FilterCompound: {YIELD_FACTORS['XenofloraSample']}",
        "",
        "Resource availability:",
        *_availability_lines(raw),
        "",
        "or_standard subsystem drain rates (per tick):",
        f"- Thermal drain: {thermal:.12g}",
        f"- Power drain: {power:.12g}",
        f"- Biofilter drain: {biofilter:.12g}",
        "",
        "Operating policy:",
        "- Always target the subsystem with the lowest buffer.",
        "- Run gather -> process -> deposit as a continuous loop.",
        "- Never leave an agent idle.",
        "",
        "Role assignment:",
        "- Assign Agent 0 and Agent 1 to thermal/power work.",
        "- Assign Agent 2 to biofilter work.",
        "- Assign Agent 3 to float to the current lowest buffer.",
        "",
        "Long-running action guidance:",
        "- If an action returns status:pending, the action is still executing.",
        "- Do not reissue the same action while it is pending.",
        "- Use observe to poll until the action completes or fails.",
    ]
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate the Thaw SOP rulebook from a config")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    text = build_rulebook(args.config)
    args.output.write_text(text)
    print(args.output)


if __name__ == "__main__":
    main()
