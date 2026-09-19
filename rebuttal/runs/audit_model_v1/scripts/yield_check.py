#!/usr/bin/env python3
"""Compare the analyzer's per-gather yield and optimistic supply bound with
the sim's f32 arithmetic and per-gather rounding for the level configs."""
import math
import struct
import sys

sys.path.insert(0, "~/Documents/scratch/thaw/.worktrees/wf_bfd2b77f-219-1/tools")
from config_feasibility import (  # noqa: E402
    LANE_MAP, load_episode, expand_resource_instances, resolve_deterministic_disasters,
    optimistic_processed_supply_upper, processed_units_per_cycle, rust_round,
)
from pathlib import Path  # noqa: E402


def f32(x: float) -> float:
    return struct.unpack("f", struct.pack("f", x))[0]


def sim_yield(quantity: int, quality: float, factor: float) -> int:
    # processed_yield_amount: ((quantity as f32) * quality * yield_factor).round().max(1.0)
    v = f32(f32(f32(quantity) * f32(quality)) * f32(factor))
    r = math.floor(v + 0.5) if v >= 0 else math.ceil(v - 0.5)  # Rust round: half away from zero
    return max(1, int(r))


for cfg in ("level0_1x", "level1_1x"):
    ep = load_episode(Path(f"~/Documents/scratch/thaw/.worktrees/wf_bfd2b77f-219-1/episodes/{cfg}.toml"))
    dis, _ = resolve_deterministic_disasters(ep)
    nodes = expand_resource_instances(ep, dis)
    print(f"== {cfg} horizon={ep.horizon_ticks}")
    print(f"{'node':10s} {'type':17s} {'q':>4s} {'qmax':>5s} {'regen':>7s} {'tool_y':>6s} {'sim_y':>5s} {'bound':>7s} {'sim_exact_supply':>16s}")
    for n in nodes:
        factor = float(LANE_MAP[n.resource_type]["yield_factor"])
        ty = processed_units_per_cycle(n)
        sy = sim_yield(int(math.ceil(min(5.0, n.quantity_max))), n.quality, factor)
        bound = optimistic_processed_supply_upper(ep, n, dis, ep.horizon_ticks)
        # sim-side exact supply if the node were drained continuously at the
        # maximum rate: gathers = (qmax + regen * horizon) / 5, each yielding sy.
        raw_total = n.quantity_max + n.regen_rate * ep.horizon_ticks
        exact = math.floor(raw_total / 5.0) * sy
        flag = "" if exact <= bound else "  <-- bound below sim-reachable supply"
        print(f"{n.node_id:10s} {n.resource_type:17s} {n.quality:4.2f} {n.quantity_max:5.0f} {n.regen_rate:7.4f} {ty:6d} {sy:5d} {bound:7.0f} {exact:16d}{flag}")
    # Tie-break probe: values that are exact .5 after f32 multiplication
    print("tie probe: quality 0.625 geothermal -> tool", rust_round(5 * 0.625 * 0.8), "sim", sim_yield(5, 0.625, 0.8))
