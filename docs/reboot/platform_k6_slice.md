# Deterministic WASM mod: outpost buffer tick hook

This development-only slice runs one local WASM module after the outpost's
ordinary drain and before episode outcome checks. It uses Wasmi's interpreter
with fuel metering, no host imports, no start function, integer-only guest
operations, and a fresh instance each tick. The sample at
`thaw-sim/content/biofilter_pulse.wat` removes one unit of biofilter buffer per
tick. It is opt-in:

```
thaw-sim --config episodes/route_phased.toml \
  --wasm-mod thaw-sim/content/biofilter_pulse.wat
```

The module must export `tick(i64 tick, i32 buffer_milli, i32 continuation) ->
i64`. The result's upper 32 bits are the next continuation value. Its lower
32 bits are a signed change to the selected buffer in thousandths, limited to
plus or minus one buffer unit each tick and clamped to the outpost maximum.
The guest receives no ECS world, map, other subsystem, socket, clock source,
or random stream. It has no host imports. Its linear memory and globals, if
present, are reset every tick; only the returned continuation persists. The
module is limited to 64 KiB of source, 64 KiB of linear memory, and 10,000
units of interpreter fuel per call. Invalid imports, wrong signatures, traps,
fuel exhaustion, and out-of-range changes fail the episode with a diagnostic.

The saved continuation and module identity are in opt-in world snapshots.
Restoring a modded snapshot under a different module or without a mod fails
before changing the world. Ordinary episodes have no new snapshot field. The
`wasm_outpost_buffer_tick` mechanic declaration names the ECS access of
the host hook; the guest ABI further limits its write to the buffer field.

The Rust tests run the sample through the real tick schedule, compare it with
an unmodded episode, and compare exact world and observation continuations
after a snapshot restore. They also reject a different module and a module
without the required capability, and exercise forbidden imports and fuel
exhaustion. This is one mod capability, not a general ECS plugin API or a
certified benchmark variant. The local switch blocks the simulator's built-in
recording outputs. A caller who records the socket session externally must
retain the module with the trace.

## Selected outpost-buffer capability

An external module can now target one of the three outpost buffers with
`--wasm-mod-lane thermal|power|biofilter`. The default remains biofilter, so
the original command and guest bytes keep their behavior. For example:

```
thaw-sim --config episodes/route_phased.toml \
  --wasm-mod thaw-sim/content/thermal_pulse.wat --wasm-mod-lane thermal
```

The guest still receives only the selected buffer value, tick and saved
continuation, and can change that buffer by at most one unit per tick. It
cannot inspect or mutate the other lanes through this interface. The host
hook declares the union of the three possible Bevy component writes; the
selected lane narrows which one it actually changes. The thermal sample adds
one unit per tick. A live schedule test finds the thermal buffer higher than
an unmodded twin after two ticks while power and biofilter remain equal. It
then restores a snapshot and compares exact subsequent world and observation
traces. Restoring that snapshot with the same guest bound to power fails
before changing the world. Invalid lane names and a lane flag without a
module fail at command-line parsing.

This remains one local, development-only module at a time. The interface does
not grant general ECS access, install third-party mechanics into the built-in
declaration list, or certify a benchmark scenario. Ordinary episodes and the
existing biofilter command are unchanged.
