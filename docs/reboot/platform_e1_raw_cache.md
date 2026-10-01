# Shared raw material cache

An episode can set `raw_cache_slots = 1` through `16` under `[outpost]`.
The field defaults to zero, which keeps the old action and observation bytes.
Each slot holds one complete raw stack, including its quantity and quality.
At the outpost, `StoreRaw { slot }` moves a carried raw stack into the first
empty cache slot. `TakeRaw { cache_slot }` moves it into the first empty
inventory slot. Both actions are instant, require outpost interaction range,
and consume the command on success or failure. Carried raw decay restarts
when a stack is withdrawn. Cached stock stays whole unless the episode sets
`raw_cache_spoilage_ticks` under `[outpost]` to a positive interval. On each
global tick divisible by that interval, each occupied cache slot loses one
unit. A zero stack clears its slot. Spoilage runs before StoreRaw and TakeRaw,
so a stack stored on a pulse tick does not lose a unit immediately, and a
withdrawal on a pulse tick receives the reduced amount.

An episode may also set `raw_cache_unit_capacity` to a positive total number
of raw units across all cache slots. This is separate from the slot count. A
StoreRaw action fills the remaining unit space in the first empty slot and
leaves any excess in the scientist's inventory with its quality and carried
decay schedule intact. A cache at its unit limit stops offering StoreRaw;
sending one anyway yields `failed_precondition` with detail
`raw cache unit capacity reached`. Taking or spoiling a stack frees unit
space. With the field absent, StoreRaw still moves a whole stack. The optional
limit appears in the public outpost registration metadata, while the current
contents remain in each scientist's public cache observation.

The cache is public outpost status in each scientist's filtered observation,
including when the outpost is outside perception range. Only scientists at
the outpost see `can_store_raw` or `can_take_raw` choices. The cache is in
snapshot/restore state. Simultaneous transfers resolve in scientist ID order,
so the lower ID claims the last slot. Existing `Deposit` continues to accept
processed goods only. Cache transfers give no throughput or deposit credit.

The free `outpost_raw_cache_handoff_and_restore` test gathers ore with one
scientist, stores it, withdraws and processes it with another, then deposits
the resulting good. It compares a mid-handoff restore with the uninterrupted
trace. A separate control verifies that the disabled cache has no state and
tests same-tick store and withdrawal contention. This is one storage and
handoff slice, not a certified supply chain.

The free `cached_raw_spoils_on_global_ticks_and_restores` test compares an
enabled cache with the unchanged default. Both scientists see the quantity
drop on each pulse, the empty slot stops offering TakeRaw, and a mid-storage
snapshot continues identically after restore.
The unit-capacity handoff test checks a partial store, a full-cache refusal,
per-seat offers reopening after a teammate withdraws, a second store, and a
processed deposit after snapshot restore.

## UI handoff

When an episode enables the cache, show its occupied and empty raw slots
beside the public outpost status. At the outpost, offer Store only for the
`can_store_raw` inventory slots and Take only for `can_take_raw` cache slots.
Show each stack's quantity and quality so a teammate can choose a recipe.
Omit the cache entirely in disabled episodes. The first slice exposes the
state and commands through the simulator and agent tools; viewer controls
remain open.
