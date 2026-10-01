# Rigged scientist character review, 2026-09-27

Status: accepted visual spike for the isometric viewer. No simulation, command,
or visibility rules changed. The [matched old frame](art_shots/commercial_scientists_v2_stage.png)
and [new frame](art_shots/commercial_scientists_v3/stage105.png) use the same
authored scientist stage, tick 105, follow S1, zoom 4, and 1920 by 1080 native
Vulkan capture. The stage is an art fixture, not model evidence.

The previous scientists used procedural box shells and cylindrical limbs.
At follow scale they were visibly rigid. The new three roles use a real
armature and anatomically shaped source mesh, recolored with broad amber,
coral, and teal panels. Their added equipment makes role silhouettes distinct:
S0 has a survey pack and mast, S1 a compact tool pack and service drum, and
S2 a specimen rack. The [regular follow zoom](art_shots/commercial_scientists_v3/regular.png)
and [restricted human seat](art_shots/commercial_scientists_v3/seat.png)
were also captured in the viewer. An old 2D halo was displaced from the mesh
feet on sloped ground. The character now owns a world-space identity ring;
the cargo canister also uses the new model's coordinate scale and appears
only when the recorded inventory says the scientist carries cargo.

## Source and rights

The base is Quaternius' [Astronaut item on Poly Pizza](https://poly.pizza/m/3hC2i0CTuO),
published 2022-02-22 and labeled Public Domain (CC0) there. The exact
[source GLB](https://static.poly.pizza/0076345b-bbea-42d5-931c-4a5ad2050b18.glb)
has SHA-256 `c825fb5dc0f3c2875f8c298938c35df79e884c8117d9ff62a6b213d783957758`.
The source includes a skin and 24 clips. The [author's pack page](https://quaternius.com/packs/ultimatespacekit.html)
also labels the 2023 Ultimate Space Kit CC0. His [general license page](https://quaternius.com/license.html)
was updated in 2026 with different terms, so the dated Poly Pizza CC0 item is
the recorded grant for these derivatives. `thaw-viewer/assets/LICENSES.md`
records each committed variant.

`tools/viewer/build_scientist_rigs.py` pins the source digest, exports three
role variants with Blender 5.2.1, and retains only five clips: Idle Neutral,
Walk, Interact, Punch Right, and Wave. Each finished GLB is about 1.5 MB;
all three total about 4.3 MB. The old procedural builder remains as a
historical first-pass recipe and will overwrite the current GLBs if run.

## Replay-time poses and checks

The viewer enables Bevy 0.19's `gltf_animation` feature and samples the
selected clip from recorded tick, action, and seat. It sets clip speed to
zero and seeks to a phase derived from replay time each frame. This avoids
wall-clock animation drift in paused, scrubbed, and repeated captures.
The [100](art_shots/commercial_scientists_v3/stage100.png),
[105](art_shots/commercial_scientists_v3/stage105.png), and
[109](art_shots/commercial_scientists_v3/stage109.png) stage frames show S1's
walk cycle and S2's work pose. Capturing tick 105 twice, with a capture of
tick 109 between them, yielded identical PNG SHA-256
`02475d897b0834d42527866b3d09a454efd703bdc18a922ef7201728729429ab`.
This is same-machine native output, not a cross-GPU frame guarantee.
No asset-load errors were logged after enabling `gltf_animation`. A first
prototype with only `bevy_animation` loaded meshes but no animation
subassets, visibly leaving the actors in T poses; that version was rejected.

The new feature and meshes increased the isolated native release binary
from 154 MB to 161 MB. Browser WASM bundle and WebGL2 frame costs still
need measurement in the integrated viewer. The packs remain rigid while the
torso bends, and the authored gait is more generic than the role equipment.
Those are the next character-specific polish gaps.
