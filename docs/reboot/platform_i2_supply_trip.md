# Client-side supply trip

This is the first action-hierarchy macro for Python controllers. It does not
change simulator commands or the human seat. `ThawMacroEpisode` wraps the
manual-clock `ThawMultiSeat` binding; version 1 offers `SupplyTrip(lane)` for
`thermal`, `power`, or `biofilter`. It is an optional control affordance, not a
new benchmark condition or a result for the macro tier.

The macro chooses the nearest currently visible, accessible matching resource
node by straight-line distance from the scientist, breaking ties by node ID.
If no node is visible, it fails without dispatching an action. It sends one
Move to that node, gathers until the inventory is full, sends one Move to the
public outpost location, processes each raw slot with the default recipe, and
deposits each resulting good at the outpost. A long action is dispatched once;
the expander waits for its result in that scientist's filtered observation.
The step limit defaults to 3,000 ticks. A failed atomic action, unavailable
node or station, or exhausted limit ends the macro with a reason. A new macro
or atomic action interrupts the old one on that seat. Omitted seats keep
their macro or existing simulator action. The adapter returns every dispatched
wire command, event, active phase, and exact-tick filtered team observation.
Those commands can be fed directly to the base binding for replay.

```python
from openreward.macro_actions import SupplyTrip, ThawMacroEpisode

with ThawMacroEpisode() as env:
    turn = env.reset("level0_1x", seed=7)
    turn = env.step({0: SupplyTrip("power")})
    while not turn.terminated and 0 in turn.active:
        turn = env.step()
    print(turn.events, turn.dispatched)
```

The free test completes the trip and replays its exact atomic schedule against
all filtered seat observations. It also checks that a hidden resource cannot
be selected and that an atomic command interrupts the macro. Resource
selection uses current visible nodes; it does not plan around future floods,
depletion, threats, teammate contention, or alternate recipes. The viewer and
human seat have no macro control yet. A future UI affordance should show the
active phase and interruption from this adapter rather than invent a new sim
command.
