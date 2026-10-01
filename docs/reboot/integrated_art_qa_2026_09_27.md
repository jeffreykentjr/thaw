# Integrated viewer art QA, 2026-09-27

The reviewed base was `reboot/manifesto` at `c4fd693b`, with the rigged
scientists and the authored cryo outcrop integrated. Captures used the actual
Bevy 0.19 viewer at 1920 by 1080 on the AMD Radeon 8060S. The replay and seat
fixtures are art and interaction checks, not model evidence.

The native [full map](art_shots/cryo_outcrop/full_after_1080.png),
[scientist stage](art_shots/commercial_scientists_v3/stage105.png), and
[cryo follow and seat views](art_cryo_outcrop_spike.md) reproduced on the
integrated branch. The three scientist meshes loaded and posed without GLB or
animation errors. The cryo outcrop was visible in the seat's current view at
sequence 1820 and absent when only remembered at sequence 2104. The source
fixture is `thaw-viewer/tests/seat_fixtures/session_fog_r60.jsonl`.

The live `scripts/play.sh` seat revealed that the station roof covers the
controlled scientist at the initial Outpost turn. The [before frame](art_shots/seat_roof_marker/before_1080.png)
shows only the small S0 label. A seat-only [YOU / ACTIONS badge](art_shots/seat_roof_marker/after_1080.png)
now sits over the roof, anchored to the controlled scientist's screen position.
Clicking it opens the existing [HERE action list](art_shots/seat_roof_marker/clicked_1080.png).
The badge appears only while the controlled scientist is in the outpost zone,
is hidden during route travel and elsewhere, and is not drawn in read-only
seat captures. It derives the position from that seat's synthetic replay and
uses only the seat's own zone and location fields for visibility. Teammate
state is not consulted. The normal map and keyboard actions are unchanged.

In a live Chromium WebGL2 session with an assigned16 clock and a scripted
teammate, the badge click opened HERE, page reload reattached to the same
seat, and `M` followed by a zone-6 click sent `move_to {"target_zone":6}`.
The right panel showed its receipt at tick 17. There were no page errors,
failed requests, GLB errors, or animation errors. Chromium logged its
preload-integrity notice and one missing favicon; neither affected the game.
The reviewer stopped these short sessions after the interaction checks.

The integrated release bundle loaded at 1920 by 1080 in Chromium WebGL2 on
ANGLE/AMD Radeon 8060S. Over 120 animation frames, median and 95th
percentile `requestAnimationFrame` intervals were both 16.7 ms in the bundled
sample replay. These include display pacing. The wasm was 35,793,789 bytes
raw and 13,290,677 bytes gzipped. Its first integrated build took 339 seconds
and peaked at 8.45 GB compiler resident memory; the small badge rebuild took
203 seconds. This is a substantial download increase over the previous
23.15 MB raw, 7.12 MB gzipped isometric checkpoint, largely concurrent with
the rigged GLBs and glTF animation support.

Native Vulkan frame stats at 1920 by 1080 on `art_fauna.thawrec` from tick
2000, at 480 replay ticks per second, were 2.96 ms mean and 4.56 ms p99 for
the full map (3D opaque GPU pass 0.717 ms, resident 476 MB), and 2.99 ms mean
and 4.99 ms p99 for the follow camera (GPU pass 0.733 ms, resident 478 MB).
These are local measurements on a shared development host. The native release
viewer build took 54 seconds and peaked at 3.62 GB compiler resident memory.

The integrated viewer test initially failed because the new
`mesh/thaw_cryo_outcrop.glb` had no `assets/LICENSES.md` row. The coordinator
fixed the row separately as `ad0d3ab1`; with that row present, all 215 viewer
tests passed and one remained ignored. Viewer Clippy and formatting passed.
