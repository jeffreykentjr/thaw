#!/usr/bin/env python3
"""Free filtered-seat supply trips on generated remote-spawn train maps."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

import toml

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from openreward.python_api import ThawMultiSeat
from tools import check_g2_gameplay, check_g2_navigation, generate_spatial_episode


class SupplyError(ValueError):
    """A filtered observation did not support a verified supply trip."""


class SupplyReference:
    """Gather, process, and deposit, optionally selecting raw for a good."""

    RAW_FOR_GOOD = {"HeatCell": "GeothermalOre", "FuelRod": "CryoCrystal",
                    "FilterCompound": "XenofloraSample"}

    def __init__(self, layout: dict, outpost: dict,
                 desired_good: str | None = None,
                 gather_at_spawn: bool = False):
        if gather_at_spawn and desired_good is None:
            raise SupplyError("spawn gather requires a desired good")
        if desired_good is not None and desired_good not in self.RAW_FOR_GOOD:
            raise SupplyError(f"unsupported desired good: {desired_good}")
        self.desired_good = desired_good
        self.desired_raw = self.RAW_FOR_GOOD.get(desired_good)
        self.gather_at_spawn = gather_at_spawn
        self.navigation = check_g2_navigation.NavigationReference(
            layout, outpost, resource_type=self.desired_raw)
        self.outpost = outpost
        self.phase = "navigate"
        self.node_id = None
        self.raw_type = None
        self.good_type = None
        self.raw_quantity = None
        self.good_quantity = None
        self.gather_tick = None
        self.return_tick = None
        self.process_tick = None
        self.deposit_tick = None
        self.buffer_name = None
        self.buffer_before = None
        self.buffer_after = None

    def _gather_offers(self, obs: dict) -> list[dict]:
        return [item for item in obs["available_actions"]["can_gather"]
                if any(resource["node_id"] == item["node_id"]
                       and resource.get("zone_id") == self.navigation.site_zone
                       and (self.desired_raw is None
                            or (item["resource_type"] == self.desired_raw
                                and resource.get("resource_type") == self.desired_raw))
                       and resource.get("accessible")
                       and resource.get("estimated_quantity", 0) > 0
                       for resource in obs["visible_resources"])]

    def observe(self, obs: dict) -> dict | None:
        own = obs["self_state"]
        inventory = [slot for slot in own["inventory"] if slot.get("item_type")]
        available = obs["available_actions"]
        zone = own["location"].get("zone_id") if own["location"]["kind"] == "in_zone" else None

        if self.phase == "navigate":
            first_observation = self.navigation.phase == "start"
            command = self.navigation.observe(obs)
            if (self.gather_at_spawn and first_observation
                    and self.navigation.phase == "outpost"
                    and zone == self.navigation.spawn_zone):
                self.navigation.site_zone = zone
                if self._gather_offers(obs):
                    self.navigation.site_tick = obs["tick"]
                    self.navigation.phase = "done"
                    self.phase = "gather"
                else:
                    self.navigation.site_zone = None
                    return command
            elif self.navigation.phase != "done":
                return command
            else:
                self.phase = "gather"

        if self.phase == "gather":
            offers = self._gather_offers(obs)
            if not offers:
                raise SupplyError("no visible legal resource at the reached site")
            offer = min(offers, key=lambda item: item["node_id"])
            self.node_id = offer["node_id"]
            self.raw_type = offer["resource_type"]
            self.phase = "wait_gather"
            return {"Gather": {"resource_node": self.node_id}}

        if self.phase == "wait_gather":
            raw = next((slot for slot in inventory if slot["item_type"] == self.raw_type), None)
            if raw is None:
                self._check_outcome(obs, "gather")
                return None
            self._require_success(obs, "gather")
            self.raw_quantity = raw["quantity"]
            self.gather_tick = obs["tick"]
            self.phase = "return"
            return {"Move": {"target": self.outpost["position"]}}

        if self.phase == "return":
            if zone != self.outpost["zone_id"]:
                self._check_outcome(obs, "move")
                return None
            self.return_tick = obs["tick"]
            self.phase = "process"

        if self.phase == "process":
            raw = next((slot for slot in inventory if slot["item_type"] == self.raw_type), None)
            if raw is None:
                raise SupplyError("gathered raw stack was lost before processing")
            offer = next((item for item in available["can_process"]
                          if raw["slot_index"] in item["processable_inventory_slots"]), None)
            if offer is None:
                raise SupplyError("outpost did not offer processing for the gathered stack")
            self.phase = "wait_process"
            return {"Process": {"input_slot": raw["slot_index"],
                                "station": offer["station_id"]}}

        if self.phase == "wait_process":
            raw = next((slot for slot in inventory if slot["item_type"] == self.raw_type), None)
            goods = [slot for slot in inventory if slot["item_type"] != self.raw_type]
            if raw is not None or not goods:
                self._check_outcome(obs, "process")
                return None
            self._require_success(obs, "process")
            good = goods[0]
            self.good_type = good["item_type"]
            if self.desired_good is not None and self.good_type != self.desired_good:
                raise SupplyError(f"processed {self.good_type} instead of {self.desired_good}")
            self.good_quantity = good["quantity"]
            self.process_tick = obs["tick"]
            offer = next((item for item in available["can_deposit"]
                          if item["target_type"] == "outpost"
                          and good["slot_index"] in item["depositable_inventory_slots"]
                          and self.good_type in item["accepts"]), None)
            if offer is None:
                raise SupplyError("outpost did not offer deposit for the processed good")
            self.buffer_name = {"HeatCell": "thermal", "FuelRod": "power",
                                "FilterCompound": "biofilter"}.get(self.good_type)
            if self.buffer_name is None:
                raise SupplyError(f"unexpected processed good: {self.good_type}")
            self.buffer_before = obs["base_status"][self.buffer_name]["buffer"]
            self.phase = "wait_deposit"
            return {"Deposit": {"target": offer["target_id"], "slot": good["slot_index"]}}

        if self.phase == "wait_deposit":
            self._require_success(obs, "deposit")
            if any(slot["item_type"] == self.good_type for slot in inventory):
                raise SupplyError("deposit succeeded but processed stack remains")
            self.buffer_after = obs["base_status"][self.buffer_name]["buffer"]
            if self.buffer_after <= self.buffer_before:
                raise SupplyError("deposit did not increase the outpost buffer")
            self.deposit_tick = obs["tick"]
            self.phase = "done"
        return None

    @staticmethod
    def _check_outcome(obs: dict, action: str) -> None:
        outcome = obs.get("last_action_outcome") or {}
        submitted = (outcome.get("action_submitted") or {}).get("action_type")
        if submitted == action and outcome.get("result") not in (None, "started", "pending", "success"):
            raise SupplyError(f"{action} failed: {outcome['result']}")

    @staticmethod
    def _require_success(obs: dict, action: str) -> None:
        outcome = obs.get("last_action_outcome") or {}
        if ((outcome.get("action_submitted") or {}).get("action_type") != action
                or outcome.get("result") != "success"):
            raise SupplyError(f"{action} lacked a successful seat outcome: {outcome}")


def run_one(seed: str, out_dir: Path, max_ticks: int = 1800) -> dict:
    config, _ = generate_spatial_episode.generate("train", seed)
    episode = out_dir / f"train_{seed}.toml"
    episode.write_text(toml.dumps(config))
    with ThawMultiSeat() as env:
        state = env.reset(str(episode.resolve()), seed=config["seed"])
        reference = SupplyReference(env.episode_layout, env.outpost_location)
        while state.tick < max_ticks and not state.terminated:
            command = reference.observe(state.observations[0])
            if reference.phase == "done":
                break
            state = env.step({0: command} if command else None)
        if reference.phase != "done" and not state.terminated:
            reference.observe(state.observations[0])
        return {
            "named_seed": seed, "episode": str(episode),
            "spawn_zone": reference.navigation.spawn_zone,
            "outpost_zone": reference.navigation.outpost_zone,
            "resource_zone": reference.navigation.site_zone,
            "resource_node": reference.node_id,
            "raw_type": reference.raw_type, "raw_quantity": reference.raw_quantity,
            "good_type": reference.good_type, "good_quantity": reference.good_quantity,
            "outpost_tick": reference.navigation.outpost_tick,
            "resource_tick": reference.navigation.site_tick,
            "gather_tick": reference.gather_tick, "return_tick": reference.return_tick,
            "process_tick": reference.process_tick, "deposit_tick": reference.deposit_tick,
            "buffer": reference.buffer_name, "buffer_before": reference.buffer_before,
            "buffer_after": reference.buffer_after,
            "routes_traversed": sorted(reference.navigation.routes_seen),
            "status": "deposited" if reference.phase == "done" else "incomplete",
            "stop_tick": state.tick,
            "terminal_outcome": state.result["outcome"] if state.result else None,
        }


def run_noop_control(episode: Path, tick: int, sim_seed: int) -> dict:
    with ThawMultiSeat() as env:
        state = env.reset(str(episode.resolve()), seed=sim_seed)
        start = state.observations[0]["self_state"]["location"]
        while state.tick < tick and not state.terminated:
            state = env.step({0: "Noop"})
        obs = state.observations[0]
        return {"start_location": start, "end_location": obs["self_state"]["location"],
                "inventory": [item for item in obs["self_state"]["inventory"]
                              if item.get("item_type")],
                "buffer": obs["base_status"], "stop_tick": state.tick,
                "terminal_outcome": state.result["outcome"] if state.result else None}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seeds", default="sample-04,local-nav-01,local-nav-02")
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--max-ticks", type=int, default=1800)
    args = parser.parse_args(argv)
    if args.max_ticks < 2:
        parser.error("max ticks must be at least two")
    try:
        seeds = check_g2_gameplay.seed_names(args.seeds)
        args.out_dir.mkdir(parents=True, exist_ok=True)
        rows = []
        for seed in seeds:
            row = run_one(seed, args.out_dir, args.max_ticks)
            if row["status"] == "deposited":
                config, _ = generate_spatial_episode.generate("train", seed)
                control = run_noop_control(Path(row["episode"]),
                                           row["deposit_tick"], config["seed"])
                if (control["stop_tick"] != row["deposit_tick"]
                        or control["terminal_outcome"] is not None
                        or control["end_location"] != control["start_location"]
                        or control["inventory"]
                        or control["buffer"][row["buffer"]]["buffer"] >= row["buffer_after"]):
                    raise SupplyError(f"{seed}: passive control did not stay passive at the matched tick")
                row["noop_control"] = {
                    "start_location": control["start_location"],
                    "end_location": control["end_location"],
                    "inventory": control["inventory"],
                    "same_tick_buffer": control["buffer"][row["buffer"]]["buffer"],
                    "stop_tick": control["stop_tick"],
                    "terminal_outcome": control["terminal_outcome"],
                }
            rows.append(row)
        report = {"sample_role": "public_development_only", "runs": rows}
        (args.out_dir / "supply.json").write_text(json.dumps(report, indent=2) + "\n")
    except (SupplyError, check_g2_navigation.NavigationError,
            check_g2_gameplay.GameplayCheckError,
            generate_spatial_episode.g2.GeneratorError, OSError, ValueError) as exc:
        parser.exit(1, f"supply sample failed: {exc}\n")
    for row in rows:
        print(f"{row['named_seed']}: {row['status']} at tick {row['stop_tick']} "
              f"({row['good_type']}: {row['buffer_before']} -> {row['buffer_after']})")
    return 0 if all(row["status"] == "deposited" for row in rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())
