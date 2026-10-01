# Play-camera art delta, 2026-09-27

This is the visual acceptance list for the current commercial art milestone.
It compares the [integrated 1920 by 1080 follow capture](art_shots/connected_route_corridor/follow.webp)
at replay tick 2000 with the [whole-world paint-over](art_concepts/whole_world_paintover_2026_09_27.png).
The paint-over is an aspirational composition, not a game render or a promise
that its geography, actors, or events exist in the simulation. The follow,
full-map, restricted seat, fog, and browser captures remain the acceptance
views. A close-up model render alone cannot close an item below.

The method comes from the recent [LAAS production brief](https://github.com/imsarah/threejs-world/blob/main/PROJECT_LAAS_v2.md):
compare fixed game frames with references, rank visible differences, fix the
largest few, and repeat. Thaw's browser viewer currently targets WebGL2, so
LAAS's WebGPU triangle and lighting budgets do not transfer. Its reference
comparison and multiscale scene construction do.

| Rank | Current game frame | Required visible change |
| --- | --- | --- |
| 1 | Broad smooth brown and charcoal slopes occupy much of the follow view. | Relief must have an erosion direction, exposed faces, deposits, and repeated mid-scale forms from route to horizon. Density should frame destinations without obscuring the scientist. |
| 2 | Vent Ridge is a set of black cones on flat orange triangles. | Connect vent columns to a fractured parent landform and a debris field. Make warmth arise from fissures and local deposits rather than large flat patches. |
| 3 | Glacier relief has a strong boundary but wide pale faces with little structure or contact. | Add layered ice and rock, broken shelf edges, talus, and snow accumulation tied to slope and ledges. Keep route crossing and actor height in the same public geometry field. |
| 4 | Moss cups have a memorable shape but sit beside angular generic leaf trees and isolated stones. | Make an old, young, and spent family sharing root/soil anatomy, rough material response, and small satellites. Keep several distinct silhouettes visible at play zoom. |
| 5 | Colored scientists are legible but their narrow bodies and stiff motions lack believable pressure-suit anatomy. | Give all three a coherent rigged suit, distinct equipment mass, readable gait and work arcs, and restrained large color panels with darker technical fabric. Judge at roughly 50 to 90 screen pixels. |
| 6 | The route is now one continuous cut, but its amber guide line and pale bank can dominate the eye. | Keep an irregular, settled tread, localized wear and drainage, and taper markings at junctions. Match surrounding material values and avoid returning to overlapping strips. |
| 7 | The outpost has a functional kit but remains a clean cluster placed on bare ground. | Ground it with pads, cable and pipe runs, service scars, loading activity, local lights, and warm/cool material hierarchy. Each part should imply a station function. |
| 8 | Fauna shapes read at map scale but lack convincing anatomy, motion, and encounter effects. | Give each threat an identifiable body, movement signature, and response to work or repel actions. Check occlusion of scientists and station. |
| 9 | Material color and lighting vary abruptly between flora, road, basalt, ice, and modules. | Author a small shared value, roughness, and weathering library. Bake self-cavity and edge detail into assets; keep cross-zone shading visibility-safe. |
| 10 | Research text and timeline still compete with the scene for attention. | Provide a compact play hierarchy for goal, threat, reserves and seat action, with research detail available on demand. Review the useful map area after chrome. |

The next acceptance pass must visibly close ranks 1 through 3 in the same
full, follow, and restricted-seat captures before surface detail is called a
world-level improvement. Character and Moss replacements may land separately
if they improve ranks 4 or 5 without making the scene less coherent. For each
accepted pass, record its source and license, before and after images, asset
bytes, native and Chromium WebGL2 timing, and a fog-leak check. A candidate
that makes only its model sheet better is rejected.

The highest-leverage production split is: deterministic code for the public
terrain/route and placement fields; editable Blender assemblies or clean-rights
source models for rigid equipment and rigged actors; selective image-to-3D for
irregular organic forms; offline bake/optimization for game meshes and PBR
materials. All are judged under one game lighting setup at the fixed cameras.
The [source-method review](art_methods_review_2026_09_27.md) records the
specific recent projects and rejected isolated texture/scan trials.
