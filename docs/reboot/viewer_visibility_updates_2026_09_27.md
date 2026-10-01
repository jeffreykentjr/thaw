# Viewer static visibility and material update audit, 2026-09-27

This audit isolated repeated Bevy change-detection writes in the isometric
viewer. The guarded-write candidate was rejected and all runtime edits were
reverted after an eight-sample native A/B. No replay, simulation, asset,
camera, geometry, fog policy, or world-residency change was retained.

## Boundary and change

Bevy's camera frustum excludes offscreen mesh draw work. The viewer still
keeps its embedded GLB bytes, decoded scenes, props, and one continuous public
terrain mesh resident after `ViewState::Ready`. The earlier complete-recording
fauna-pool change reduced unused scene roots; this trial concerns per-frame
updates of the remaining world.

`iso_world::update_world` writes every `IsoRegion` root's
`Visibility` on every update, even when the fog table was unchanged. It also
calls `Assets<StandardMaterial>::get_mut` for each route on every frame, even
when its terrain and accessibility stayed the same. `hide_flat_art` similarly
rewrites already-hidden 2D fallback entities. The candidate processed static
region roots only when `FogView` changed, wrote a visibility value only when
different, and acquired mutable route material access only when color or
emissive value differed. The fallback loops likewise wrote only on a change.
Live and seat fog transitions flowed through `compute_fog_view` before
`update_world`; the trial cached no visibility independently of that resource.

## Fixed-view pixel check

Baseline source: `57ddb828`. Baseline release binary SHA-256:
`0332a775730b88667962245ccad117eb8b5948167697473ceece19c756406e21`.
Candidate release binary SHA-256:
`ce3c079b77071c9c44724c4972a70e689451704584fb80608818546185976943`.
Both were built with the same `release` profile and runtime on the AMD Radeon
8060S Vulkan machine. The full and follow replay captures use
`tests/art_fixtures/art_fauna.thawrec` at tick 2000; the restricted seat
capture uses `tests/seat_fixtures/session_fog_r60.jsonl` at sequence 3244.
All are 1920 by 1080 with 120 warm frames.

| View | Baseline and candidate PNG SHA-256 |
| --- | --- |
| Full map | `5a29652bfdbe9b2ff98d98cba0f2abd9cc3d07f1474ca7036915a9dffa59fd31` |
| Follow seat 0, zoom 2.3 | `f4f9b2a6f86c829b638896d8a8f195dd61cbda9b8fa697e9d11526dd6790e9d7` |
| Restricted seat, sequence 3244 | `93ec5006d99785adc4e89504aa050aa5a1dd10cbdcece12423dcb5d09b624256` |

At additional seat sequences 27 and 1200, baseline and candidate PNG files
matched byte for byte, with respective SHA-256 values
`f5e9eec8f75b3c851018eea367b8f5ad00b98ec39619da7f70abe9bfa3ec0e72`
and `2de2de08c1b8632db4872b632945a3d94ce3e24b0e08a430e0c5751885270417`.
At late sequence 6203, the PNG file hashes differed, but decoded RGBA pixels
were exactly identical (no bounding box in the image difference). This is a
PNG byte-encoding difference, not a visible fog difference. Sequence 1 was
not captured because it precedes a drawable seat state.

## Native cost

Each trial played the same fauna replay from tick 2000 in follow view at
480 replay ticks per second for up to four wall seconds. The machine sampled
the baseline and candidate in ABBA then BAAB order, with no viewer build
during capture.
The native `--frame-stats` instrument reports frame wall time and main-world
CPU work as per-frame mean and p99; render diagnostics report only a recent
moving average of individual GPU passes, not full render-world timing or p99.

| Trial | Frame mean / p99 (ms) | Main-world mean / p99 (ms) | RSS (MB) | Main 3D GPU pass average (ms) |
| --- | ---: | ---: | ---: | ---: |
| Baseline A | 3.11 / 14.29 | 2.69 / 13.38 | 527 | 0.667 |
| Candidate B | 3.02 / 14.28 | 2.61 / 13.34 | 508 | 0.630 |
| Candidate C | 3.05 / 14.24 | 2.64 / 13.12 | 533 | 0.623 |
| Baseline D | 3.18 / 14.29 | 2.72 / 13.41 | 524 | 0.617 |
| Candidate E | 2.97 / 14.41 | 2.58 / 13.48 | 530 | 0.663 |
| Baseline F | 2.86 / 14.02 | 2.46 / 12.92 | 525 | 0.618 |
| Baseline G | 2.96 / 13.89 | 2.56 / 13.17 | 525 | 0.623 |
| Candidate H | 3.03 / 14.32 | 2.63 / 13.32 | 531 | 0.654 |

The first ABBA suggested about 0.1 ms less main-world work. The second BAAB
reversed that result. Across all eight samples, baseline and candidate
main-world means average 2.608 and 2.615 ms; frame means average 3.028 and
3.018 ms. Tail and GPU-pass values overlap. RSS averages 525.3 and 525.5 MB,
within a 508 to 533 MB sample spread. The extra guards add code without a
repeatable runtime gain; they were not retained. These measurements make no
memory, speed, or frame-tail improvement claim.

## Bundle and scale decision

The trial changed no mesh, texture, GLB, or other embedded asset. The pinned native
binary is 179,832,384 bytes before and 179,768,832 bytes after; this small
link-size difference is not a browser bundle measurement. A browser bundle
size or WebGL2 performance benefit is not claimed. Because the trial was
reverted, the shipped browser bundle and scene-residency behavior are
unchanged by this decision.

If the world grows enough that offscreen props or terrain dominate resident
memory, split terrain and dressing into bounded chunks and evaluate lazy,
versioned asset bundles and distance LOD. Do this only with exact replay and
seat visibility gates, asset hashes in export provenance, browser loading and
moving-frame measurements, and a fixed game-camera visual comparison. This
small fixed world does not yet justify that change.
