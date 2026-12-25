"""Stage the ground animals, overgrown ground and scientists for art review.

    .venv/bin/python tools/viewer/build_creature_stage.py OUTPUT.json

This is an authored art fixture, not a simulation recording. It takes the map
of a play mission, puts one zone in the chosen terrain state, and walks the
herd animal, two ore mites and a striking grazer past three scientists, so
one capture compares them. Play it with the viewer's --replay flag.
"""

import argparse
import json
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MISSION = ROOT / "episodes" / "play" / "living_colony.toml"
FIRST, STEP, COUNT = 100, 10, 13
# Kind, offset from the stage zone, step per frame, state while standing.
HERD = (
    ("trellis_grazer", (-26.0, 22.0), (0.0, 0.0), "feeding"),
    ("ore_mite", (3.0, 50.0), (0.0, 0.0), "feeding"),
    ("ore_mite", (26.0, 64.0), (-0.7, 0.3), "patrolling"),
    ("grazer", (-40.0, -12.0), (1.2, 0.5), "hunting"),
)
SCIENTISTS = (
    ("gather", (4.0, 8.0), (0.0, 0.0)),
    ("move", (-12.0, 34.0), (1.0, 1.0)),
    ("noop", (34.0, 38.0), (0.0, 0.0)),
)


def mission_map(config: dict) -> dict:
    """The public map of an episode config, as a replay file writes it."""
    home = config["outpost"].get("zone_id", config["map"]["zones"][0]["zone_id"])
    zones = [
        {
            "id": zone["zone_id"],
            "name": zone["name"],
            "x": zone["position"]["x"],
            "y": zone["position"]["y"],
            "is_outpost": zone["zone_id"] == home,
            "terrain": zone["initial_terrain"],
        }
        for zone in config["map"]["zones"]
    ]
    at = {zone["id"]: [zone["x"], zone["y"]] for zone in zones}
    routes = [
        {"id": r["route_id"], "a": at[r["zone_a"]], "b": at[r["zone_b"]]}
        for r in config["map"]["routes"]
    ]
    resources = [
        {
            "id": 1000 + k,
            "zone_id": r["zone_id"],
            "resource_type": r["resource_type"],
            "quantity_max": r["quantity_max"],
        }
        for k, r in enumerate(config["resources"])
    ]
    return {"zones": zones, "routes": routes, "resources": resources}


def stage(config: dict, terrain: str, zone_id: int) -> dict:
    """The review replay: `terrain` on the stage zone, every animal there."""
    public = mission_map(config)
    center = next((z["x"], z["y"]) for z in public["zones"] if z["id"] == zone_id)
    last = FIRST + STEP * (COUNT - 1)

    def spot(offset, step, k):
        return {axis: center[i] + offset[i] + step[i] * k for i, axis in enumerate("xy")}

    frames = [
        {
            "tick": FIRST + k * STEP,
            "base_health": 100.0,
            "buffers": {"thermal": 24.0, "power": 24.0, "biofilter": 24.0},
            "thaw": 0.5,
            "agents": [
                {"id": n, "action": act, "energy": 90.0, "progress": 0.4, **spot(at, step, k)}
                for n, (act, at, step) in enumerate(SCIENTISTS)
            ],
            "nodes": [{"id": r["id"], "q": r["quantity_max"]} for r in public["resources"]],
            "zones": [
                {
                    "id": z["id"],
                    "terrain": terrain if z["id"] == zone_id else z["terrain"],
                    "thaw": 1.0 if z["id"] == zone_id else 0.0,
                }
                for z in public["zones"]
            ],
            "fauna": [
                {"id": 40 + n, "type": kind, "state": state, "zone": zone_id, **spot(at, step, k)}
                for n, (kind, at, step, state) in enumerate(HERD)
            ],
        }
        for k in range(COUNT)
    ]
    return {
        "version": 2,
        "episode": {
            "config": "creature_stage",
            "mode": "endurance",
            "max_ticks": last,
            "agent_count": len(SCIENTISTS),
            "max_energy": 100.0,
            "initial_integrity": 100.0,
            "tick_rate": 60.0,
            "seed": 1,
            "stride": STEP,
            "source": "creature_stage",
            "controller": "authored art stage",
            "first_tick": FIRST,
            "final_tick": last,
            "outcome": "incomplete",
        },
        "subsystems": {
            name: {"buffer_max": 30.0, "initial_buffer": 24.0, "drain_rate": 0.02}
            for name in ("thermal", "power", "biofilter")
        },
        "has_buffers": True,
        "map": public,
        "frames": frames,
    }


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("output", type=Path)
    parser.add_argument("--mission", type=Path, default=MISSION, help="episode config for the map")
    parser.add_argument("--zone", type=int, default=121, help="zone id that holds the stage")
    parser.add_argument("--terrain", default="overgrown", help="the stage zone's terrain state")
    args = parser.parse_args(argv)
    config = tomllib.loads(args.mission.read_text())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    data = stage(config, args.terrain, args.zone)
    args.output.write_text(json.dumps(data, separators=(",", ":")))


if __name__ == "__main__":
    main()
