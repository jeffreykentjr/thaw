# Scene-first art sprint, 2026-09-28

> Superseded by the game-look sprint, which closed on 2026-10-01. The current
> state, decisions and open work are in the
> [game-look handoff](ART_HANDOFF_2026_10_01.md), and the rules are the
> `thaw-art-bible` project skill. Kept as the record of this sprint.

This decision changes the unit of art work from one prop or surface tweak to
one complete, playable view. It follows the owner's review that the viewer has
improved slowly and still falls well below a commercial game presentation.
The current accepted [full map](art_shots/rime_bank_material_2026_09_28/candidate_full.webp),
[follow view](art_shots/hud_focus_row_2026_09_28/candidate_s0.webp), and
[whole-world paint-over](art_concepts/whole_world_paintover_2026_09_27.png)
are the local comparison set. The paint-over is an ambition reference, not an
engine frame or a map layout to copy.

## What the current image says

At 1920 by 1080 the bank material is more credible, the Moss family has a
distinctive silhouette, and the station has visible function. Most pixels of
the map are still broad smooth slopes, without the broken structure and
mid-scale density of the paint-over. The dressed objects are isolated: Moss
growth, faceted mineral markers, crystalline props, station structures and
road surfaces use different shape and material languages. The scientist can
be found in follow view because of color and selection UI, but motion at play
size is still weak. A sharper material in one area or one more isolated prop
cannot repair this composition.

The viewer currently authors a great deal of geometry directly in Rust,
including the landform (`iso_mass.rs`), state surfaces (`iso_surface.rs`) and
dressing (`iso_dressing.rs`). Asset bytes are embedded into the executable.
This gives deterministic placement and safe seat visibility, but it also means
that small visual changes often trigger a full release relink and another
capture. The recent rejected glacier, roof, resource node, scan-suit, carry
case and action-clip trials show that an asset can look good on its own, then
fail at the public terrain contact or the actual follow camera. The gates
caught real defects; the expensive part is discovering them only after a
single-object implementation cycle.

The constraints to keep are the Bevy sim/renderer boundary, the public
terrain-height field, exact-node visibility, known-zone fog, replay-driven
animation and WebGL2 support. None requires final object forms to be written
as Rust triangles or embedded before every visual trial.

There is also a specific interaction defect behind the recent rejected Gather
pose: `iso_effects.rs` places Gather sparks and the tool beam at a fixed
offset of `(13, -11)` from the scientist. It does not resolve the recorded
resource-node target. A more animated arm still reads as pantomime when the
tool misses the thing being worked on. The next action slice needs one shared
contact endpoint for the node, rig, beam, material response and sound. In a
restricted seat this endpoint can be used only when that node is in the
current observation; the seat's zone-center projection is the appropriate
fallback when exact coordinates are absent.

## What recent projects actually teach

