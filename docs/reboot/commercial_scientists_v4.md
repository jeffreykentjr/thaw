# Scientist role-readability pass, 2026-09-27

Status: accepted art revision for the isometric viewer. This changes three
embedded GLBs and their reproducible Blender builder. It does not change
simulation, role behavior, command timing, camera code, or visibility.

The [matched before](art_shots/commercial_scientists_v4/stage_ground_before.png)
and [after](art_shots/commercial_scientists_v4/stage_ground105.png) captures use
the same native 1920 by 1080 camera, tick 105, S1 follow at zoom 4, and
`thaw-viewer/tests/art_fixtures/scientist_ground_stage.json`. The only difference
is the three character GLBs. The fixture moves the three agents from the old
ice stage to flat basalt so the current terrain relief does not occlude them.
These are authored visual fixtures, not experimental evidence. A
[full-map replay](art_shots/commercial_scientists_v4/full.png) and
[restricted human seat](art_shots/commercial_scientists_v4/seat.png) show the
current presentation at ordinary game scale.

At close and normal follow scale, ochre S0, coral S1 and teal S2 now carry
their role colors over the pressure suit, rather than only on small trim.
S0 has a broad foldout survey unit and aerial, S1 a wider power and hose
assembly, and S2 a specimen shelf with flask housings and a sample mast.
The existing five animation clips and replay-time pose selection are retained.
The packs still behave as rigid armature attachments, and the underlying
source anatomy remains stylized. At full-map scale, an individual character
spans only a few dozen pixels; the role label and identity ring remain
essential. This pass does not meet the complete commercial character bar by
itself.

## Source and rebuild

All three variants derive from Quaternius' [Astronaut item on Poly Pizza](https://poly.pizza/m/3hC2i0CTuO),
published 2022-02-22 with a Public Domain (CC0) grant. The pinned
[source GLB](https://static.poly.pizza/0076345b-bbea-42d5-931c-4a5ad2050b18.glb)
has SHA-256 `c825fb5dc0f3c2875f8c298938c35df79e884c8117d9ff62a6b213d783957758`.
`thaw-viewer/assets/LICENSES.md` records the source and role derivatives.
The source is rebuilt with Blender 5.2.1 by
`tools/viewer/build_scientist_rigs.py`. The new exported GLBs have SHA-256:

| Role | SHA-256 | Bytes |
| --- | --- | ---: |
| S0 surveyor | `d7c2fb3821edc966263f0e7c4d3e65b61760db72edc19dbc75a63cef7bea7b5e` | 1,509,168 |
| S1 engineer | `9d863521ef9866de386a70b56c69ac4d1935d433dbaf4327841fb78145068570` | 1,509,780 |
| S2 biologist | `b5cf938a673d22ee9813237a053c88f9df1472e061a862b4155c61d873c97b13` | 1,531,728 |

## Review and limitations

The native release build loaded all three new GLBs without asset errors on
AMD Radeon 8060S / Vulkan. Captures of stage ticks 100, 105 and 109 showed
S1's gait and S2's working pose. Tick 105 captured again after tick 109 was
byte identical to the first capture: SHA-256
`296254e77320f3174d5de9f5f06b7129d9ac40c1421f47f94fc5657616ac3e76`.
This checks same-machine native replay capture, not a cross-GPU frame promise.

The original `scientist_stage.json` placed agents at y=92 on an ice shelf.
After the separately integrated terrain relief change, that shelf visually
buried all three agents; the
[occlusion capture](art_shots/commercial_scientists_v4/stage105.png) records
the defect. The coordinator fixed actor placement using the same visible
shelf-height query as the surface and rendered a
[matched stage capture](art_shots/commercial_scientists_v4/stage105_heightfix.png).
The native v3 capture predates the relief. The actual fog-seat capture at
seq 3244 shows S0 grounded and visible.

The optimized browser build completed with Trunk. Chromium loaded its
1920 by 1080 [WebGL2 frame](art_shots/commercial_scientists_v4/browser.png),
including the role assets, and reported no application or GLB load error.
The only console error was a missing `/favicon.ico`. The built WASM is 35 MB
on disk. This checks browser viability and appearance, not a 60 fps guarantee;
a steady-state frame-time profile remains part of integrated viewer QA.
