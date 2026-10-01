# S2 first shared team marker

Status: opt-in development slice. Add `[team_markers]` with a positive
`ttl_ticks` to an episode. Each scientist may send
`{"SetTeamMarker":{"text":"supply route open"}}` while in a zone. Text must
contain non-whitespace characters and fit in 64 UTF-8 bytes. The action
updates that scientist's one marker without interrupting its current work.

The marker records the author's own zone and update tick. Every teammate sees
the same board in its own observation, even across zones and outside sight or
radio range. The board contains submitted text, not another seat's observation
or hidden resource truth. Each entry exposes age and ticks remaining; it
expires at update tick plus `ttl_ticks`. Updating refreshes the expiry. Empty
boards and disabled configs omit the wire field. The board is saved in world
snapshots and omitted from global state and spectator frames. A quarantined
scientist cannot update its marker, matching the message block.

`tools/test_team_markers.py` runs a free two-seat check for cross-zone
placement, update, invalid text, expiry, and the disabled default. The seat
projection allowlists the already filtered board. The public OpenReward
`set_team_marker` tool can update it, and the regular model runner offers that
tool only on opted-in episodes. Model-facing text shows the board.
The viewer does not yet render markers or offer a marker composer. This does not implement general
blackboards, general task management, plans, tampering, or error states from
the full S2 gate.

## Task claims

The task-board follow-up treats each opt-in note as one task
slot owned by its author. A scientist may send
`{"ClaimTeamTask":{"owner":0,"updated_tick":12,"text":"restore power"}}`
for an unclaimed note,
and the claimant may send `ReleaseTeamTask` with its `owner` and
`updated_tick`. The
update tick and exact text must match the visible note so an update cannot
silently change the task being claimed. The first valid claim processed wins. The
seat-filtered `team_markers` entry then includes `claimed_by`; release omits
it. Updating a note clears its claim, and the note and claim expire together.
Quarantined scientists cannot change claims. These side actions leave ongoing
movement and work intact.

The model-facing text observation places a literal `ClaimTeamTask` command
under each unclaimed note visible to that scientist, with its current owner,
update tick, and exact text. It places `ReleaseTeamTask` with owner and update
tick only under notes claimed by that scientist. Quarantined seats see the
notes but no claim or release choices. Empty boards keep the earlier text.

The public OpenReward and model-runner tools expose both actions on opted-in
episodes. `tools/test_team_markers.py` covers two-seat claim, conflict,
release, stale update, and expiry; the snapshot test covers a claimed note.
This remains a one-slot-per-author development task board. It has no separate
task lifecycle, plan object, tamper state, benchmark certification, or viewer
composer. An in-flight work action can overwrite a side action's raw
`last_action_outcome`; the OpenReward tool confirms success from the filtered
board and may return `unconfirmed` for a competing claim during that work.

## Shared route board

An episode may opt into `[shared_routes]` with positive `ttl_ticks` and
`max_entries` from 1 to 32. `PublishRoute { route_id }` succeeds only when the
acting scientist can currently see that route by the same endpoint and
effective perception rule as `visible_routes`. It is a side action that leaves
movement and work intact. A quarantined scientist cannot publish. The
filtered `can_publish_route` list offers only visible route IDs that fit on
the board, or IDs already on it that can be updated.

Each entry stores the route status the author observed at publication, its
author, update tick, age, and remaining lifetime. Teammates can read those
entries even when they cannot see the route directly. Later changes to the
route do not silently refresh the board. Publishing the same route replaces
its entry; a different route is refused when the board is full. Entries expire
at the configured tick, and snapshots preserve the board. Disabled episodes
retain their prior wire and replay behavior. This is a bounded development
shared map, not a verified live route oracle.
