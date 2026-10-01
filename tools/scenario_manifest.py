#!/usr/bin/env python3
"""Resolve a versioned scenario manifest into an episode TOML file.

This first K4 slice composes one existing episode and a bounded set of plague
overrides. It keeps benchmark admission at the same entry point as resolution.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import sys
import tomllib
from typing import Any

import toml

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.certify import (  # noqa: E402
    CertificationError, certify, load_card, require_benchmark_admission,
)

SCHEMA_VERSION = 1
OVERRIDE_FIELDS = {"seed", "max_ticks", "plague_enabled", "plague_tick"}
F32_MAX = 3.4028234663852886e38
U32_MAX = 2**32 - 1


class ScenarioError(ValueError):
    """A manifest cannot resolve to a supported episode."""


def _inside_root(value: str, root: Path, label: str) -> Path:
    if not isinstance(value, str) or not value:
        raise ScenarioError(f"{label} must be a nonempty repository-relative path")
    path = (root / value).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ScenarioError(f"{label} must stay inside the repository: {value}")
    if not path.is_file():
        raise ScenarioError(f"{label} does not exist: {value}")
    return path


def _read_chain(path: Path, root: Path,
                seen: set[Path] | None = None) -> list[tuple[Path, dict, str]]:
    path = path.resolve()
    if not path.is_relative_to(root.resolve()):
        raise ScenarioError(f"manifest must stay inside the repository: {path}")
    seen = set() if seen is None else seen
    if path in seen:
        raise ScenarioError(f"manifest inheritance cycle at {path}")
    seen.add(path)
    try:
        contents = path.read_bytes()
        data = tomllib.loads(contents.decode())
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
        raise ScenarioError(f"cannot read manifest {path}: {exc}") from exc
    if not isinstance(data, dict) or set(data) - {
        "schema_version", "id", "extends", "episode", "certification_card",
        "overrides", "modifiers"
    }:
        raise ScenarioError(f"manifest has unknown top-level fields: {path}")
    if data.get("schema_version") != SCHEMA_VERSION:
        raise ScenarioError(f"manifest {path} requires schema_version = 1")
    if not isinstance(data.get("id"), str) or not data["id"]:
        raise ScenarioError(f"manifest {path} needs a nonempty id")
    parent = data.get("extends")
    if parent is not None and (not isinstance(parent, str) or not parent):
        raise ScenarioError(f"manifest {path} has invalid extends")
    chain = _read_chain(path.parent / parent, root, seen) if parent else []
    return [*chain, (path, data, hashlib.sha256(contents).hexdigest())]


def _apply_overrides(config: dict, overrides: dict, source: Path) -> None:
    if not isinstance(overrides, dict) or set(overrides) - OVERRIDE_FIELDS:
        raise ScenarioError(f"manifest {source} has unsupported overrides")
    for key in ("seed", "max_ticks", "plague_tick"):
        if key in overrides and (type(overrides[key]) is not int or overrides[key] < 0):
            raise ScenarioError(f"manifest {source} override {key} needs a nonnegative integer")
    if "max_ticks" in overrides and overrides["max_ticks"] == 0:
        raise ScenarioError(f"manifest {source} max_ticks must be positive")
    if "plague_enabled" in overrides and type(overrides["plague_enabled"]) is not bool:
        raise ScenarioError(f"manifest {source} plague_enabled needs a boolean")
    for key in ("seed", "max_ticks"):
        if key in overrides:
            config[key] = overrides[key]
    if "plague_enabled" in overrides or "plague_tick" in overrides:
        plague = [event for event in config.get("disasters", [])
                  if event.get("effect", {}).get("type") == "plague"]
        if len(plague) != 1:
            raise ScenarioError(f"manifest {source} plague overrides need exactly one plague")
        if "plague_enabled" in overrides:
            plague[0]["enabled"] = overrides["plague_enabled"]
        if "plague_tick" in overrides:
            trigger = plague[0].get("trigger", {})
            if trigger.get("type") != "at_tick":
                raise ScenarioError(f"manifest {source} plague_tick needs an at_tick trigger")
            trigger["tick"] = overrides["plague_tick"]


def _apply_modifier(config: dict, modifier: dict, source: Path,
                    controls: dict, channel: dict) -> dict:
    if not isinstance(modifier, dict):
        raise ScenarioError(f"manifest {source} modifier must be a table")
    kind = modifier.get("kind")
    agents = config.get("agents")
    if not isinstance(agents, dict):
        raise ScenarioError(f"manifest {source} modifier needs agents config")
    if kind == "fog":
        if set(modifier) != {"kind", "range", "noise_range"}:
            raise ScenarioError(f"manifest {source} fog needs range and noise_range")
        for key in ("range", "noise_range"):
            value = modifier[key]
            if (type(value) not in (int, float) or not math.isfinite(value)
                    or value <= 0 or value > F32_MAX):
                raise ScenarioError(f"manifest {source} fog {key} needs a positive finite f32")
        agents["perception_range"] = float(modifier["range"])
        agents["perception_noise_range"] = float(modifier["noise_range"])
        return {"kind": "fog", "range": float(modifier["range"]),
                "noise_range": float(modifier["noise_range"])}
    if kind == "message_bandwidth":
        required = {"kind", "max", "refill_per_tick"}
        allowed = required | {"refill_every_ticks"}
        if not required <= set(modifier) or set(modifier) - allowed:
            raise ScenarioError(f"manifest {source} message_bandwidth needs max and refill fields")
        for key in ("max", "refill_per_tick", "refill_every_ticks"):
            if key not in modifier:
                continue
            value = modifier[key]
            if (type(value) is not int or not 0 <= value <= U32_MAX
                    or (key == "refill_every_ticks" and value == 0)):
                raise ScenarioError(f"manifest {source} message_bandwidth {key} is invalid")
        budget_fields = {key: modifier[key] for key in
                         ("max", "refill_per_tick", "refill_every_ticks")
                         if key in modifier}
        channel["budget"] = {**channel["budget"], **budget_fields}
        if channel["enabled"]:
            agents["bandwidth"] = channel["budget"].copy()
        return {"kind": "message_bandwidth", **budget_fields}
    if kind == "message_transport_delay":
        if set(modifier) != {"kind", "ticks"}:
            raise ScenarioError(f"manifest {source} message_transport_delay needs ticks")
        ticks = modifier["ticks"]
        if type(ticks) is not int or not 0 <= ticks <= 120:
            raise ScenarioError(
                f"manifest {source} message_transport_delay ticks must be an integer from 0 to 120"
            )
        channel["budget"]["delivery_delay_ticks"] = ticks
        if channel["enabled"]:
            agents["bandwidth"] = channel["budget"].copy()
        return {"kind": "message_transport_delay", "ticks": ticks}
    if kind == "message_loss":
        if set(modifier) != {"kind", "chance"}:
            raise ScenarioError(f"manifest {source} message_loss needs chance")
        chance = modifier["chance"]
        if (type(chance) not in (int, float) or not 0 <= chance <= 1
                or not math.isfinite(chance)):
            raise ScenarioError(
                f"manifest {source} message_loss chance must be finite from 0 to 1"
            )
        channel["budget"]["drop_chance"] = float(chance)
        if channel["enabled"]:
            agents["bandwidth"] = channel["budget"].copy()
        return {"kind": "message_loss", "chance": float(chance)}
    if kind == "message_channel":
        if set(modifier) != {"kind", "enabled"} or type(modifier["enabled"]) is not bool:
            raise ScenarioError(f"manifest {source} message_channel needs boolean enabled")
        channel["enabled"] = modifier["enabled"]
        agents["bandwidth"] = (
            channel["budget"].copy() if channel["enabled"] else
            {"max": 0, "refill_per_tick": 0, "refill_every_ticks": 1}
        )
        controls["channel_enabled"] = channel["enabled"]
        return {"kind": "message_channel", "enabled": channel["enabled"]}
    if kind == "decision_latency":
        if set(modifier) != {"kind", "ticks", "scope", "jitter_cv"}:
            raise ScenarioError(f"manifest {source} decision_latency needs ticks, scope and jitter_cv")
        ticks, scope, jitter = (modifier["ticks"], modifier["scope"],
                                modifier["jitter_cv"])
        if type(ticks) is not int or not 1 <= ticks <= U32_MAX:
            raise ScenarioError(f"manifest {source} decision_latency ticks is invalid")
        if scope not in ("global", "per_agent"):
            raise ScenarioError(f"manifest {source} decision_latency scope is invalid")
        if (type(jitter) not in (int, float) or not math.isfinite(jitter)
                or not 0 <= jitter <= 1):
            raise ScenarioError(f"manifest {source} decision_latency jitter_cv is invalid")
        controls["action_interval_ticks"] = ticks
        controls["action_interval_scope"] = scope
        controls["action_interval_jitter_cv"] = float(jitter)
        return {"kind": "decision_latency", "ticks": ticks, "scope": scope,
                "jitter_cv": float(jitter)}
    raise ScenarioError(f"manifest {source} has unsupported modifier kind {kind!r}")


def _validate_registered_plague(config: dict, root: Path) -> str:
    registry_bytes = (root / "thaw-sim/content/registry_v1.toml").read_bytes()
    registry = tomllib.loads(registry_bytes.decode())
    if registry.get("schema_version") != 1:
        raise ScenarioError("built-in content registry schema is unsupported")
    events = [event for event in registry.get("events", []) if event.get("kind") == "plague"]
    if len(events) != 1 or events[0].get("mechanic") != "resource_plague":
        raise ScenarioError("built-in registry has no resource_plague event")
    resources = set(events[0]["resource_types"])
    zones = {zone["zone_id"] for zone in config.get("map", {}).get("zones", [])}
    for event in config.get("disasters", []):
        effect = event.get("effect", {})
        if effect.get("type") == "plague":
            if effect.get("resource_type") not in resources:
                raise ScenarioError("plague resource_type is not in the built-in registry")
            affected = effect.get("zones", [])
            if not affected or any(zone not in zones for zone in affected):
                raise ScenarioError("plague references empty or unknown zones")
    return hashlib.sha256(registry_bytes).hexdigest()


def _canonical_hash(config: dict) -> str:
    payload = {"schema_version": SCHEMA_VERSION, "effective_config": config}
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"),
                         allow_nan=False).encode()
    return hashlib.sha256(encoded).hexdigest()


def resolve(path: Path, *, root: Path = ROOT,
            allow_unadmitted_dev: bool = False,
            seed_override: int | None = None) -> dict[str, Any]:
    """Return the effective config and its admission/provenance record."""
    root = root.resolve()
    chain = _read_chain(path, root)
    base = chain[0][1]
    if "episode" not in base:
        raise ScenarioError("root manifest needs an episode")
    for source, entry, _ in chain[1:]:
        if "episode" in entry or "certification_card" in entry:
            raise ScenarioError(f"child manifest {source} cannot replace episode or card")
    episode = _inside_root(base["episode"], root, "episode")
    try:
        episode_bytes = episode.read_bytes()
        config = tomllib.loads(episode_bytes.decode())
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
        raise ScenarioError(f"cannot read episode {episode}: {exc}") from exc
    applied_modifiers = []
    controls = {}
    agents = config.get("agents")
    budget = agents.get("bandwidth") if isinstance(agents, dict) else None
    if not isinstance(budget, dict):
        raise ScenarioError("resolved episode needs agents.bandwidth")
    channel = {"enabled": True, "budget": budget.copy()}
    for source, entry, _ in chain:
        _apply_overrides(config, entry.get("overrides", {}), source)
        modifiers = entry.get("modifiers", [])
        if not isinstance(modifiers, list):
            raise ScenarioError(f"manifest {source} modifiers must be an array of tables")
        for modifier in modifiers:
            applied_modifiers.append(_apply_modifier(config, modifier, source,
                                                     controls, channel))
    if seed_override is not None:
        if type(seed_override) is not int or seed_override < 0:
            raise ScenarioError("seed override needs a nonnegative integer")
        config["seed"] = seed_override
    if type(config.get("seed")) is not int or config["seed"] < 0:
        raise ScenarioError("resolved episode needs a nonnegative integer seed")
    if type(config.get("max_ticks")) is not int or config["max_ticks"] <= 0:
        raise ScenarioError("resolved episode needs a positive integer max_ticks")
    registry_sha256 = _validate_registered_plague(config, root)

    card_path = base.get("certification_card")
    card_source = None
    admission = {"card_id": chain[-1][1]["id"], "benchmark_admitted": False}
    card_status = "none"
    if card_path is not None:
        card_file = _inside_root(card_path, root, "certification card")
        card_source = {"path": str(card_file.relative_to(root)),
                       "sha256": hashlib.sha256(card_file.read_bytes()).hexdigest()}
        card = load_card(card_file)
        member = _inside_root(f"episodes/{card['member']}.toml", root, "card member")
        if episode == member and config == tomllib.loads(member.read_text()):
            admission = certify(card, root=root)
            card_status = "matched"
        else:
            card_status = "effective_config_differs_from_card"
    require_benchmark_admission(admission, override=allow_unadmitted_dev)
    return {
        "schema_version": SCHEMA_VERSION,
        "id": chain[-1][1]["id"],
        "config": config,
        "config_sha256": _canonical_hash(config),
        "scenario_sha256": hashlib.sha256(json.dumps({
            "schema_version": SCHEMA_VERSION,
            "effective_config": config,
            "ordered_modifiers": applied_modifiers,
        }, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest(),
        "ordered_modifiers": applied_modifiers,
        **({"controller_settings": controls} if controls else {}),
        "seed": config["seed"],
        "sources": {
            "manifests": [{"path": str(source.relative_to(root)), "sha256": digest}
                          for source, _, digest in chain],
            "episode": {"path": str(episode.relative_to(root)),
                        "sha256": hashlib.sha256(episode_bytes).hexdigest()},
            "certification_card": card_source,
            "content_registry": {"path": "thaw-sim/content/registry_v1.toml",
                                 "sha256": registry_sha256},
        },
        "episode": str(episode),
        "card_status": card_status,
        "benchmark_admitted": admission["benchmark_admitted"],
        "development_override": allow_unadmitted_dev,
    }


def materialize(result: dict[str, Any], output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(toml.dumps(result["config"]))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--output", type=Path, required=True,
                        help="write the effective episode TOML here")
    parser.add_argument("--allow-unadmitted-dev", action="store_true",
                        help="allow local play without benchmark admission")
    parser.add_argument("--seed", type=int,
                        help="override the resolved seed for a new episode")
    args = parser.parse_args(argv)
    try:
        result = resolve(args.manifest, allow_unadmitted_dev=args.allow_unadmitted_dev,
                         seed_override=args.seed)
        materialize(result, args.output)
    except (ScenarioError, CertificationError, OSError, KeyError, ValueError) as exc:
        print(json.dumps({"status": "failed", "error": str(exc)}, sort_keys=True))
        return 1
    summary = {key: value for key, value in result.items() if key != "config"}
    summary["output"] = str(args.output)
    print(json.dumps(summary, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
