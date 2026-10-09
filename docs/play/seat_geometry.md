# Geometry preparation for human seats

## Scope and current state

This repair keeps camera input responsive while near-field meshes are prepared.
It preserves the existing settled geometry, materials, rendering quality and
capture limits. Production display acceptance is pending. The public receipt
and quarantine drawer and its actual-input runner remain separate dependencies.
No instrumented diagnostic win admits a production mission.

The native timing probe identified synchronous work on the main thread:
first-person zone detail took 16,601.379 ms and ground detail 1,637.886 ms in a
single camera-switch Update of 18,241.461 ms. Two discovery updates spent
3,371.918 and 3,291.057 ms rebuilding a reference shelf that generated maps
never draw. Their scene transitions also rebuilt the same horizon ring in
2,840.629 and 2,939.228 ms. These are raw costs under shared machine load,
not isolated performance benchmarks. Original failed runs remain preserved.

The detailed measurements, commands, source patches, binaries and limitations
are in the local diagnostic record:
`~/Documents/scratch/thaw-human-ping-input/.cache/discovery/round4/README.md`.
The corresponding private worktree and all four diagnostic rounds remain
unchanged. The diagnostic viewer is separate from the production source here.

## Construction and cache boundaries

Generated maps skip reference-shelf regeneration. The independent visible flood
surface update still runs, with current-sight checks and the existing materials.
Reference maps retain their shelf construction and fog changes.

The first integrated native display attempt failed before Start at
`~/Documents/scratch/thaw-human-ping-input/.cache/discovery/geometry-after-native/native-conflicting_reports-6f35f615`.
At 2026-10-05T20:42:13.926930Z the Bevy slab allocator rejected a copy for an
unallocated key. The generated-map skip had left the old empty shelf mesh
published: the previous expensive update filled it before extraction. Bevy
0.19.1 `mesh/allocator.rs::allocate_meshes` skips a zero-byte vertex allocation
but its following copy loop still visits that mesh. Hidden visibility does not
prevent asset extraction. Generated shelf/plate lifecycle slots now publish
neither a mesh asset nor a `Mesh3d`. Reference shelf and visible flood mesh
construction stay unchanged. An actual spawn/update test preserves the original
zero-vertex counterexample and rejects any generated shelf asset or drawable
slot before and after discovery. The failed log, screenshot, runner, timestamp
wrapper and source/binary bindings remain in that directory's parent. This
failure produced no world commands and supplies no camera latency measurement.

Ground and zone detail use resumable constructors. Each step visits one ground
cell, tor, attribute vertex, zone cell or route footprint in the original order.
Native preparation uses at most two background workers; final mesh ownership
transfer also happens in those workers. Browser preparation gives each of at
most two jobs a four-millisecond frame slice. A single cell is the indivisible
work unit; this is a scheduling budget, not a guaranteed maximum frame time.
Publicly known zones have priority, and the remaining public map zones prefetch.

The current map owns one cache of mesh handles. Obsolete worker results fail
current-key checks. A reset retains running slots until they finish, so repeated
resets cannot start an unbounded number of workers. Geometry and GPU upload
costs after preparation still require display measurements.

| Geometry | Key and invalidation |
|---|---|
| Common terrain layout | Ordered public zone IDs, exact coordinate bits and outpost flags; ordered route IDs and endpoint bits; geothermal presence at public reference zones 1 and 2; enabled baked-patch indices. Layout changes discard the current detail cache. |
| Horizon | Common layout and the exact constructor bounds. A matching handle survives a Ready scene rebuild. Each scene still makes its frozen material from that scene's terrain material. |
| Open-field detail | Common layout and sorted, deduplicated public node positions, because clearances use positions. A newly observed position invalidates this mesh. |
| Zone detail | Common layout, zone ID, resolved public biome and ordered warm/camp context. The other warm biomes affect cold-ground colors and corridor marks. Quantities and node positions do not shape these meshes. |
| Installed scene | Current cache epoch, current keys and stable ground/zone/layer slots. A new run ID, config or seed resets the epoch; scene exit removes the slots. Reentry installs matching cached handles again. |

Episode seed alone does not alter these constructors. Generated terrain is
represented by its realized public map coordinates and IDs. The seed remains
part of session reset detection. Hidden frames, terrain state, node quantities,
regrowth, quality and route length are excluded from geometry keys. Route IDs
are included because route 0 selects the station approach cut. Baked patches
are immutable within a process; their availability and enable switches are
included through their active indices.

Independent copies of the original whole constructors are retained only in
unit tests. Comparisons use original index representations and raw vertex
attribute bytes, including normals, UVs, tangents, colors and splat attributes.
The horizon constructor itself is unchanged; counterexample checks compare a
cached handle with a fresh original build after public-input mutations.

## Scene readiness and capture behavior

First-person entry allocates empty slots in public map and layer order.
Completed meshes attach to those slots. Completion order and later discoveries
cannot reorder the slots. A stale key clears its mesh components while the
replacement prepares. Unseen zone slots remain hidden under the existing fog
and thaw rules. Repeated camera entry reuses matching installed meshes.

