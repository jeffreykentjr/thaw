# Bounded Python counterfactual API

Status: development-only R2 slice, stacked on the P6.4 snapshot pair. It does
not complete the general R2 event-fork API, frame gate, or dataset export.

`tools.seat.counterfactual_api.run_counterfactual(ForkRequest(...))` accepts a
snapshot from the pinned sim, an explicit post-snapshot `Dispatch` schedule,
and one typed `SendNote(sender, target, text)`,
`SendThreatAlert(sender, target, zone)`, `Move(agent_id, x, y)`, or
`Gather(agent_id, node_id)` intervention at a selected dispatch tick. These
generate the existing message, Move, and Gather wire actions. The alert uses
the same threat-message planner as a model seat. Move coordinates must be
finite f32 values; Gather needs an unsigned 64-bit resource node ID. The
sim applies its normal action preconditions and duration. The source must
declare a paused clock. Realtime forks, inferred controller decisions,
arbitrary event injection, other action classes,
overlapping commands for the same agent and tick, and snapshots without named
random streams are refused before launching the branch sims.
When another agent has a command at the intervention tick, both commands
dispatch in agent-ID order, matching the recorded per-agent scheduler.

The request carries the config, seed, tick rate, exact source snapshot bytes,
sim binary, controller version, pair ID, source provenance mapping, schedule,
end tick, selected intervention tick, and typed command. A historical request
must also supply `source_replay_report`, a passed P6.1 report whose source
identity and branch-tick raw and canonical hashes match the request. Its
report hash enters each branch's lineage. A free no-model fixture may omit
the report only with its explicit fixture label. The original simulator
identity must still be established separately. The underlying P6.4 pair
verifies binary and config hashes and restores the snapshot into fresh
processes. It runs a byte-identical null pair first, then a branch with the
one extra command. A Note compares every named random stream. Move compares
all except perception, which can advance when a scientist changes position.
Gather compares the corruption stream and any present message-noise streams;
harvesting can change resource observations, nearby fauna, disaster triggers
and action telemetry. A configuration where harvesting also changes a compared
stream fails this bounded gate.
The API checks that all branches start from the same canonical
snapshot and that control and intervention states agree through the selected
dispatch tick. Its report records a distinct branch ID and shared source,
schedule, pair ID, and snapshot hash for control, null repeat, and
intervention.

Set `compare_seat` to a scientist ID to include that scientist's filtered
views and inboxes for all three branches. The null views must match, and the
intervention cannot change the selected seat's data before the dispatch tick.
The free Move fixture at `(0, -90)` shows a changed action outcome and
position in scientist 0's filtered view after dispatch.
The free Gather fixture starts from a saved tick with an offered geothermal
node. Its branch completes an ordinary multi-tick harvest and shows raw ore in
that scientist's filtered inventory; the null branch stays empty. It does not
infer actions or replay an archived episode.

The caller schedule is not matched to the historical command trace. A passed
historical-source request is a new-schedule fork from a verified starting
snapshot, not a verified continuation of the original episode. Every report
and branch lineage records `historical_continuation_verified: false` and
`baseline_schedule_provenance: caller_supplied_unverified`. A P4 example
omitting the original tick-10791 move command passes a null fork but reaches a
different tick-10792 world hash than the P6.1 timeline.

Example with an already captured snapshot and explicit schedule:

```python
from tools.seat.counterfactual_api import ForkRequest, Move, run_counterfactual

report = run_counterfactual(ForkRequest(
    config="fog_r60_1x", seed=7, tick_rate=60,
    snapshot=snapshot_bytes, schedule=tuple(recorded_dispatches),
    end_tick=8, sim_binary=original_binary,
    source=source_provenance, source_replay_report=replay_report_path,
    controller_version="fixed-wire-v1",
    pair_id="free-move-7", intervention_tick=3,
    command=Move(agent_id=0, x=0.0, y=-90.0), compare_seat=0,
))
assert report["passed"]
```

For a saved snapshot and a `dp_replay_agent.py` JSONL action log, use
`run_recorded_counterfactual(snapshot_path=..., action_log=..., ...)` with the
same remaining arguments. It reads the original wire payloads and dispatch
ticks, selecting the interval from the snapshot tick through `end_tick - 1`.
The log needs `agent_id`, `dispatch_tick`, and `payload` in each action row.
Commands outside that interval are ignored. A missing command is never
reconstructed. The live free fixture test captures a snapshot, saves a log,
and forks it through this file-backed entry point.

The existing return includes the control and null-repeat timelines under
`null`, the changed timeline under `intervention`, and
`first_intervention_difference_tick` for a compact comparison.

This path is free with local fixtures and does not call a model, write an
export, or render frames. `passed` covers world-state, null, shared-prefix,
and named-stream gates. `frames_gate` remains pending until the offline
renderer is joined to the pair output. Historical source eligibility remains
blocked where archived traces or original binary evidence are absent.
