# Carried raw material decay

Set `carried_raw_decay_ticks` under `[params]` in an episode to a positive
integer. Every carried raw stack loses one unit after that many ticks and one
more unit at each subsequent interval. The clock starts when Gather completes.
If the stack reaches zero, its slot becomes empty. Processing converts the
remaining quantity into a durable good, which does not decay. The setting is
absent by default, preserving existing episodes.

The registration response reports the interval. Each loss changes the owner's
inventory observation and produces an `inventory_decayed` event with scientist,
slot, item, lost units and remaining units. Only the owner receives this
event, including when another scientist shares the same zone.
At the expiry tick the loss happens before Process or Deposit.

The free paired test
`cargo test -p thaw-sim carried_raw_decay_changes_a_free_episode_and_restores_mid_trip`
runs the same gather schedule with the rule enabled and disabled. It checks
that the enabled seat carries less raw material, the disabled seat sees no
decay event, and a mid-trip snapshot continues identically after restore.
This is a single transport pressure mechanic. It does not add storage,
temperature control, waste, or a certified supply-chain task.
