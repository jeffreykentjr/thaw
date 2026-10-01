# Organic engineer suit: accepted partial character pass

The engineer (Scientist 1) now uses a formed pressure suit with a continuous
torso, adult limb mass, a built-in service pack, and a rose role color. The
existing five skeletal clips drive the new mesh. This replaces the visible
engineer GLB only; simulation, observations, fog, camera, and controls did not
change.

## Matched native review

| 900 by 740 view | Previous asset | New asset | Finding |
| --- | --- | --- | --- |
| Scientist 1 follow, authored walk stage, tick 220, zoom 4 | [before](before_follow.webp) | [after](after_follow.webp) | Formed torso, pack and limbs read more clearly; rose distinguishes the engineer from the yellow surveyor. |
| Restricted Scientist 0 seat, free scripted fixture `session_fog_r60.jsonl`, tick 1872 | [before](before_seat.webp) | [after](after_seat.webp) | Scientist 1 is a visible teammate at Zone 3. The improvement is small because that seat camera renders the teammate at roughly 24 pixels tall. This is not proof of an S1-owned seat at that scale. |

The [normal-speed 120-tick/s walk sample](engineer_walk_120tps.mp4) uses the
same 900 by 740 follow camera, ticks 100 to 220 of the authored stage, and 15
captured frames per second. It is a visual motion sample, not a historical
episode or an animation-quality benchmark. The source [tick 100](walk_100.webp),
[tick 140](walk_140.webp), and [tick 180](walk_180.webp) frames show limb
articulation at separate phases. Idle, Interact, Punch_Right, Walk, and Wave
remain in the GLB and loaded in the native viewer without animation errors.

This is a character-form milestone, not a complete commercial character pass.
The high follow zoom helps, but a normal or seat camera still makes finer suit
detail subpixel; hand-to-tool contact and an expressive action set remain open.

## Source and provenance

The mesh and material atlas came from the [original Thaw suit concept](../../art_concepts/scientist_engineer_organic_target_2026_09_28.png)
(SHA-256 `ed2574c6de60f4ce61a642ded8bddaf3aa78b6db3f2e20fc95dd1574a27ca566`),
reconstructed locally with the pinned TRELLIS.2 Vulkan pipeline described in
the [Moss family record](../trellis2_moss_family/README.md). No downloaded
character mesh or image is in this asset. The raw 141,300-face GLB is not in
Git (SHA-256 `5b4741e2ed2d32384ab313b2756d10d2b061254e99932b02de85205e0e71cd63`).
Generation used this command with the locally installed model cache:

```sh
trellis-cli --image docs/reboot/art_concepts/scientist_engineer_organic_target_2026_09_28.png \
  --output RAW.glb --models MODELS_DIR --backend Vulkan --require-gpu \
  --res 512 --seed 42 --steps 12 --atlas 1024 --tex-res 512 --webp off --dump-bg
```

Blender 5.2.1 normalized the generated mesh to 1.82 m and reduced it to
42,390 triangles. Six nearby donor skin samples per generated vertex transferred
the existing CC0 [Quaternius Astronaut](https://poly.pizza/m/3hC2i0CTuO)
engineer armature's four strongest weights. Inverse skinning at the donor idle
pose restored the generated suit shape before its five clips were exported.
The rose treatment is a mesh corner-color attribute, not an edited generated
bitmap. The [editable Blender source](../../../../thaw-viewer/assets/mesh/thaw_scientist_engineer_organic.blend)
contains that mesh, material, rig, and clips. The
[export script](../../../../tools/viewer/export_scientist_engineer_organic.py)
rebuilds the shipped GLB byte for byte from this source:

```sh
blender -b --python tools/viewer/export_scientist_engineer_organic.py -- \
  thaw-viewer/assets/mesh/thaw_scientist_engineer_organic.blend \
  thaw-viewer/assets/mesh/thaw_scientist_engineer.glb
```

The GLB is 4,958,888 bytes, versus 1,632,328 bytes before this pass. It uses
one skinned mesh and five clips. The original input concept and Thaw edits use
the repository license; the inherited donor rig is CC0. TRELLIS.2 code and
weights are MIT; its DINOv3 image encoder has separate terms, including a
research-publication acknowledgement condition, as recorded in the Moss
family provenance. Model weights are not bundled.

## Checks

- Re-export from the committed Blender source matched the shipped GLB byte for
  byte (SHA-256 `c54d9ce6f666a3da147537c2e3ee836c5cf03c8627d3db39789c8196d7367f5a`).
- Native viewer and `wasm32-unknown-unknown` `cargo check --locked` passed with
  Rust 1.98.0. The local native check used the Wayland development package
  path from this machine's existing isolated package cache.
- The GLB parser found one mesh, one skin, one primitive, `COLOR_0`, four bone
  weights per vertex, and all five named clips. Native follow and restricted
  seat capture logged no animation or asset-load errors.
