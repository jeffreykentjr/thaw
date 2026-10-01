#!/usr/bin/env python3
"""The stock heuristic (v1) with one probe-only change: it can stop
commanding a scientist. Used by run_corr.py for the P4 design probe
(p4_design.md, section 3). Nothing in tools/baselines is edited; this module
loads heuristic_agent.py into a namespace, replaces pick_action there
(decide() looks it up at call time), then runs its main block.

P4_DROP (environment):
  none          v1 unchanged (v1 already drops a scientist from its pool
                once that scientist's own corruption_phase reads
                "assimilated", heuristic_agent.py:1434-1441)
  onset         also stop commanding a scientist from the first observation
                in which its corruption_phase is not "clean" (an oracle
                quarantine at onset: corruption acts only on submitted
                actions, input.rs:104-121, so an uncommanded scientist is
                inert; it also stops working)
  tick:T:A      stop commanding scientist A from tick T, whatever its phase
                (the cost of losing one worker, run on the corruption-free
                twin)

A dropped scientist finishes the action it is on and then idles. The
heuristic re-enqueues it without dispatching (params None), so the per
scientist gate is not consumed.
"""

from __future__ import annotations

import os
import sys
import types
from pathlib import Path

HERE = Path(__file__).resolve()
BASELINES = HERE.parents[2] / "baselines"
sys.path.insert(0, str(BASELINES))
sys.path.insert(0, str(HERE.parents[3]))

SOURCE = (BASELINES / "heuristic_agent.py").read_text()
_head, _main = SOURCE.split('\nif __name__ == "__main__":\n', 1)
_MOD = types.ModuleType("heuristic_agent")
_MOD.__file__ = str(BASELINES / "heuristic_agent.py")
sys.modules["heuristic_agent"] = _MOD
NS = _MOD.__dict__
exec(compile(_head, str(BASELINES / "heuristic_agent.py"), "exec"), NS)

_base_pick = NS["pick_action"]
_mode = os.environ.get("P4_DROP", "none")
_dropped: dict[int, int] = {}


def _should_drop(obs, agent_id) -> bool:
    if agent_id in _dropped:
        return True
    tick = int(obs.get("tick", 0) or 0)
    if _mode == "onset":
        phase = (obs.get("self_state") or {}).get("corruption_phase", "clean")
        if phase != "clean":
            _dropped[agent_id] = tick
            print(f"P4DROP agent={agent_id} tick={tick} phase={phase}", flush=True)
            return True
    elif _mode.startswith("tick:"):
        _, t, a = _mode.split(":")
        if agent_id == int(a) and tick >= int(t):
            _dropped[agent_id] = tick
            print(f"P4DROP agent={agent_id} tick={tick}", flush=True)
            return True
    return False


def pick_action(obs, agent_id, outpost_zone_id, zones_by_id):
    if _mode != "none" and _should_drop(obs, agent_id):
        return "wait", None
    return _base_pick(obs, agent_id, outpost_zone_id, zones_by_id)


NS["pick_action"] = pick_action

if __name__ == "__main__":
    sys.argv[0] = str(BASELINES / "heuristic_agent.py")
    body = "if True:\n" + _main
    exec(compile(body, str(BASELINES / "heuristic_agent.py"), "exec"), NS)
