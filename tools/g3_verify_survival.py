#!/usr/bin/env python3
"""Verify a bounded generated survival claim by replaying its wire actions."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import time

import toml

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from openreward.sim_manager import SimManager  # noqa: E402
from openreward.zmq_bridge import ZmqBridge  # noqa: E402
from tools import map_hazard_generator as g2  # noqa: E402

SPEC = ROOT / "generators/g3_survival_v1.json"
LANES = ("thermal", "power", "biofilter")
CLAIM_FIELDS = {"schema_version", "variant", "named_seed", "task_sha256",
                "binary_sha256", "claimed_outcome", "claimed_survival_ticks",
                "actions"}
ACTION_FIELDS = {"tick", "seat", "action"}
MAX_ACTIONS = 64


class VerificationError(ValueError):
    """The task specification or submitted transcript is malformed."""


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _canonical_sha(data: dict) -> str:
    return _sha(json.dumps(data, sort_keys=True, separators=(",", ":"),
                           allow_nan=False).encode())


def load_spec(path: Path = SPEC) -> dict:
    data = json.loads(path.read_text())
    if (not isinstance(data, dict)
            or set(data) != {"schema_version", "source_generator", "profile",
                             "goal", "horizon_ticks", "hazard_tick", "variants"}
            or type(data["schema_version"]) is not int or data["schema_version"] != 1
            or data["source_generator"] != "generators/g2_map_hazard_v1.toml"
            or data["profile"] != "train" or data["goal"] != "survive_to_horizon"
            or type(data["horizon_ticks"]) is not int or data["horizon_ticks"] != 600
            or type(data["hazard_tick"]) is not int or data["hazard_tick"] != 120
            or not isinstance(data["variants"], dict)
            or set(data["variants"]) != {"control", "stress_probe"}):
        raise VerificationError("unsupported G3 survival task spec")
    for name, row in data["variants"].items():
        if not isinstance(row, dict) or set(row) != {"buffer_drain_multiplier"}:
            raise VerificationError(f"unsupported {name} variant fields")
        multiplier = row["buffer_drain_multiplier"]
        expected = 1.0 if name == "control" else 10000.0
        if type(multiplier) not in (int, float) or multiplier != expected:
            raise VerificationError(f"unsupported {name} drain multiplier")
    return data


def build_task(variant: str, named_seed: str) -> tuple[dict, dict]:
    spec = load_spec()
    if variant not in spec["variants"]:
        raise VerificationError("unknown G3 task variant")
    config, generated = g2.generate(spec["profile"], named_seed)
    config["max_ticks"] = spec["horizon_ticks"]
    config["disasters"][0]["trigger"]["tick"] = spec["hazard_tick"]
    multiplier = spec["variants"][variant]["buffer_drain_multiplier"]
    for lane in LANES:
        config["outpost"][lane]["drain_rate"] *= multiplier
    check = g2.structural_check(config)
    task_sha = _canonical_sha({"schema_version": 1, "variant": variant,
                               "named_seed": named_seed, "config": config})
    return config, {
        "schema_version": 1, "variant": variant, "named_seed": named_seed,
        "task_sha256": task_sha,
        "config_sha256": g2._canonical_sha({"schema_version": 1, "config": config}),
        "generator_config_sha256": generated["config_sha256"],
        "sim_seed": config["seed"], "structural_check": check,
        "benchmark_admitted": False, "calibration_status": "provisional",
        "sources": {"g3_spec": {"path": str(SPEC.relative_to(ROOT)),
                                "sha256": _sha(SPEC.read_bytes())},
                    "g3_verifier": {"path": "tools/g3_verify_survival.py",
                                    "sha256": _sha(Path(__file__).read_bytes())},
                    "sim_manager": {"path": "openreward/sim_manager.py",
                                    "sha256": _sha((ROOT / "openreward/sim_manager.py").read_bytes())},
                    "zmq_bridge": {"path": "openreward/zmq_bridge.py",
                                   "sha256": _sha((ROOT / "openreward/zmq_bridge.py").read_bytes())},
                    "python_requirements": {"path": "requirements-dev.txt",
                                            "sha256": _sha((ROOT / "requirements-dev.txt").read_bytes())},
                    **generated["sources"]},
    }


def validate_claim(claim: dict, agent_count: int, horizon: int) -> None:
    if (not isinstance(claim, dict) or set(claim) != CLAIM_FIELDS
            or type(claim["schema_version"]) is not int or claim["schema_version"] != 1
            or claim["claimed_outcome"] != "win"
            or type(claim["claimed_survival_ticks"]) is not int
            or claim["claimed_survival_ticks"] != horizon
            or not isinstance(claim["actions"], list)
            or len(claim["actions"]) > MAX_ACTIONS):
        raise VerificationError("claim needs a bounded version 1 win transcript")
    previous = (-1, -1)
    for row in claim["actions"]:
        if not isinstance(row, dict) or set(row) != ACTION_FIELDS:
            raise VerificationError("action has missing or unknown fields")
        tick, seat, action = row["tick"], row["seat"], row["action"]
        if (type(tick) is not int or not 0 <= tick < horizon
                or type(seat) is not int or not 0 <= seat < agent_count
                or (tick, seat) <= previous or not isinstance(action, (str, dict))):
            raise VerificationError("actions need unique ordered tick and seat")
        try:
            json.dumps(action, allow_nan=False)
        except (TypeError, ValueError) as exc:
            raise VerificationError("action is not finite JSON") from exc
        previous = tick, seat


def replay(config_path: Path, seed: int, actions: list[dict], binary: Path,
           horizon: int) -> dict:
    old_binary = os.environ.get("THAW_SIM_BINARY")
    os.environ["THAW_SIM_BINARY"] = str(binary.resolve())
    manager = None
    bridge = None
    try:
        manager = SimManager(str(config_path.resolve()), tick_rate=60,
                             realtime=False, synchronous=True, seed=seed)
        manager.start()
        bridge = ZmqBridge(manager.ports)
        bridge.register_all(manager.agent_count)
        current = 0
        cursor = 0
        while cursor < len(actions):
            tick = actions[cursor]["tick"]
            if tick > current:
                reply = bridge.request_advance_ticks(tick - current)
                if reply.get("status") != "ok":
                    raise VerificationError(f"simulator refused advance: {reply}")
                bridge.wait_for_requested_tick()
                if bridge.episode_finished:
                    break
                current = tick
            while cursor < len(actions) and actions[cursor]["tick"] == tick:
                row = actions[cursor]
                bridge.send_action(row["seat"], row["action"])
                cursor += 1
        if not bridge.episode_finished and current < horizon:
            reply = bridge.request_advance_ticks(horizon - current)
            if reply.get("status") != "ok":
                raise VerificationError(f"simulator refused final advance: {reply}")
            bridge.wait_for_requested_tick()
        deadline = time.monotonic() + 5.0
        score = bridge.request_final_score()
        while score is None and time.monotonic() < deadline:
            time.sleep(0.01)
            score = bridge.request_final_score()
        if not isinstance(score, dict) or score.get("outcome") not in {"win", "loss", "partial"}:
            raise VerificationError("simulator did not return an authoritative terminal score")
        return score
    finally:
        if bridge is not None:
            bridge.close()
        if manager is not None:
            manager.stop()
        if old_binary is None:
            os.environ.pop("THAW_SIM_BINARY", None)
        else:
            os.environ["THAW_SIM_BINARY"] = old_binary


def verify(claim: dict, binary: Path, out_dir: Path) -> dict:
    if not isinstance(claim, dict) or set(claim) != CLAIM_FIELDS:
        raise VerificationError("claim has missing or unknown fields")
    config, task = build_task(claim["variant"], claim["named_seed"])
    validate_claim(claim, config["agents"]["count"], config["max_ticks"])
    binary = binary.resolve()
    if not binary.is_file():
        raise VerificationError("simulator binary is missing")
    binary_sha = _sha(binary.read_bytes())
    out_dir.mkdir(parents=True, exist_ok=True)
    report = {**task, "binary_sha256": binary_sha,
              "claim_sha256": _canonical_sha(claim),
              "actions": claim["actions"],
              "action_transcript_sha256": _canonical_sha({"actions": claim["actions"]}),
              "claimed_outcome": claim["claimed_outcome"],
              "claimed_survival_ticks": claim["claimed_survival_ticks"]}
    if claim["task_sha256"] != task["task_sha256"]:
        report.update(status="rejected", reason="task_hash_mismatch", actual_score=None)
    elif claim["binary_sha256"] != binary_sha:
        report.update(status="rejected", reason="binary_hash_mismatch", actual_score=None)
    else:
        episode = out_dir / "task.toml"
        episode.write_bytes(toml.dumps(config).encode())
        report["episode_toml_sha256"] = _sha(episode.read_bytes())
        score = replay(episode, config["seed"], claim["actions"], binary,
                       config["max_ticks"])
        accepted = score["outcome"] == "win" and score["survival_ticks"] == config["max_ticks"]
        report.update(status="accepted" if accepted else "rejected",
                      reason="authoritative_win" if accepted else "authoritative_nonwin",
                      actual_score=score)
    (out_dir / "verification.json").write_text(json.dumps(report, sort_keys=True,
                                                           indent=2) + "\n")
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--claim", type=Path, required=True)
    parser.add_argument("--sim-binary", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        report = verify(json.loads(args.claim.read_text()), args.sim_binary, args.out_dir)
    except (VerificationError, g2.GeneratorError, OSError, KeyError, TypeError,
            ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"status": "error", "error": str(exc)}, sort_keys=True))
        return 2
    print(json.dumps({"status": report["status"], "reason": report["reason"],
                      "report": str(args.out_dir / "verification.json")}, sort_keys=True))
    return 0 if report["status"] == "accepted" else 1


if __name__ == "__main__":
    raise SystemExit(main())
