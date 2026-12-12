# Hidden radio meshes and rendering errors

## Failure and repair

An actual-input mission can win while its renderer logs an error. The October 5
native radio records contained four render allocator errors at startup and
more during view changes. Focused native and WebGPU runs with the stricter
selfplay runner reject the old viewer before Start. Browser messages use
`%cERROR%c` formatting; the runner removes those style markers as well as
native ANSI colors when identifying an error.

The first-person message ribbon and ping ring each started as an indexed mesh
with zero vertices and zero indices. In Bevy 0.19.1, `allocate_meshes` skips
allocation when the vertex buffer is empty but its later loop still calls
the vertex and index copy functions. The resulting messages say
`Use-after-free: attempted to copy element data for an unallocated key`.
An expired message uploaded empty buffers again even when its entity was hidden.

Both markers now start with a transparent zero-area triangle, as the particle
batches already do. Expiry or leaving first person hides the last valid mesh
without uploading empty buffers. A new message replaces its geometry before
showing it. Message timing, knowledge filtering and visible geometry are unchanged.
There is no dependency patch or log suppression.

## Checks

The native and WASM lint gate passes, with 565 native tests passing and four
ignored. Two system tests exercise initial empty state, active messages,
expiry, repeated empty frames and reactivation. The ribbon also exercises
leaving and returning to first person. They require valid buffers while
hidden and visibility to clear expired geometry.

The actual-input runner's native and browser error probes are retained under
`~/Documents/scratch/thaw-human-ping-input/.cache/ping-selfplay/error-tripwire/`.
The corrected probes and commands are logged in
`~/Documents/scratch/thaw-human-ping-input/.cache/ping-selfplay/error-tripwire-fixed.log`
and `run-error-tripwire.sh` beside it. Both old-viewer runs must fail with a
renderer error, not a command or simulator refusal. The preceding browser
probe exposed the styled-log detection omission and was stopped; it is not
a successful clean-rendering run.

## Display and input results

The repair at `f3aa94e2b` was built with `.cache/build.sh` in
`~/Documents/scratch/thaw-radio-mesh-uploads/`. Native comparison used
the merged camera build and `art_fauna.thawrec` at tick 2000, full and ego
cameras, scientist 0, 1920 by 1080 and 20 settling frames. The exact commands
are in `.cache/capture-native.sh`; binaries and their hashes are recorded in
`.cache/native/binaries.sha256`. Each baseline log has four allocator errors;
each repaired log has zero errors. Both repaired PNGs equal their baseline
decoded pixels exactly. The coordinator inspected both whole repaired frames.

Both release browser builds pass `web_check.py` with zero request, exception,
panic or renderer errors. The command is in `.cache/check-web.sh`, its output
in `.cache/web-check-fixed.log`, and screenshots in `.cache/web-check/`.
The first check lacked its output directory and failed when writing its
screenshot; `.cache/web-check-write-abort.log` is retained. These are startup
checks, not independent art acceptance or an actual-input mission.

The matching human-radio producer includes this exact repair at `a15e3623a`.
With the stricter runner at `79c910a56`, native actual input passes all eight
checks and wins, with zero renderer errors during startup, all six signals,
both cameras, expiry, reconnect and ordinary supply work. Its record is
`~/Documents/scratch/thaw-human-ping-input/.cache/ping-selfplay/native-mesh/native-first_supply-8e977e66/`.
The same binary first failed the input harness's executable-name discovery
when copied as `viewer-mesh`; that abort is retained alongside the successful
run, which uses the name `thaw-viewer-mesh`. WebGPU and WebGL2 also pass all thirteen checks and win, with no renderer
errors. Their 900 by 507 captures cover the six signals, both cameras,
cancellation, crew selection and orders, reconnect, and finite nonzero sound
output. Records:

- WebGPU: `~/Documents/scratch/thaw-human-ping-input/.cache/ping-selfplay/browser-mesh/webgpu-first_supply-8c7da4c9/`.
- WebGL2: `~/Documents/scratch/thaw-human-ping-input/.cache/ping-selfplay/browser-mesh/webgl2-first_supply-6ed2313f/`.

The runner source and viewer WASM hashes are recorded in `webgpu-source-context.txt`
and `webgl2-source-context.txt` beside those records. Both use runner
`79c910a56` and viewer `a15e3623a`. The coordinator inspected both whole
`ping-danger-draft.png` frames; the preceding station caption is fully visible.
This is a repair inspection, not independent art acceptance.

Fresh independent review approves this scoped buffer-lifecycle repair at
`72a57a594`. It independently ran the uninstrumented native and WASM viewer
gate (565 tests passed, four ignored), recomputed the capture and mission
bindings, and checked different message geometry after expiry. Two temporary
private probes pass on the repair and both fail when the nonempty-upload guards
are removed. The private tree was restored clean. The executed commands,
probe patches and evidence computations are recorded in
`/tmp/thaw-radio-mesh-fresh-review.md` and its linked files. Reproduce the
repository gate with `tools/viewer/check_viewer.py`.

This acceptance concerns mesh lifetime and the recorded rendering results.
It does not accept equipment art or full motion quality.
