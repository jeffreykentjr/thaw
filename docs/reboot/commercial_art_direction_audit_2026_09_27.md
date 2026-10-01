# Commercial art direction audit, 2026-09-27

This audit uses the integrated 1920 by 1080 [full, follow, seat, and scientist
stage captures](art_shots/combined_moss_camera_2026_09_27/README.md) from
`c617a803`, the original [Thaw banner](../thaw-banner.jpg), the current
[presentation brief](commercial_presentation.md), and the viewer source at
`ef8ba099`. It addresses the owner's concern that recent agent-built browser
games achieve much richer forms than Thaw. This is a visual and production
review, not a claim that any of those games is commercially finished. No
candidate art or renderer change was made for this audit.

## Diagnosis at the play camera

The Moss cups are the first form with a distinctive silhouette. The station
and color-coded scientists also read more clearly than the earlier pass. The
rest of the frame still combines several incompatible visual languages:

| Concern | What the fixed captures show | Required correction |
| --- | --- | --- |
| Composition | The full frame has broad, nearly empty charcoal and pale fields; the large pale shelf dominates the stage view. In follow, the left cups clip at the edge while the station fills the lower right. | Plan each shot as foreground, route, work site, landmark, and background. Add scene-scale shapes in the empty areas before small props. Recheck focus framing after each family. |
| Landform and roads | Glacier relief has volume, but soil, vent, and road shoulders still read as separate layers. The road is a bright raised ribbon with visible angular changes. Black vent spires stand on triangular orange patches. | One continuous ground-height and material vocabulary, with a graded road cut, berm, drainage, eroded banks, and foundations. Keep existing route clearance and actor ground sampling. |
| Forms and density | One polished Moss family sits beside repeated mint leaves, simple black cones, and crystalline shards. The station modules have panel detail but little site infrastructure between buildings and wilderness. | Build small, related sets of large, medium, and small forms for each biome and station function. Vary silhouette and age, not just rotation and scale. |
| Materials and light | The cups are glossy amber, foliage is flat green, basalt is dark faceted solid color, road is flat orange, and ice is a broad pale texture. Their roughness, grain scale, and edge treatment do not share a look. Many objects have weak ground contact. | A limited PBR material library with common value range, controlled accent colors, baked local cavity/edge wear, and physical contact geometry. Review all materials under one lighting rig. |
| Actors and action | The stage shot proves three roles have different suit colors and gear. At full-map scale they are tiny. Still frames cannot establish whether walking, carrying, work, threats, and collisions feel convincing. | Inspect screen-pixel silhouette and animation clips at game zoom. Give each role distinctive mass and motion; make state changes visible without text. |
| Interface and sound | The replay panel is a dense text instrument and the seat view still exposes research-style detail. A screenshot cannot assess the existing procedural audio. | Add a human-play hierarchy for goal, next action, consequence, and danger, while retaining research overlays as an optional layer. Review a recorded five-minute play session with sound on and off. |

The core issue is connected form. Another isolated hero mesh or another subtle
terrain shader will leave the current seams visible. The rejected CC0 cliff
trial is evidence: a 20,752-triangle scan looked like a clipped slab because
its silhouette, placement, scale, and material did not belong to the ridge.
The rejected contact-shadow trials likewise show that screen-space effects do
not repair unsupported geometry. Their records are in
[the existing methods review](art_methods_review_2026_09_27.md) and
[contact trial](commercial_contact_trial_2026_09_27.md).

### Calibrate against shipped games

