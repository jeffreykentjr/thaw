"""PettingZoo Parallel API for one manual-clock Thaw team episode.

The wire_json field is the complete filtered observation for that seat. The
other observation fields are small typed conveniences for standard policies.
"""

from __future__ import annotations

import json
import string
from collections.abc import Mapping

import numpy as np
from gymnasium import spaces
from pettingzoo import ParallelEnv

from openreward.python_api import ThawMultiSeat
from openreward.sim_manager import SimManager

ADAPTER_VERSION = 1
ACTION_NAMES = (
    "Noop", "Move", "Gather", "Process", "Deposit", "Repair", "Repel",
    "Quarantine",
)
EXTENDED_ACTION_NAMES = ACTION_NAMES + ("Build", "SendMessage")
TASK_BOARD_ACTION_NAMES = ("ClaimTeamTask", "ReleaseTeamTask")
RAW_CACHE_ACTION_NAMES = ("StoreRaw", "TakeRaw")
DIRECT_RAW_HANDOFF_ACTION_NAMES = ("GiveRaw",)
STRUCTURE_TYPES = ("FieldStation", "CommRelay")
TEAM_REWARD = {"win": 1.0, "partial": 0.5, "loss": 0.0, "timeout": 0.0}
MAX_WIRE_JSON_CHARS = 1_048_576
NUMERIC_RESOURCE_CAPACITY = 32
RESOURCE_TYPES = ("GeothermalOre", "CryoCrystal", "XenofloraSample")
RESOURCE_FEATURES = (
    "x", "y", "estimated_quantity", "estimated_quality", "accessible",
    "geothermal_ore", "cryo_crystal", "xenoflora_sample", "regen_rate",
)


class _ActionSamplingMaskSpace(spaces.Space):
    """A Dict action sampling mask with None for unconstrained fields."""

    def __init__(self, *, action_count: int, extended_actions: bool):
        super().__init__()
        self.verb_space = spaces.MultiBinary(action_count)
        self.keys = {"verb", "target_xy", "entity_id", "slot"}
        if extended_actions:
            self.keys.update({"structure_type", "message_target", "message_text"})

    def contains(self, value):
        return (isinstance(value, dict) and value.keys() == self.keys
                and self.verb_space.contains(value["verb"])
                and all(item is None for key, item in value.items()
                        if key != "verb"))

    def sample(self, mask=None):
        if mask is not None:
            raise ValueError("an action sampling mask cannot itself be masked")
        bits = np.zeros(self.verb_space.shape, dtype=np.int8)
        bits[0] = 1
        return {key: bits if key == "verb" else None for key in self.keys}


