# Browser asset packs for the viewer

Status: architecture plan only, 2026-09-27. No runtime or build behavior changes
are part of this note. The present world is small enough that a streaming
framework needs a measured reason to exist. The first target is browser
download size and conditional asset residency, while native replay and live
seat behavior remain the acceptance controls.

## Current load path and size

`thaw-viewer/src/main.rs` registers 16 GLBs and a 27,225-byte snow image via
`include_bytes!` and `EmbeddedAssetRegistry`; `art/iso_resource_site.rs` adds
the cryo GLB. Thus 17 GLBs are compiled into both the native executable and
the browser WASM. The `thaw_moss_colony.glb` file is present on disk but has no
viewer registration. Counts must distinguish files on disk from embedded
assets. `Trunk.toml` and `index.html` produce a single optimized WASM with no
separate art directory. The older 5.77 MB gzip human-seat figure predates the
isometric mesh art.

| Referenced GLBs | Bytes before PNG repack | Separate gzip estimate before repack | Use |
| --- | ---: | ---: | --- |
| Station and three scientist roles | 10,222,288 | 2,798,042 | Common scene, though exact roles depend on team size |
| Moss rocks and four trellis ages/forms | 8,915,124 | 8,504,839 | Moss regions, currently spawned even while fog-hidden |
| Three fauna species | 691,844 | 302,170 | Recording-dependent pool; live and seat retain capacity |
| Four transect structures | 622,448 | 174,186 | Only when `public_transect` finds a placement |
| Cryo outcrop | 155,932 | 42,625 | Only when a qualifying crystal node exists |
| **Embedded total, 17 GLBs** | **20,607,636** | **11,821,862** | Historical source tree before the accepted repack |

The repository had 18 GLB files totaling 20,986,676 bytes before repack;
the extra 379,040-byte Moss colony file was not embedded. Individual gzip
sizes are a directional estimate, not an additive prediction of a new WASM.
The accepted lossless PNG repack in PR #364 changed neither decoded pixels
nor scene geometry. The **current 17 embedded GLBs total 20,228,144 bytes**
(18 files on disk total 20,607,184 bytes), of which the Moss pack candidate
is 8,596,388 bytes raw and about 8,185,040 bytes when separately gzipped.
The measured delivered optimized browser WASM was **19,320,874 bytes gzip
before** and is **18,950,087 bytes gzip after** the repack, a 370,787-byte
reduction. These are distinct builds at the same viewer source. The latter
is the current baseline for any future external pack experiment. See
`viewer_asset_payload_2026_09_27.md` for build and image parity provenance.

The isometric plugin spawns the world at `ViewState::Ready`. Moss roots,
resource sites and fauna scenes receive handles before their fog visibility
changes, so hiding them does not undo the asset load. Bevy can cull their
draws by camera frustum and visibility, but the current one-piece terrain and
hidden scene roots do not provide region unloading or distance LOD. The
recording fauna pool is already sized from complete frames; live and seat
sources keep the larger pool because future arrivals are unknown.

## Two bounded stages

1. **Externalize before changing when scenes load.** Keep native embedding
   initially. In the browser build, move the Moss family into one versioned
   external pack first. It is the largest optional family and gives a clean
   no-Moss episode control. Use content-addressed filenames and a small
   catalog digest pinned to the viewer build. Trunk can copy files, but its
   `copy-dir` output is not content-hashed automatically. The loader must
   verify each pack's SHA-256 before handing GLB bytes to Bevy. Finish
   verification and loading before entering `Ready`; otherwise a temporarily
   empty scene changes captured pixels. This first stage can reduce initial
   WASM transfer and make art independently cacheable. If it still requests
   every pack on `Ready`, it cannot claim lower total transfer or decoded
   memory. Measure that distinction explicitly.
2. **Load conditionally only after the first stage is exact.** Choose packs
   from public replay/scenario facts, or from information that the focused
   seat has already received. Give each optional scene root a scoped handle
   so a later unload is possible when no loaded region or replay frame needs
   it. Keep the station, required scientist roles and snow available before
   play. A spectator replay can plan from its public map and complete frame
   sequence. A live seat cannot use spectator truth to predict its next
   discovery. It may prefetch a content-neutral potential set before controls
   become active, or request a pack only after the restricted observation
   reveals the relevant content. The pack name, request time and response
   size are observable; they must not disclose hidden biomes, fauna or nodes.
   Loading after a discovery must not stall the simulation command clock or
   silently omit an expected visible entity. If these constraints cannot be
   met, keep that pack eager for live seats and take the replay-only gain.

Use the same logical asset names on native and browser. Prefer a small
browser-only fetch-and-verify adapter at the asset boundary to rewriting the
renderer. The existing `embedded://` paths provide a native fallback.
Avoid pinning assets by an unversioned directory name: a cached old GLB and
new WASM can otherwise compose a frame that no release produced. A catalog
contains schema version, content hashes, byte lengths, and logical paths;
blob URLs carry hashes and can have immutable cache lifetimes. Activate a
catalog atomically with its viewer build and resolve URLs relative to the
page base path. A cache hit still must resolve to the expected digest.

## Replay, offline use and migration gate

The simulator state and witness hashes are independent of art. A rendered
replay or LeRobot frame needs additional provenance: viewer source/build
digest, catalog digest, every loaded pack digest, camera, resolution, tick,
and fog/seat projection version. Capture waits for verified assets, then
records the hashes. A null counterfactual pair must use the same catalog and
produce the same frames; an unavailable or wrong-hash pack is an explicit
export failure, never a substituted blank object. Native export can retain
embedded assets while the browser migration is proved.

For browser offline use, a previously cached, hash-matching pack may load;
a missing pack shows a clear retry or use-classic option before the live
seat connects or the replay capture begins. Do not silently render holes.
The existing classic view uses the same restricted seat messages and command
vocabulary; any fallback must preserve that boundary and identify its visual
mode in capture provenance.

Promote the first pack only with paired native and WebGL2 full, follow,
restricted-seat and fog-transition frames at fixed ticks, including a
no-Moss episode and a Moss episode. Require exact decoded-frame equality
after load, a request trace that shows no hidden-seat disclosure, offline
and wrong-hash failure checks, and a reproducible replay/export bundle. For
performance, report cold and warm bytes until first interactive frame and
total session transfer, cache-hit rate, start-to-ready time, native RSS and
browser heap/GPU memory, plus moving-frame mean and p99. The no-Moss case
should save at least 5 MB of cold total transfer before promoting conditional
loading; a split with no meaningful transfer or resident-memory benefit stays
an archive-only trial. No new per-frame CPU work or live-seat clock delay is
accepted without a measured payoff.

Sources: `thaw-viewer/src/main.rs`, `thaw-viewer/src/art/mod.rs`,
`thaw-viewer/src/art/iso_world.rs`, `iso_richness.rs`, `iso_dressing.rs`,
`iso_resource_site.rs`, and `docs/reboot/material_unification_2026_09_27.md`.
Bevy 0.19 documents [asset sources](https://docs.rs/bevy/0.19.1/bevy/asset/struct.AssetPlugin.html)
and [web loading](https://docs.rs/bevy/0.19.1/bevy/asset/io/web/struct.WebAssetPlugin.html);
Trunk documents [copy-dir without hashing](https://github.com/trunk-rs/trunk/blob/main/guide/src/assets/index.md).
