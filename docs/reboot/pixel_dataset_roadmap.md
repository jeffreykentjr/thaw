# P6: per-seat pixel replay and dataset export

Status (2026-10-02): the first slice is delivered: exact replay, seat-safe
offline capture, null-first counterfactual pairs and LeRobot export, with
Hugging Face trajectory and RLDS conversions (`tools/pixel/README.md`,
`p6_coverage_report.md`). The pixel-observation controller arm still needs the
owner's separate approval (see the approval gate below). Engineering start was
authorized on 2026-09-27.

## Place in the program

The owner advanced the P6 engineering start on 2026-09-27. Exact replay,
source inventory and dataset schema work can run beside the plugin and
certification foundation. Integrate offline rendering after the active art
changes settle. The novice Training playtest and presentation review remain
release gates for the playable milestone, not prerequisites for P6 engineering.
The current paper need not wait for P6. Report P6 as a new data product, not
as more evidence for any prior mechanic card.

The goal is to turn *existing recorded episodes* into per-seat visual data
without calling controllers again. Every capture has the image shown from one
scientist's limited view, that seat's discrete command and messages, and the
complete serialized world state as separate ground truth. A second path forks
a pinned world snapshot into controlled pairs. Both paths produce loadable
LeRobot datasets and a reproduction report by condition and seed.

This is an offline pipeline. Simulation mechanics, balance, action vocabulary,
live spectator behavior and human play are outside its scope. It must not
rewrite the original episode or silently replace an unreproducible run.

## What exists and what the exporter must add

| Boundary | Existing source | P6 implication |
|---|---|---|
| Full spectator truth | `thaw-protocol/src/spectator.rs`, `.thawrec` and `thaw-viewer` | The spectator header includes hidden schedules and every node. A replay frame is not a seat observation and cannot be given directly to the per-seat renderer. Its cadence may also be too sparse for requested capture ticks. |
| Seat-safe view | `thaw-protocol/src/seat.rs`, `openreward/server.py` `fog_view`, the runner's `FogTracker`, `thaw-viewer` seat source | Reuse the model/human seat visibility and memory rules. Current visibility and remembered knowledge have different display states. The export view is an offline projection, never a live spectator feed to a seat. |
| Replay and state | `tools/seat/replay_session.py`, `tools/engine/snapshot.py`, `thaw-sim/src/snapshot.rs` | A pinned config, seed, sim binary and ordered, tick-landed dispatch trace can reproduce world state. A final snapshot or a `.thawrec` alone does not supply a complete command and state timeline. |
| Rendering and art | `thaw-viewer/src/camera.rs`, viewer replay and art modules | Reuse the completed isometric 3D look and a scientist-following camera. Add a deterministic offline capture mode with a fixed size and tick schedule. |
| Action and message record | Runner step logs, seat session records and the spectator message events | Export original structured tool calls and their landing ticks, including sends, deliveries, receipts and corruption-injected messages. A displayed current action is not a substitute for the issued command. |

The first work package inventories actual retained P1 to P4 run artifacts and
seat sessions. For each candidate, it records the exact config and its hash,
seed, named-stream settings, sim binary and protocol versions, command trace,
spectator recording, controller assignment and archive location. It classifies
reproduction as possible, possible after fetching archived files, or blocked
with a concrete missing field. Do not claim all older runs are exportable until
this inventory is done.

## Work packages and gates

### P6.1 Reproduction spine

Build a read-only replay driver that launches the pinned sim and re-dispatches
recorded commands at their original landing ticks. It makes no model, human or
scripted policy decisions. Verify the terminal result and any committed
snapshot/score references before rendering. Hash world state after every tick;
at each requested capture tick, also save the complete serialized world
snapshot. Record
the original source artifact hashes, runner commit, sim binary hash, config
hash, seed, clock, named-stream configuration and controller type per seat.
Reject a replay whose commands, timestamps, binary or configuration cannot be
recovered; do not fill gaps with an inferred policy.

Gate: a second replay of the same source has the same canonical world-state
hash at every tick, not just the terminal tick. A reproduction report names
every attempted condition and seed and every failure.

### P6.2 Seat projection and camera

Add an offline camera mode that follows a chosen scientist in the existing
isometric renderer and uses the completed art assets. Feed it a seat projection
built from the same filtered observation and memory semantics as model and
human seats. At each capture tick distinguish currently visible, remembered
but no longer visible, and never seen areas. A remembered node uses its last
observed value, not current truth. Hide unknown terrain changes, fauna,
structures, teammates and labels, and do not let hidden world events alter
props, lighting, shadows, edge markers or HUD elements. Research overlays,
truth schedules, comparison panels and postgame reveal are off by default;
an explicit debug switch can show them, and debug captures are marked as
unsafe for the dataset. The rendered frame and its metadata use the same
post-tick world state.

Run headless over the replay bundle, with configurable resolution and capture
interval in simulation ticks. Write exact tick and timestamp for each frame.
The capture interval must map without drift to the pinned LeRobot writer's
frame-rate convention; reject unsupported rates explicitly. The camera has
no wall-clock easing or input dependence during export.

Gate: instrument the render scene with entity and region IDs and compare
sampled visible objects with that seat's view and fog memory. Include a
negative test with hidden truth changed but the seat projection held fixed;
the frame must not reveal the change. Confirm no research overlay in a
normal export frame.

### P6.3 LeRobot export and alignment

