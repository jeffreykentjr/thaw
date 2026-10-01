# Direct raw-material handoff

Set `direct_raw_handoff = true` under `[params]` to let a scientist transfer
one carried raw stack directly to a nearby teammate. The default is off.
`GiveRaw { target, slot }` names the receiver's scientist ID and the giver's
inventory slot. Both scientists must be within the giver's current visible
and interaction range, and the receiver must have an empty inventory slot.
The full stack moves to the first empty slot, keeping its quantity, quality,
and carried decay age. Processed goods cannot be given this way. The command
consumes the giver's action and reports success or a specific failed
precondition; no throughput or deposit credit is awarded.

Only the acting scientist receives `can_give_raw` choices, and only for its
own raw slots and teammates it can currently see and reach. The offer does
not reveal whether the receiver has an empty slot; a full receiver makes the
authoritative transfer fail without changing either inventory.
Opt-in observations use named MessagePack fields; default observation and
action encodings remain unchanged. Simultaneous transfers resolve in
scientist ID order. Snapshot/restore retains inventories and decay timing.

The simulator's live socket tests cover a gather, direct transfer, processing
and deposit; a restored continuation; disabled, full, and distant receivers;
and two givers competing for one slot. The PettingZoo catalog test selects the
handoff from each scientist's filtered numeric candidate table. These are free
fixture checks, not a benchmark result.
