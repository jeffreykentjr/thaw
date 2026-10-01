# Scientist readability pass, 2026-09-26

This is the second authored character pass in the grounded illustrated 3D
program. At 1080p follow scale, the three scientists should read from a
different head, shoulder, pack and tool silhouette before a player reads their
seat color or HUD label. The source is
`tools/viewer/build_scientist_meshes.py`; Blender 5.2.1 exports the three GLBs.
The source uses only authored geometry and materials. The asset ledger in
`thaw-viewer/assets/LICENSES.md` records them.

S0 now has one offset sensor mast, a folded survey wing, a wider reflective
visor and map panels front and rear. S1 has a low hardhat, asymmetric side
winch, broad guards and a vented power pack. S2 has a taller hood and
respirator, shorter shoulder sails and illuminated specimen rack. The three
GLBs total 757,104 bytes and export as 9, 9 and 8 material meshes. This is
larger than the first pass and remains below 1 MB of source mesh data.

The viewer now joints each forearm at the elbow. Replay tick drives walking
gait, gathering, processing, depositing, building, repairing, repelling,
exhaustion and idle. Recent successful message and quarantine actions get a
brief gesture when recorded in that scientist's own outcome. A visible cargo
pod follows the recorded inventory. These are visual projections of existing
actions and state. No simulation or controller behavior changed. The focused
seat can show only its own inventory and teammates already visible to it.

## Fixed visual review

The [matched stage comparison](art_shots/commercial_scientists_v2_compare.png)
uses the authored `scientist_stage.json` at tick 105, 1920 by 1080, follow
camera on S1, zoom 4. It places S0 idle, S1 walking, and S2 gathering on open
ice. The [full stage frame](art_shots/commercial_scientists_v2_stage.png) is
available for pixel-level review. The
[four-tick walk strip](art_shots/commercial_scientists_v2_walk_strip.png)
shows S1's actual tick-driven stride and elbow swing at ticks 100, 103, 106
and 109. The
[vent replay frame](art_shots/commercial_scientists_v2_vent.png) is the bundled
heuristic replay at tick 17 with S0 and S1 gathering, the same camera and
resolution. These frames were captured in the native viewer on the AMD Radeon
8060S using Vulkan, with the replay paused and 120 frames allowed for GLB
loading. The stage is an art fixture, not a model episode or research result.

The comparison shows larger role cues on S0 and S1. The improved elbows and
gather pose remain subtle at full-map scale, where the HUD label and seat color
still carry identity. The current limb kit is stylized and rigid; it does not
yet have a human-quality walk cycle, cloth motion or face animation. Those
remain coverage gaps for later character work.

Capture recipe, from `thaw-viewer/`:

```
BIN=/absolute/path/to/thaw-viewer
$BIN --replay tests/art_fixtures/scientist_stage.json --at-tick 105 \
  --paused --camera follow --follow 1 --zoom 4 \
  --screenshot-size 1920x1080 --wait-frames 120 --screenshot stage.png
$BIN --at-tick 17 --paused --camera follow --follow 0 --zoom 4 \
  --screenshot-size 1920x1080 --wait-frames 120 --screenshot vent.png
```

`cargo fmt --check`, viewer Clippy with warnings denied, focused `cargo test
art::`, and native release build passed in this worktree. A 1080p browser
profile and first-session play review belong to the integrated milestone.