| Source | Observable method | What transfers to Thaw |
| --- | --- | --- |
| [Bot Crossing](https://github.com/Station-Sciences/bot-crossing), its [asset-pipeline note](https://github.com/Station-Sciences/bot-crossing/blob/main/.skills/agent-session-world/references/asset-pipeline.md) and [packer source](https://github.com/Station-Sciences/bot-crossing/blob/main/tools/build-kit.mjs) | This current browser agent world packs CC0 Kay Lousberg and Kenney modular kits into four GLBs. Its packer merges single-model glTF documents into one named-node scene, then welds and deduplicates the shared atlas/material. It controls color and PBR properties per atlas cell, and retargets animation clips onto one skeleton. Its source separates borrowed art licenses from MIT code. | A related kit and atlas provide rich coherent forms cheaply. Pack once, vary by named part and instance, and keep one rig for a character family. Start with Bevy's normal PBR materials; per-cell shader controls need their own later cost/quality decision. |
| [Dream Loop](https://github.com/achimala/dream-loop) | A September 2026 Codex/Astra example generates a target scene image, captures the real browser scene, has an independent visual critic compare them, then iterates. The repository demonstrates one isometric graphics prototype; it does not establish commercial quality or a reliable one-hour schedule. | Use Thaw's paint-over and fixed in-engine frames as a *whole-frame* critic loop. Ask for the largest mismatch by screen location and visible cause before dispatching another asset change. |
| [DeCarlo Boyz](https://github.com/scalabled/decarlo-boyz) | A dense procedural browser city uses a design bible, GPU-backed named shots, blind randomized A/B and real play probes. Its own transcript accounting reports 243 hours and 1,007 agents for the original build, then 25 hours and 63 agents for a quality pass. Its skyline gallery shows whole-place density, with simplified object detail. | Source-visible richness often hides a very large agent budget. Copy its composition/capture discipline, not its scale of Rust-equivalent hand-coded procedural assets. |
| [Georg Zoeller's September war-game account](https://georgzoeller.com/blog/posts/what-reverse-engineering-and-modernising-an-old-war-game-tells-us-about-the-econ/) | Model-written Python drives headless Blender to generate GLBs; an agent harness captures and visually checks live play. The reported 80 to 100 models per subscription week and four-hour intro are the author's reports, not Thaw performance measurements. | Generate editable *families* offline, then judge in engine. Avoid treating a promotional cinematic as proof of ordinary play quality. |
| [APEX GP build process](https://github.com/jolbol1/apex-gp/blob/main/PROCESS.md) | Fixed real-GPU cameras, runtime probes and screen-cell luma/saturation/edge comparisons located regressions. A separate critic loop raised its score from 47 to 67.3 over 38.6 hours, but the author identifies procedural-only assets as the remaining ceiling. | Pin Thaw's live views, inspect native GPU output, and use image measures to find regressions. Source or author richer forms instead of endlessly tuning procedural color. |
| [GameScene3D](https://cerebralvalley.ai/e/openai-gpt-6-astra-sf/hackathon/gallery/14) | Image-based scene understanding, generated meshes, Blender composition and refinement, then a browser gallery. The shown scenes were prepared, so this is a pipeline example rather than a one-prompt quality guarantee. | Compose a whole biome from a reference and inspect the resulting game scene; use generated meshes selectively with rights and cleanup. |
| [Blender-to-web](https://github.com/cth9191/blender-to-web) | Editable Blender source, GLB import validation and browser captures. Its 1,792 repeated pieces use a shared mesh and three draw calls. | Prefer repeated authored parts, material buckets and visual variants to many unique hand-written meshes. |
| [Agent Arena](https://github.com/sametkabay/agent-arena) | Thirteen shipped character GLBs with a separate asset-attribution file support a browser agent world. | Reuse a coherent, rights-checked base library for secondary forms; a character need not start as a custom primitive assembly. |

The 2026 social-media one-shot examples are useful inspiration, but most lack
source, license, runtime or in-play evidence. They should not set a schedule
estimate for this Rust/WebGL2 viewer. The art target is judged from Thaw's
normal play camera, not from Blender beauty renders.

### Newer, closer production evidence (September 2026)

- [Shards of Stone's 26 September web RTS asset pipeline](https://www.shardsofstone.com/blog/generating-and-rigging-game-ready-3d-units)
  and its [MIT toolkit with sample assets](https://github.com/AdamJSturrock/shards-asset-toolkit)
  are the closest concrete answer yet for our fauna and scientists. A clean,
  isolated three-quarter concept feeds a textured organic mesh; headless
  Blender scripts separate rigid parts, fit a rig, and author or retarget
  motions. The author then shrinks textures and mesh data for the browser.
  The sample shoreline frame demonstrates a much richer creature silhouette
  and surface than our current oversized grazer, although it also has an
  obvious terrain seam. Adopt the **subject pipeline and multi-view review**,
  not its claim that an entire scene is production-ready. For Thaw, author one
  grazer and one scientist against our existing art brief, then inspect them
  at actual 1080p full, scene and restricted-seat scale before extending the
  family. Mesh synthesis needs separate account/rights verification; the
  toolkit license alone does not license a paid service's output. In
  particular, [Tencent Hunyuan3D 2.1's license](https://huggingface.co/tencent/Hunyuan3D-2.1/blob/main/LICENSE)
  expressly excludes the UK, so its hosted or local outputs are unsuitable
  for this project from the current workspace. An attempted hosted probe was
  stopped before receiving or integrating an output.
- [BuildMidas's current Unity lab](https://buildmidas.com/unity-lab/)
  uses concept paintings as element inventories, recreates named hero assets
  in headless Blender, then checks the playable WebGL build against the
  concepts after each round. The key transferable constraint is a **closed
  visual contract** for a whole playable scene: every named landmark and
  supporting layer must survive the real engine capture. Its small gallery
  scenes are demonstrations, so they do not establish a complete survival
  world's production quality.
- [PaperRoute's dated browser-game devlog](https://www.paperroute.lol/devlog)
  preserves ordinary desktop gameplay frames through its development, not
  only beauty renders. Its early distant isometric street was sparse; the
  later closer rider camera presents dense houses, gardens, street activity,
  illustrated surfaces and a coherent HUD. The creator used scripted Blender
  families for houses and props, then fitted a generated hero rider to the
  playable skeleton. Its published checkpoints document sustained visual
  review rather than a single prompt. The transferable lesson is to change
  **camera, occupancy and coherent asset families together**. Thaw should keep
  its full-map research view, but a separate human follow camera needs a
  lower, more immersive composition once the nearby scene can support it.
- [Claude of Duty's source and honest visual review](https://github.com/KenTokyo/Claude-of-Duty)
  is a recent fully procedural browser-game counterexample. It has a modular
  street, hundreds of repeated props, many PBR material treatments, calibrated
  lighting, and fixed GPU screenshot sets. Even after substantial agent work,
  its eleven critics scored the frames about 5/10 at best against its stated
  commercial FPS target, with weak character form, indirect light and material
  richness still visible. Its report says isolated parallel art edits broke
  coupled lighting assumptions; a single owner for each coupled visual system
  improved the result more. Thaw can parallelize independent asset families,
  but one integrator must judge the combined frame and own exposure, camera,
  tone and palette before promotion. Avoid building a complex procedural
  shader stack merely to hide weak silhouettes or sparse composition.
- [The Archipelago's September before/after account](https://www.matthewswong.com/en/blog/chatgpt-astra-3d-portfolio-game-archipelago/)
  shows a correct but crude first 3D build followed by an integrated world
  pass: ground and collision share one organic shape, scatter avoids paths and
  footprints, and buildings, shoreline, material texture and contact were
  rebuilt together. The author reports roughly 84 to 130 draw calls and 26.6k
  to 71k triangles after instancing, then used headless play screenshots to
  catch visible defects. This supports a connected Thaw environment pass, but
  the author still identifies the custom avatar and Blender art pass as open.
- [Blender Game Asset Pipeline](https://github.com/ruykin/blender-asset-pipeline)
  is a recent MIT agent-facing source library for scripted Blender geometry,
  baked base-color/normal/ORM textures, shared LOD exports and review renders.
  It records a concrete glTF trap already hit in Thaw's site spike: imported
  objects may retain quaternion rotation mode, so assigning Euler angles can
  silently leave the export in the wrong place. This is useful tooling for
  repeatable props and bounds checks; its sample crates and walls are not a
  ready-made Thaw art direction.
- [3AGameFactory's public demos and source](https://github.com/OpenDCAI/GameFactory-3A)
  are a closer comparison than a standalone 3D web hero. The authors say their
  Unity and UE5 scenes draw on existing scene libraries while Meshy/Hunyuan3D
  supply selected characters, weapons and vehicles; Mixamo or their own motion
  pipeline supplies clips. The framework's Apache licence does **not** cover
  all third-party scene and motion assets. Its demos support the strategy of
  coherent sourced environment kits plus selectively authored hero objects;
  they do not prove that a single coding prompt made a finished commercial game.
  The team's [9 September production account](https://www.meshy.ai/blog/ai-agent-game-asset-pipeline)
  makes its acceptance loop unusually concrete: five orthographic asset views,
  an engine-import report for triangle count, scale, materials and texture
  bindings, then a playable-scene review. It reports that the agent chooses
  between generated, procedural and open-library assets per task, rather than
  applying one modeling method to everything. That is the missing gate for our
  grazer: a plausible standalone GLB is insufficient if it becomes a flat
  shape or a station-scale obstruction at the real camera.
- [Microsoft TRELLIS.2](https://github.com/microsoft/TRELLIS.2) is a potentially
  useful local image-to-PBR-mesh source because its
  [model weights](https://huggingface.co/microsoft/TRELLIS.2-4B) are MIT-licensed,
  and a [ROCm fork](https://github.com/Cardboard-box-a/TRELLIS.2_rocm) exists.
  This is not currently a production asset source: the fork documents gfx1201,
  while this machine is gfx1151. A direct quality probe using the official
  Hugging Face Space preprocessed the Thaw grazer concept but its generation
  endpoint failed server-side without a mesh. A
  [Strix Halo port report](https://github.com/Lamothe/strix-halo-toolbox/blob/rocm-7.2.4/TRELLIS.2.md)
  describes garbled GLB texture baking, and a
  [Microsoft issue](https://github.com/microsoft/TRELLIS.2/issues/169) documents
  microholes on gfx1151 outputs. Its rendering dependencies also include
  [nvdiffrast's noncommercial-use limit](https://github.com/NVlabs/nvdiffrast/blob/main/LICENSE.txt).
  A later local `trellis.cpp` Vulkan port on this AMD machine produced a
  textured Leviathan mesh in 102 seconds and an original stalker mesh in 125
  seconds, without the blocked remote endpoint or `nvdiffrast`. The first
  Leviathan was too small at the real 900-pixel camera; a larger rigged screen
  is in progress. The stalker had coherent source anatomy but still merged
  with its target at encounter scale and lacked a useful attack clip. Their
  fixed native screens are recorded in
  `art_shots/leviathan_trellis_screen_2026_09_29/` and
  `art_shots/stalker_trellis_screen_2026_09_29/`. The local route is viable for
  source generation, but no generated creature is accepted until it clears
  motion, contact, fog, and normal-scale scene gates.
- [OpenGame's playable Zhaoye production account](https://opengame.app/blog/wuxia-browser-game-development-zhaoye)
  is unusually specific about effort and defects: three image-to-3D character
  trials, 21 weapon concepts, twelve Blender weapon revisions, then rig,
  animation, hand/weapon contact and actual browser-input checks for one stage.
  Its sample generated character meshes ranged from about 0.5 to 2 million
  triangles before reduction, and its optimized browser package is about
  61 MiB. The published stage still has transition, contact and balance limits.
  For Thaw this argues for a representative Gather-to-deposit **sequence**
  with one rig and shared motion clips, instead of a polished static scientist.
- [OpenGame's Golden Gate scene account](https://opengame.app/blog/browser-3d-scene-design-golden-gate-bridge)
  describes an immediately legible landmark supported by shoreline, traffic,
  ships, birds, fog and light at different scales. It is a scene demo, not a
  finished game. The transferable point is that many coordinated layers make
  one place feel complete. Thaw's Rime/Glass screenshot needs a connected
  landform, site, road edge and activity; more isolated rocks cannot substitute.
- [Vesper: The Last Light](https://kvickan.itch.io/vesper-the-last-light)
  is a September 2026 three-chapter Three.js browser game. Its creator
  [reports](https://www.reddit.com/r/codex/comments/1wh0666/vesper_a_threechapter_browser_adventure_i_built/)
  40–50 hours of Astra work with human guidance, image references and textures
  passed through Blender MCP for models, animation and VFX, plus procedural and
  licensed resources. The public review verified menu/loading but did not
  complete a playthrough. It is a closer visual ambition reference than a web
  sculpture, while its effort and mixed asset sources undercut a one-shot story.
- [Unity's Survival Kids terrain account](https://unity.com/blog/level-layout-and-terrain-workflows-in-survival-kids)
  gives a concrete small-team environment workflow: reusable cliff sides and
  corners with a continuous terrain top, one shared material, painted control
  texture, vertex AO for contact, and sparse scatter conditioned on material,
  curvature and larger objects. It also removes faces hidden from the game
  camera. This is a practical template for Thaw's Rime/Glass terrain skin.
- [The September Three.js game starter kit](https://github.com/vibegameengine/web-starter-kit)
  is a source-visible, agent-facing production reference rather than a claim
  that its demo is a finished game. It starts character work from a textured,
  skinned GLB and compatible Mixamo animation, keeps Blender tasks in small
  reference-locked labs, then optimizes textures and animation at import. Its
  ground and road are blended by height on one mesh with anti-tiling treatment;
  its VFX uses world depth, and its static and moving shadow casters have
  separate update policies. For Thaw the immediate lesson is to author and
  review an entire material/animation family in an external stage, then ship
  only the pieces that survive the real Bevy cameras. The JavaScript build
  plugins and asset licenses do not transfer directly to this Rust viewer.
- [Asset Studio](https://github.com/zorrobyte/asset-studio) provides a
  unusually explicit image-to-3D to Blender to validated GLB pipeline with
  manifests, LODs, collision meshes and measured timings. Its reference stack
  requires an NVIDIA RTX 5090 and roughly 105 GB of model weights, so it is
  not a local production shortcut on this AMD gfx1151 machine. Likewise,
  [MyMeshy](https://github.com/felippeomgt/mymeshy) supports only CUDA for
  real generation and falls back to placeholder meshes without NVIDIA. The
  useful transferable parts are the staged artifact contract and inspection,
  not their runtimes or a claim of effortless game-ready output.

### Method reset after the first scene trials

The first site and geology trials confirm the user's criticism: a correct
shader, a smoother berm, or a better material on a small prop still leaves a
mid-quality full frame. Reject a candidate when its main silhouette and
contact do not work in the 1080p play camera, even if the GLB is technically
valid. Stop iterating within an unsuitable source form: the hippo-based
grazer still reads as a pig after several edits, and several analytic Rime
heightfields still read as pale mounds. Both need a different source or
authoring method before another engine integration cycle.

Use a locked sequence for the next family: (1) paint or collect one whole-view
target and isolate the hero forms; (2) choose a scan, coherent commercial-use
library family, generated mesh with verified rights, or Blender-authored
family according to the object; (3) compose the large and medium forms in a
Blender stage at the actual Bevy camera angle; (4) import through the native
asset override and judge full, follow and restricted-seat frames at 100%
size; (5) inspect 10 to 20 seconds of ordinary motion, visibility and contact;
(6) only then optimize bytes, triangles and draw calls. Preserve the rejected
proofs so the next trial changes the method instead of repeating the shape.
No generated model, sourced kit or Blender beauty render is accepted by itself.

These examples sharpen the rejection rule. A scanned cliff pasted onto the
existing smooth hill, or a detailed exact resource node surrounded by the old
flat-shaded crystal stacks, leaves the low-quality majority of the frame in
place. Review the **screen area and continuity** changed by each candidate.
The current restricted-seat Rime frame still shows empty smooth banks over
most of the image, a bright road ribbon without a cut or shoulder, old
flat-shaded prism stacks beside a scan-derived work site, and an actor too
small to carry the scene. That is the present quality gap, not an asset count
to celebrate. The next accepted frame should remove these mismatches in one
composed view; a local texture or isolated prop that only changes a few
percent of pixels is a candidate to reject, even if it is technically sound.
The first accepted landscape pass should replace the visual skin of a broad
contiguous region while retaining public walkable heights. The first accepted
site pass should retire the mismatched public dressing near its exact node.
Finish the actor slice with contact, carried prop, visible node/station response
and normal-speed playback before judging its static pose.

## Immediate sprint: a connected Rime and Glass place

**Goal.** In one fixed replay frame, the public Rime-to-Glass bank, route,
work site and crystal field should read as one inhabited, geological place.
The change must cover enough of the full and follow camera to be obvious
without labels. This is a composition and asset-family spike, not a new sim
mechanic. The existing accepted bank material and public height field are the
starting point.

1. **Remove the slow asset loop.** Add a native-only local asset override that
   reads GLB and texture bytes from a directory using the same registry names
   as the embedded build. First copy the shipped assets into the override
   directory and confirm the pinned full/follow/seat captures match the normal
   native binary. The production and WASM binaries keep embedded assets. A
   restart on each candidate is sufficient; live reload is optional.
2. **Author one scene family.** Use Blender Python and editable source for
   three related scales: large broken ice and stratified rock faces that frame
   the route; medium shelves, ice blocks and talus that settle into the parent
   field; small snow deposits, fractured crystal clusters and work-site
   contact pieces. A few pieces should repeat with deliberate age and
   silhouette variants. Give crystals a host-rock base and a material transition
   so they look grown from the ground. Keep roads and actor feet on the public
   Rust height field. If a model changes the walkable shape, export or sample
   the same shape into that field before acceptance.
   Give the exported parts stable names and pack variants that share one
   atlas into a small number of GLBs. Preserve enough part boundaries for
   separate zone and node visibility. The Bot Crossing packer is a concrete
   example of merging glTF documents while retaining named nodes; its code is
   MIT, but the source packs still need their own asset-license review.
3. **Use clean sources as ingredients.** [Poly Haven's CC0 license](https://polyhaven.com/license)
   permits commercial redistribution. Its [Mountainside](https://polyhaven.com/a/mountainside)
   and [Rock Face 04](https://polyhaven.com/a/rock_face_04) are candidate
   form/material sources; choose only pieces that survive five-view and play
   camera inspection. Trim scan boundaries, decimate or retopologize, remove
   baked source lighting and incompatible colors, rebake self AO and normals,
   and put the family on a common restrained value/roughness board. A scan
   pasted into the bank as a standalone slab repeats the earlier failed trial.
4. **Integrate by visibility group.** Broad landform/dressing may depend only
   on public map topology and a seat's known zone. Exact playable resource
   meshes remain gated by that seat's current node observation. Do not bake
   hidden-zone contact shadows or resources into a visible shared asset.
   Reuse meshes/materials for repeated pieces and merge static geometry by
   material *within* a visibility group. One mega-mesh across zones would leak
   hidden silhouettes.
5. **Compare complete frames.** Capture the accepted and candidate 1920 by
   1080 full map at tick 2000, S0 follow at tick 2000 and 2.3x, restricted
   seat sequence 3244, a focused Rime/Glass view, and 10 to 20 seconds of
   ordinary route and work playback. Show research overlays off in at least
   one human-facing capture. Record specific frame coordinates for the five
   largest remaining defects. A critic should compare the whole image, not
   only the edited corner. Screen-cell edge/luma/saturation deltas can flag
   unintended flattening or palette drift; they do not measure beauty.

Timebox the first Blender and override-driven candidate to about one working
day after the override exists; allow another day to refine the winning family
and run the full gate. This is an estimate to expose whether the method speeds
iteration, not a quality claim. If the first candidate is still a smoother
bank with a few scattered props, stop and revise the scene composition before
adding detail. Do not spend more cycles on a new lone crystal, rock texture or
roof at that point.

### Acceptance and cost

At 100 percent 1080p size, the route must have a coherent surrounding cut,
the Rime and Glass sites must have distinct yet related landmarks, and the
ground/ice/crystals must share physical contacts and material response. At
least one new large silhouette and several distinct mid-scale forms should
read in the full-map image; the effect cannot exist only at a close camera.
Scientists, routes and threat cues remain clear. The restricted seat must show
no unknown entity or hidden terrain state; exact-node asset checks continue.
The real Bevy native and Chromium WebGL2 builds must load without material or
texture errors. Only after this visual gate, report GLB and texture bytes,
triangles, draw calls, memory and frame times against the accepted binary.
Run `python tools/viewer/glb_report.py path/to/candidate.glb` and store its JSON
with the fixed-camera captures. It reports scene bounds in raw glTF units,
triangle counts, primitive attributes, material texture bindings, images,
skins and animation names; the viewer's instance transform and actual
on-screen size still need separate inspection.
The current compact bank material added 13 to 18 MB resident memory in a short
local run, so new family costs need measurement; there is no assumed free
budget. Require a low-detail or fewer-scatter variant if the playable browser
cannot hold its target.

This sprint's first acceptance is one strong contiguous place. It does not
claim the full map or human GUI is commercial-ready. Repeat the method across
Vent, Moss, Cinder, station and fauna, then evaluate UI hierarchy and sound
against a recorded normal play session. A separate character/action package
should stage rigged scientists, tools, node contact, motion, VFX and a small
audio response together, first on one recorded Gather-to-deposit sequence.
Resolve the target from the recorded action and current seat observation, aim
the body and hand at it, attach the carried object to the hand, and let the
node and station respond at the relevant action ticks. Hide target-dependent
effects if the target is not currently visible. Inspect 10 to 20 seconds at
normal play speed with labels off. The isolated carry and Gather poses did
not read at play scale.

## Ownership for the next pass

- Viewer coordinator: native asset override, fixed capture contract,
  integration and CI, with production green after each merge.
- Geology artist: connected Rime/Glass landform and material family, including
  playable full/follow/seat evidence.
- Station/resource artist: host-rock and mineral/work-site kit as an external
  Blender family, coordinated on the same palette and ground contacts. Its
  exact-node visibility stays separate from public dressing.
- Character artist: pause isolated arm/cargo clip patches; design the
  character/action package around a normal-speed work sequence after the
  whole-scene method is working.

All candidates remain on WIP branches until the coordinator sees the exact
in-engine frames, the relevant fog checks and a green local build. The
coordinator merges and pushes accepted milestones to `reboot/manifesto`, then
checks CI before retiring WIP branches.
