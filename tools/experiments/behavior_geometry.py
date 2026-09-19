"""Episode geometry for behavior analysis: zones, routes, lanes, and the
position -> zone / route inference used to read movement out of the sim's
per-tick metrics log.

The metrics log (tools/decode_metrics.py) carries each agent's (x, y) every
tick but not its zone or route; the episode config (episodes/<name>.toml)
carries the zone centers and the route graph. This module loads the config
once per episode and turns positions into zone ids (nearest center within a
radius) or route positions (projection onto the route segment). The radius
is calibrated against LLM traces, whose JSON observations carry the agent's
zone at tick_after (calibrate_zone_radius).

Plain module with a sys.path shim like its neighbours; no Bevy, no sim.
"""

from __future__ import annotations

import json
import math
import sys
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))
if str(_HERE.parent) not in sys.path:
    sys.path.insert(0, str(_HERE.parent))

REPO_ROOT = _HERE.parents[1]
EPISODES_DIR = REPO_ROOT / "episodes"
CONFIG_SEARCH_DIRS = ("", "old", "demand")

LANES = ("thermal", "power", "biofilter")

# Raw resource -> lane, in both the config (snake_case) and observation
# (CamelCase) spellings, plus the processed good names that deposits report.
RESOURCE_TO_LANE = {
    "geothermal_ore": "thermal",
    "cryo_crystal": "power",
    "xenoflora_sample": "biofilter",
    "GeothermalOre": "thermal",
    "CryoCrystal": "power",
    "XenofloraSample": "biofilter",
    "HeatCell": "thermal",
    "FuelRod": "power",
    "FilterCompound": "biofilter",
}

# Zone radius for position -> zone inference. The sim holds an agent exactly
# at the zone center while it is in a zone (distance 0.0 on every gather,
# process and noop tick of the sample bins) and reports on_route from the
# first movement tick, so the radius must be below one movement step
# (0.5 units per tick on the 1x family, 9.0 on the fast family) and well
# below interact_range (10). Calibration against the LATSTRESS sample trace
# agrees 100 percent for every radius up to 3 and drops to 85 percent at
# interact_range (see test_behavior_geometry); 0.05 is speed independent.
DEFAULT_ZONE_RADIUS = 0.05
ON_ROUTE = -1
NO_ROUTE = -1


@dataclass
class Geometry:
    config_name: str
    zones: dict[int, tuple[float, float]]
    routes: dict[int, tuple[int, int]]
    outpost_zone: int
    outpost_position: tuple[float, float]
    params: dict
    lanes: dict[str, dict]
    nodes: list[dict]
    floods: list[dict] = field(default_factory=list)
    thaw_rate: float = 0.0
    max_ticks: int | None = None

    @property
    def zone_radius(self) -> float:
        """Calibrated inference radius (see DEFAULT_ZONE_RADIUS); the
        config's interact_range is deliberately not used."""
        return DEFAULT_ZONE_RADIUS

    @property
    def n_zones(self) -> int:
        return len(self.zones)

    @property
    def zone_ids(self) -> list[int]:
        return sorted(self.zones)

    def zone_array(self) -> np.ndarray:
        """(n_zones, 2) centers indexed in zone_ids order."""
        return np.array([self.zones[z] for z in self.zone_ids], dtype=float)

    def hop_distance(self) -> dict[int, int]:
        """Graph hops from the outpost zone along routes (all initially
        listed routes, traversable or not)."""
        adj: dict[int, set[int]] = {z: set() for z in self.zones}
        for a, b in self.routes.values():
            adj.setdefault(a, set()).add(b)
            adj.setdefault(b, set()).add(a)
        dist = {self.outpost_zone: 0}
        frontier = [self.outpost_zone]
        while frontier:
            nxt = []
            for z in frontier:
                for m in adj.get(z, ()):
                    if m not in dist:
                        dist[m] = dist[z] + 1
                        nxt.append(m)
            frontier = nxt
        return dist

    def far_zones(self) -> set[int]:
        """Zones two or more hops from the outpost, plus zones whose every
        node is thaw-gated. On the 1x family this is {4, 5, 6}."""
        hops = self.hop_distance()
        far = {z for z, h in hops.items() if h >= 2}
        by_zone: dict[int, list[float]] = {}
        for node in self.nodes:
            by_zone.setdefault(node["zone_id"], []).append(
                float(node.get("requires_thaw_level") or 0.0)
            )
        for z, gates in by_zone.items():
            if gates and min(gates) > 0.0:
                far.add(z)
        far.discard(self.outpost_zone)
        return far

    def lane_zones(self) -> dict[str, list[int]]:
        """Zones holding at least one ungated node of each lane."""
        out: dict[str, list[int]] = {lane: [] for lane in LANES}
        for node in self.nodes:
            lane = node.get("lane")
            if lane and not node.get("requires_thaw_level"):
                if node["zone_id"] not in out[lane]:
                    out[lane].append(node["zone_id"])
        return out

    def node_id_offset(self) -> int:
        """Observation node ids are config indices offset by the zone count
        (entities are spawned zones first); verified against the LATSTRESS
        sample trace in the tests."""
        return self.n_zones

    def node_by_observation_id(self, node_id: int) -> dict | None:
        idx = node_id - self.node_id_offset()
        if 0 <= idx < len(self.nodes):
            return self.nodes[idx]
        return None