class ThawParallelEnv(ParallelEnv):
    """A synchronous ParallelEnv with stable spaces.

    Each step advances ``ticks_per_step`` simulator ticks (default 1) and
    returns the observations of the last one; see ThawMultiSeat.
    """

    metadata = {"name": "thaw_parallel_v1", "render_modes": [], "is_parallelizable": True}

    def __init__(self, config: str = "level0_12x", *, default_seed: int = 0,
                 extended_actions: bool = False,
                 numeric_resources: bool = False,
                 action_mask: bool = False,
                 task_board_actions: bool = False,
                 raw_cache_actions: bool = False,
                 direct_raw_handoff_actions: bool = False,
                 ticks_per_step: int = 1):
        if not isinstance(numeric_resources, bool):
            raise TypeError("numeric_resources must be a boolean")
        if not isinstance(action_mask, bool):
            raise TypeError("action_mask must be a boolean")
        if not isinstance(task_board_actions, bool):
            raise TypeError("task_board_actions must be a boolean")
        if not isinstance(raw_cache_actions, bool):
            raise TypeError("raw_cache_actions must be a boolean")
        if not isinstance(direct_raw_handoff_actions, bool):
            raise TypeError("direct_raw_handoff_actions must be a boolean")
        self.config = config
        self.default_seed = default_seed
        self.extended_actions = extended_actions
        self.numeric_resources = numeric_resources
        self.action_mask = action_mask
        self.task_board_actions = task_board_actions
        self.raw_cache_actions = raw_cache_actions
        self.direct_raw_handoff_actions = direct_raw_handoff_actions
        manager = SimManager(config, tick_rate=None, realtime=False)
        self._interaction_enabled = bool(
            manager._parsed_config.get("interactions", [])
        )
        self._action_names = (EXTENDED_ACTION_NAMES if extended_actions else ACTION_NAMES) + (
            TASK_BOARD_ACTION_NAMES if task_board_actions else ()
        ) + (
            RAW_CACHE_ACTION_NAMES if raw_cache_actions else ()
        ) + (
            DIRECT_RAW_HANDOFF_ACTION_NAMES if direct_raw_handoff_actions else ()
        ) + (("Interact",) if self._interaction_enabled else ())
        # SimManager reads the same TOML as the live binding without starting
        # a process. PettingZoo possible_agents and spaces exist before reset.
        count = manager.agent_count
        self.possible_agents = [f"scientist_{seat}" for seat in range(count)]
        self.agents: list[str] = []
        self._binding = ThawMultiSeat(ticks_per_step=ticks_per_step)
        self.ticks_per_step = ticks_per_step
        self._started = False
        self._tick: int | None = None
        self._last_wires: dict[int, dict] = {}
        observation_space = spaces.Dict({
            "wire_json": spaces.Text(
                max_length=MAX_WIRE_JSON_CHARS, min_length=2,
                charset=string.printable,
            ),
            "tick": spaces.Box(0, np.iinfo(np.int64).max, shape=(), dtype=np.int64),
            "self_present": spaces.Discrete(2),
            "self_position": spaces.Box(-np.inf, np.inf, shape=(2,), dtype=np.float32),
            "self_energy": spaces.Box(-np.inf, np.inf, shape=(), dtype=np.float32),
            "base_integrity": spaces.Box(-np.inf, np.inf, shape=(), dtype=np.float32),
            "visible_resource_count": spaces.Box(
                0, np.iinfo(np.int32).max, shape=(), dtype=np.int32,
            ),
            **({"action_mask": _ActionSamplingMaskSpace(
                action_count=len(self._action_names), extended_actions=extended_actions,
            )} if action_mask else {}),
            **({
                "visible_resource_ids": spaces.Box(
                    0, np.iinfo(np.uint64).max,
                    shape=(NUMERIC_RESOURCE_CAPACITY,), dtype=np.uint64,
                ),
                "visible_resource_features": spaces.Box(
                    -np.inf, np.inf,
                    shape=(NUMERIC_RESOURCE_CAPACITY, len(RESOURCE_FEATURES)),
                    dtype=np.float32,
                ),
                "visible_resource_mask": spaces.MultiBinary(NUMERIC_RESOURCE_CAPACITY),
            } if numeric_resources else {}),
        })
        action_space = spaces.Dict({
            "verb": spaces.Discrete(len(self._action_names)),
            "target_xy": spaces.Box(-1000.0, 1000.0, shape=(2,), dtype=np.float32),
            "entity_id": spaces.Discrete(2**32),
            "slot": spaces.Discrete(64),
            **({
                "structure_type": spaces.Discrete(len(STRUCTURE_TYPES)),
                "message_target": spaces.Discrete(count + 1),
                "message_text": spaces.Text(max_length=120, min_length=0,
                                            charset=string.ascii_letters
                                            + string.digits + string.punctuation + " "),
            } if extended_actions else {}),
        })
        self.observation_spaces = {
            agent: observation_space for agent in self.possible_agents
        }
        self.action_spaces = {agent: action_space for agent in self.possible_agents}

    def reset(self, seed: int | None = None, options: dict | None = None):
        """Start at tick 1. Only the constructor's manual clock is supported."""
        if options is not None and not isinstance(options, dict):
            raise TypeError("options must be a dictionary or None")
        if options and ("clock_mode" in options or "tick_rate" in options):
            raise ValueError("clock options are unsupported by this manual-clock adapter")
        try:
            transition = self._binding.reset(
                self.config, self.default_seed if seed is None else seed,
            )
            if self._binding.agent_ids != tuple(range(len(self.possible_agents))):
                raise RuntimeError("episode agent count changed after spaces were declared")
            self._started = True
            self._tick = transition.tick
            self.agents = list(self.possible_agents)
            if transition.terminated:
                raise RuntimeError("episode ended before the first action")
            return self._observations(transition), self._infos(transition)
        except Exception:
            self.close()
            raise

    def step(self, actions: Mapping[str, dict]):
        if not self._started:
            raise RuntimeError("reset must be called before step")
        if not self.agents:
            if actions:
                raise ValueError("episode has ended; call reset")
            return {}, {}, {}, {}, {}
        if not isinstance(actions, Mapping) or set(actions) != set(self.agents):
            raise ValueError("actions must include exactly the live agents")
        commands = {}
        for seat, agent in enumerate(self.agents):
            action = actions[agent]
            if not self.action_space(agent).contains(action):
                raise ValueError(f"invalid action for {agent}: {action!r}")
            commands[seat] = self._wire_action(action, seat=seat)
        try:
            transition = self._binding.step(commands)
            self._tick = transition.tick
            observations = self._observations(transition)
            infos = self._infos(transition)
            if transition.terminated:
                outcome = transition.result["outcome"]
                if outcome not in TEAM_REWARD:
                    raise RuntimeError(f"unsupported terminal outcome: {outcome!r}")
                reward = TEAM_REWARD[outcome]
                terminated = outcome != "timeout"
                truncated = outcome == "timeout"
                self.agents = []
            else:
                reward = 0.0
                terminated = truncated = False
            rewards = {agent: reward for agent in self.possible_agents}
            terminations = {agent: terminated for agent in self.possible_agents}
            truncations = {agent: truncated for agent in self.possible_agents}
            return observations, rewards, terminations, truncations, infos
        except Exception:
            self.close()
            raise

    def _wire_action(self, action: dict, *, seat: int):
        verb = self._action_names[int(action["verb"])]
        entity_id = int(action["entity_id"])
        slot = int(action["slot"])
        if verb == "Noop":
            return "Noop"
        if verb == "Move":
            x, y = action["target_xy"]
            return {"Move": {"target": {"x": float(x), "y": float(y)}}}
        if verb == "Gather":
            return {"Gather": {"resource_node": entity_id}}
        if verb == "Interact":
            return {"Interact": {"interaction_id": entity_id}}
        if verb == "Process":
            return {"Process": {"input_slot": slot, "station": entity_id}}
        if verb == "Deposit":
            return {"Deposit": {"target": entity_id, "slot": slot}}
        if verb == "StoreRaw":
            return {"StoreRaw": {"slot": slot}}
        if verb == "TakeRaw":
            return {"TakeRaw": {"cache_slot": slot}}
        if verb == "GiveRaw":
            return {"GiveRaw": {"target": entity_id, "slot": slot}}
        if verb == "Repair":
            return {"Repair": {"target": entity_id}}
        if verb == "Repel":
            return {"Repel": {"zone": entity_id}}
        if verb == "Build":
            x, y = action["target_xy"]
            return {"Build": {
                "structure_type": STRUCTURE_TYPES[int(action["structure_type"])],
                "position": {"x": float(x), "y": float(y)},
            }}
        if verb == "SendMessage":
            target = int(action["message_target"])
            return {"SendMessage": {
                "message": {
                    "sender": seat,
                    "tick": self._tick,
                    "payload": {"Note": {"text": action["message_text"]}},
                },
                "target": "Broadcast" if target == 0 else {"Agent": target - 1},
            }}
        if verb in TASK_BOARD_ACTION_NAMES:
            # Only this seat's exact-tick filtered board can supply the version.
            # An absent owner uses an out-of-range owner, so no unseen task
            # can be claimed or released by guessing an ID.
            matches = [row for row in self._last_wires.get(seat, {}).get(
                "team_markers", []) if row["owner"] == entity_id]
            if len(matches) > 1:
                raise RuntimeError(f"seat {seat} has duplicate task owner {entity_id}")
            marker = matches[0] if matches else None
            owner = entity_id if marker else len(self.possible_agents)
            updated_tick = marker["updated_tick"] if marker else 0
            if verb == "ClaimTeamTask":
                return {verb: {"owner": owner, "updated_tick": updated_tick,
                               "text": marker["text"] if marker else ""}}
            return {verb: {"owner": owner, "updated_tick": updated_tick}}
        return {"Quarantine": {"target": entity_id}}

    def _observations(self, transition):
        observations = {}
        last_wires = {}
        for seat, agent in enumerate(self.possible_agents):
            wire = transition.observations[seat]
            if wire["tick"] != transition.tick:
                raise RuntimeError(f"seat {seat} is not aligned to tick {transition.tick}")
            wire_json = json.dumps(wire, sort_keys=True, separators=(",", ":"),
                                   ensure_ascii=True, allow_nan=False)
            if len(wire_json) > MAX_WIRE_JSON_CHARS:
                raise RuntimeError("filtered observation exceeds declared Text space")
            own = wire.get("self_state")
            position = own.get("position", {}) if own else {}
            observation = {
                "wire_json": wire_json,
                "tick": np.asarray(transition.tick, dtype=np.int64),
                "self_present": int(own is not None),
                "self_position": np.array(
                    [position.get("x", 0.0), position.get("y", 0.0)],
                    dtype=np.float32,
                ),
                "self_energy": np.asarray(
                    own.get("energy", 0.0) if own else 0.0, dtype=np.float32,
                ),
                "base_integrity": np.asarray(
                    wire["base_status"]["integrity"], dtype=np.float32,
                ),
                "visible_resource_count": np.asarray(
                    len(wire["visible_resources"]), dtype=np.int32,
                ),
            }
            if self.numeric_resources:
                observation.update(self._numeric_resources(
                    wire["visible_resources"], seat=seat,
                ))
            if self.action_mask:
                bits = self._action_mask(wire, agent=agent)
                observation["action_mask"] = {
                    key: bits if key == "verb" else None
                    for key in self.action_space(agent).spaces
                }
            if not self.observation_space(agent).contains(observation):
                raise RuntimeError(f"seat {seat} observation left its declared space")
            observations[agent] = observation
            last_wires[seat] = wire
        self._last_wires = last_wires
        return observations

    def _action_mask(self, wire: dict, *, agent: str) -> np.ndarray:
        """Mark verbs with at least one offered, representable parameter choice."""
        available = wire.get("available_actions") or {}
        space = self.action_space(agent).spaces
        entity = space["entity_id"]
        slot = space["slot"]

        def target(rows, key):
            return any(entity.contains(row[key]) for row in rows)

        def target_slot(rows, key, slots_key):
            return any(
                entity.contains(row[key])
                and (key != "station_id" or row["open_slots"] > 0)
                and any(slot.contains(index) for index in row[slots_key])
                for row in rows
            )

        bits = [
            True,
            available.get("can_move") is True,
            target(available.get("can_gather") or [], "node_id"),
            target_slot(available.get("can_process") or [], "station_id",
                        "processable_inventory_slots"),
            target_slot(available.get("can_deposit") or [], "target_id",
                        "depositable_inventory_slots"),
            target(available.get("can_repair") or [], "structure_id"),
            bool((available.get("can_repel") or {}).get("in_leviathan_zone")
                 and entity.contains(available["can_repel"]["leviathan_zone"])),
            any(entity.contains(index) for index in
                (available.get("can_quarantine") or {}).get("targets") or []),
        ]
        if self.extended_actions:
            build = available.get("can_build") or {}
            bits.append(any(
                row.get("can_afford") is True
                and row.get("unlocked", True) is True
                and row.get("structure_type") in STRUCTURE_TYPES
                and space["structure_type"].contains(
                    STRUCTURE_TYPES.index(row["structure_type"]))
                for row in build.get("buildable") or []
            ))
            send = available.get("can_send_message") or {}
            bits.append(send.get("bandwidth_remaining", 0) >= 1
                        and space["message_target"].contains(0)
                        and space["message_text"].contains(""))
        if self.task_board_actions:
            seat = self.possible_agents.index(agent)
            quarantined = any(
                row["agent_id"] == seat and row["until_tick"] is not None
                for row in wire.get("quarantined_until") or []
            )
            markers = [row for row in wire.get("team_markers") or []
                       if entity.contains(row["owner"])]
            bits.extend((
                not quarantined and any(row.get("claimed_by") is None
                                        for row in markers),
                not quarantined and any(row.get("claimed_by") == seat
                                        for row in markers),
            ))
        if self.raw_cache_actions:
            bits.extend((
                any(slot.contains(index) for index in
                    available.get("can_store_raw") or []),
                any(slot.contains(index) for index in
                    available.get("can_take_raw") or []),
            ))
        if self.direct_raw_handoff_actions:
            bits.append(any(
                entity.contains(row["agent_id"])
                and any(slot.contains(index) for index in row["raw_inventory_slots"])
                for row in available.get("can_give_raw") or []
            ))
        if self._interaction_enabled:
            bits.append(any(
                row.get("available") is True and entity.contains(row["interaction_id"])
                for row in available.get("can_interact") or []
            ))
        return np.asarray(bits, dtype=np.int8)

    @staticmethod
    def _numeric_resources(resources: list[dict], *, seat: int) -> dict:
        capacity = NUMERIC_RESOURCE_CAPACITY
        if len(resources) > capacity:
            raise RuntimeError(
                f"seat {seat} has {len(resources)} visible resources, exceeding "
                f"numeric resource capacity of {capacity}"
            )
        ids = np.zeros(capacity, dtype=np.uint64)
        features = np.zeros((capacity, len(RESOURCE_FEATURES)), dtype=np.float32)
        mask = np.zeros(capacity, dtype=np.int8)
        seen = set()
        for row, resource in enumerate(sorted(resources, key=lambda item: item["node_id"])):
            node_id = resource["node_id"]
            if not isinstance(node_id, int) or isinstance(node_id, bool) or not 0 <= node_id < 2**64:
                raise ValueError(f"seat {seat} has invalid resource node ID: {node_id!r}")
            if node_id in seen:
                raise ValueError(f"seat {seat} has duplicate resource node ID: {node_id}")
            seen.add(node_id)
            try:
                resource_type = RESOURCE_TYPES.index(resource["resource_type"])
            except ValueError as exc:
                raise ValueError(
                    f"seat {seat} has unknown resource type: {resource['resource_type']!r}"
                ) from exc
            position = resource["position"]
            values = (
                position["x"], position["y"], resource["estimated_quantity"],
                resource["estimated_quality"], float(resource["accessible"]),
            )
            ids[row] = node_id
            features[row, :5] = values
            features[row, 5 + resource_type] = 1.0
            features[row, 8] = float(resource.get("regen_rate") or 0.0)
            if not np.isfinite(features[row]).all():
                raise ValueError(f"seat {seat} has nonfinite resource features: {node_id}")
            mask[row] = 1
        return {
            "visible_resource_ids": ids,
            "visible_resource_features": features,
            "visible_resource_mask": mask,
        }

    def _infos(self, transition):
        return {
            agent: {
                "tick": transition.tick,
                **({"team_result": transition.result} if transition.terminated else {}),
            }
            for agent in self.possible_agents
        }

    def render(self):
        return None

    def observation_space(self, agent):
        return self.observation_spaces[agent]

    def action_space(self, agent):
        return self.action_spaces[agent]

    def close(self):
        try:
            self._binding.close()
        finally:
            self.agents = []
            self._started = False
            self._tick = None
            self._last_wires = {}

    def __enter__(self):
        return self

    def __exit__(self, _type, _value, _trace):
        self.close()
