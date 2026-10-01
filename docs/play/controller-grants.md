# Controller grants for a local team session

Thaw can now run one manual-step episode for several controllers while keeping
each controller's filtered scientist views separate. This is a local Python
adapter for building and testing player flows; it is not a hosted session
service.

```python
from openreward.granted_session import GrantedMultiScientistSession

with GrantedMultiScientistSession({"player": (0,), "scout": (1,)}) as game:
    frames = game.reset("fog_r60_1x", seed=42)
    player_view = frames["player"]
    scout_view = frames["scout"]

    # The host gathers the commands for this tick, then submits one shared step.
    frames = game.step({
        "player": {0: "Noop"},
        "scout": {1: "Noop"},
    })
```

`reset` and `step` return one `ControllerTransition` per controller. Each
transition contains only the filtered observations for that controller's
granted scientist IDs, alongside the shared tick and terminal status. Each
scientist can have only one controller. A command for an unknown or ungranted
scientist is rejected before any command in the batch is sent to the
simulator, and the shared tick does not advance.

The wrapped `ThawMultiSeat` still owns the simulation step. Its clock advances
once per `step()` call, and scientists whose controllers supplied no command
continue their current simulator actions. The returned observations are the
simulator's ordinary per-scientist filtered observations. The adapter does not
combine team knowledge or reveal spectator state.

The focused check runs a fixed two-scientist schedule from
`fog_r60_1x` twice, confirms both scientists receive observations at the same
tick, and confirms a controller cannot read or command the other scientist
through its returned view. A second check uses the runnable
`custom_material_research_dev.toml` mission: the commander gathers and deposits
Obsidian-derived Ceramic to unlock the Glass recipe, and the scout gathers
Silica, processes Glass, and delivers it. The starting mission wins through
legal offered actions and the simulator's authoritative result. The check
repeats that mission with the same seed and compares its terminal tick and
complete result. Run both after building the simulator:

```sh
cargo build
.venv/bin/python -m pytest -q openreward/test_python_api.py -k granted
```

This wrapper is synchronous and local. A trusted host must route each
controller's frame only to that controller; Python object boundaries are not
a security sandbox. The existing `ThawMultiSeat` API and its all-seat results
remain unchanged for research callers.

The next connected work is to put this grant check behind a Thaw-owned session
runtime with a continuous shared clock and accepted/landed command results.
Commander knowledge projection, networking, reconnects, and viewer controls
can then build on that session contract.