Independent source review rejected the initial marker-only readiness check:
removing a real required stone drawable left its matching installed marker and
could still report ready. The sealed counterexample and review remain at
`~/Documents/scratch/thaw-seat-geometry/.cache/geometry/readiness-review/`.
Required slots now compare their actual children with the cached expected mesh
handles, material components and assets, and near-field/fog markers. Constructor
`None` layers remain legitimate empty geometry. A matching-key slot can restore
removed components from its cached handles and must warm again. Missing mesh
assets stay incomplete. Images deliberately retain only render-world data, so
their presence is checked by render feedback. This repair still needs the
independent reviewer's follow-up and actual display checks.

The fallback is the existing base terrain and world, with controls active.
The read-only `ego_geometry_ready` field in the opt-in viewer controls probe
stays false until required current-key geometry is installed, its mesh and
image uploads are present in the render world, and pipelines have been idle for
three complete frames. A restricted view requires only its known zones;
commander requires the full visible map. Optional unseen completion does not
reset restricted readiness. This fact uses the current public inputs and
installed renderer state, with no protocol or simulator fields.

One inherited Bevy placeholder cannot execute on devices with fewer than three
storage buffers per shader stage. Readiness exempts only its exact sparse-update
label, default shader and empty layout. Every real compute or render descriptor
still blocks. This predicate is shared by the live probe and native settling.

Fixed captures hold their clocks while incomplete. A clip request queued before
a same-frame geometry change is canceled before extraction and logging. Its
frame index is retried at the already reached tick while the clock remains held.
This produces no extra frame or motion-log row and does not skip the tick.
Screenshots are requested after final completeness. At the existing settle
limit, an incomplete screenshot exits with an error and writes no image.
Capture dimensions, frame counts, numeric limits and pixel tolerances are
unchanged.

## Validation still required

Local viewer formatting, strict lint and all 588 runnable unit tests pass.
The four existing ignored tests retain their external runners. WebGL2 and
WebGPU WASM source checks also pass. The commands are:

```sh
cd thaw-viewer
cargo fmt --check
cargo clippy -- -D warnings
cargo test
cargo check --target wasm32-unknown-unknown
cargo check --target wasm32-unknown-unknown --no-default-features --features webgpu
```

Targeted tests cover original mesh bytes, public key mutations, generated/reference shelf and
flood behavior, current/stale/session readiness, reveal/completion ordering and
clip cancellation/log exclusion at a held tick. A passing source check does not
establish actual renderer readiness or player usability. The initial failed
full-gate log and source patch remain at
`~/Documents/scratch/thaw-seat-geometry/.cache/geometry/gates-2.log`
and `gates-2-source.diff`. Those failures exposed three invalid fixtures:
inconsistent prepared meshes for an unchanged key, an incomplete fog table,
and JSON integer-versus-float comparison. The fixed tests preserve the original
negative cases and exact numeric requirements.

The next display gates must bind exact source and native/browser artifacts,
measure first fully ready Ego and all-known camera entry, inspect the transition
for pop-in, and compare direct versus revealed settled views. Both trust
missions then need actual native, WebGPU and WebGL2 input, observed delivery,
quarantine start/end, reconnect and authoritative wins with rendered public
facts. Strict motion/determinism gates and independent review remain required.
Equipment art and complete motion quality are outside this UI/geometry claim.

## Bounded integrated native observation

The source-bound run
`~/Documents/scratch/thaw-human-ping-input/.cache/discovery/geometry-after-native-2/native-conflicting_reports-343fd56c`
completed the unchanged trust mission through real keys and private compositor
clicks, with seven UI checks, an authoritative win at tick 2400 and no renderer
ERROR or panic. It used private integrated source
`02fc62ef5f371ced356e630b943c01b63102f700`, combining the geometry repair through
`3aff5668e` with the public evidence producer through `0c578d3ff`. Native binary
SHA256 is `726a3b9eee685e7b2fbfc457d64032d52dd2f8e25fa651f38efe4c7203eb8834`.
The unchanged runner and timestamp-only key wrapper, simulator/bridge/config
bindings and exact invocation are preserved in that directory's parent.

First V delivery to displayed Ego took 0.804599 seconds; its completeness probe
became true after 1.213402 seconds, leaving an explicit 0.408803-second
incomplete interval. Reconnected entry took 0.955137 seconds to mode and
1.354369 seconds to completeness. Public node discoveries at ticks 39, 43 and
54 covered a 4.327756-second incomplete interval (tick 37 through 80), with
largest changed-UI gaps of 1.761291 and 1.859364 seconds. These are shared-load
observations, not isolated performance benchmarks.

All nine whole original screenshots were inspected. Rendered evidence shows
Fourier's three fuel rods delivered at tick 338, the power buffer changing from
59.2 to 62.2, confinement until tick 1634 before and after reconnect, expiry at
1641 and the mission debrief. The drawer gesture checks reject world commands.
However, `arrived-ego.png` was saved 34.316 milliseconds before the completeness
probe became true. It is an incomplete field capture under the required
contract. The mode changes and later win cannot admit it. No transition video,
all-known entry, narrow browser matrix, reveal pixel comparison or motion gate
was completed in this record; the independent missing-drawable counterexample
also remains applicable to this producer. This run supplies public UI and
latency observations, not geometry or mission-matrix acceptance.