I inspected the developer-published 1920 by 1080 gameplay stills for
[The Wandering Village](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1121640/577c727eea7a4128927bc30a049baf0825bc7cfa/ss_577c727eea7a4128927bc30a049baf0825bc7cfa.1920x1080.jpg)
and
[Frostpunk 2](https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1601580/5fcef70d6bc626f4c0cfc74826c3a27125bd1376/ss_5fcef70d6bc626f4c0cfc74826c3a27125bd1376.1920x1080.jpg).
The former is a released isometric simulation with a deliberately illustrated
style; the latter is a high-end cold-climate survival city image with a
different scale and hardware budget. Neither is a direct asset or frame-time
target. Both organize the frame into connected terrain, repeated functional
structures, depth layers, value hierarchy and evidence of habitation. The
[developer press kit](https://strayfawnstudio.com/presskit/sheet.php?p=the_wandering_village)
identifies The Wandering Village's mix of 3D and hand-drawn animation. These
properties are the benchmark for Thaw's own grounded illustrated direction.

Ranked by the amount of the *current frame* each change can improve:

| Rank | Thaw weakness against those frames | One system-level remedy |
| --- | --- | --- |
| 1 | Huge smooth slopes and bare outboard fields consume more attention than the active world. | One art-directed terrain generator supplies ridge direction, erosion, shelf strata, material masks and compatible biome scatter over the entire visible map. Require near, middle and distant density at each camera, with intentional quiet space. |
| 2 | Road joins and shoulders are visibly discontinuous; orange strips seem laid over terrain. | A route corridor generator produces continuous spline center/width, cuts the same ground-height mesh, adds graded shoulders, drainage and wear, and exposes a single collision/clearance boundary to dressing. |
| 3 | Vent spires and orange triangular ground patches look like markers, while Moss cups look toy-like beside them. | Author biome *assemblies* with parent landform, hero, secondary silhouettes, debris and local surface wear. Replace the vent decal wedges with exposed strata; rework Moss cups with irregular wall thickness, torn rim, internal anatomy and substrate, then bake material detail. |
| 4 | Scientists still read as thin mannequins despite stronger role colors, and the pale leviathan can become a large white blob over the station. | Set an actor and threat silhouette budget at screen size: three role-specific masses and animation arcs, anatomy-led fauna shapes, separated luminance/materials, and a camera review of station and scientist occlusion on every encounter. |
| 5 | The station is a neat cluster of modules with few visible signs that people operate and maintain it. | Build one functional station kit: pipes, cable trays, vents, handrails, tanks, doors, ladders, loading areas, footprints, repair patches, warm working lights and animated service states, all placed by subsystem rather than random clutter. |
| 6 | The replay or human-seat panel occupies about 315 of 1920 horizontal pixels, or 16.4 percent, and reads as a research instrument. | Make a human-play HUD with compact persistent essentials, contextual action and threat cards, and expandable research details; test the effective camera area after the HUD is present. |

This ranking does not imply that the quieter terrain should be filled uniformly
with objects. The commercial frames use empty areas to frame landmarks, but
their empty areas still have deliberate landform, material and atmospheric
structure. The current Thaw slopes have little of that structure.

## What the recent projects actually do

These are primary source methods reviewed on September 27, 2026. Project
showcases are evidence of a workflow, not independent quality or speed tests.

* [The Forest](https://github.com/jalexiscv/TheForest) builds a 600 m terrain
  with a single height function, a trail that widens and erodes uphill,
  photogrammetric trail material, grass instancing, tree skeletons and LOD,
  sky and cloud shadows, and surface-specific sound. Its
  [architecture](https://github.com/jalexiscv/TheForest/blob/main/ARCHITECTURE.md)
  is the clearest example of richness from a few coupled systems. Its first
  person camera and vegetation count do not transfer literally to Thaw's
  isometric, fog-limited scene.
* [Fable Cities' terrain source](https://github.com/rawprogress/fable-cities/blob/main/src/modules/terrain/TerrainMaterial.js)
  combines slope, curvature, shore and distance scales; its
  [credits](https://github.com/rawprogress/fable-cities/blob/main/public/assets/CREDITS.md)
  name CC0 source materials. The useful lesson is coherent surface response
  over all terrain scales, not a plug-in shader or its large reported load.
* [Operation Blackout's technical write-up](https://github.com/kelvincai522/operation-blackout/blob/main/docs/technical-writeup.md)
  describes relieved and beveled primitives, material buckets, instancing,
  vertex-color grime, and iterative profiling. Its 84 percent triangle
  increase for two additional draw calls is a project-specific report, not a
  Thaw budget. The repository has no top-level art license at review, so copy
  no geometry or texture.
* [Kiln](https://github.com/matthew-kissinger/kiln) has an agent write source
  code for an asset, render multiple views, check structure, revise, and export
  GLB. Its gallery explicitly describes old examples as unvetted. The useful
  pattern is the editable recipe and render/revise loop, not assuming an asset
  is game-ready because a beauty render looks good.
* [Blender Game Asset Pipeline](https://github.com/ruykin/blender-asset-pipeline)
  packages authored Blender generators with a shared build library, bevels,
  applied transforms, baked base color/normal/ORM, common LOD atlas, GLB export
  and preview sheets. Its published examples are props, so its methods need a
  terrain and biome extension for Thaw.
* The [Three.js Game Starter Kit](https://github.com/vibegameengine/web-starter-kit)
  uses a real Blender-to-browser pipeline and build-time glTF optimization.
  Its reported 5.2 MB to 0.7 MB character reduction is one example, not a
  guaranteed ratio. Its distinct contributions are import contracts,
  mesh/texture compression, and a measured first-load path.
* [Procedura, August 2026](https://arxiv.org/abs/2608.26238) and
  [Nova3D, July 2026](https://arxiv.org/abs/2607.22738) both argue for named,
  editable part assemblies over an opaque generated surface. Their reported
  benchmarks concern object modeling and do not establish that their outputs
  would look good in Thaw. They do support a source-controlled approach for
  station machinery, vehicles, and riggable characters; Nova3D explicitly
  concedes texture realism to baked PBR methods.
* The [AI Sim Benchmark lobby scene](https://github.com/AiondaDotCom/ai-sim-benchmark)
  records one agent finding seven render bugs by reviewing every beat; another
  needed repeated human correction for floating decals, broken silhouettes,
  occlusion, hands, camera and audio. This is a useful failure catalog for a
  game-shot audit, not evidence that generated assets alone make a polished
  scene.
* [Terrain World Fable](https://github.com/cgr-ai/terrain_world_fable) is a
  compelling one-prompt density demonstration with terrain, vegetation,
  ocean, weather and camera presets in one HTML file. Its README describes
  the visual goal and methods; no independent frame-time or license evidence
  supports lifting its code, and its seasonal island style is not Thaw's.

## Production decision: use code as an asset factory

The best time-to-quality route is hybrid. Keep simulation-driven placement,
visibility and state in Rust. Move authored *form* into reusable, editable
asset recipes and licensed source models. Render the result in Bevy at its
actual camera scale. The method changes by subject:

| Method | Best Thaw use | Failure mode and rule |
| --- | --- | --- |
| Procedural terrain and placement in Rust | Shared public height, thaw boundaries, route cuts, biome scatter, fog-safe grouping. | Raw noise and vertex colors alone produce broad flat or faceted fields. First define erosional shape, material masks, and road/river contact as one system. |
| Blender Python or Geometry Nodes assemblies | Station modules, machinery, cryo outcrops, vent strata, trees, roots, fauna shells, modular debris. | Handwritten final triangles make crude one-offs. Write named parametric parts, bevel real edges, add asymmetry, render five views, then bake/export. Geometry Nodes are an authoring tool; do not assume its instances survive glTF and Bevy unchanged. Blender warns that realizing instances can sharply increase cost. |
| CC0 kitbash and photogrammetry | Soil/rock material masters, smaller secondary rocks, equipment detail, possible rig/animation base. | Imported scans can have incompatible scale, baked lighting, excessive material count, and cut-off edges. Break, trim, recolor, re-bake, and ground them inside the destination scene. The single-cliff trial failed this gate. |
| Baked textures and compact atlases | Local cavity, wear, edge variation and fine normals on hard-surface and hero forms. Reused 512 to 1024 px material sets for scene families. | Baking a whole world's shadows can reveal hidden objects in a seat view and is costly to update. Bake self-occlusion into assets; keep cross-zone contact conditional and visible-state safe. Normal maps cannot fix a missing silhouette. |
| Generated mesh services | A small A/B trial for a difficult organic hero shape after rights are recorded; then retopo, part separation, UV, bake and LOD. | One generated mesh is usually an opaque, uneven asset, often with wrong cavities/pivots or style. [Meshy free output](https://docs.meshy.ai/en/webapp/pricing) is CC BY 4.0 with attribution; its paid plans allow commercial use. [Tripo free output](https://www.tripo3d.ai/help/privacy-policy/how-to-use-tripo-models-commercially) does not convey commercial rights. No paid generation is authorized by this audit. |

[Blender's baking manual](https://docs.blender.org/manual/en/4.3/render/cycles/baking.html)
supports baking normal and ambient occlusion for game assets. Its
[glTF exporter manual](https://docs.blender.org/manual/id/5.0/addons/import_export/scene_gltf2.html)
notes triangle conversion, UV/flat-edge vertex duplication, and limitations
for GPU instancing. [Bevy's WebGL2 instancing example](https://bevy.org/examples/shaders/custom-shader-instancing/)
says the renderer can batch identical mesh/material handles, so reuse those
handles and measure actual draw calls rather than trusting GLB instance counts.
Asset rights can be straightforward: [Poly Haven](https://polyhaven.com/license),
[Kenney](https://kenney.nl/support), and
[Quaternius](https://quaternius.com/faq.html) explicitly allow commercial CC0
use, though each imported asset still needs a pinned source and license row.

## Next two production slices

### Slice A: prove one complete scene family

Use the existing Moss-to-Vent station approach and the same replay tick 2000.
One owner controls terrain, material and light so the whole frame stays
coherent. In `iso_mass.rs`, `iso_surface.rs`, `iso_routes.rs` and `iso_world.rs`,
make the road center, shoulder, drainage, exposed stratum and station pad
derive from one public height/biome field. The artistically important controls
are bank height, width, curvature, erosion direction, deposits and clearance,
not another noise octave. Keep actor feet and props on
`visible_ground_height`; fog must never use a hidden-zone shape or shadow.

Then build one editable Blender source for each of three related sets:
fractured vent rock with rubble and warm seams; Moss roots/cups with young,
old and broken forms; field infrastructure with pipes, cables, supports,
containers and work scars. Each set needs at least three materially different
silhouettes, an authored ground footprint, and one common material atlas or
small set of material buckets. Stage close and far previews, but accept from
the Bevy full/follow/seat frames. The current Moss colony is a useful hero
asset and does not have to be discarded.

### Slice B: character and event readability

At the stage tick 105, compare each scientist at full-map and follow pixel
sizes, walking and doing one job. Give roles different pack/tool/helmet mass,
glove and boot articulation, carried load, and a clear action arc. Use named
parts and exportable rigs, not a color-only variant. Record a short gather,
deposit, failure, and repel clip with effects and sound; make the player able
to identify what changed when labels and research overlays are off. The
current still gallery is insufficient evidence for this slice.

## Fixed-shot acceptance gate

Before editing, pin a commercial reference with a comparable elevated camera
and note which properties are being matched. Keep the external image out of
git unless redistribution rights are clear. Capture from the same viewer
binary and provenance-stamped replay commands:

1. Full tick 2000, S0 follow tick 2000 at zoom 2.3, focused seat sequence
   3244, and stage tick 105. Preserve the four image hashes for baseline and
   candidate, and add a second dynamic scene at the biome boundary.
2. Record 10 to 20 seconds each of route traversal, work, and a threat/event
   response with UI and audio. Inspect normal play speed and paused frames.
3. At 100 percent 1080p size, check that roads have a cut and shoulder; each
   large asset has a contact/foundation and a nonrepeated outline; no prop,
   label, shadow or effect leaks hidden seat information; the three scientists
   remain distinguishable without text; and critical action/danger cues read
   without research overlays. Record failures by frame coordinate and tick.
4. Present unlabeled before/after pairs to at least three reviewers and a
   matched external reference. Require a majority to prefer the candidate for
   overall world coherence and no reviewer to identify a new game-state
   ambiguity. This is an art decision aid, not a statistical claim.
5. Only after a visual pass, measure release native and real Chromium WebGL2
   on the AMD machine. Report first frame, transfer bytes, draw calls,
   triangle count, GPU pass time, 30-second p95/p99 frame intervals, and memory
   with the same camera and replay. Target 60 fps at 1080p with margin. A
   `requestAnimationFrame` average of 16.67 ms by itself does not establish
   rendering headroom. Reject a prettier shot that cannot load or hold the
   target, or provide a visibly equivalent low preset.

The review is successful when one *whole* Thaw play frame reaches the
reference's degree of place-making while staying readable, fog-safe and fast.
Then repeat the family process across the rest of the map and the coverage
ledger in `commercial_presentation.md`.