def path_length(geom: Geometry, src: int, dst: int) -> float | None:
    """Shortest route-graph distance in position units between two zones
    (Dijkstra over the config's routes with Euclidean edge lengths;
    traversability is ignored). None when unreachable."""
    if src == dst:
        return 0.0
    adj: dict[int, list[tuple[int, float]]] = {}
    for a, b in geom.routes.values():
        if a in geom.zones and b in geom.zones:
            d = math.dist(geom.zones[a], geom.zones[b])
            adj.setdefault(a, []).append((b, d))
            adj.setdefault(b, []).append((a, d))
    dist = {src: 0.0}
    todo = [(0.0, src)]
    import heapq
    while todo:
        d, z = heapq.heappop(todo)
        if z == dst:
            return d
        if d > dist.get(z, math.inf):
            continue
        for m, w in adj.get(z, ()):
            nd = d + w
            if nd < dist.get(m, math.inf):
                dist[m] = nd
                heapq.heappush(todo, (nd, m))
    return None


def service_loop_ticks(geom: Geometry) -> dict[str, float | None]:
    """Per lane, one service loop in ticks: the round trip from the outpost
    to the nearest ungated zone holding that lane's resource at
    movement_speed, plus gather_duration and process_duration (the
    travel + gather + process loop of docs/experiments/
    latency_stress_condition.md). None when the config lacks the inputs."""
    speed = geom.params.get("movement_speed")
    gather = geom.params.get("gather_duration")
    process = geom.params.get("process_duration")
    out: dict[str, float | None] = {}
    for lane, zones in geom.lane_zones().items():
        dists = [path_length(geom, geom.outpost_zone, z) for z in zones]
        dists = [d for d in dists if d is not None]
        if not dists or not speed or gather is None or process is None:
            out[lane] = None
            continue
        out[lane] = 2.0 * min(dists) / float(speed) + float(gather) + float(process)
    return out


def config_path(config_name: str | Path) -> Path:
    """episodes/<name>.toml (also episodes/old, episodes/demand); an
    existing path is returned as is."""
    p = Path(config_name)
    if p.suffix == ".toml" and p.is_file():
        return p
    name = p.name[:-5] if p.name.endswith(".toml") else p.name
    for sub in CONFIG_SEARCH_DIRS:
        cand = EPISODES_DIR / sub / f"{name}.toml"
        if cand.is_file():
            return cand
    raise FileNotFoundError(f"no episode config named {config_name!r} under {EPISODES_DIR}")


def _route_ends(route: dict) -> tuple[int, int] | None:
    for a_key, b_key in (("zone_a", "zone_b"), ("from", "to"), ("from_zone", "to_zone")):
        if a_key in route and b_key in route:
            return int(route[a_key]), int(route[b_key])
    return None


