"""Make a small visual stage for comparing the three scientist silhouettes.

This is an authored art fixture, not a simulation recording or benchmark run.
It reuses the bundled replay's map and puts one suit in each pose on open ice.
"""

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "thaw-viewer" / "assets" / "sample_replay.json"
OUTPUT = ROOT / "thaw-viewer" / "tests" / "art_fixtures" / "scientist_stage.json"


def stage_frame(base, tick, engineer_x):
    frame = dict(base)
    frame["tick"] = tick
    frame["agents"] = [
        {"x": -80.0, "y": 92.0, "action": "noop", "energy": 100.0},
        {"x": engineer_x, "y": 92.0, "action": "move", "energy": 100.0},
        {"x": 10.0, "y": 92.0, "action": "gather", "energy": 100.0,
         "progress": 0.45},
    ]
    return frame


data = json.loads(SOURCE.read_text())
data["episode"]["agent_count"] = 3
data["episode"]["controller"] = "authored art stage"
data["episode"]["source"] = "scientist_stage"
data["episode"]["first_tick"] = 100
data["episode"]["final_tick"] = 110
data["episode"]["max_ticks"] = 110
data["episode"]["outcome"] = "incomplete"
data["frames"] = [stage_frame(data["frames"][0], 100, -50.0),
                  stage_frame(data["frames"][1], 110, -34.0)]
OUTPUT.write_text(json.dumps(data, separators=(",", ":")))
print(OUTPUT)
