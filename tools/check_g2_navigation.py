#!/usr/bin/env python3
"""Free navigation sample on generated remote-spawn maps using scientist views."""

from __future__ import annotations

import argparse
import heapq
import json
import math
from pathlib import Path
import sys

import toml

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from openreward.python_api import ThawMultiSeat  # noqa: E402
from tools import check_g2_gameplay, generate_spatial_episode  # noqa: E402


class NavigationError(ValueError):
    """The public map or a scientist's navigation result is unusable."""


class NavigationReference:
    """Go from a remote spawn to the outpost, then to a seen resource site."""

    def __init__(self, layout: dict, outpost: dict,
                 resource_type: str | None = None):
        self.positions = {zone["zone_id"]: zone["position"]
                          for zone in layout["zones"]}
        self.resource_type = resource_type
        self.outpost_zone = outpost["zone_id"]
        if self.outpost_zone not in self.positions:
            raise NavigationError("outpost is absent from the public map")
        self.neighbors: dict[int, list[tuple[int, float]]] = {
            zone: [] for zone in self.positions}
        self.route_ids = set()
        for route in layout["routes"]:
            if not route["initial_traversable"]:
                continue
            a, b = route["zone_a"], route["zone_b"]
            if a not in self.positions or b not in self.positions:
                raise NavigationError("route endpoint is absent from the public map")
            length = math.dist(tuple(self.positions[a][axis] for axis in ("x", "y")),
                               tuple(self.positions[b][axis] for axis in ("x", "y")))
            self.neighbors[a].append((b, length))
            self.neighbors[b].append((a, length))
            self.route_ids.add(route["route_id"])
        self.spawn_zone: int | None = None
        self.site_zone: int | None = None
        self.outpost_tick: int | None = None
        self.site_tick: int | None = None
        self.routes_seen: set[int] = set()
        self.phase = "start"

    def distance(self, source: int, target: int) -> float:
        """Shortest public-route distance, used only to choose among seen sites."""
        best = {source: 0.0}
        pending = [(0.0, source)]
        while pending:
            length, zone = heapq.heappop(pending)
            if zone == target:
                return length
            if length > best[zone]:
                continue
            for neighbor, edge_length in self.neighbors[zone]:
                candidate = length + edge_length
                if candidate < best.get(neighbor, math.inf):
                    best[neighbor] = candidate
                    heapq.heappush(pending, (candidate, neighbor))
        return math.inf

    def _move(self, target_zone: int) -> dict:
        return {"Move": {"target": self.positions[target_zone]}}

    def observe(self, observation: dict) -> dict | None:
        """Return a new command only at a leg boundary; otherwise retain Move."""
        self_state = observation.get("self_state")
        if not isinstance(self_state, dict):
            raise NavigationError("scientist observation has no self state")
        location = self_state["location"]
        if location["kind"] == "on_route":
            route_id = location["route_id"]
            if route_id not in self.route_ids:
                raise NavigationError("scientist traversed a route outside the public map")
            self.routes_seen.add(route_id)
        zone = location.get("zone_id") if location["kind"] == "in_zone" else None
        if self.phase == "start":
            if zone is None or zone == self.outpost_zone:
                raise NavigationError("scientist did not start at a remote zone")
            if not math.isfinite(self.distance(zone, self.outpost_zone)):
                raise NavigationError("outpost is unreachable on the public map")
            self.spawn_zone = zone
            self.phase = "outpost"
            return self._move(self.outpost_zone)
        if self.phase == "outpost" and zone == self.outpost_zone:
            self.outpost_tick = observation["tick"]
            candidates = {resource["zone_id"] for resource in
                          observation.get("visible_resources", [])
                          if resource.get("accessible")
                          and resource.get("estimated_quantity", 0) > 0
                          and (self.resource_type is None
                               or resource.get("resource_type") == self.resource_type)
                          and resource.get("zone_id") in self.positions
                          and resource["zone_id"] not in (self.outpost_zone,
                                                          self.spawn_zone)}
            if not candidates:
                if self.resource_type is None:
                    raise NavigationError("no other resource site is visible at the outpost")
                raise NavigationError(
                    f"no visible {self.resource_type} resource site at the outpost")
            self.site_zone = min(candidates, key=lambda candidate: (
                self.distance(self.outpost_zone, candidate), candidate))
            if not math.isfinite(self.distance(self.outpost_zone, self.site_zone)):
                raise NavigationError("visible resource site is unreachable")
            self.phase = "resource"
            return self._move(self.site_zone)
        if self.phase == "resource" and zone == self.site_zone:
            if not any(resource.get("zone_id") == zone
                       and (self.resource_type is None
                            or resource.get("resource_type") == self.resource_type)
                       for resource in
                       observation.get("visible_resources", [])):
                raise NavigationError("selected resource site was not visible on arrival")
            self.site_tick = observation["tick"]
            self.phase = "done"
        return None


