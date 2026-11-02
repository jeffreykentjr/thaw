# Excluded first evaluation attempt

The first fresh-seed launch completed all 240 planned cells, but one cell
failed exact replay, so its report is incomplete and none of this attempt is
used as an effect result. In the Sol timing pool, thermal-first policy, thermal
goal, seed 2017, the final deposit was dispatched at tick 2999. The runner
returned a terminal score at tick 3000 but supplied no action tick metadata;
the recorded row consequently used tick 2999. Replay returned the scored
terminal tick instead. The terminal score and metric hashes matched, but the
action-tick mismatch correctly failed replay.

The batch response now includes the actual pre-dispatch tick and the scored
terminal tick when an episode ends after dispatch. It does not mark a call
that arrived after termination as dispatched. A short regression covers both
paths, and the same seed and settings completed with exact replay after the
repair. This repair changes the response instrumentation, not the declared
world, seeds, policies, outcome or gate. A complete rerun under one corrected
producer is required; the original 240 raw attempts remain retained separately.

The first repeat also completed 240 cells but was incomplete: Sol timing,
goal-aware policy, thermal goal, seed 2022 produced a terminal wrapper while
replay received the successful deposit response. Both ended at tick 3000 with
identical score and metrics, but the action-result mismatch correctly failed.
The scored terminal message and last observation use different channels, so
their arrival order can change which reply is constructed. This second attempt
is also excluded and retained; no rows from either incomplete attempt enter the
reference screen. The follow-up repair checks the authoritative control score
before constructing the batched response.

A subsequent launch stopped after 24 cells when independent review found the
same publication race in clock advancement and in dispatch preflight. These
cells are excluded and retained. The follow-up checks the control score at the
synchronous clock and dispatch barriers, including before sending commands.
