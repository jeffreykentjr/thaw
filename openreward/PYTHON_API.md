# Local synchronous Python API, version 1

## Choose a path

- Choose or edit a world: [episode config guide](../episodes/README.md).
- Step a local team: start with the example below.
- Train a team with [Gymnasium](#gymnasium-centralized-team-adapter-version-1)
  or [PettingZoo](#pettingzoo-parallel-adapter-version-1).
- Compare branches from a saved state: [snapshot example](#branch-a-live-team-episode).
- Automate repeated work with
  [standing orders](#standing-gather-process-deposit-storeraw-and-takeraw-orders).
- Inspect task choices with the [local Inspect task](#local-inspect-task) or
  [verifier taskset](#local-verifiers-v1-taskset); run many episodes with
  [headless batches](#headless-batches).

`ThawMultiSeat` wraps one local `thaw-sim` process. It runs in manual-step mode
at the episode config's tick rate, with OS-assigned ports. It makes no model
calls. Build `thaw-sim` first and use the repository virtual environment.

```python
from openreward.python_api import ThawMultiSeat

with ThawMultiSeat() as env:
    turn = env.reset("level0_12x", seed=9)
    while not turn.terminated:
        turn = env.step({seat: "Noop" for seat in env.agent_ids})
    print(turn.result["outcome"], turn.result["survival_ticks"])
```

`reset(config, seed)` starts a new episode and returns tick 1. Manual mode
publishes its first observation after that tick. `step(commands)` sends at
most one wire action for each supplied seat in seat-ID order, then advances
one tick, or `ticks_per_step` ticks when the binding was built with that
option (see below). An omitted seat retains its current simulator action.
Actions use the JSON wire shape, for example `"Noop"` or
`{"Move": {"target": {"x": 40.0, "y": 0.0}}}`. Invalid seat IDs are rejected
before any action is sent. Action types and JSON serialization are checked at
that point; the simulator validates the wire action schema. `close()` shuts
down the bridge and simulator;
`reset()` may also be called again on an open instance.

Each `Transition` has `tick`, `observations`, `terminated`, and `result`.
`observations[seat]` is a copy of that scientist's own structured wire
observation at the requested tick. It does not contain spectator state or
unfiltered teammate observations. On termination, `result` is the
authoritative simulator score. Every returned seat view must match the
terminal survival tick even when the terminal state arrives before the last
seat observation. A missing exact-tick view or terminal score is an error,
never a stale view or synthetic loss. The Python API version is
`API_VERSION == 1`.

[`project_seat`](SEAT_PROJECTIONS.md) derives compact text and canonical JSON
from one of these filtered exact-tick observations. Both views identify the
seat and tick and reject unknown top-level fields.

## Controller grants for a local team

Use [`GrantedMultiScientistSession`](../docs/play/controller-grants.md) when a
local host needs to assign scientists to separate controllers. It wraps the
same shared-tick simulator, validates the whole controller command batch
before dispatch, and returns a separate transition containing only each
controller's granted scientist observations. The unmodified `ThawMultiSeat`
continues to return all scientist views for research callers.

This is a synchronous local adapter, not a security sandbox or a realtime
service. A trusted host routes each filtered frame to its controller. It does
not implement commander knowledge, networking, or reconnect behavior.

## Manual lockstep clock descriptor

After `reset()`, `env.clock_parameters` returns a copy of a versioned clock
descriptor. It declares `manual_lockstep`, the effective simulator tick rate,
the ticks per `step()` (`step_ticks`), seat-ID action order before advance, and exact-tick
observations for all seats. It is `None` before reset and after close. This
adds metadata without changing the version 1 `Transition` shape.

The API test runs the same short multi-seat command schedule in two fresh
local processes and checks each exact-tick seat view. This covers manual
lockstep only; it does not verify historical replay or other clock modes.

## Branch a live team episode

`save_snapshot()` returns a `TeamSnapshot` with the simulator's opaque `data`,
`format_version`, `tick`, and a copy of each seat's filtered observation.
Reading `snapshot.observations` gives a fresh copy; edits to that copy cannot
change what a later restore returns.
`restore_snapshot(snapshot)` restores that state and returns a `Transition`
at the saved tick. The next `step()` advances from there. Restore clears
later-branch observation buffers, so a policy sees the saved seat views and
then fresh exact-tick views from its new branch. Snapshots are local to a
compatible episode and simulator build; the simulator rejects incompatible
bytes. Save before termination.

```python
with ThawMultiSeat() as env:
    turn = env.reset("fog_r60_1x", seed=7)
    saved = env.save_snapshot()
    control = env.step({seat: "Noop" for seat in env.agent_ids})
    turn = env.restore_snapshot(saved)
    branch = env.step({seat: "Noop" for seat in env.agent_ids})
    assert branch == control
```

## Several ticks per step

`ThawMultiSeat(ticks_per_step=k)` makes every `step()` advance `k` ticks
instead of one, so a policy acts every `k` ticks. `k` is an integer from 1 to
512 and defaults to 1, which keeps the one-tick behavior. The step's commands
land on the first of its ticks, every seat then continues its current action
through the rest, and the returned `Transition` holds the observations of the
last tick. `reset()` still returns tick 1, so the decision ticks are 1,
1 + k, 1 + 2k and so on. A step during which the episode ends returns at the
terminal tick, as a one-tick step does. `clock_parameters["step_ticks"]`
reports `k`.

A step returns only its last tick's observations. Anything a scientist sees
on one tick only, such as a delivered message, a message receipt or an
event, is not in the returned view when it happened on an earlier tick of
the step. Use `k = 1` when a policy needs every tick's events.

The simulator runs the ticks of one request back to back, and one `k`-tick
step leaves the world exactly as `k` one-tick steps with the same commands
do; `openreward/test_python_api.py` checks this on the world snapshot.

Every adapter below takes the same keyword argument and passes it to its
binding: `ThawParallelEnv`, `ThawNumericParallelEnv`,
`ThawDiscreteParallelEnv`, `ThawCatalogParallelEnv`, `ThawTeamEnv`,
`ThawSingleSeatEnv`, `ThawNumericSeatEnv`, `ThawDiscreteSeatEnv`,
`ThawCatalogSeatEnv`, and the batches `ThawBatch`, `ThawDiscreteSeatBatch`,
`ThawDiscreteParallelBatch` and `ThawCatalogParallelBatch`. For example,
`ThawParallelEnv("level0_1x", ticks_per_step=4)` or
`ThawBatch(16, ticks_per_step=16)`.

## Supply-trip macro, version 1

`ThawMacroEpisode` is an optional client-side layer over this binding. Send
`SupplyTrip("power")`, `SupplyTrip("thermal")`, or
`SupplyTrip("biofilter")` for a seat, then call `step()` once per tick while
the seat appears in `turn.active`. The layer picks a currently visible node,
gathers a full inventory, returns to the outpost, processes, and deposits.
Each `turn.dispatched` contains the ordinary wire actions that landed that
tick, and `turn.events` reports start, completion, interruption, or failure.
An ordinary wire action for the same seat interrupts the trip. See
`docs/reboot/platform_i2_supply_trip.md` for exact selection and limits.

`BuildRelay()` uses the same client-side tick loop and interruption rules.
It chooses the nearest visible, accessible raw node, gathers one stack,
returns to the public outpost, converts that stack to BuildingMaterial at an
offered station, and builds one CommRelay at the scientist's reported position.
It fails with an event if no raw node, processing station, affordable relay
offer, or suitable inventory is available. Spatial build rules still run in
the simulator; their failure appears as an atomic-action failure event.
`turn.dispatched` can be replayed through `ThawMultiSeat` at the same ticks.

```python
from openreward.macro_actions import BuildRelay, ThawMacroEpisode

with ThawMacroEpisode() as env:
    turn = env.reset("level0_1x", seed=7)
    turn = env.step({0: BuildRelay()})
    while not turn.terminated and 0 in turn.active:
        turn = env.step()
```

`MaintainSubsystem("Thermal")`, `MaintainSubsystem("Power")`, or
`MaintainSubsystem("Biofilter")` shares the visible Gather and
BuildingMaterial processing stages. It requires a visibly damaged subsystem,
then sends Maintenance only when that seat receives the matching
`can_maintain` offer. A missing visible raw source or maintenance offer ends
the macro with a failure event. Maintenance restores health but does not
refill the subsystem buffer. The same interruption and exact-command replay
rules apply.

```python
from openreward.macro_actions import MaintainSubsystem, ThawMacroEpisode

with ThawMacroEpisode() as env:
    turn = env.reset("path/to/maintenance-enabled-episode.toml", seed=7)
    turn = env.step({0: MaintainSubsystem("Thermal")})
    while not turn.terminated and 0 in turn.active:
        turn = env.step()
```

## Standing Gather, Process, Deposit, StoreRaw, and TakeRaw orders

`RepeatGather(node_id)` is an optional per-seat order in `ThawMacroEpisode`.
The node must appear in that seat's current `visible_resources` and
`available_actions.can_gather`. The adapter sends one ordinary Gather, waits
for its result, and repeats while the node remains available. It stops on
depletion, a failed action, full inventory, or loss of the visible Gather
offer. `CancelOrder()` sends Noop to interrupt work already in progress. Any
ordinary wire action also replaces the order. Omitted seats keep their orders.

```python
from openreward.macro_actions import CancelOrder, RepeatGather, ThawMacroEpisode

with ThawMacroEpisode() as env:
    turn = env.reset("path/to/episode.toml", seed=7)
    node = turn.observations[0]["available_actions"]["can_gather"][0]["node_id"]
    turn = env.step({0: RepeatGather(node)})
    turn = env.step()  # continue the order for another tick
    turn = env.step({0: CancelOrder()})
```

`turn.active` names the node and phase; `turn.events` reports start, stop, or
failure, and `turn.dispatched` is the exact wire schedule. An order has no
total tick limit, but evaluates one filtered view and sends at most one
command per tick. `save_snapshot()` and `restore_snapshot()` on the adapter
save the simulator and pending order together, including the exact filtered
seat views. Reset discards all orders. The underlying `ThawMultiSeat` snapshot
holds only simulator state and does not carry client orders.

`RepeatProcess(station_id)` works the same way for raw inventory at a station
currently listed in that seat's `available_actions.can_process` offers. It
sends one ordinary Process for the lowest eligible raw slot, waits for its
outcome, and repeats until no eligible raw slot remains. It uses the default
recipe for each material. A failed Process or a lost station offer ends the
order with a failure event. `CancelOrder()` interrupts an in-flight Process
with Noop; omitted seats continue independently. The exact Process commands
appear in `turn.dispatched` and survive adapter snapshot and restore.

```python
from openreward.macro_actions import RepeatProcess

station = turn.observations[0]["available_actions"]["can_process"][0]["station_id"]
turn = env.step({0: RepeatProcess(station)})
while not turn.terminated and 0 in turn.active:
    turn = env.step()
```

`RepeatDeposit(target_id)` deposits processed goods at a target currently
listed in that seat's `available_actions.can_deposit` offers. It selects the
lowest eligible own inventory slot, sends one ordinary Deposit, and waits for
the outcome before selecting another. The order completes when no eligible
goods remain. A failed Deposit or a lost target offer while goods remain ends
it with a failure event. `CancelOrder()` interrupts an in-flight Deposit with
Noop. The adapter snapshot saves the pending order, and `turn.dispatched`
contains the exact atomic commands for replay.

```python
from openreward.macro_actions import RepeatDeposit

target = turn.observations[0]["available_actions"]["can_deposit"][0]["target_id"]
turn = env.step({0: RepeatDeposit(target)})
while not turn.terminated and 0 in turn.active:
    turn = env.step()
```

`RepeatStoreRaw()` moves raw material from the acting scientist's inventory
into the opt-in shared cache. It starts only when that seat has a
`can_store_raw` offer, then selects the lowest offered raw slot and sends one
ordinary StoreRaw at a time. It stops when no eligible raw remains, the cache
fills, the offer is lost, or an action fails. The public cache view and the
registered unit limit distinguish a full cache from a lost offer. Partial
stores can leave raw material in the same inventory slot. `CancelOrder()`
interrupts the order with Noop, and adapter snapshots restore pending work.
`turn.dispatched` holds the exact StoreRaw schedule for replay.

```python
from openreward.macro_actions import RepeatStoreRaw

turn = env.step({0: RepeatStoreRaw()})
while not turn.terminated and 0 in turn.active:
    turn = env.step()
```

`RepeatTakeRaw()` moves offered raw cache slots into the acting scientist's
inventory. It starts only with a current `can_take_raw` offer, takes the lowest
offered occupied cache slot one action at a time, and stops when the inventory
fills or the cache empties. A lost offer or failed TakeRaw ends with a failure
event. `CancelOrder()` sends Noop to stop the order. Adapter snapshots preserve
the pending TakeRaw and `turn.dispatched` records its exact atomic commands.

```python
from openreward.macro_actions import RepeatTakeRaw

turn = env.step({1: RepeatTakeRaw()})
while not turn.terminated and 1 in turn.active:
    turn = env.step()
```

## Fast executor with a slower team planner

`HybridTeam` is a free local reference architecture on the direct Python
binding. The planner receives the current filtered observation for each seat
at tick 1 and then every chosen number of ticks. It assigns each scientist a
`hold` or resource-specific `harvest` goal. On every tick, a separate scripted
executor for each scientist uses only that scientist's current filtered view
to move, gather, process, and deposit. It sends atomic wire actions through
`ThawMultiSeat`. An in-progress move is canceled before changing destination;
in-progress work is allowed to complete.

```python
from openreward.hybrid_team import Goal, HybridTeam

def planner(tick, views):
    resource = "GeothermalOre" if tick < 30 else "CryoCrystal"
    return {seat: Goal("harvest", resource) for seat in views}

with HybridTeam(planner, planner_interval_ticks=30) as team:
    turn = team.reset("level0_12x", seed=9)
    while not turn.terminated:
        turn = team.step()
    print(turn.result["outcome"])
```

The first position seen for each scientist is used as its return point. This
reference assumes scientists spawn at the outpost, as they do in the bundled
episodes. Planner calls pause the manual simulator clock and have no latency
or token cost. The free test demonstrates that changing a goal changes the
team's action schedule and eventual route, and that harvesting deposits goods
while a hold control does not. It is not a matched-latency benchmark of a
hosted planner.

## Standard adapters

The current [Gymnasium Env contract](https://gymnasium.farama.org/main/api/env/)
is single-agent and returns `(observation, info)` from `reset()` and a
five-item `(observation, reward, terminated, truncated, info)` tuple from
`step()`. The current [PettingZoo Parallel API](https://pettingzoo.farama.org/main/api/parallel/)
is the closer multi-agent contract: its `step()` returns five dictionaries
keyed by live agent, and implementations declare observation and action
spaces. Checked 2026-09-27. The direct binding above retains the complete
variable structured wire observation; the Parallel adapter below declares
stable spaces and an explicit shared team reward. A single-agent Gymnasium
adapter controls all seats through one team action below.

## PettingZoo Parallel adapter, version 1

`ThawParallelEnv` implements the official [PettingZoo Parallel API](https://pettingzoo.farama.org/main/api/parallel/)
as checked against PettingZoo 1.27.0 on 2026-09-27. The adapter and its
official `parallel_api_test` need `pettingzoo==1.27.0`, installed through
`requirements-dev.txt`. It uses the same manual simulator clock as
`ThawMultiSeat`: reset returns tick 1, then one complete action dictionary
advances one tick, or `ticks_per_step` ticks when given. `possible_agents`
and both space objects are fixed from the episode config before reset. No real-time, asynchronous, or variable
tick-rate mode is supported by this adapter. The `options` argument is
accepted for the Parallel API; clock overrides raise an error.

```python
import numpy as np
from openreward.pettingzoo_parallel import ThawParallelEnv

with ThawParallelEnv("level0_12x") as env:
    observations, infos = env.reset(seed=9)
    action = {"verb": 0, "target_xy": np.zeros(2, dtype=np.float32),
              "entity_id": 0, "slot": 0}
    while env.agents:
        observations, rewards, terminations, truncations, infos = env.step(
            {agent: action for agent in env.agents}
        )
```

Each observation is a Gymnasium `Dict` with a lossless `wire_json` string of
that seat's filtered structured wire observation, plus typed `tick`,
`self_present`, `self_position`, `self_energy`, `base_integrity`, and
`visible_resource_count` fields. `wire_json` is capped at 1,048,576 ASCII
characters; overflow fails explicitly. Decode it with `json.loads` to reach
the full `available_actions`, fogged entities, messages, and events. It never
contains spectator or global truth. The action `Dict` has `verb` (0 Noop,
1 Move, 2 Gather, 3 Process, 4 Deposit, 5 Repair, 6 Repel, 7 Quarantine),
`target_xy` (used by Move), `entity_id` (used by targeted commands), and
`slot` (used by Process and Deposit). Every live seat needs an action each step;
use Noop to replace a standing action rather than silently retaining it.

Pass `numeric_resources=True` to any of the three adapters for fixed-size
numeric resource-site fields alongside the unchanged `wire_json`. Each seat
gets `visible_resource_ids` (`uint64[32]`),
`visible_resource_features` (`float32[32, 9]`), and
`visible_resource_mask` (`int8[32]`). The public
`NUMERIC_RESOURCE_CAPACITY` constant is 32. Rows are sorted by node ID and
contain x, y, estimated quantity, estimated quality, accessibility, and
one-hot GeothermalOre, CryoCrystal, XenofloraSample type flags, then the
effective per-tick `regen_rate` (`RESOURCE_FEATURES` names the columns). The
rate already includes the active season, visible local pollution, committed
research, and weather. Only rows with mask value 1 are
valid; all other IDs and features are zero padding. Values come only from
that scientist's `visible_resources` wire field, so hidden sites have no row.
If a filtered seat sees more than 32 sites, reset or step raises instead of
discarding sites. The default observation space is unchanged. These fields
cover resource sites only; other entities, inventory, messages, and action
affordances remain in `wire_json`. Values are raw simulator coordinates and
estimates, not normalized policy inputs.

Pass `action_mask=True` to any of the three adapters to add
`observation["action_mask"]["verb"]`, an `int8` verb mask, to each scientist's
observation. The nested dictionary has the same keys as the adapter's `Dict`
action space, with `None` for the other fields, so it can be passed to
`action_space.sample(mask=observation["action_mask"])`. Its indices match
`verb` in the declared action space (8 entries by default, 10 with
`extended_actions=True`, plus 2 with `task_board_actions=True` or
`raw_cache_actions=True`, and plus 1 with
`direct_raw_handoff_actions=True`). A 1 means
that the scientist's filtered view offers at least one parameter choice that
fits the declared action space; Noop is always 1. Gather, Process,
Deposit, Repair, Repel, and Quarantine check offered target IDs and, where
needed, inventory slots. Build checks an affordable offered structure type.
SendMessage checks that at least one unit of bandwidth remains, enough for an
empty Note to the representable broadcast target. A 0 means no offered choice
fits the adapter's space. The mask is a verb-level hint: it does not validate
an arbitrary target, slot, build position, message recipient, or message
length, and the simulator may still reject a submitted action. It is computed
only from that seat's filtered `available_actions` and the declared action
space. In particular, `can_send_message` can still show bandwidth for a
quarantined sender even though the simulator refuses the send. The default
observation space stays unchanged.

With `task_board_actions=True`, the mask also checks the acting scientist's
filtered `team_markers` for an unclaimed task or one claimed by that scientist.
It uses the visible `quarantined_until` list to suppress both verbs while the
scientist is quarantined. It cannot predict a competing claim, task update,
or expiry between observation and dispatch; the simulator may reject those
actions.

```python
with ThawParallelEnv("level0_12x", numeric_resources=True) as env:
    observations, _ = env.reset(seed=9)
    seat = observations["scientist_0"]
    sites = seat["visible_resource_features"][seat["visible_resource_mask"].astype(bool)]
```

Pass `extended_actions=True` to `ThawParallelEnv`, `ThawTeamEnv`, or
`ThawSingleSeatEnv` to append
Build and SendMessage to the verb list, at indices 8 and 9. The default space
and existing verb indices stay unchanged. Every action in the extended space
also includes `structure_type` (0 FieldStation, 1 CommRelay), `message_target`
(0 broadcast, or 1 plus the recipient seat number), and `message_text` (up to
120 printable ASCII characters). Build uses `target_xy` as its position.
SendMessage emits a Note with the current scientist as sender; the simulator
stamps its authoritative tick. The extra fields are ignored for other verbs.
Other message kinds, board note authoring, and recipe selection still use
the direct Python binding.

Pass `task_board_actions=True` to any of the three adapters to append
ClaimTeamTask and ReleaseTeamTask. They occupy indices 8 and 9, or 10 and 11
with `extended_actions=True`; existing indices and default spaces stay the
same. Set `entity_id` to the task note's `owner` from that scientist's
decoded `wire_json` `team_markers` list. The adapter copies the required
`updated_tick` and, for a claim, exact text from that scientist's last
filtered observation.
This also permits claiming UTF-8 notes that the adapter's ASCII message field
cannot represent. An owner absent from that view is replaced with an
out-of-range owner ID, which the simulator rejects. A competing claim or
changed note can likewise cause rejection. These simple adapters still use the
direct binding's `SetTeamMarker` to author a note; this option acts on existing
visible tasks.

Pass `raw_cache_actions=True` to any adapter to append `StoreRaw` and `TakeRaw`
after all other enabled verbs. They occupy indices 8 and 9 by themselves,
10 and 11 with either `extended_actions` or `task_board_actions`, and 12 and
13 with both. `slot` selects the carried raw inventory slot for StoreRaw or
the occupied cache slot for TakeRaw; the other action fields are ignored.
The option expands the action space and, when `action_mask=True`, its verb
mask; an episode must also enable `[outpost] raw_cache_slots` for transfers
to succeed. With
`action_mask=True`, the two new hints use only the acting scientist's filtered
`can_store_raw` and `can_take_raw` lists. The public cache contents remain in
that seat's `wire_json`. The default verb list and indices stay unchanged.
If `[outpost] raw_cache_unit_capacity` is set, a StoreRaw candidate appears
only while an empty cache slot and unit space remain. A successful store can
move part of a raw stack, leaving the rest in the acting seat's inventory.
The optional unit limit is in registration `episode.outpost`.

Pass `direct_raw_handoff_actions=True` to append `GiveRaw` after the other
enabled verbs. It is index 8 with no other options, or index 14 when all
other optional verbs are enabled. Set `entity_id` to a nearby teammate's ID
and `slot` to the carried raw inventory slot from this scientist's
`available_actions.can_give_raw` offer. The adapter sends those fields to the
simulator, which validates the pair. With
`action_mask=True`, the appended verb is 1 when this scientist has at least
one representable offered pair. As with the other standard verbs, a sampled
or supplied pair outside that offer can be rejected by the simulator. The
mask does not reveal whether the receiver has an empty inventory slot; a full
receiver produces an authoritative
`failed_precondition` outcome. The episode must enable
`[params] direct_raw_handoff = true` for offers to appear. Default spaces and
existing indices stay unchanged.

Rewards are zero on intermediate ticks. The authoritative terminal outcome
maps to the same reward for every seat: win = 1.0, partial = 0.5, loss = 0.0,
timeout = 0.0. These are shared team outcomes, not an estimate of individual
contribution. Win, partial and loss set every seat's `termination` flag;
simulator timeout sets every seat's `truncation` flag. All agents leave the
active list together. Terminal `infos[agent]["team_result"]` contains the
same authoritative score for each seat. No postgame score is exposed earlier.

## Gymnasium centralized team adapter, version 1

`ThawTeamEnv` implements the current Gymnasium `Env` reset and five-value step
contract as checked against the official environment checker. One Gymnasium
agent controls the full team: the action and observation spaces are stable
`Dict` objects keyed by `scientist_0`, `scientist_1`, and so on. Every step
requires one action for every seat and advances one exact simulator tick, or
`ticks_per_step` ticks when given. Each
observation retains only that seat's filtered `wire_json` and typed fields;
the adapter does not combine them with spectator truth. Use PettingZoo above
for separate policies per scientist.

```python
from openreward.gymnasium_team import ThawTeamEnv

with ThawTeamEnv("level0_12x") as env:
    observations, info = env.reset(seed=9)
    while True:
        actions = {seat: env.action_space[seat].sample()
                   for seat in env.possible_agents}
        observations, reward, terminated, truncated, info = env.step(actions)
        if terminated or truncated:
            print(reward, info["team_result"])
            break
```

The team reward is the Parallel adapter's single authoritative outcome
mapping, not the sum of seat rewards. Simulator timeout is truncation;
win, partial and loss are termination. `info` carries the aligned tick and,
only at the end, the authoritative team result. The same action limits apply.
This adapter supports manual exact-tick stepping only, with no rendering or
asynchronous clock mode. It accepts the same `extended_actions=True` option.

## Gymnasium single-scientist adapter, version 1

`ThawSingleSeatEnv` exposes the action and filtered observation of one chosen
scientist. Other scientists act through an explicit `partner_policy` callback;
the default sends Noop to each of them on every step. A callback receives only
its own seat name and previous filtered observation, and returns an action in
that seat's declared space. All actions are sent before advancing one exact
simulator tick, or `ticks_per_step` ticks when given. The adapter uses the same shared terminal reward and
termination or truncation flags as the team adapter.

```python
from openreward.gymnasium_single import ThawSingleSeatEnv

with ThawSingleSeatEnv("level0_12x", seat="scientist_0") as env:
    observation, info = env.reset(seed=9)
    while True:
        observation, reward, terminated, truncated, info = env.step(
            env.action_space.sample()
        )
        if terminated or truncated:
            print(reward, info["team_result"])
            break
```

The controlled policy sees no partner observation or spectator state in its
observation or info. The adapter supports manual exact-tick stepping only.
In extended mode its default Noop partner fills the extra action fields;
custom partner policies must return actions in the declared extended space.

## Numeric single-scientist observation

`ThawNumericSeatEnv` wraps the default single-scientist adapter and replaces
its `wire_json` observation with a fixed-shape, numeric Gymnasium `Dict`.
The action space remains the default eight-verb parameterized `Dict`, and
reward, partner policy, reset, and termination behavior remain the same.
This is an observation surface for numeric policies; the parameterized action
space can still need a custom policy head or action mapper in common RL
libraries.

```python
from openreward.gymnasium_numeric_single import ThawNumericSeatEnv

with ThawNumericSeatEnv("level0_12x", seat="scientist_0") as env:
    observation, info = env.reset(seed=9)
    sites = observation["visible_resource_features"][
        observation["visible_resource_mask"].astype(bool)
    ]
```

The numeric keys are `tick` (`int64[1]`), `self_present` (`int8[1]`),
`self_features` (`float32[7]`), `base_features` (`float32[10]`), and the
existing `visible_resource_ids` (`uint64[32]`),
`visible_resource_features` (`float32[32, 9]`), and
`visible_resource_mask` (`int8[32]`). `SELF_FEATURES` orders x, y, velocity
x/y, energy, max energy, and exhaustion flag. An absent own state has
`self_present` zero and zero-padded features. `BASE_FEATURES` orders outpost
integrity, then buffer, buffer maximum, and health for thermal, power, and
biofilter. The resource feature columns, ID ordering, and mask follow
`RESOURCE_FEATURES` above. Values are raw simulator units, not normalized.
Every value comes from the controlled scientist's filtered seat observation;
hidden resource sites get no row. More than 32 visible sites raises during
reset or step instead of silently truncating. The numeric view omits inventory,
routes, messages, fauna, action availability, and other wire fields; use
`ThawSingleSeatEnv` when a policy needs them.

Pass `own_role_features=True` to the numeric single-seat, numeric Parallel,
discrete single-seat, discrete Parallel, or any catalog adapter to append
`own_role_features` (`float32[4]`) and `own_role_mask` (`int8[4]`). The columns
are this seat's current movement speed in units per tick, its inventory
slot count, its configured sight range before a power modifier, and its Gather
duration in ticks after its own speed modifier. The speed
uses the seat's own exhaustion flag to apply the simulator's half-speed rule.
The mask is one for a value supplied by this seat's filtered observation; absent
values are zero with mask zero. The speed and sight columns appear only when
their per-scientist episode settings are active. Gather duration appears only
when per-scientist Gather speed is configured. Inventory slot count comes
from this scientist's own inventory array. These fields never read a
teammate's registration or private state. The option also works for catalog
team, AEC, and Gymnasium vector views; their default spaces stay unchanged.
Values that cannot be represented as finite `float32` raise an error.

## Discrete single-scientist actions

`ThawDiscreteSeatEnv` is a separate Gymnasium option for policies that need a
`Discrete` action space. It wraps `ThawNumericSeatEnv` and keeps its own-state,
outpost, and visible-resource numeric fields. The default parameterized action
spaces of `ThawSingleSeatEnv` and `ThawNumericSeatEnv` do not change. The
one-tick clock, partner policy, team reward, and terminal flags are inherited.

```python
from openreward.gymnasium_discrete_single import ThawDiscreteSeatEnv

with ThawDiscreteSeatEnv("fog_r60_1x") as env:
    observation, info = env.reset(seed=7)
    action = 3 if observation["action_mask"][3] else 0
    observation, reward, terminated, truncated, info = env.step(action)
```

The action space is `Discrete(22)` with fixed slot meanings:

| Slot | Action |
| --- | --- |
| 0 | Noop |
| 1-16 | Move to one of 16 public map zones, ordered by zone ID |
| 17-19 | Gather the nearest currently offered GeothermalOre, CryoCrystal, or XenofloraSample node |
| 20 | Process the lowest offered station ID and inventory slot |
| 21 | Deposit to the lowest offered target ID and inventory slot |

`action_mask` is `int8[22]`. Zone Move slots are marked only when the acting
scientist's filtered view says it can move and shows a traversable route from
its current zone to that zone. The three Gather slots use only that seat's
`can_gather` offers; Process and Deposit use only its `can_process` and
`can_deposit` offers. Unrepresentable entity IDs and inventory slots are
masked. Ties break by distance then node ID for Gather, and by target ID then
slot for Process and Deposit. A selected in-range masked slot sends Noop and
sets `info["masked_action"]` to the selected slot. An out-of-range value raises.
The mask is based on the previous exact-tick view; a contested offer or route
change can still make the simulator reject a submitted action.

The observation adds `zone_ids` (`uint32[16]`), `zone_xy` (`float32[16, 2]`),
`zone_mask` (`int8[16]`), `zone_links` (`int8[16, 16]`), and
`outpost_zone_mask` (`int8[16]`). These are padded copies of the public map
from the simulator's registration reply. `current_zone_index` and
`route_destination_index` (`int32[1]`, or -1 when absent) and
`visible_open_neighbor_mask` (`int8[16]`) come from that scientist's filtered
view. A map with more than 16 zones fails at reset instead of losing zones.
In a fogged episode, a policy can explore through one currently visible open
route at a time; it must repeat a Move slot while crossing a route. This view
still omits numeric inventory details, so Process and Deposit offer only one
deterministic choice each and do not tell a policy which carried item they
will use. Use the parameterized adapter for explicit target and slot control.

## Numeric scientist action catalog

`ThawCatalogSeatEnv` is an opt-in Gymnasium environment for a policy that
needs distinct work choices. It keeps the filtered numeric and public-map
fields above, and adds a fixed 96-row candidate table. Each row has a
`candidate_mask` bit, `candidate_kinds`, `candidate_target_ids`,
`candidate_slots`, `candidate_recipe_codes`, and eight
`candidate_features`: target x/y, distance, item type, item quantity, item
quality, recipe yield factor, and subsystem health. Item type codes are zero
for no item, then one-based in the order GeothermalOre, CryoCrystal,
XenofloraSample, HeatCell, FuelRod, FilterCompound, BuildingMaterial.
`inventory_items` is a 16-slot, two-column numeric array for this scientist's
carried item type and quantity, indexed by inventory slot. An empty slot is
`[0, 0]`; an inventory slot beyond 15 fails explicitly.

For a `complete_research` or `complete_any_research` scenario, fixed-size
numeric fields describe the public objective. The 16 positions follow registration
`episode.tech_tree.nodes` order: `research_node_mask` marks present nodes,
`research_goal` marks nodes all required for completion, `research_goal_any`
marks nodes where any one completes its criterion, and `research_unlocked`
marks current team commitments. `research_choice_group` gives mutually
exclusive nodes the same nonzero group number. `research_drain_system` uses
1 for thermal, 2 for power and 3 for biofilter, while
`research_drain_multiplier` gives that node's factor; other effects use zero.
`research_xenoflora_regrowth_multiplier` gives an unlocked benefit's factor for
xenoflora recovery; other effects use zero. It is applied after current season
and local pollution factors, and the resulting rate is reported on visible
xenoflora nodes.
`research_yield_recipe_codes` and `research_recipe_yield_multiplier` identify
the named processing recipe and its unlocked output multiplier for each node;
other effects use zero. Process recipe choices report the effective
`yield_factor`, including any committed research benefit, so a policy can
compare processing options directly.
`research_prerequisites[i, j]` is 1 when node `i` requires
node `j`. `research_trigger_codes` uses 1 for start, 2 for a HeatCell station
deposit, 3 for a FuelRod deposit, and 4 for a FilterCompound deposit; 0 means
padding. These arrays are zero when there is no research objective. The
adapter rejects objectives with more than 16 nodes or more than one any-choice
criterion. The generated train
and held-out research profiles fit this limit. Both team seats see the same
public goal and commitment progress, including after snapshot restore.

```python
from openreward.gymnasium_catalog_single import ThawCatalogSeatEnv

with ThawCatalogSeatEnv("level0_1x") as env:
    observation, info = env.reset(seed=7)
    choices = observation["candidate_mask"].nonzero()[0]
    observation, reward, terminated, truncated, info = env.step(int(choices[0]))
```

To compare choices from the same tick, call `save_snapshot()` while the episode
is live, then `restore_snapshot(saved)` as often as needed. Restore returns
`(observation, {"tick": saved.tick})`, the same shape as `reset`. It rebuilds
the numeric view and row-to-wire command table from the saved filtered seat
view, so a row chosen after restore refers to the saved tick's offer. A saved
live state can also be restored after a terminal step; this reopens the episode.
Snapshots belong to the running simulator episode and require `reset` first.

Row 0 is Noop, row 1 continues the current action without redispatch, and
rows 2-17 correspond to public zones ordered by zone ID. The remaining rows
list every currently offered Gather node, Process station/inventory pair and
alternate recipe, Deposit target/inventory pair, StoreRaw inventory slot,
TakeRaw cache slot, Maintenance subsystem, shared task-board Claim and
Release choice, Repair structure, Repel zone, Quarantine scientist, and Build
structure type, followed by SetTeamMarker templates, optional PublishRoute
choices, and direct raw handoff choices when `params.direct_raw_handoff` is
enabled. Each GiveRaw row names a visible nearby teammate in
`candidate_target_ids`, the giver's raw inventory
slot in `candidate_slots`, and that stack's type, quantity, and quality in
`candidate_features`.
They are ordered by action kind, then target ID, slot, and recipe; Build rows
are ordered by structure type and posting templates by code. Kind codes
follow that order from Noop=0 through PublishRoute=16 and GiveRaw=17.
`candidate_recipe_codes` is 0 for the default conversion, 1 and 3 through 5
for the existing named recipes, 2 for BuildingMaterial conversion from an
offered raw inventory slot, and 6 for a recipe ID supplied by the content
registry. For a registry recipe row, `candidate_features`' item type is its
output item type and its yield field is the offered yield. The input remains
available through `candidate_slots` and `inventory_items`. This lets the
fixed-size numeric catalog distinguish the supported output goods and yield
while the selected row still sends the exact recipe ID from the offer.
Built-in recipe rows keep their existing feature values. Masked rows send Noop and report
`info["masked_action"]`; out-of-range indices raise.
The simulator still validates a selected offer when it receives the command,
so a changed or contested offer may fail there.

`candidate_process_open_slots` is a separate `int32` value for each row.
Every Process choice for a station carries that scientist's current filtered
`can_process.open_slots` count; other rows carry zero. A full station has no
offered Process row. Existing feature positions, action indices, and masks
are unchanged.

The dynamic rows come only from the acting scientist's exact-tick filtered
observation. The map fields come from public registration. A row count over
96, a map over 16 zones, or a registry recipe with an output outside the three
registered processed goods fails explicitly.
Pass `message_actions=True` to `ThawCatalogSeatEnv`,
`ThawCatalogTeamEnv`, `ThawCatalogParallelEnv`, or
`make_catalog_aec_env` to append directed and broadcast SendMessage rows. The
default catalog and observation spaces stay unchanged. For each teammate listed in
that scientist's `can_send_message.agents_in_comm_range`, rows offer the fixed
Note texts "Need help", "Returning to outpost", and "Ready for handoff" when
`bandwidth_remaining` covers their one- or two-unit cost. Kind code 18 means
SendMessage, `candidate_target_ids` is the recipient scientist ID, and the
new `candidate_message_template_codes` field is 1, 2, or 3 in the text order
above. Three broadcast rows follow the directed rows when at least one other
scientist is in range. For these rows, `candidate_message_broadcast` is 1 and
`candidate_target_ids` is 0; directed rows have a broadcast bit of 0. One
broadcast spends one message's bandwidth and reaches every other scientist in
range when the simulator delivers it. `message_bandwidth_remaining` is a
one-element `uint32` array. A recipient outside the reported communication
range or a note beyond the
remaining bandwidth, or a quarantined sender, gets no row. The simulator
still applies its configured delivery delay, loss, and corruption; these
rows do not guarantee arrival.
With `message_actions=True`, a 32-row numeric inbox also projects matching
Note deliveries from that scientist's filtered `messages` field. The
`message_inbox_mask` marks occupied rows;
`message_inbox_senders`, `message_inbox_template_codes`,
`message_inbox_delivery_ticks`, and `message_inbox_age_ticks` give the sender,
the same 1 to 3 template code, the current delivery tick, and ticks since the
message was sent. Rows follow the wire's delivery order and are zero-padded.
Only deliveries in the current observation appear; there is no inbox history.
Other message kinds and Note text outside these templates have no numeric row.
More than 32 matching deliveries at one tick raises instead of dropping rows.
The default space has no inbox fields. Use `ThawMultiSeat` or the structured
wire adapter for arbitrary messages.
PublishRoute rows require the route ID in both that seat's `visible_routes`
and `can_publish_route`; an inconsistent offer fails explicitly.
The optional shared-route board appears in eight fixed 32-row numeric arrays:
`shared_route_mask`, `shared_route_ids`, `shared_route_zone_ids`,
`shared_route_owners`, `shared_route_traversable`,
`shared_route_terrain_codes`, `shared_route_thaw_levels`, and
`shared_route_timing`. Timing columns are the publication tick, age, and ticks
remaining. Terrain codes are 1=frozen, 2=thawing, 3=thawed, 4=flooded, and
5=overgrown; code 0 marks an empty row. Rows are ordered by route ID and
report what the author saw when publishing. They can remain visible to a
teammate who cannot see that route and do not update when the route changes.
The board comes from each scientist's filtered observation; a board over 32
rows fails explicitly. The same catalog projector serves the single-seat
Gymnasium, team Gymnasium, and PettingZoo adapters.
Other scientists send Noop each tick. This interface does not expose a
separate Research action: opt-in research choices commit through deposits,
and unlocked processing recipes then appear in the filtered Process offers.
Other wire actions remain on the direct binding. The existing 22-slot
discrete environment and parameterized Gymnasium environment keep their
previous action spaces.

For standard Gymnasium vector training, `ThawCatalogVectorEnv` stacks
independent `ThawCatalogSeatEnv` instances. It is a `SyncVectorEnv`: Gymnasium
coordinates steps serially, while each slot owns a separate simulator process.
Its `MultiDiscrete` action has one catalog row per slot, and observations use
`observations[field][slot]`, including a separate `candidate_mask` for each
scientist. Each slot sees only its own scientist's filtered view. `infos` uses
Gymnasium's batched fields and `_field` presence masks.

```python
from openreward.gymnasium_catalog_vector import ThawCatalogVectorEnv

with ThawCatalogVectorEnv(2, "level0_1x") as env:
    observations, infos = env.reset(seed=7)  # Slot seeds are 7 and 8.
    actions = observations["candidate_mask"].argmax(axis=1)
    observations, rewards, terminated, truncated, infos = env.step(actions)
```

Gymnasium's `NEXT_STEP` mode returns each slot's masked terminal view and
terminal result on the ending step. On the next `step`, it resets that slot
with a new deterministic seed, ignores its submitted action, and lets other
slots advance. An explicit `reset(seed=...)` repeats the same seed sequence.
To restart selected slots immediately, pass a Boolean NumPy array in
`reset(options={"reset_mask": mask})`; other slots retain their observations
and ticks. The `configs` argument can also be a list of one episode path per
slot.

When the opt-in shared task board is enabled, each currently visible,
unclaimed note adds one ClaimTeamTask row. A note claimed by this scientist
adds one ReleaseTeamTask row instead. Quarantined scientists receive neither.
`candidate_target_ids` identifies the note owner, and the row's target
coordinates identify its public zone. The action uses the exact update tick
and, for a claim, the note text from this scientist's filtered view. The
`candidate_task_updated_ticks` row gives the exact `uint64` note version.
`candidate_task_text_bytes` contains up to 64 UTF-8 bytes for the row, padded
with zeros; `candidate_task_text_lengths` gives the meaningful byte count.
Other rows have zero values in these fields. A policy can decode the bounded
bytes to read the task wording without a text observation field. These rows
count toward the same 96-row limit.

When this scientist's filtered `can_set_team_marker` offer is present, the
catalog adds three SetTeamMarker rows: template code 1 is "Gather raw material",
2 is "Deliver heat cells", and 3 is "Restore power". Each row carries its
exact UTF-8 wording in `candidate_task_text_bytes` and its one-based code in
`candidate_task_template_codes`; other rows use code 0. Templates longer than
the offered byte limit are masked out. A quarantined scientist gets no posting
rows, even if an inconsistent offer appears. Posting places or updates that
scientist's one note at its current zone without interrupting ongoing work.
Posting rows identify their author in `candidate_target_ids` and have an
update tick of 0 until the simulator publishes the note.
These fixed requests are a small numeric action set; arbitrary text still
requires the direct binding.

Repair, Repel, and Quarantine rows appear only when this scientist's filtered
`available_actions` offers them. Repair uses the offered structure ID and
position; its health fraction is the last `candidate_features` value.
`candidate_structure_types` is 1 for FieldStation and 2 for CommRelay, or 0
on other rows. Repel uses the offered leviathan zone ID and its public zone
center. `candidate_repel_state` gives current points, required points, and
remaining window ticks, with -1 for no active window. Quarantine uses each
offered scientist ID and the outpost filing location;
`candidate_quarantine_timing` gives filing and duration ticks. The commands
are exactly `Repair(target)`, `Repel(zone)`, and `Quarantine(target)`. A
contested or expired offer can still fail when the simulator executes it.

Build adds one row per affordable structure type in this scientist's filtered
`can_build.buildable` list. `candidate_structure_types` distinguishes
FieldStation from CommRelay; the row's item type is BuildingMaterial and its
item quantity is the offered material cost. The wire command places the
structure at this scientist's current reported position. Other sites remain
available through the direct binding. A build can still fail on a route,
flooded terrain, or spacing even when its material offer is present; the
simulator checks those spatial rules when it executes the action.

`ThawCatalogParallelEnv` exposes the same 96-row catalog to each scientist in
one PettingZoo Parallel team episode. The shared projector uses the public
zone map and each scientist's own exact-tick filtered wire. Candidate rows
can differ between scientists as fog, inventory, cache access, processing
recipes, and maintenance offers change. Each `inventory_items` array also
shows only that scientist's carried stacks.

```python
from openreward.pettingzoo_catalog_parallel import ThawCatalogParallelEnv

with ThawCatalogParallelEnv("level0_12x") as env:
    observations, infos = env.reset(seed=7)
    while env.agents:
        actions = {agent: 0 for agent in env.agents}
        observations, rewards, terminations, truncations, infos = env.step(actions)
```

The Parallel catalog also exposes `save_snapshot()` and
`restore_snapshot(saved)`. Restore returns `(observations, infos)` like
`reset`, recreates each scientist's own filtered numeric catalog and command
table, and restores `env.agents` even after a terminal step. This lets a team
policy compare different joint actions and replay a null continuation from
the same saved tick. Save is available only before the episode ends.

Every live scientist submits one row index before the simulator advances one
tick. Row 0 sends Noop for that scientist. Row 1 leaves its current action in
place without redispatch; teammates may independently choose Noop or another
row. A masked row sends Noop and marks only that scientist's info with
`masked_action`. Rewards and terminal flags are the same shared team result
as in the standard Parallel adapter. The original 22-slot discrete Parallel
adapter remains available for policies that need the smaller action space.
As with the standard Parallel adapter, generic PettingZoo `options` dictionaries
are accepted but ignored; `clock_mode` and `tick_rate` overrides raise.

For turn-by-turn PettingZoo consumers, `make_catalog_aec_env` wraps this same
catalog in the official AEC API. Scientist actions are collected in seat order;
the simulator advances one tick only after the last live scientist acts. Each
scientist still sees only its own filtered numeric observation and action mask.

```python
from openreward.pettingzoo_catalog_aec import make_catalog_aec_env

env = make_catalog_aec_env("level0_12x")
try:
    env.reset(seed=7)
    for agent in env.agent_iter():
        observation, reward, terminated, truncated, info = env.last()
        env.step(None if terminated or truncated else 0)
finally:
    env.close()
```

`ThawCatalogTeamEnv` gives a centralized Gymnasium policy one fixed
`MultiDiscrete([96] * scientist_count)` action. The indices follow the
scientist order in `env.possible_agents`. Its observation is a `Dict` keyed by
scientist, with each scientist's filtered numeric catalog and mask unchanged
from the Parallel adapter. The team controller can see all seat views; each
individual seat's view still contains only that seat's information.

```python
from openreward.gymnasium_catalog_team import ThawCatalogTeamEnv

with ThawCatalogTeamEnv("level0_12x") as env:
    observations, info = env.reset(seed=7)
    actions = [0] * len(env.possible_agents)
    observations, reward, terminated, truncated, info = env.step(actions)
```

`save_snapshot()` stores a live team tick. `restore_snapshot(saved)` returns
`(observations, info)` like `reset`, rebuilding each filtered numeric catalog
and its joint row choices. The saved state can be restored repeatedly, even
after a terminal step, to compare different joint actions from that tick.

Each complete action advances exactly one simulator tick. Row 1 continues
the current action for its scientist. A masked row sends Noop, with that
scientist's index in `info["masked_actions"]`. The scalar reward and terminal
flags represent the same shared team outcome as the Parallel adapter. The
action and observation spaces stay fixed after the episode ends; reset starts
a new episode. This interface exposes catalog actions only; other wire
commands remain available through the direct Python binding.

`ThawCatalogTeamVectorEnv` batches independent complete teams for standard
Gymnasium vector training. Each action has shape `(slots, scientists)`, one
catalog row per scientist in each team; Gymnasium exposes the batched action
space as an integer `Box(0, 95, shape=(slots, scientists))`. Observations are
keyed by scientist, then numeric field, then slot. All slot configurations
must have the same scientist count.

```python
from openreward.gymnasium_catalog_team_vector import ThawCatalogTeamVectorEnv

with ThawCatalogTeamVectorEnv(2, "level0_12x") as env:
    observations, infos = env.reset(seed=7)
    actions = env.action_space.sample()  # Shape (2, 2).
    observations, rewards, terminated, truncated, infos = env.step(actions)
```

Each slot owns a separate simulator. Gymnasium returns a finished team's
masked terminal catalogs and result on the ending step, then resets only that
slot on the next step and ignores its submitted action. A partial
`reset(options={"reset_mask": mask})` leaves unselected slots at their current
ticks. An explicit reset seed gives sequential slot seeds; automatic resets
draw new deterministic seeds from each slot's Gymnasium random generator.

### Research and supply task

`ResearchSupplyTaskEnv` wraps the catalog team on the public research-and-fuel
episode:

```python
from tools.research_supply_task_env import ResearchSupplyTaskEnv

with ResearchSupplyTaskEnv() as env:
    views, info = env.reset(seed=0)
    views, reward, terminated, truncated, info = env.step([0, 0])
    print(reward, info["first_missing_step"])
```

The task uses the catalog team's existing action and observation spaces.
One reward point is given for each of six ordered, simulator-confirmed work
stages. Success terminates when the final FuelRod is deposited; reaching the
deadline without it truncates the task even if the base simulator reports a
survival win. An early simulator loss terminates the task. `info` reports
milestones and completion tick from scientist zero's filtered wire view,
without the simulator's team score. The catalog team also exposes read-only
copies of its latest filtered seat wires through
`filtered_seat_views` for task scorers; these are not spectator state.

For separate PettingZoo Parallel policies, `ResearchSupplyParallelEnv` runs
the same episode and six-stage task. Each scientist gets its own numeric
filtered catalog, with one shared stage reward and terminal flag:

```python
from tools.research_supply_parallel_env import ResearchSupplyParallelEnv

with ResearchSupplyParallelEnv() as env:
    views, infos = env.reset(seed=0)
    while env.agents:
        actions = {agent: 0 for agent in env.agents}
        views, rewards, ends, timeouts, infos = env.step(actions)
```

Each scientist's info reports task progress. Completing the fuel deposit
terminates both scientists; an early simulator loss also terminates them, and
an incomplete 20-tick deadline truncates them. The task scorer uses only
scientist zero's filtered wire view and does not expose spectator state or the
generic adapter's team result.

## Numeric PettingZoo Parallel observation

`ThawNumericParallelEnv` gives each scientist the same fixed numeric schema
listed above, using only that scientist's filtered observation. It wraps the
manual-clock `ThawParallelEnv` with `numeric_resources=True`; every active
scientist still supplies one action per step, and each step advances one tick
or `ticks_per_step` ticks.
Action spaces, shared team rewards, and termination or truncation flags are
unchanged. The default is still the eight-verb action space. The existing
`extended_actions`, `task_board_actions`, `raw_cache_actions`, and
`direct_raw_handoff_actions` options are
passed through when requested.

```python
from openreward.pettingzoo_numeric_parallel import ThawNumericParallelEnv

with ThawNumericParallelEnv("level0_12x") as env:
    observations, infos = env.reset(seed=9)
    actions = {seat: env.action_space(seat).sample() for seat in env.agents}
    observations, rewards, terminations, truncations, infos = env.step(actions)
```

The returned observations contain no `wire_json` or other text field. They
carry up to 32 visible resource rows per seat and raise if a seat exceeds that
capacity. The numeric view leaves out messages, inventory, routes, task-board
details, and action availability. The standard Parallel adapter retains the
`action_mask=True` sampling hint; that hint is a structured sampling mask, so
it is not part of this fixed numeric observation schema. The parameterized
action `Dict` may still require a custom policy head or action mapper in common
RL libraries.

## Discrete PettingZoo Parallel actions

`ThawDiscreteParallelEnv` gives each scientist the same numeric observation
fields and `Discrete(22)` action slots as `ThawDiscreteSeatEnv`. Each seat's
`action_mask`, visible routes, resource rows, and offered work come from that
seat's own filtered observation at the current tick. The public zone layout
provides the same fixed zone ordering for all seats. The default Parallel and
numeric Parallel adapters keep their parameterized action spaces.

```python
from openreward.pettingzoo_discrete_parallel import ThawDiscreteParallelEnv

with ThawDiscreteParallelEnv("fog_r60_1x") as env:
    observations, infos = env.reset(seed=9)
    actions = {seat: 0 for seat in env.agents}
    observations, rewards, terminations, truncations, infos = env.step(actions)
```

Every live scientist supplies one slot per step, which advances one simulator
tick and preserves the Parallel adapter's team rewards and terminal flags.
The 22 slots, numeric fields, deterministic offer choices, and 16-zone hard
capacity are described in the single-scientist section above. A masked slot
sends Noop and sets `info["masked_action"]` only for the scientist that chose
it. A mask describes the previous exact-tick view; another scientist can
consume an offer before the simulator applies a selected action. Process and
Deposit still expose only one deterministic inventory choice each, without
numeric inventory details. Use the parameterized Parallel adapter when a
policy needs explicit target and slot control.

## Local MCP adapter

Install `requirements-dev.txt` and `mcp==2.2.0`, build `thaw-sim`, and run the
server from the repository root:

```sh
.venv/bin/python -m openreward.mcp_server
```

Connect a local MCP client over stdio. One server process owns one team episode.
`reset_episode(config, seed)` starts a named episode and returns tick 1 and the
seat IDs. `observe_seat(seat)` returns only that scientist's filtered wire
observation at the current tick. `step_episode(commands)` requires one wire
action for every seat, keyed by string seat ID, and advances exactly one tick.
For example, `{"0": "Noop", "1": "Noop"}` is a complete two-seat batch.
For tool clients that do not construct wire actions, call
`list_offered_actions(seat)` for each seat. It returns concrete choices from
that seat's filtered observation and the public static map, each with an
`index`, `kind`, `action`, and `choice_id`. Select one `choice_id` per seat with
`step_offered_actions(choices)`, where `choices` uses string seat IDs. Copy the
IDs from the current lists; they are bound to that seat and paused state. The
server rejects missing seats, another seat's choice, and choices from before a
step, reset, or restore without advancing the sim.
`Continue` retains the seat's current action; `Noop` cancels it. The returned
commands are choices the current view offers, not a guarantee that another
scientist will not take a resource first. Raw `step_episode` remains available
for actions outside the bounded catalog.
The status contains the authoritative team result only when the episode ends.
`save_episode()` returns an opaque handle and its tick. Up to eight saved states
can be held per episode. `restore_episode(handle)` returns the restored tick
status and permits a new action branch, including after a terminal step. Before
either step tool accepts an action after restore, call `observe_seat` for every
active seat to read its exact-tick filtered view. An attempted step while any
restored seat view is unread leaves the paused tick unchanged. Offers from the
discarded branch expire on restore; list new choices after reading the views.
The handle never contains simulator state or observations. Reset and close
discard all handles.
`close_episode()` stops the sim; reset can start another. The server also stops
its sim when the stdio session exits. There is no spectator or global-state
tool, rendering, or paid model call. This adapter supports manual clock mode
only; other clock modes and MCP transports are outside this slice.

## Agent-facing text offers

`openreward.observation.format_observation` now prints each offered Deposit
target ID and slot, Repair structure ID, and affordable Build type, material
cost, and current-seat position for the wire command. Build text also states
the public build range and site constraints; the shown position is a candidate
that the simulator still validates. These lines use only the
acting scientist's filtered `available_actions` and position. The text
observation instrument version is `reboot-3`; the local Inspect task below
uses JSON by default and can opt into this text rendering.

## Local Inspect task

Install `inspect-ai==0.3.271` alongside the repository's Python development
dependencies, then build `thaw-sim`. `openreward.inspect_team@thaw_team` is an
[Inspect task](https://inspect.aisi.org.uk/tasks.html) for one local team
episode. Its solver sends each exact-tick set of filtered seat observations to
the selected model and requires one JSON wire action for every seat before the
simulator advances a tick. The [custom scorer](https://inspect.aisi.org.uk/custom-scorers.html)
uses the simulator's terminal team result and exposes it in the Inspect score
metadata. A missing terminal result or an incomplete action batch is an error.
No spectator truth enters the prompt. The task uses manual clock mode only.
Pass `observation_mode="text"` to `thaw_team` to give the central controller
one labeled `format_observation` block per scientist. Each block uses only
that scientist's exact-tick filtered wire observation and the public episode
info; the action reply stays a complete JSON wire-action object and scoring
is unchanged. The default `observation_mode="json"` keeps the original
prompt. The text mode is covered by a free fake-model episode in which one
scientist moves into fogged resources and only its own block gains Gather
offers.

For a free local check with no model calls, run:

```sh
.venv/bin/python -m pytest -q openreward/test_inspect_team.py
```

The test creates a temporary four-tick episode and plays it with both a
scripted Noop solver and Inspect's fake model. Regular Inspect runs use
model-generated action batches;
configure model use and spending separately before invoking them. This adapter
does not make a benchmark admission or leaderboard claim.

## Local verifiers v1 taskset

`thaw_verifiers` exports a [verifiers v1 taskset and custom environment](https://github.com/PrimeIntellect-ai/verifiers/blob/v0.3.1/docs/v1/tasksets.md),
checked against verifiers 0.3.1. One agent receives the separate filtered
scientist observations at each exact tick and replies with a JSON object
containing one wire action for every seat. The local simulator advances one
tick per complete batch. The trace's `team_outcome` reward maps the
authoritative terminal outcome to win 1.0, partial 0.5, loss 0.0, or timeout
0.0, and `trace.info["thaw"]` contains the terminal result and tick. Missing
views, incomplete batches, unsupported terminal outcomes, and a step limit
reached before termination fail the rollout.

Build `thaw-sim` and install `requirements-verifiers.txt` in its own virtual
environment. This dependency uses `mcp<2`, while the existing local MCP test
uses `mcp==2.2.0`. The free check uses a scripted agent with no model calls:

```sh
python3 -m venv .venv-verifiers
.venv-verifiers/bin/python -m pip install -r requirements-verifiers.txt
.venv-verifiers/bin/python -m pytest -q openreward/test_verifiers_team.py
```

From the repository root, this checks v1 discovery and configuration without
playing an episode:

```sh
PYTHONPATH=. .venv-verifiers/bin/eval thaw_verifiers --dry-run --no-push
```

A model-backed `eval` run is separate work requiring an explicitly
selected model and budget. The taskset currently contains one configurable
episode and seed under `--env.taskset.episode` and `--env.taskset.seed`.
It supports one centralized model, manual lockstep, text observations, and
the existing wire actions. It is a local adapter, not a certified new
benchmark or a paid model result.

## Headless batches

`ThawBatch` runs independent paused simulator instances concurrently, one
process and bridge per slot, with no viewer or model calls. The batch keeps
results in slot order. It checks every slot's commands before dispatch. The
original `step()` advances all slots by one step, one tick or
`ThawBatch(n, ticks_per_step=k)` ticks, and raises if any slot has
terminated. For training loops with different episode lengths, `step_active()`
advances each slot in `active_slots` by one step while retaining each terminal
slot's exact last `Transition`, including its filtered seat observations and
authoritative result. Supply one command block per slot; a terminal slot must
receive `None` or `{}`. A nonempty terminal command fails before any active
slot advances. When all slots are terminal, `step_active()` returns the held
transitions without advancing a process.

`reset_slot(slot, config, seed)` restarts just that slot at tick 1, so the
other slots continue at their own ticks. It may also deliberately replace an
active episode. A failed slot reset closes the batch. Each slot has its own
explicit unsigned 64-bit seed. The return value is a tuple of direct-binding
`Transition` objects, with no new observation schema or reward shaping.

```python
from openreward.headless_batch import ThawBatch

with ThawBatch(2) as batch:
    turns = batch.reset("level0_1x", [7, 11])
    for _ in range(100):
        turns = batch.step_active(tuple(
            {} if slot in batch.active_slots else None
            for slot in range(batch.instances)
        ))
    batch.reset_slot(0, "level0_1x", 13)
    turns = batch.step_active(({}, {}))
```

Use `tools/bench_headless.py --config level0_1x --seeds 7,11 --steps 100`
for a free local report; add `--ticks-per-step k` to measure `k` ticks per
step. It records the source and effective config hashes,
sim binary hash, host, startup time, aggregate tick rate and sampled process
tree RSS. This is a development measurement on its stated hardware, not a
cross-machine speed claim or a certified difficulty result. The batch uses
threads to coordinate independent local processes, not an in-process vector
simulator. It does not automatically reset completed slots or distribute work
across machines.

## Discrete scientist training batches

`ThawDiscreteSeatBatch` runs several independent `ThawDiscreteSeatEnv`
instances concurrently, using the same one-process-per-slot model as
`ThawBatch`. Each slot has the same fixed numeric observation keys and
22 discrete action slots described above. A slot's action mask comes only
from its own scientist's filtered observation. The batch accepts one config
name for every slot or a list of config names for different episode lengths.

```python
from openreward.discrete_seat_batch import ThawDiscreteSeatBatch

with ThawDiscreteSeatBatch(2, "fog_r60_1x") as batch:
    observations, infos = batch.reset([7, 11])
    while batch.active_slots:
        actions = [0 if slot in batch.active_slots else None
                   for slot in range(batch.instances)]
        observations, rewards, terminated, truncated, infos = batch.step_active(actions)
    observations_0, info_0 = batch.reset_slot(0, 13)
```

Each observation key is stacked into a NumPy array with a leading slot axis.
Rewards and end flags are arrays in slot order; infos are a tuple of per-slot
dictionaries. `step_active` checks all actions before advancing any slot.
Finished slots require `None`; they keep their last observation, end flags and
info, receive zero reward on later calls, and do not advance. `reset_slot`
restarts only the chosen slot. Seeds must be explicit unsigned 64-bit integers;
there is no automatic reset or random seed allocation. A failed simulator
call closes every slot.

This is a small training batch API, not a Gymnasium `VectorEnv`. The current
[Gymnasium vector contract](https://gymnasium.farama.org/main/api/vector/)
uses a batched info dictionary and declares an automatic reset mode. This
batch instead keeps per-slot infos and explicit terminal resets so a training
loop can choose when to restart each simulator. Use a `ThawDiscreteSeatEnv`
directly when a library requires the official single-environment API.

`ThawDiscreteParallelBatch` provides the same explicit slot lifecycle for
whole discrete scientist teams. Each slot owns an independent
`ThawDiscreteParallelEnv` and requires one action mapping for every live
scientist. All configs must declare the same scientist IDs. The batch checks
every mapping and discrete action before any simulator advances.

```python
from openreward.discrete_parallel_batch import ThawDiscreteParallelBatch

with ThawDiscreteParallelBatch(2, "fog_r60_1x") as batch:
    observations, infos = batch.reset([7, 11])
    while batch.active_slots:
        actions = [
            {agent: 0 for agent in batch.possible_agents}
            if slot in batch.active_slots else None
            for slot in range(batch.instances)
        ]
        observations, rewards, terminations, truncations, infos = (
            batch.step_active(actions)
        )
    first_views, first_infos = batch.reset_slot(0, 13)
```

`observations[agent][field][slot]` is that scientist's filtered numeric
observation, including its own 22-entry action mask. `rewards[agent][slot]`,
`terminations[agent][slot]`, and `truncations[agent][slot]` are NumPy arrays
in stable slot order. `infos[slot][agent]` is the corresponding seat info.
Finished slots require `None` and retain their final observation, flags, and
info, with zero reward on subsequent batch calls. They do not advance until
`reset_slot` supplies a new explicit seed. This is a local training batch,
not an implementation of a PettingZoo vector API.

`ThawCatalogParallelBatch` uses the same slot lifecycle for independent
`ThawCatalogParallelEnv` teams. Its action space has 96 catalog rows per
scientist, including separate offered recipe, deposit, cache, and maintenance
choices. Observations use the same `observations[agent][field][slot]` layout,
with each team's filtered `candidate_mask` and candidate table kept in its
own slot. Submit one action mapping per active team and `None` for a finished
team. Every seed is explicit, and `reset_slot` restarts one team without
advancing its peers.

```python
from openreward.catalog_parallel_batch import ThawCatalogParallelBatch

with ThawCatalogParallelBatch(2, "fog_r60_1x") as batch:
    observations, infos = batch.reset([7, 11])
    actions = [{agent: 0 for agent in batch.possible_agents}
               for _ in range(batch.instances)]
    observations, rewards, terminations, truncations, infos = batch.step(actions)
```

Like the discrete team batch, this is a local training helper with one
simulator process per slot, not a PettingZoo vector API.