def load_geometry(config_name: str | Path) -> Geometry:
    path = config_path(config_name)
    with path.open("rb") as handle:
        cfg = tomllib.load(handle)
    map_cfg = cfg.get("map") or {}
    zones: dict[int, tuple[float, float]] = {}
    for idx, zone in enumerate(map_cfg.get("zones") or []):
        zid = int(zone.get("zone_id", idx))
        pos = zone.get("position") or {}
        zones[zid] = (float(pos.get("x", 0.0)), float(pos.get("y", 0.0)))
    routes: dict[int, tuple[int, int]] = {}
    for idx, route in enumerate(map_cfg.get("routes") or []):
        ends = _route_ends(route)
        if ends is None:
            continue
        routes[int(route.get("route_id", idx))] = ends
    outpost = cfg.get("outpost") or {}
    outpost_zone = int(outpost.get("zone_id", 0))
    opos = outpost.get("position") or {}
    outpost_position = (
        float(opos.get("x", zones.get(outpost_zone, (0.0, 0.0))[0])),
        float(opos.get("y", zones.get(outpost_zone, (0.0, 0.0))[1])),
    )
    params_cfg = cfg.get("params") or {}
    agents_cfg = cfg.get("agents") or {}
    params = {
        "movement_speed": params_cfg.get("movement_speed"),
        "gather_duration": params_cfg.get("gather_duration"),
        "process_duration": params_cfg.get("process_duration"),
        "tick_compression": params_cfg.get("tick_compression"),
        "gather_range": params_cfg.get("gather_range"),
        "interact_range": params_cfg.get("interact_range"),
        "inventory_slots": agents_cfg.get("inventory_slots"),
        "agent_count": agents_cfg.get("count"),
        "processing_slots": outpost.get("processing_slots"),
        "initial_integrity": outpost.get("initial_integrity"),
    }
    lanes = {}
    for lane in LANES:
        lane_cfg = outpost.get(lane) or {}
        lanes[lane] = {
            "initial_buffer": lane_cfg.get("initial_buffer"),
            "buffer_max": lane_cfg.get("buffer_max"),
            "drain_rate": lane_cfg.get("drain_rate"),
        }
    nodes = []
    for idx, res in enumerate(cfg.get("resources") or []):
        rtype = res.get("resource_type")
        nodes.append({
            "index": idx,
            "zone_id": int(res.get("zone_id", 0)),
            "resource_type": rtype,
            "lane": RESOURCE_TO_LANE.get(rtype),
            "regen_rate": res.get("regen_rate"),
            "quantity_max": res.get("quantity_max"),
            "requires_thaw_level": res.get("requires_thaw_level", 0.0),
        })
    floods = []
    for dis in cfg.get("disasters") or []:
        trig = dis.get("trigger") or {}
        eff = dis.get("effect") or {}
        if eff.get("type") != "flood":
            continue
        floods.append({
            "id": dis.get("id"),
            "tick": trig.get("tick"),
            "routes": list(eff.get("routes") or []),
            "zones": list(eff.get("zones") or []),
            "duration_ticks": eff.get("duration_ticks"),
            "temporary": eff.get("temporary"),
        })
    thaw = cfg.get("thaw") or {}
    return Geometry(
        config_name=path.stem,
        zones=zones,
        routes=routes,
        outpost_zone=outpost_zone,
        outpost_position=outpost_position,
        params=params,
        lanes=lanes,
        nodes=nodes,
        floods=floods,
        thaw_rate=float(thaw.get("thaw_rate") or 0.0),
        max_ticks=cfg.get("max_ticks"),
    )


def zone_of(geom: Geometry, x: float, y: float, radius: float | None = None) -> int | None:
    """Nearest zone center within radius (default geom.zone_radius), else None."""
    radius = geom.zone_radius if radius is None else float(radius)
    best = None
    best_d = None
    for zid, (zx, zy) in geom.zones.items():
        d = math.hypot(x - zx, y - zy)
        if best_d is None or d < best_d:
            best, best_d = zid, d
    if best is None or best_d > radius:
        return None
    return best


def _project(px, py, ax, ay, bx, by):
    """Projection parameter t in [0, 1] of P onto segment AB and the
    perpendicular distance."""
    dx, dy = bx - ax, by - ay
    seg = dx * dx + dy * dy
    if seg <= 0.0:
        return 0.0, math.hypot(px - ax, py - ay)
    t = ((px - ax) * dx + (py - ay) * dy) / seg
    t = min(1.0, max(0.0, t))
    qx, qy = ax + t * dx, ay + t * dy
    return t, math.hypot(px - qx, py - qy)


def route_of(geom: Geometry, x: float, y: float, prev: tuple[float, float] | None = None):
    """(route_id, progress from zone_a to zone_b, heading zone) for the
    route segment nearest to (x, y). Heading is the end the agent moves
    towards, decided from prev (the previous tick's position) when given;
    None otherwise. Returns None when the config has no routes."""
    best = None
    for rid, (a, b) in geom.routes.items():
        if a not in geom.zones or b not in geom.zones:
            continue
        ax, ay = geom.zones[a]
        bx, by = geom.zones[b]
        t, d = _project(x, y, ax, ay, bx, by)
        if best is None or d < best[1]:
            best = (rid, d, t, a, b)
    if best is None:
        return None
    rid, _d, t, a, b = best
    heading = None
    if prev is not None:
        ax, ay = geom.zones[a]
        bx, by = geom.zones[b]
        t_prev, _ = _project(prev[0], prev[1], ax, ay, bx, by)
        if t > t_prev:
            heading = b
        elif t < t_prev:
            heading = a
    return rid, float(t), heading


def zone_track(geom: Geometry, xs, ys, radius: float | None = None) -> np.ndarray:
    """Vectorised zone id per position (ON_ROUTE where no center is within
    radius)."""
    radius = geom.zone_radius if radius is None else float(radius)
    xs = np.asarray(xs, dtype=float)
    ys = np.asarray(ys, dtype=float)
    centers = geom.zone_array()
    if centers.size == 0 or xs.size == 0:
        return np.full(xs.shape, ON_ROUTE, dtype=np.int16)
    d = np.hypot(xs[:, None] - centers[None, :, 0], ys[:, None] - centers[None, :, 1])
    nearest = d.argmin(axis=1)
    ids = np.array(geom.zone_ids, dtype=np.int16)[nearest]
    within = d[np.arange(xs.size), nearest] <= radius
    return np.where(within, ids, np.int16(ON_ROUTE))


