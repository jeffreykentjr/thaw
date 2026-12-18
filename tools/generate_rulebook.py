#!/usr/bin/env python3
"""Generate the SOP rulebook text from a current route-topology config."""

from __future__ import annotations

import argparse
from pathlib import Path

try:
    import tomllib

    def _load_toml_text(text: str) -> dict:
        return tomllib.loads(text)
except ModuleNotFoundError:  # Python < 3.11: fall back to the toml package
    import toml as _toml

    def _load_toml_text(text: str) -> dict:
        return _toml.loads(text)


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG = PROJECT_ROOT / "episodes" / "route_phased.toml"
DEFAULT_OUTPUT = PROJECT_ROOT / "openreward" / "rulebook_route_phased.txt"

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
    "- A route edge is committed once entered. Retargeting changes the final destination, but the agent finishes the current edge before rerouting at its endpoint.",
    "- While ON a route, gather/deposit return FailedPrecondition. The agent must reach the destination zone first.",
    "- Movement energy per tick = base_move_cost * distance actually traveled that tick * route base_traversal_cost * route_terrain_multiplier. Flooded routes are impassable.",
    "- Watch the LOCATION line in each observation: kind=in_zone vs kind=on_route tells you which actions are valid.",
]

def _integrity_lines(process_duration: int, tick_compression: float = 1.0) -> list[str]:
    """Subsystem failure-model lines, with the process-duration example and the
    per-tick rates derived from the loaded config so they stay correct for
    mini variants that divide the durations down and for configs whose
    tick_compression scales the sim's hardcoded per-tick rates (the same
    scaling the sim applies: OFFLINE_INTEGRITY_DRAIN_UNIT * tc,
    SUBSYSTEM_HEALTH_DEGRADE_RATE * tc)."""
    tc = float(tick_compression or 1.0)
    base = 0.05 * tc
    health_decay = (1.0 / 60.0) * tc

    def _ticks_per_point(rate: float) -> str:
        ticks = 1.0 / rate
        if ticks >= 2.0:
            return f"1% integrity per {ticks:.0f} ticks"
        return f"{ticks:.1f} ticks per 1%"

    return [
        "- Each subsystem has two values: buffer (depleted by drain, refilled by deposit) and health (decays only when the subsystem is non-operational).",
        f"- A subsystem becomes non-operational when its buffer reaches 0 OR its health reaches 0. While non-operational, health decays at {health_decay:.3f}/tick.",
        "- Refilling the buffer before health reaches 0 restores the subsystem; an empty buffer is recoverable, an empty health is terminal.",
        f"- Base outpost integrity drain is 0 when all subsystems are operational. Each offline subsystem adds {base:.3g} * n_offline^2 per tick:",
        f"    n_offline=1 -> {base:.2f}/tick ({_ticks_per_point(base)})",
        f"    n_offline=2 -> {base * 4:.2f}/tick ({_ticks_per_point(base * 4)}; cascade!)",
        f"    n_offline=3 -> {base * 9:.2f}/tick ({_ticks_per_point(base * 9)}; terminal fast)",
        "- Those rates are a floor: cold damage (thermal offline) and contamination (biofilter offline) add further integrity drain on top.",
        "- Thermal offline throttles outpost energy regen to 25% of nominal.",
        f"- Power offline doubles processing duration (shared base example: a {process_duration}-tick Process becomes {process_duration * 2} ticks). Scientist-specific skill timings are shown in observations.",
        "- Priority: compare buffer / drain_rate and serve the subsystem with the shortest runway. Once two subsystems go offline at once the cascade is fast.",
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
    """Build the rulebook text from a config file path (CLI entry point)."""
    raw = _load_toml_text(config_path.read_text())
    return build_rulebook_text(raw, config_path.stem)


def build_rulebook_text(raw: dict, config_label: str) -> str:
    """Build the rulebook text from an already-parsed episode config dict.

    Split out from build_rulebook so in-process consumers holding a parsed
    TOML (openreward/server.py generates the SOP rulebook per episode at
    setup()) can share the exact builder the CLI uses.
    """
    outpost = raw.get("outpost", {})
    thermal = float(outpost.get("thermal", {}).get("drain_rate", 0.0) or 0.0)
    power = float(outpost.get("power", {}).get("drain_rate", 0.0) or 0.0)
    biofilter = float(outpost.get("biofilter", {}).get("drain_rate", 0.0) or 0.0)
    params = raw.get("params", {}) or {}
    process_duration = int(params.get("process_duration", 30) or 30)
    tick_compression = float(params.get("tick_compression", 1.0) or 1.0)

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
        "- Output = round(input quantity * quality * yield factor), minimum 1. Quality is applied exactly once here; gathering quantity is unaffected.",
        "- Rust rounds non-negative yields to the nearest integer with half values rounded upward.",
        "- Each Gather fills one empty inventory slot with up to 5 raw units. Normally fill the available slots before returning unless subsystem runway demands an early delivery.",
        "- Process and Deposit each operate on one inventory slot per call. A full raw inventory remains processable: output replaces the input slot when no spare exists. Each deposited good unit adds one point to its matching subsystem buffer, capped at buffer_max.",
        "",
        "Movement (graph topology):",
        *MOVEMENT_LINES,
        "",
        "Subsystem failure model:",
        *_integrity_lines(process_duration, tick_compression),
        "",
        "Resource availability:",
        *_availability_lines(raw),
        "- Resource quality multiplies processed yield; quantity_max is node capacity; regen_rate is raw units restored per tick.",
        "",
        f"{config_label} subsystem drain rates (per tick):",
        f"- Thermal drain: {thermal:.12g}",
        f"- Power drain: {power:.12g}",
        f"- Biofilter drain: {biofilter:.12g}",
        "",
        "Operating policy:",
        "- Target the subsystem with the shortest runway (buffer / drain_rate), including travel, gather, process, and deposit time.",
        "- Run gather -> process -> deposit as a continuous loop.",
        "- Plan around route traversal time when dispatching to far zones; while ON a route the agent cannot gather/deposit.",
        "- Avoid letting two subsystems go offline simultaneously -- the integrity cascade goes quadratic.",
        "- Never leave an agent idle.",
        "",
        "Role assignment:",
        "- With 4 agents: 1 thermal, 1 power, 1 biofilter, 1 floater on the shortest-runway subsystem.",
        "- With 2 agents: power is usually the binding lane; the second agent floats between thermal and biofilter.",
        "",
        "Long-running action guidance:",
        "- If an action returns status:pending, the action is still executing.",
        "- Do not reissue the same action while it is pending.",
        "- Observe submits no action and does not interrupt work. Whether time passes during the model call depends on the episode clock mode; avoid redundant polling.",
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
