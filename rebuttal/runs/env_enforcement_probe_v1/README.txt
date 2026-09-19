Environment-property enforcement probe v1
=========================================

Binary-enforcement red-team gate for the THAW and FLOOD environment
conditions, run against the current sim binary before any spend.

Binary : ~/tg-inertia-fix/release/thaw-sim (sha e835dfd3, energy-regen-fix)
Source : experimental-bugs @ 97ce5f54
Driver : manual-step + TCP + json, one tick per advance, every tick's
         observation read (probe_harness.py). All checks are FREE (scripted).

VERDICTS
--------
flood-enforced             PASS   in-transit agent freezes at tick 301
flood-observation-exposed  PASS   route 0 traversable=false, terrain=flooded
reroute                    PASS   second agent takes route 1 (0->2->1), not route 0
thaw-drain-ramp            PASS   late/early drain ratio ~1.40x, matches multiplier
thaw-unlock                PASS   zone-5 node flips accessible at tick 11113
docs/rulebook.md:31 note   FALSIFIED   Move DOES enforce route blocking

FLOOD (flood_probe.toml -> flood_result.json)
---------------------------------------------
Config: level0_1x plus one disaster (trigger at_tick 300; effect flood
zones=[] routes=[0] temporary duration_ticks=2000).

Agent 0 dispatched onto route 0 (Move -> zone 1 center -120,60) at tick 290,
mid-transit and advancing (progress +0.00373/tick) through tick 300
(progress 0.04099, pos -4.919,2.460, route 0 still traversable).

Tick 301, flood enforced on the in-transit agent:
  - position and progress frozen at (-4.919, 2.460) / 0.04099458 tick-over-tick
  - self_state.location.kind stays "on_route" (route_id 0)
  - last_action_outcome = failed_precondition,
    detail "route 0 became impassable during transit"
  - visible_routes route 0: traversable=false, terrain="flooded"
Freeze held through the remaining probe ticks.

Reroute: a second agent dispatched zone 0 -> zone 1 after the flood entered
route_id 1 (edge 0-2) at tick 315 heading to zone 2, i.e. it rerouted 0->2->1
around the flooded edge instead of taking route 0.

The apply_movement_on_route guard (simulation.rs:759-772) that zeroes velocity
and raises FailedPrecondition on !r.traversable is live in this binary. The
docs/rulebook.md:31 note ("Move does not currently enforce route blocking") is
stale and wrong for this build.

THAW (thaw_probe.toml -> thaw_result.json)
------------------------------------------
Config: level0_1x with thaw_rate=8.333333e-6, acceleration=1.388889e-8
(existing single thaw center at origin, intensity 1.0), agents.count=1.
Subsystem buffers enlarged to initial=max=300 so they stay positive and
f32-representable at tick ~15000; drain_rate values are UNCHANGED, and the
per-tick drain (= drain_rate * multiplier) is independent of buffer size, so
this only affects the reservoir, not the measured ramp.

Mean thaw (mean over 7 zones): tick 500 = 0.00317, tick 15000 = 0.80968.
Expected drain multiplier 1 + mean_thaw*0.5: early 1.00158, late 1.40484
(ratio 1.4026).

Measured per-tick buffer decrease (averaged over a 20-tick window):
  subsystem   early(t=500)   late(t=15000)   ratio
  thermal     0.0037535      0.0052640       1.4024
  power       0.0061645      0.0086395       1.4015
  biofilter   0.0017395      0.0024110       1.3860

thermal and power match the expected 1.4026 to three decimals; biofilter is
1.386 (its 0.0017/tick decrement is the smallest, so the f32 window read
carries the most relative rounding), still clearly above 1.2 and within 0.02
of expected.

Unlock: the two zone-5 nodes (requires_thaw_level 0.5) report accessible=false
from tick 1 and flip to accessible=true at tick 11113, when zone 5's thaw
crosses 0.5, and stay accessible. tick_resources threshold gate
(simulation.rs:3185-3218) working as specified.

REPRODUCE
---------
export THAW_SIM_BINARY=~/tg-inertia-fix/release/thaw-sim
python flood_probe.py flood_probe.toml
python thaw_probe.py thaw_probe.toml
