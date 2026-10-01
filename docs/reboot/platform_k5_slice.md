# K5 first composable modifier slice

Status: first implementation slice, 2026-09-27. Scenario manifests can now
carry ordered `[[modifiers]]` tables for two existing independent axes:
`fog` changes agent perception and its noise range;
`message_bandwidth` changes the message budget and refill cadence. Both use
existing simulator fields and handlers. No legacy episode TOML changes.

`scenarios/p2_b1a_fog_bandwidth_dev.toml` stacks both on the short B1a
development scenario. This is a free combined condition outside the original
P1 fog and P2 plague cards. It is unadmitted and requires K4's explicit
`--allow-unadmitted-dev` flag to materialize. A live test confirms that the
combined condition hides resources beyond the 60-unit range, starts with a
two-unit message budget, and rejects a three-unit note with a `no_bandwidth`
receipt. The test uses one pinned sim binary and a seed from the resolved
manifest; it spends nothing on model runs.

For each manifest in parent-to-child order, the loader applies `[overrides]`
first and then each `[[modifiers]]` in file order. A later modifier of the same
kind wins for fields it writes. Unknown kinds and incomplete or invalid
parameter sets fail before materialization. `config_sha256` hashes schema and
effective config, so any changed field changes that hash. `scenario_sha256`
also includes the ordered modifier declarations, distinguishing two orders
even when independent axes leave the same effective config. The JSON report
lists the normalized ordered modifiers and K4 source hashes.

The transport follow-up adds `message_transport_delay` with an integer `ticks`
from 0 to 120 and `message_loss` with a finite `chance` from 0 to 1. Both set
the simulator's existing `agents.bandwidth` fields. They compose in order with
fog, bandwidth, and channel enablement; a disabled channel retains the latest
transport settings for a later reenable. The new
`scenarios/p2_b1a_fog_bandwidth_transport_dev.toml` inherits the free combined
condition, then adds a two-tick delay and certain loss. A live test checks the
fogged view, budget charge, queued and final dropped receipts, empty recipient
inbox, and matching continuation after snapshot restore. The older scenarios,
witnesses, and P1/P2 evidence thresholds are unchanged. This condition is
unadmitted and does not certify a modifier's effect across scenarios.
