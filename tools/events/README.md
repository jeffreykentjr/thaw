# Recorded event envelopes, schema 1

`event_log.py` reads an existing LLM trace or scripted action log and,
optionally, a `.thawrec` spectator recording. It writes one JSON object per
decision, dispatched command or simulator event. It does not change simulator
state or replay a model.

```
.venv/bin/python -m tools.events.event_log build \
  --trace path/to/trace.jsonl --recording path/to/episode.thawrec \
  -o path/to/events.jsonl
.venv/bin/python -m tools.events.event_log diff \
  path/to/events.jsonl path/to/other.events.jsonl
```

Use `--action-log` in place of `--trace` for a scripted controller. A build
without `--recording` has decisions and commands only. The diff exits 0 for
aligned logs, 1 for a divergence and 2 for invalid inputs. It reports the
common prefix and the first differing envelopes. Config and seed must match;
process run IDs may differ between exact replays.
If either log lacks a config or seed, the diff refuses an alignment claim.
The JSONL reader requires a nonblank config and a nonnegative integer seed on
every event; booleans and mixed episode identities are invalid inputs.
Normalization also rejects boolean or out-of-range seeds in source rows before
it assigns one episode identity to the output stream.
Scripted command arguments come from the action log's `params` object; trace
arguments come from `tool_args_json`.

Every envelope has `schema_version`, `episode` (`config`, `seed`, `run_id`),
`event_id`, `tick`, `seat`, `source`, `kind`, `type`, `caused_by`, `payload`, and
`source_index`. `seat` is the scientist ID for a per-agent decision or a
physical command, `-1` for a centralized decision, and `null` when a sim event
names no scientist. A command's `caused_by` names its decision in the same
trace row. The opt-in `tech_committed` event names its depositing scientist,
committed node, and Deposit action, target and slot. Its `caused_by` links to
the unique recorded Deposit for that scientist, target and slot at the
preceding dispatch tick. A missing or ambiguous match stays unlinked. Older
recordings without the explicit Deposit fields also stay unlinked. Other
simulator events remain unattributed; matching a tick alone is not causation.

Events sort by actual tick, then decision, command and simulator event. Seats
sort within decision and command ticks. Simulator events retain their source
order within a tick. IDs are assigned after sorting. A spectator event must
carry its own tick, which can differ from the later frame that carried it.
Restored timelines in one recording are rejected. The diff compares recorded
actions, results and simulator event payloads; it ignores wall time and run
IDs. Config identity currently uses its name and seed, without a source-file
hash. An aligned result establishes agreement of the recorded event stream,
not complete world-state parity. This is a typed event-log slice, not complete
state-change coverage or viewer delivery. The exact viewer action is in
`docs/reboot/platform_ui_handoff.md` under R1-UI-1.

## Ordered episode changes

`diff_streams.py` adds a machine-readable all-changes report beside the first
divergence command above:

```
.venv/bin/python -m tools.events.diff_streams \
  path/to/events.jsonl path/to/other.events.jsonl
```

It accepts validated schema-1 event JSONL, prints one JSON object, and exits
0 for aligned streams, 1 for changes, or 2 for invalid input. The report
refuses an alignment claim if either stream lacks a config or seed. It
includes `first_divergent_tick` and an ordered `changes` array. Each change
has an operation (`insert`, `delete`, `update`, or `cause_change`), zero-based
left/right indices, changed fields, and the original envelopes with their
event IDs, ticks, payloads, and `caused_by` links.

The comparison anchors exact event payloads first, then pairs remaining events
with the same tick, seat, source, kind and type. A new event can renumber later
IDs and trace row indices without turning unchanged commands into changes.
Causal links compare their aligned target events; a link to a different
decision is a `cause_change`. Source row indices and process run IDs are
provenance, so they do not count as replay changes. The result does not infer a
cause for a simulator event whose recorded `caused_by` is null. This report is
for offline analysis; the R1 viewer row remains open.
The free tests include small insertion, deletion, and changed-cause fixtures
plus two local `level0_12x` simulator runs with the same command; that live
case skips when no sim binary is built.
