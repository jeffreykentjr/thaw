"""Replay inputs for local continuous play, checked by the replay consumer."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shlex

from openreward.sim_manager import _find_thaw_sim_binary


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def inputs(config, seed):
    args = shlex.split(os.environ.get("THAW_SIM_EXTRA_ARGS", ""))
    external = {}
    for index, arg in enumerate(args):
        if arg in ("--content-registry", "--lua-mod", "--mechanic-mod", "--wasm-mod"):
            path = Path(args[index + 1]).resolve()
            external[str(path)] = hashlib.sha256(path.read_bytes()).hexdigest()
    binary = Path(_find_thaw_sim_binary())
    return {"config": Path(config).read_text(), "seed": seed,
            "sim_sha256": hashlib.sha256(binary.read_bytes()).hexdigest(),
            "extra_args": args, "external_sha256": external}


def check_inputs(header, config, seed):
    current = inputs(config, seed)
    for key, value in current.items():
        if header.get(key) != value:
            raise ValueError(f"record is stale: {key} differs; verify again with this build and inputs")


def replay(path):
    """Replay one exact atomic schedule and compare the final filtered state."""
    import tempfile
    from openreward.python_api import ThawMultiSeat
    rows = [json.loads(line) for line in Path(path).read_text().splitlines()]
    header = rows[0]
    if header.get("type") != "header" or header.get("version") != 3:
        raise ValueError("not a continuous play record")
    final = next((r for r in reversed(rows) if r["type"] in ("end", "checkpoint")), None)
    if final is None:
        raise ValueError("record has no final state reference")
    old = os.environ.get("THAW_SIM_EXTRA_ARGS")
    os.environ["THAW_SIM_EXTRA_ARGS"] = shlex.join(header["extra_args"])
    try:
        with tempfile.TemporaryDirectory() as directory:
            config = Path(directory) / "episode.toml"
            config.write_text(header["config"])
            check_inputs(header, config, header["seed"])
            with ThawMultiSeat() as sim:
                frame = sim.reset(str(config), header["seed"])
                for row in rows[1:]:
                    if row["type"] != "tick":
                        continue
                    frame = sim.step({int(k): v for k, v in row["actions"].items()})
                    if frame.tick != row["tick"]:
                        raise ValueError("atomic schedule changed its landing tick")
                granted = {k for grants in header["grants"].values() for k in grants}
                observed = {str(k): v for k, v in frame.observations.items() if k in granted}
                if digest(observed) != final["observations_sha256"] or frame.result != final["result"]:
                    raise ValueError("replay final state differs")
                return {"tick": frame.tick, "outcome": (frame.result or {}).get("outcome"), "replay": "passed"}
    finally:
        if old is None:
            os.environ.pop("THAW_SIM_EXTRA_ARGS", None)
        else:
            os.environ["THAW_SIM_EXTRA_ARGS"] = old