def run_one(profile: str, named_seed: str, out_dir: Path,
            max_ticks: int = 1800) -> dict:
    """Run an unchanged generated episode with one navigating scientist."""
    config, _ = generate_spatial_episode.generate(profile, named_seed)
    episode = out_dir / f"{profile}_{named_seed}.toml"
    episode.write_text(toml.dumps(config))
    with ThawMultiSeat() as env:
        state = env.reset(str(episode.resolve()), seed=config["seed"])
        reference = NavigationReference(env.episode_layout, env.outpost_location)
        while state.tick < max_ticks and not state.terminated:
            command = reference.observe(state.observations[0])
            if reference.phase == "done":
                break
            state = env.step({0: command} if command else None)
        if reference.phase != "done" and not state.terminated:
            reference.observe(state.observations[0])
        return {
            "profile": profile, "named_seed": named_seed,
            "episode": str(episode), "spawn_zone": reference.spawn_zone,
            "outpost_zone": reference.outpost_zone, "resource_zone": reference.site_zone,
            "outpost_tick": reference.outpost_tick, "resource_tick": reference.site_tick,
            "routes_traversed": sorted(reference.routes_seen),
            "status": "arrived" if reference.phase == "done" else "not_arrived",
            "stop_tick": state.tick,
            "terminal_outcome": state.result["outcome"] if state.result else None,
        }


def run_noop_control(profile: str, named_seed: str, out_dir: Path,
                     ticks: int) -> dict:
    config, _ = generate_spatial_episode.generate(profile, named_seed)
    episode = out_dir / f"{profile}_{named_seed}.toml"
    if not episode.is_file():
        episode.write_text(toml.dumps(config))
    with ThawMultiSeat() as env:
        state = env.reset(str(episode.resolve()), seed=config["seed"])
        first = state.observations[0]["self_state"]["location"]
        for _ in range(ticks):
            if state.terminated:
                break
            state = env.step({0: "Noop"})
        last = state.observations[0]["self_state"]["location"]
        return {"start_zone": first.get("zone_id"), "end_location": last,
                "outpost_zone": env.outpost_location["zone_id"], "stop_tick": state.tick}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=("train", "heldout"), default="train")
    parser.add_argument("--seeds", default="sample-04,local-nav-01,local-nav-02")
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--max-ticks", type=int, default=1800)
    parser.add_argument("--noop-control-ticks", type=int, default=0)
    args = parser.parse_args(argv)
    if args.max_ticks < 2 or args.noop_control_ticks < 0:
        parser.error("tick limits must be positive")
    try:
        seeds = check_g2_gameplay.seed_names(args.seeds)
        args.out_dir.mkdir(parents=True, exist_ok=True)
        rows = [run_one(args.profile, seed, args.out_dir, args.max_ticks)
                for seed in seeds]
        control = (run_noop_control(args.profile, seeds[0], args.out_dir,
                                   args.noop_control_ticks)
                   if args.noop_control_ticks else None)
        report = {"sample_role": "public_development_only", "runs": rows,
                  "noop_control": control}
        (args.out_dir / "navigation.json").write_text(json.dumps(report, indent=2) + "\n")
    except (NavigationError, check_g2_gameplay.GameplayCheckError,
            generate_spatial_episode.g2.GeneratorError, OSError, ValueError) as exc:
        parser.exit(1, f"navigation sample failed: {exc}\n")
    for row in rows:
        print(f"{row['named_seed']}: {row['status']} at tick {row['stop_tick']} "
              f"via {len(row['routes_traversed'])} routes")
    return 0 if all(row["status"] == "arrived" for row in rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())
