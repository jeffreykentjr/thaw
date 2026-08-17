#!/usr/bin/env python3
"""Generate the SOP rulebook text from a current route-topology config."""

from __future__ import annotations

import argparse
import tomllib
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG = PROJECT_ROOT / "episodes" / "route_phased.toml"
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

MOVEMENT_LINES = [
    "- The world is a graph: zones are points and routes are edges between them.",
    "- Each agent is either IN a zone (at the zone's center) or ON a route between two zones.",
    "- Same-zone Move = no-op success in one tick. Different-zone Move snaps the agent onto a connecting route and travels along it across multiple ticks.",
    "- Move accepts target_zone (auto-pathfinds across the graph) or target_route (travels along that specific route to its other endpoint).",
    "- While ON a route, gather/deposit return FailedPrecondition. The agent must reach the destination zone first.",
    "- Per-tick energy on a route = base_traversal_cost * route_terrain_multiplier. Flooded routes are impassable.",
    "- Watch the LOCATION line in each observation: kind=in_zone vs kind=on_route tells you which actions are valid.",
]

def _integrity_lines(process_duration: int) -> list[str]:
    """Subsystem failure-model lines, with the process-duration example derived
    from the loaded config so it stays correct for mini variants that divide
    the durations down."""
    return [
        "- Each subsystem has two values: buffer (depleted by drain, refilled by deposit) and health (decays only when the subsystem is non-operational).",
        "- A subsystem becomes non-operational when its buffer reaches 0 OR its health reaches 0. While non-operational, health decays at 1/60 per tick (~0.017/tick).",
        "- Refilling the buffer before health reaches 0 restores the subsystem; an empty buffer is recoverable, an empty health is terminal.",
        "- Base outpost integrity drain is 0 when all subsystems are operational. Each offline subsystem adds 0.05 * n_offline^2 per tick:",
        "    n_offline=1 -> 0.05/tick (1% integrity per 20 ticks)",
        "    n_offline=2 -> 0.20/tick (1% integrity per 5 ticks; cascade!)",
        "    n_offline=3 -> 0.45/tick (~2 ticks per 1%; terminal in seconds)",
        "- Thermal offline throttles outpost energy regen to 25% of nominal.",
        f"- Power offline doubles processing duration (a {process_duration}-tick Process becomes {process_duration * 2} ticks).",
        "- Priority: refill the buffer that is closest to 0. Once two subsystems go offline at once the cascade is fast.",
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
            "- Ore, crystal, and xenoflora nodes are available from episode start across multiple zones.",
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
    params = raw.get("params", {}) or {}
    process_duration = int(params.get("process_duration", 30) or 30)
    config_label = config_path.stem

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
        "Movement (graph topology):",
        *MOVEMENT_LINES,
        "",
        "Subsystem failure model:",
        *_integrity_lines(process_duration),
        "",
        "Resource availability:",
        *_availability_lines(raw),
        "",
        f"{config_label} subsystem drain rates (per tick):",
        f"- Thermal drain: {thermal:.12g}",
        f"- Power drain: {power:.12g}",
        f"- Biofilter drain: {biofilter:.12g}",
        "",
        "Operating policy:",
        "- Always target the subsystem with the lowest buffer.",
        "- Run gather -> process -> deposit as a continuous loop.",
        "- Plan around route traversal time when dispatching to far zones; while ON a route the agent cannot gather/deposit.",
        "- Avoid letting two subsystems go offline simultaneously -- the integrity cascade goes quadratic.",
        "- Never leave an agent idle.",
        "",
        "Role assignment:",
        "- With 4 agents: 1 thermal, 1 power, 1 biofilter, 1 floater on the lowest buffer.",
        "- With 2 agents: power is usually the binding lane; the second agent floats between thermal and biofilter.",
        "",
        "Long-running action guidance:",
        "- If an action returns status:pending, the action is still executing.",
        "- Do not reissue the same action while it is pending.",
        "- Use observe to poll until the action completes or fails.",
        "- A FailedPrecondition on gather/deposit while on a route means you need to finish the route first; reissue Move with target_zone set to the destination zone.",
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
