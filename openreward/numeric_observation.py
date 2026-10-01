"""Shared numeric projection of one already filtered scientist observation."""

from __future__ import annotations

import json

import numpy as np
from gymnasium import spaces

from openreward.pettingzoo_parallel import NUMERIC_RESOURCE_CAPACITY, RESOURCE_FEATURES

SELF_FEATURES = (
    "x", "y", "velocity_x", "velocity_y", "energy", "max_energy",
    "is_exhausted",
)
BASE_FEATURES = (
    "integrity", "thermal_buffer", "thermal_buffer_max", "thermal_health",
    "power_buffer", "power_buffer_max", "power_health", "biofilter_buffer",
    "biofilter_buffer_max", "biofilter_health",
)
OWN_ROLE_FEATURES = (
    "movement_speed", "inventory_slots", "perception_range", "gather_duration_ticks",
)


def numeric_observation_space(*, own_role_features: bool = False) -> spaces.Dict:
    """The fixed numeric schema shared by single-seat and parallel views."""
    if type(own_role_features) is not bool:
        raise TypeError("own_role_features must be a boolean")
    fields = {
        "tick": spaces.Box(0, np.iinfo(np.int64).max,
                           shape=(1,), dtype=np.int64),
        "self_present": spaces.MultiBinary(1),
        "self_features": spaces.Box(-np.inf, np.inf,
                                     shape=(len(SELF_FEATURES),), dtype=np.float32),
        "base_features": spaces.Box(-np.inf, np.inf,
                                     shape=(len(BASE_FEATURES),), dtype=np.float32),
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
    }
    if own_role_features:
        fields["own_role_features"] = spaces.Box(
            0, np.inf, shape=(len(OWN_ROLE_FEATURES),), dtype=np.float32)
        fields["own_role_mask"] = spaces.MultiBinary(len(OWN_ROLE_FEATURES))
    return spaces.Dict(fields)


def _finite_vector(values, *, name: str) -> np.ndarray:
    with np.errstate(over="ignore", invalid="ignore"):
        result = np.asarray(values, dtype=np.float32)
    if not np.isfinite(result).all():
        raise ValueError(f"{name} contains a nonfinite float32 value")
    return result


def project_numeric_observation(observation: dict, *, space: spaces.Dict) -> dict:
    """Read only this seat's filtered wire and typed resource projection."""
    wire = json.loads(observation["wire_json"])
    resources = {key: observation[key] for key in (
        "visible_resource_ids", "visible_resource_features", "visible_resource_mask",
    )}
    return project_numeric_wire(wire, observation["tick"], resources, space=space)


def project_numeric_wire(wire: dict, tick: int, resources: dict, *,
                         space: spaces.Dict) -> dict:
    """Project a filtered wire dictionary without a JSON round trip."""
    own = wire["self_state"]
    if own is None:
        self_features = np.zeros(len(SELF_FEATURES), dtype=np.float32)
    else:
        self_features = _finite_vector((
            own["position"]["x"], own["position"]["y"],
            own["velocity"]["x"], own["velocity"]["y"],
            own["energy"], own["max_energy"], float(own["is_exhausted"]),
        ), name="self state")
    base = wire["base_status"]
    base_values = [base["integrity"]]
    for name in ("thermal", "power", "biofilter"):
        subsystem = base[name]
        base_values.extend((subsystem["buffer"], subsystem["buffer_max"],
                            subsystem["health"]))
    result = {
        "tick": np.asarray([tick], dtype=np.int64),
        "self_present": np.asarray([own is not None], dtype=np.int8),
        "self_features": self_features,
        "base_features": _finite_vector(base_values, name="base status"),
        "visible_resource_ids": resources["visible_resource_ids"].copy(),
        "visible_resource_features": resources["visible_resource_features"].copy(),
        "visible_resource_mask": resources["visible_resource_mask"].copy(),
    }
    if "own_role_features" in space.spaces:
        values = [0.0] * len(OWN_ROLE_FEATURES)
        mask = np.zeros(len(OWN_ROLE_FEATURES), dtype=np.int8)
        speed = wire.get("own_movement_speed") if own is not None else None
        if speed is not None and own["is_exhausted"]:
            speed *= 0.5
        for index, value in ((0, speed),
                             (1, len(own["inventory"]) if own is not None
                              and own.get("inventory") is not None else None),
                             (2, wire.get("own_perception_range")
                              if own is not None else None),
                             (3, wire.get("own_gather_duration_ticks")
                              if own is not None else None)):
            if value is not None:
                values[index] = value
                mask[index] = 1
        result["own_role_features"] = _finite_vector(values, name="own role")
        result["own_role_mask"] = mask
    if not space.contains(result):
        raise RuntimeError("numeric seat observation left its declared space")
    return result