As of this plan, upstream's official `LeRobotDataset` reports codebase format
`v3.0`. It uses Parquet for tabular data and episode metadata, and MP4 video
per camera key. The implementation must recheck the current upstream format,
pin a released LeRobot package or commit, and use its writer and loader rather
than copying a directory layout by hand. Upstream references:

- <https://github.com/huggingface/lerobot/blob/main/docs/source/lerobot-dataset-v3.mdx>
- <https://github.com/huggingface/lerobot/blob/main/src/lerobot/datasets/dataset_metadata.py>
- <https://github.com/huggingface/lerobot/blob/main/src/lerobot/datasets/lerobot_dataset.py>

The proposed logical row is one source episode and capture tick, with each
scientist's image under its own stable camera key, for example
`observation.images.seat_0`. Keep separate dataset schemas for different team
sizes if the official fixed feature schema requires it. Each row also carries
the exact simulation tick, condition identifier, seed, branch identifier and
the complete serialized world state, losslessly encoded if the writer cannot
hold binary data. Treat the state as privileged training ground truth, never
as a visible input. Store its canonical hash next to it.

For every seat on that tick, store the original structured action fields in
the existing command vocabulary and a versioned, stable categorical index
for its verb. Keep target IDs, parameters, message payload and dispatch tick;
represent no command with a mask rather than a newly invented action. Preserve
the ordered list if more than one event for a seat lands on one tick. Keep sent
and received messages distinct, including delivery status and injected
messages. The schema spike must prove that the pinned writer and loader retain
these fields exactly; if its fixed feature rules require a different row
shape, document that choice before bulk export. Do not convert the action
vocabulary into a continuous control vector.

Use official writer calls through episode completion and `finalize()`. The
dataset must expose condition and seed as filterable fields through the
official loader. Link the source run and any counterfactual pair through
in-dataset fields and an export manifest with checksums. State which video
codec, pixel format, frame rate, resolution, LeRobot version and encoder
settings were used. Preserve the uncompressed frame hashes alongside encoded
video checksums so lossy MP4 output is not mistaken for pixel identity.

Gate: load a fresh export with the official `LeRobotDataset` loader, without a
Thaw-specific loader. Verify one-to-one `(episode, tick, seat)` alignment
between decoded video frames, ordered action events, messages and state;
verify the schema and condition/seed filters; and decode the stored state
losslessly back to the replay's canonical snapshot bytes.

### P6.4 Deterministic counterfactual pairs

Take a snapshot at a declared branch tick, restore it into two fresh runs of
the same pinned config and binary, and apply one intervention through an
existing action or control. A message sent versus withheld, or a quarantine
versus no quarantine, are candidate interventions already expressible by the
command path. A stalker spawn or corruption-onset intervention is only in
scope if a current control can apply it after restore without changing the
config hash or simulation mechanics. Both branches use the same scripted
controllers after the fork, with the same clock and recorded policy version.
They are free and deterministic. Record the intervention, branch tick,
snapshot hash, seed, controller versions and pair ID in both outputs.

Run a null pair first: restore the same snapshot twice and apply the same
commands to both. State hashes, named-stream states and rendered frames must
match at every tick. Diagnose and fix any null divergence before generating
non-null pairs. In an intervention pair, state and frames must agree through
the branch tick and diverge only after the applied control can take effect.
Check that named streams unrelated to the intervention remain identical; if a
stream diverges, report why and reject the pair as a single-intervention
control. Export both branches using P6.3 and link them by pair metadata.

### P6.5 Coverage and delivery

Run the pipeline over available recorded episodes from each existing mechanic
condition: fog and messaging, depletion and thaw front, specialization and
scale, fauna and joint action, and corruption. Include full-vision controls
where available. Publish a compact table of attempted, reproduced, exported
and blocked runs by condition and seed, with exact failure reasons and source
hashes. Deliver a short pipeline README and dataset schema. Keep large videos
and state data in the run archive or a dataset store, with hashes and fetch
instructions in the repository; do not bulk-commit them.

## Acceptance checks for the milestone

1. Replaying the same source twice yields identical canonical world-state
   hashes at every tick. Test GPU frame identity on the same machine. If exact
   bytes differ, measure the variation, pin hardware and renderer settings,
   and use a documented image tolerance or perceptual comparison.
2. Automated sampled-tick visibility checks find no forbidden entity, node,
   terrain change, teammate, overlay or indirect visual cue in a seat frame.
3. Frame, structured action events, messages and full state have the same
   explicit tick key and survive a loader round trip without dropped fields.
4. The official LeRobot loader opens the dataset without custom code and can
   filter by condition and seed.
5. The null pair is identical in state and frames. Non-null pairs agree before
   the branch and preserve unrelated named streams afterward.
6. The coverage report lists every attempted existing condition and seed,
   including runs that fail to reproduce. Failures are not silently omitted.

## Separate approval gate: pixel-observation controller arm

P6 may assess this idea but must not build or run it without the owner's
separate approval. The feasibility report should identify one already
certified condition and compare a potential pixel arm with its existing text
observation arm. It should inspect the current model API's image input limits,
resolution and encoding, the exact frame-to-model path, per-decision latency
against that condition's command clock, expected cost per episode versus the
text runs, and differences in information shown by each observation. Favor a
condition where the image can represent the decision-relevant facts without
an extra overlay, and state any remaining confounds. The action vocabulary,
clock and team composition would remain the same if the owner later approves
the arm.