def route_track(geom: Geometry, xs, ys) -> np.ndarray:
    """Vectorised nearest-route id per position (NO_ROUTE without routes)."""
    xs = np.asarray(xs, dtype=float)
    ys = np.asarray(ys, dtype=float)
    if not geom.routes or xs.size == 0:
        return np.full(xs.shape, NO_ROUTE, dtype=np.int16)
    rids = []
    dists = []
    for rid, (a, b) in geom.routes.items():
        if a not in geom.zones or b not in geom.zones:
            continue
        ax, ay = geom.zones[a]
        bx, by = geom.zones[b]
        dx, dy = bx - ax, by - ay
        seg = dx * dx + dy * dy
        if seg <= 0:
            t = np.zeros_like(xs)
        else:
            t = np.clip(((xs - ax) * dx + (ys - ay) * dy) / seg, 0.0, 1.0)
        dists.append(np.hypot(xs - (ax + t * dx), ys - (ay + t * dy)))
        rids.append(rid)
    if not rids:
        return np.full(xs.shape, NO_ROUTE, dtype=np.int16)
    stack = np.vstack(dists)
    return np.array(rids, dtype=np.int16)[stack.argmin(axis=0)]


def observation_zone_samples(trace_rows) -> list[tuple[int, int, int | None]]:
    """(tick, agent_id, zone or None when on a route) from every JSON
    observation in an LLM trace, for calibration."""
    samples = []
    for row in trace_rows:
        if row.get("record_type", "step") != "step":
            continue
        content = row.get("tool_result_content")
        if not isinstance(content, str) or not content.startswith("{"):
            continue
        try:
            obs = json.loads(content)
        except ValueError:
            continue
        agent = obs.get("agent") if isinstance(obs, dict) else None
        tick = obs.get("tick") if isinstance(obs, dict) else None
        if not isinstance(agent, dict) or not isinstance(tick, int):
            continue
        aid = agent.get("id")
        if not isinstance(aid, int):
            continue
        loc = agent.get("location") or {}
        zone = agent.get("zone")
        if loc.get("kind") == "on_route":
            zone = None
        samples.append((tick, aid, zone if isinstance(zone, int) else None))
    return samples


def zone_agreement(geom: Geometry, samples, positions, radius: float) -> float | None:
    """Share of samples whose inferred zone matches the observed one.
    positions: {(tick, agent_id): (x, y)}."""
    hits = total = 0
    for tick, aid, zone in samples:
        pos = positions.get((tick, aid))
        if pos is None:
            continue
        total += 1
        if zone_of(geom, pos[0], pos[1], radius) == zone:
            hits += 1
    return hits / total if total else None


def positions_from_bin(bin_arrays) -> dict[tuple[int, int], tuple[float, float]]:
    """{(tick, agent_id): (x, y)} from behavior_metrics.read_bin arrays."""
    out = {}
    ticks = bin_arrays["tick"]
    agent_ids = bin_arrays["agent_ids"]
    xs = bin_arrays["x"]
    ys = bin_arrays["y"]
    for ai, aid in enumerate(agent_ids):
        for ti, tick in enumerate(ticks):
            out[(int(tick), int(aid))] = (float(xs[ai, ti]), float(ys[ai, ti]))
    return out


def calibrate_zone_radius(trace_path, bin_path, radii=None, config_name=None):
    """Zone radius that maximises agreement between the geometry inference
    and the observed agent.zone across an LLM trace; ties go to the smallest
    radius. Returns (best_radius, {radius: agreement}). config_name defaults
    to the trace header's config."""
    from behavior_metrics import read_bin, read_trace  # local import: no cycle at load

    header, steps = read_trace(trace_path)
    name = config_name or (header or {}).get("config")
    geom = load_geometry(name)
    arrays = read_bin(bin_path)
    positions = positions_from_bin(arrays)
    samples = observation_zone_samples(steps)
    if radii is None:
        radii = [1.0, 2.0, 3.0, 5.0, 8.0, 10.0, 12.0, 15.0, 20.0, 30.0]
    scores = {}
    for r in radii:
        scores[float(r)] = zone_agreement(geom, samples, positions, float(r))
    valid = {r: s for r, s in scores.items() if s is not None}
    if not valid:
        return None, scores
    best = max(valid.items(), key=lambda kv: (kv[1], -kv[0]))
    return best[0], scores
