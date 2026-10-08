# Replay identity after a refused world

Clearing a world that exceeds viewer capacity advances the replay generation
while keeping its derived tables registered and empty. If a valid replacement
arrives in the same spectator or seat message drain, the model retains a new
identity instead of returning to an earlier generation. View components and
presentation caches can distinguish that replacement from the previous run.

The spectator regression queues an oversized header and a valid replacement
before one update of the actual live ingest system. It also checks that the
replacement contains only its own frames and that a reconnect header for the
same run keeps the generation unchanged. Run it from the viewer directory:

```sh
cargo test live::tests::rejected_then_valid_header_in_one_update_advances_generation -- --exact
```

The test fails on the prior reset behavior. The existing replay reset test
checks retained derived-table registration and new-frame updates. This repair
recovers the small model-identity fix from the crowd continuation without
introducing its position, ground or animation caches. Source review and exact
green CI precede merge; it establishes no crowd speedup or rendering acceptance.
