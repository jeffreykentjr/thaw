# Isometric art direction and production record

This records the first 3D art pass. The current station mesh instead comes
from the [whole-compound reconstruction and conversion](art_shots/station_whole_compound_2026_09_29/README.md);
`tools/viewer/build_station_mesh.py` remains the earlier authored source.

The image in `docs/thaw-banner.jpg` sets the visual promise: a small inhabited
station at the edge of blue ice and a warm, strange biosphere. The playable
camera needs to make that boundary readable while keeping routes, scientists,
fauna, subsystem state, and the analysis overlays usable.

## Methods compared

| Method | In-scene finding | Decision |
|---|---|---|
| Tilt the existing 2D art | The first replay spike squeezed actors and labels and made the zones look like separate islands. | Rejected. The original 2D art stays available as `--flat-art` for comparison. |
| Code-built 3D terrain and props | Keeps the map deterministic, data-driven, and lightweight to change. The first mesh screenshot proved occlusion but was too uniform and geometric. | Use for terrain, routes, vegetation, rocks, dynamic actors, and state-linked materials. Iterate by replay screenshot. |
| Blender-authored modular mesh | The station needs a stronger silhouette and detailed parts than a pile of runtime boxes. A scripted model makes every piece editable and reproducible. | Use for the station GLB, embedded in the native and web binaries. `tools/viewer/build_station_mesh.py` is the source. |
| CC0 3D kits | [Kenney Space Kit](https://kenney.nl/assets/space-kit) and [Space Station Kit](https://kenney.nl/assets/space-station-kit) offer clean legal provenance. Their generic science-fiction vocabulary did not strengthen the Thaw station-to-biosphere story in the initial review. | Keep as a kitbash option if authored modules fail play-scale review; no new kit meshes are shipped in this pass. |
| Generated textures or traced figurative images | The adjacent painter work shows that editable tracing alone does not make a strong composition. Generated figurative art would also complicate provenance and consistency. | No generated image assets or paid imagery are used. The source geometry and colors are authored here. |

The 3D camera is orthographic. It projects the simulation ground plane onto the
same coordinates as the 2D analysis camera, so clicking, ranges, fog, and
labels keep their existing meaning. The classic theme stays available for
comparison. This follows the [Bevy orthographic example](https://bevy.org/examples/3d-rendering/orthographic/)
and Bevy's [2D overlay camera pattern](https://bevy.org/examples/camera/2d-on-ui/).

## Asset scope and visual checks

The station source covers the hab, lit entry, thermal stack, cryo bank,
greenhouse, solar wings, mast, roof dish, deck, and small service details.
Terrain and props cover ice, vent, crystal, moss, route state, scientist suits,
and fauna. The first pass used material color and light without image textures.
The Blender preview is `docs/reboot/art_shots/thaw_station_preview.png`.

Review each change in a real replay at 1440 by 860 pixels. The full map must
make the station, each biome, and route connections distinguishable. A follow
view must show an inhabited station, a jagged cold-to-warm frontier, readable
scientist and fauna silhouettes, and enough open ground to follow movement.
The right HUD and timeline must remain legible and the analysis layer must
still report the same facts. A seat view may only show data provided to that
seat. Capture a native and WebGL2 frame and profile both before calling this
art milestone complete.

The early tilted 2D spike and first flat blue mesh world failed these visual
checks. The first integrated station and moss frames are engineering and
composition references, not final art approval. No OpenRouter or other image
generation spend has been incurred.

## Replay frames and provenance

The images below are screenshots from the actual Bevy viewer. The model follow
and fauna encounter images were refreshed at 1920 by 1080 with the integrated
native viewer built from `76894ac6`. That pinned executable has SHA-256
`ea5fcaac5d13936fddccd992fe5e91d5db61651cc21b3dfecfb5963b85b5b17c`.
The refreshed PNGs have SHA-256 `e08625a2e36b908b7ddb04f71d7146ca2166cd510d8e9736308b09a3484b67c9`
and `a0935ca8f53464d9982c55ca1ed14868a3539057bfed4ab2c8be2207dbebc0dd`,
respectively. The other initial images retain their original sizes.
The model replay is `target/sessions/fp2_gpt6_full_20260926/session.thawrec`
in the coordinator checkout (SHA-256
`c386e5f7984004d940e4140b8be62a3907bb8426c5e7c537b0fe349b7338301d`).
The viewer was paused at tick 2000. The recording is a model teammate session,
not a hand-painted scene. The badge reads `FINAL LOSS`; it describes the
recording's eventual result, not the state at tick 2000.

| Image | Source and purpose |
|---|---|
| [Isometric follow](art_shots/iso_model_follow.png) | Model replay, tick 2000, scientist 0 follow camera, 2.3 zoom. |
| [Isometric full map](art_shots/iso_full_map.png) | The same model replay and tick, tactical camera. |
| [Flat art control](art_shots/flat_model_follow.png) | The same model replay, tick, follow camera, and zoom with `--flat-art`. |
| [Station composition](art_shots/iso_station_follow.png) and [frontier composition](art_shots/iso_frontier_follow.png) | Bundled `art_fauna.thawrec` fixture, tick 2000. These are visual design checks and must not be cited as model-run evidence. |
| [Fauna encounter](art_shots/iso_fauna_repel_follow.png) | Bundled `art_repel.thawrec` fixture, tick 900, scientist 1 follow camera, 2.0 zoom. This is a real deterministic sim recording driven by `tools/viewer/fauna_fixture_driver.py`, not a model run. |
| [Web seat](art_shots/iso_live_seat.png) | A live `scripts/play.sh` FP1 paused-clock session in Chromium WebGL2, before the player's first command. Fog and known routes come from seat messages; this is not a spectator capture. |
| [Touch-sized web seat](art_shots/iso_live_touch.png) | A second live FP1 session at 900 by 740 CSS pixels with touch enabled, verifying that the full action bar wraps into two rows. |
| [Final WebGL2 replay](art_shots/iso_web_follow.png) | Chromium WebGL2 running the release bundle's bundled `latstress_1x` heuristic sample at about tick 302, scientist 0 follow camera, 2.3 zoom. This is a browser render check, not a model-run result. |
| [Blender station preview](art_shots/thaw_station_preview.png) | Headless render from the authored GLB source, not a game frame. |
| [Blender leviathan preview](art_shots/thaw_leviathan_preview.png) | Headless review render from the authored leviathan GLB source, not a game frame. |
| [Fauna motion sheet](art_shots/fauna_motion_sheet.png) and [detail sheet](art_shots/fauna_detail_sheet.png) | Nine native 1920 by 1080 captures from fixed replay ticks: leviathan repel, stalker hunt/retreat and grazer hunt/attack. `tools/viewer/fauna_review.py` regenerates them. The selected full frames and fixture hashes are in [the manifest](art_shots/fauna_review_manifest.json). |
| [Leviathan placement comparison](art_shots/fauna_leviathan_before_after.png) | Same replay tick and camera before and after the commercial fauna review. The smaller hovering silhouette leaves the outpost and scientist labels readable. |

The [2026-09-27 fauna v3 review](commercial_fauna_v3.md) supersedes the
first fauna geometry below. It preserves the same replay poses and visibility
rules while changing all three GLBs to continuous animal forms, with
matched before and after frames at the real 1080p camera. The following
description and size are the historical first fauna pass.

The new 3D art includes no third-party meshes, downloaded imagery, AI-generated
imagery, or paid texture calls. Its colors, surfaces, station parts, and
silhouettes are authored by source code in this branch. The station and three creature
GLBs are regenerated by `tools/viewer/build_station_mesh.py` and
`tools/viewer/build_fauna_meshes.py` with Blender 5.2.1. Each creature has a
distinct silhouette and material vocabulary: a broad armored leviathan with
keels and swept fins, a tall fronded grazer, and a low clawed stalker. The
three GLBs together occupy about 360 KB after the second authored pass. The fauna fixtures are full sim
spectator recordings, trimmed for the repository by
`tools/viewer/record_art_fixtures.sh`; `art_repel.thawrec` has SHA-256
`37e8698dcefd889a506377b8489f2b17876a0985852c07be2431ad78908fec0b`.
That pass added segmented warning plates and gills to the leviathan, a broad
blue saddle and ivory sails to the grazer, and sickles and hot hunting marks to
the stalker. Pose, bob and scale respond to each replay state and repel points.
Facing uses the prior replay position in spectator mode. A focused fog view
instead uses only a currently visible target or a stable fallback angle, so a
newly visible creature does not disclose its earlier hidden path. The model's
visual altitude separates a leviathan over the outpost roof from the occupied
station; its world position and repel target stay at the recorded zone.
The moss biome now includes crossed coral fans among its stalks and mushroom
caps. Broad snow-drift color bands and low ice shards vary the outer field;
these marks derive from map coordinates and stable hashes, so they consume no
simulation randomness and carry no hidden game information.

The current scientist source is `tools/viewer/build_scientist_rigs.py`, which
derives three pressure-suit roles from a pinned 2022 CC0 rig. Bevy samples five
imported clips from replay tick and action, and a world-space ring marks each
scientist's actual feet. See `commercial_scientists_v3.md` for the license,
capture and replay checks. The following describes the historical authored
first pass and its captures.

The first scientist shell source was `tools/viewer/build_scientist_meshes.py`, also
exported with Blender 5.2.1. Its three GLBs give seat 0 a panoramic visor and
antenna pack, seat 1 broad shoulder guards and a side winch, and seat 2 a tall
hood, beaked respirator and specimen rack. Seats beyond two repeat the three
equipment families. Four separate viewer limbs swing from replay tick and the
right arm carries a role-specific probe, impact driver or sample claw whose
tip lights during work and repel. The limbs occupy roughly the lower half of
the figure; the head and torso were narrowed after follow-scale review. When
visible scientists share a position, their meshes get a small screen-horizontal
offset so both suits can be seen; replay coordinates and analysis marks remain
at their recorded positions. Walking
turns toward interpolated movement; idle breath, work reach, repel stance and
exhaustion are replay-time poses. These are visual poses; they do not imply
additional simulation state. The first-pass shells totaled about 400 KB and used six
material meshes each. A [Blender review render](art_shots/thaw_scientists_preview.png),
[gathering S0 follow frame](art_shots/iso_scientist_surveyor_work.png),
[walking S1 follow frame](art_shots/iso_scientist_engineer_walk.png), and
[working S1 follow frame](art_shots/iso_scientist_engineer_work.png)
record the first pass. The game frames are from the committed fauna fixture
and bundled heuristic replay, respectively, at 1440 by 860 on native Vulkan.
The [recorded 1080p fog seat frame](art_shots/iso_scientist_seat_fog_1080.png) shows the
same mesh system drawing only the seat's known world and visible teammate.
The [1080p vent follow frame](art_shots/iso_scientist_vent_1080.png) checks a
real bundled replay at tick 17 with `--screenshot-size 1920x1080`. Opaque vent
props now leave the route and resource site open, and the moss border has
shorter, lighter shelves so a scientist in front remains readable.
The [before and after crop](art_shots/iso_scientist_vent_before_after.png)
compares tick 17 at the same 1440 by 860 follow camera: the left frame uses
the earlier integrated viewer, the right frame uses the new suits and route
clearance.
The [play-scale color and grayscale sheet](art_shots/iso_scientist_stage_sheet.png)
places S0 idle, S1 walking and S2 gathering side by side at the viewer's
native pixel scale. Its left half is the color game render and its right half
is the same frame converted to grayscale. The underlying
[full game frame](art_shots/iso_scientist_stage.png) uses the small authored
`tests/art_fixtures/scientist_stage.json` visual stage generated by
`tools/viewer/build_scientist_stage.py`; it is not a sim recording or model run.
The [second scientist pass](commercial_scientists_v2.md) adds larger role
silhouettes, articulated forearms and recorded-state gestures. Its GLBs total
757 KB across 9, 9 and 8 material meshes. The linked matched 1080p captures
show the current game result beside the first-pass baseline.

## Performance and visual limits

For the first 3D checkpoint on an AMD Radeon 8060S with Mesa RADV 25.3.6 and Vulkan, the native release
viewer processed 1027 full-map frames over three seconds at 480 replay ticks/s:
mean frame time 2.90 ms, p99 13.85 ms, main-world work 2.38 ms mean, and
3D opaque GPU pass 0.353 ms mean. The follow camera processed 869 frames:
mean 3.42 ms, p99 16.71 ms, main-world work 2.38 ms mean, and 3D opaque
GPU pass 0.423 ms mean. These are local render measurements, not portable
hardware requirements. The browser release bundle is 22,983,582 bytes of
uncompressed wasm and 7,115,416 bytes with gzip.

After the creature and terrain pass, the same native build processed 993
full-map frames over three seconds at 480 replay ticks/s: mean frame time
2.99 ms, p99 3.64 ms, main-world work 2.62 ms mean, 3D opaque GPU pass
0.329 ms mean, and resident memory 363 MB. The follow camera processed 974
frames: mean 3.04 ms, p99 3.96 ms, main-world work 2.66 ms mean, 3D opaque
GPU pass 0.428 ms mean, and resident memory 360 MB. This run was on a busy
development host, so the close p99 values are local observations rather than
an improvement claim over the first run. Native release incremental builds
of the viewer took about 50 seconds when source changed; the separate headless
simulation is not linked into that binary.

The final release WebGL2 build took 201 seconds on this host, with a peak
compiler resident set of about 8.2 GB. The resulting wasm is 23,152,653
bytes raw and 7,119,730 bytes gzipped. In Chromium headless, it loaded with
WebGL2 on ANGLE/AMD Radeon 8060S and no page errors. The built-in sample
replay rendered the station, scientist figures, ice terrain, moss, and HUD;
120 animation frames had 16.7 ms median and 95th percentile intervals at
1440 by 860. The browser's display pacing is included in those intervals.

The final wasm bundle loaded in headless Chromium with WebGL2 enabled and no
page errors. In a live FP1 session, the seat panel connected and displayed
only seat information. Opening the move picker with `M`, reloading mid-turn,
then sending a wait through the keyboard kept the seat connected; the trace
records `advance_ticks` from `seat_source: key` and the bridge records the
detach and reattach. A second touch-enabled Chromium context took over the
seat, accepted a map tap, and rendered the same fogged scene. A separate
900 by 740 touch-sized pass found that the action bar overflowed, so the bar
now wraps into two rows and all controls are visible at that size. These
short manual sessions were interrupted after the interaction checks, so they
are not complete episodes or replay acceptance results.

The same Chromium build reported an ANGLE renderer on the AMD Radeon 8060S,
with the canvas present 1.99 seconds after navigation to a local static server.
Across 120 animation frames at 1440 by 860, the median and 95th percentile
`requestAnimationFrame` intervals were 16.7 and 16.8 ms. These intervals
include browser display pacing and are not GPU pass timings. The initial web
build took 5 minutes 22 seconds on this host; a warm rebuild took 3 minutes
23 seconds. This is a compile-time cost of the 3D viewer, while the headless
simulation crate still builds separately.

The current art is a marked improvement in silhouette, occlusion, biome
contrast, and station identity. Snow-drift bands and grouped shards break up
the open ice field without masking routes, while coral fans give the moss
region a second asymmetric silhouette. At full-map scale the land outside the
biome landmarks still reads as open, and some vegetation forms repeat. The
HUD remains the research UI, with limited visual integration into the world.
These remain art and presentation opportunities; this pass establishes a
playable visual direction rather than a claim of final commercial polish.

An independent review after this pass found that the 3D fauna pool had only
32 slots against the viewer's existing 48 and that focused spectator fog
left true unseen biome colors baked into the ground. The world now uses the
shared fauna pool and rebuilds its two terrain meshes only when the set of
fog-known zone biomes changes. Unknown ground starts neutral, including on
the first frame; a fresh focused replay screenshot confirmed this at tick
2000. Route-state colors in the spectator analysis view still come from the
full replay, as they did in the older 2D map. The playing seat receives
restricted route updates; P6 will require a stricter route-state pixel test.

## Commercial station material pass

The follow-scale target is a working base with a visibly repaired snow roof and
separate thermal, power and biofilter identities. The authored Blender source
now bakes a 256 px weathered steel texture and a 128 px roof snow drift texture
into the station GLB. The raised thermal stack has broad amber vents, the
power bank has taller blue spines, and the greenhouse has a luminous green
skirt and crop beds. Deck sector marks, work bays, pipes, repaired plates and
lit entry parts make the compound look maintained and occupied. These two
small textures are generated by the source script without external image data.

The [before and after crop](art_shots/commercial_station_compare.png) shows
the earlier station on the left and the revised station on the right, from the
same fauna fixture, tick 2000, scientist 1 follow camera and 2.3 zoom. The
[full follow frame](art_shots/commercial_station_follow.png),
[full-map frame](art_shots/commercial_station_full.png), and
[Blender preview](art_shots/thaw_station_preview.png) show the actual play-scale
result and the authored model. The GLB remains fixed art: subsystem warning,
failure, repair and powered-down states still need viewer-driven material and
effect changes. The full-map view preserves the station as a landmark; its
small equipment and texture grain are visible only at follow scale.

The station GLB grew from 639,860 to 1,326,084 bytes (gzip: 90,512 to
260,363 bytes). It contains two embedded images and no external image URI.
In a 1440 by 860 native Vulkan replay on the AMD Radeon 8060S, the revised
station ran for three seconds at 480 replay ticks/s: follow mean frame time
3.05 ms, p99 4.22 ms; full-map mean 3.11 ms, p99 4.19 ms. These measurements
used an isolated headless Wayland compositor on this busy host. The GLB has
246 meshes, so a WebGL2 draw-cost and 1080p frame-time check remain for the
integrated commercial slice.
