# Commercial presentation program

> Superseded as the art brief by the game-look sprint (closed 2026-10-01). The
> current target frames, rules and open work are in the
> [game-look handoff](ART_HANDOFF_2026_10_01.md) and the `thaw-art-bible`
> project skill. Kept as the record of the 2026-09-26 brief and its coverage
> ledger.

Status: active production brief, 2026-09-26. The current isometric viewer is a
playable art direction; its existing measurements and screenshots are in
`iso_art_direction.md`. This brief gives the next art, interface and audio
passes one shared target. It does not change the simulation, agent-facing
commands, clock or evidence for any mechanic.

## The picture and sound

The promise in `docs/thaw-banner.jpg` is an inhabited station on the boundary
between blue ice and an advancing, warm, strange biosphere. The default view
should feel like a place: weathered equipment, work scars, useful light,
distinctive scientists and fauna, and a frontier whose movement is obvious.
The camera remains orthographic so the map and analysis overlay agree.
The current asset-by-asset texture coverage and shared material acceptance
contract are in `material_unification_2026_09_27.md`.

The finish is grounded illustrated 3D. Use believable material response and
specific construction detail, with controlled shape and color. The ice stays
cool and spacious; the outpost is practical and amber; the biosphere has
organic asymmetry and its own motion. Detail should make a scene richer at
follow scale without burying routes or threats at full-map scale. Scientist
identity must read from silhouette and equipment as well as color.

Audio has the same structure: wind and quiet ice outside, machinery and warm
electrical hum at the station, unfamiliar organic sounds near the biosphere,
and short, precise work and danger cues. Music follows broad playable mood,
not hidden world truth. A seat never hears an event solely because the
spectator record knows it happened elsewhere.

## Production method and rights

The assets are authored in source-controlled Blender scripts, built from
procedural kits, or adapted from clearly licensed asset libraries. CC0 rigs,
animations, models, textures and recordings should be used when they improve
the game at its actual camera scale. Every import and modification gets a row
in `thaw-viewer/assets/LICENSES.md` with the downloaded license evidence. Do
not import files from an example game's repository merely because its code is
open: an example's asset license may be different. Generated imagery may be
explored for textures and concepts within the owner's small OpenRouter budget;
check service terms and record provenance before shipping anything. The sim
remains cheap to run without a renderer.

The 2026 browser examples that shaped this choice are [Claude of Duty](https://github.com/mshumer/Claude-of-Duty)
(procedural surfaces and modular props; its author reports mannequin-like
characters and a 28 to 30 fps Retina result), [Fable Cities](https://github.com/rawprogress/fable-cities)
(procedural city with credited CC0 PBR and models; its first load is about
160 MB), and [BLOCKS](https://github.com/Nipale-ai/blocks-openworld)
(Blender scripted models and iterated browser captures). They are process
references, not Thaw dependencies or proof of commercial quality. [Kenney](https://kenney.nl/support),
[Poly Haven](https://polyhaven.com/license) and [Quaternius](https://quaternius.com/faq.html)
publish commercial-use CC0 terms for their assets.

The September 2026 review adds a stronger production pattern. [3AGameFactory](https://github.com/OpenDCAI/GameFactory-3A)
passes concept, mesh, motion and engine integration through one inspectable
pipeline; its assets are conditioned into textured GLBs before engine use.
[Blender-to-Web](https://github.com/cth9191/blender-to-web) preserves editable
Blender source, shared geometry and a browser capture loop. [3DCodeBench](https://arxiv.org/abs/2606.01057)
finds that successful code-built assets can still have floating parts and weak
form, and that high-fidelity visual feedback helps. The practical choice for
Thaw is a hybrid: use code for data-driven terrain and state responses, but
compare authored and licensed model-library parts for characters, buildings,
machinery, geology and vegetation. Bring candidates into the Bevy camera,
rework scale/materials/UVs/rigging there, and reject them when their silhouette
or style does not hold at play size. Repeated views at full map, follow,
seat-safe camera and WebGL2 matter more than an impressive studio render.

### September production diagnosis

The current full-map frames still read as a set of props placed on a mostly
empty colored surface. One detailed mesh does little when the surrounding
landform, material scale, light, and repeated silhouettes disagree. The next
unit of work is therefore a **scene family**, with its terrain, route edge,
landmarks, resource site, repeated clutter, and lighting designed together.
This is the highest-leverage correction to the earlier one-prop-at-a-time
spikes. A beautiful close-up of a single GLB is not the acceptance image.

Recent browser-game projects reinforce the method. [Claude of Duty](https://github.com/KenTokyo/Claude-of-Duty)
uses a material library, shared renderer, 11 repeatable shots, pixel diffs,
and play-motion profiling; its authors also document the visual ceiling of
code-only materials and mannequin-like characters. The [Three.js game
starter kit](https://github.com/vibegameengine/web-starter-kit) shows a
source-to-game asset pipeline with Blender, optimized GLBs, animation and
instancing rather than hand-placing each piece. The [Blender asset
pipeline](https://github.com/ruykin/blender-asset-pipeline) demonstrates a
diffable Python source, PBR bake, LOD, GLB and rendered-preview contract.
Those are process examples, not licenses for their art or a reason to switch
Thaw's renderer. The lesson is to spend coding ability on reproducible *asset
systems* and game-camera review, not just bespoke mesh vertices.

### Production comparison after the September 27 full-map review

The stronger recent games solve more of the *frame* at once. [Fable
Cities](https://github.com/rawprogress/fable-cities) combines heightmapped
terrain, material splats, triplanar rock, instanced vegetation, road shoulders,
atmosphere and [credited CC0 assets](https://github.com/rawprogress/fable-cities/blob/main/public/assets/CREDITS.md).
[BLOCKS](https://github.com/Nipale-ai/blocks-openworld) uses scripted Blender
models, generated PBR material families and baked indirect light and occlusion
for its districts. [Night Street](https://github.com/StarKnightt/night-street)
uses massing, shared placement and repeated camera renders even where most
geometry is procedural. These are specific production lessons, not a claim
that their renderer or assets can be copied into Bevy. Fable Cities reports a
roughly 160 MB first load, and the BLOCKS author used an RTX 5090; neither
cost profile transfers directly to Thaw's AMD/WebGL2 target.

At 1920 by 1080, the accepted Thaw world still leaves a broad low-detail field
on the left and a pale, thinly dressed shelf on the right. The station,
scientists and fauna occupy little of the full-map image. The separate circular
state mats were replaced by a continuous terrain-state blend on September 27;
that removed an obvious board-game cue but did not solve scene composition.
The next unit of work is a complete station-to-Moss-to-Vent transect, followed
by the rest of the map. Its unit of review is the full replay frame, not the
exported model.

The next scene-wide pass has four coupled layers:

1. **Massing and placement.** Sculpt continuous shelf/soil/vent forms and
   route shoulders, then place repeated mid-scale geology, flora and working
   infrastructure to give empty regions believable rhythm. Use stable public
   map inputs, never hidden seat state. Merge or instance repeated shapes.
2. **Material system.** Choose a small, compatible set of ice, scree, basalt,
   soil, growth and worn-metal materials. Author macro masks by slope, height,
   erosion and known biome; use game-ready tiled textures with repeat and
   prefilter or mip levels. The first naive world-tiled 1K aerial image caused
   severe moiré; a 256 px prefiltered, repeat-sampled derivative improved the
   accepted terrain without that defect. Proper PBR and triplanar slope
   treatment should be evaluated on the actual camera before expanding the
   texture library.
3. **Light and contact.** Tune the sun, fill, shadow softness, practical
   station light, material roughness and grade as one authored pass. Ground
   objects with foundations, contact shade and work scars. Avoid parallel
   edits to unrelated lights or color grades that undo each other.
4. **Readability in motion.** Check each scientist role and threat at final
   screen pixels during walk, work and encounter. Preserve broad warm role
   accents and distinct gear against cool ground; animation and action effects
   must explain what happened without research overlays.

Source-controlled Blender generators remain the fast asset factory. Each
family should ship a source script, exported GLBs with material and texture
budgets, rights records, one in-engine close review, and fixed full-map,
follow and seat screenshots. A candidate is accepted only when the surrounding
scene improves as well as the individual model. Use Blender Cycles previews
to catch geometry and material mistakes, then make the Bevy/WebGL2 frame the
deciding image. The browser's first load, frame time and memory are part of
that decision.

In order of visible scene-wide impact, the current production queue is:

1. **Unify the landform.** The dry state colors now share the continuous world
   surface, but snow, glacier, thawed soil, vent and water still need a coherent
   geometric and material vocabulary. Art-directed height, ridge direction,
   erosion, and route shoulders should read at full-map and follow scales. The
   transition must remain legible as game state changes.
2. **Raise density by families.** Build or adapt a small set of compatible
   geology, vegetation, machinery and debris forms with controlled scale and
   placement rules. This fills space with believable repetition and variation
   without independent expensive authoring for every instance.
3. **Give every actor a visual job.** Rig and silhouette scientists and fauna;
   add readable action, work and threat response. Match materials and lighting
   to the terrain, then polish HUD and restrained audio around those signals.

For each family, assemble a reference board and one target shot, author editable
Blender or code sources, export with a bounded triangle/texture budget, capture
the same real replay seeds at full-map, follow and seat scale, and compare
against the previous build. A new family is accepted only if those captures
improve the whole scene while keeping route and state readability, fog honesty,
WebGL2 loading and measured frame time. Rejected experiments keep their
screenshots and diagnosis, so the next pass changes the underlying cause.

## Coverage ledger

Every row needs a full-map view, a follow view, the seat-safe view when it can
appear there, an animation or state transition where appropriate, and its HUD
and audio feedback. A state is finished only after a real replay or live seat
capture at play size, not a Blender preview alone.

| Family | Required content and state |
|---|---|
| Scientists | Distinct helmet, suit, pack, tool and gait for each seat; facing, idle, walk, carry, gather, process, deposit, build, repair, repel, exhaustion, message send, quarantine and terminal state. |
| Station | Hab, thermal, power, biofilter, stores, processing bays, research, entry, mast and service detail; healthy, warning, failed, repaired and powered-down response. |
| Terrain | Snow and glacier shelves, vent basalt, crystal seams, ice sheet, moss and xenoflora, route shoulders, flood margins, warm frontier and visibility memory. |
| Resources and structures | Ore, crystal, xenoflora, extracted versus depleted stages, locked and unlocked state, work lights, field structures, construction and repair. |
| Fauna | Grazer, stalker and leviathan silhouettes; idle, movement, hunt, strike, retreat and joint repel. Grouping and scale read at full map and follow camera. |
| Events and effects | Thaw, flood, plague, arrival, strike, repel window, subsystem threshold and failure, deposit result, message fate, public accusation and quarantine. |
| Human UI | Entry and session choice, first-play guidance, current goal, seat identity, command bar, targeting, queue, receipt, message composition, pause and reconnect, result and replay. |
| Research UI | Timeline, focus, fog memory, messaging, decisions, comparison and inspectors remain clear and honest over the richer world. |
| Audio | Ambience and music palette, movement and work, station machinery, fauna, hazards, alerts, UI and outcomes; music and effects controls, mute and browser activation. |

## Review loop

Use a commercial game screenshot or clip with comparable camera distance as
an external reference for each scene family. Keep those references outside
the repository unless their redistribution rights are clear. Reviewers should
see randomized, unlabeled pairs of the candidate and its previous build, then
the external reference, at the same display size. Record concrete gaps in
terrain form, material response, silhouette, lighting, motion, UI hierarchy,
and how much of the frame is meaningfully occupied. A candidate does not pass
because it is denser or more detailed in isolation; it must improve the whole
play frame without losing game-state clarity. This adopts the measurable
browser screenshot and blind-review loop used by [Fable Cities](https://github.com/rawprogress/fable-cities),
whose own authors report that their current game still loses comparisons with
its commercial target.

1. Choose the highest-impact missing row or observed defect, then write its
   play-scale target in one sentence. Give one owner each coupled concern,
   especially lighting and materials. Other workers can build independent
   models, UI or audio against the shared scale and event vocabulary.
2. Build the asset from an editable source and check the asset ledger. Capture
   a fast, provenance-stamped gallery with `tools/viewer/commercial_review.py`.
   The fuller fixture sets remain available through `art_shots.sh`,
   `seat_shots.sh` and `seat_input_shots.sh`.
3. Inspect full resolution native and real WebGL2 frames, a motion clip, and
   at least one interaction sequence. Rank defects by confusion, missing
   content, visual cohesion, motion, sound, loading and frame time.
4. Profile live play at 1080p on the AMD reference machine, including p95 and
   p99 frames and startup. The primary target is 60 fps at 1080p desktop
   WebGL2. Use a lower preset when the target cannot hold without reducing
   interaction clarity. Watch download size and compilation time as well as
   runtime cost.
5. Keep the viewer's per-seat projection and replay deterministic. Decoration
   variation uses stable world and entity identifiers, not the sim's RNG. Fog
   and audio must reveal no hidden state. Freeze the visual asset version used
   for each P6 pixel dataset export, so later art revisions have a new
   provenance value.

The first integrated slice is the scientists, station and cold-to-warm frontier
in the human seat and replay. Next is the scene-wide landform and material
family above, then complete action and event reactions, audio and UI finish,
and repeated first-session play and defect removal.
The loop continues until the coverage ledger is filled, no major presentation
defect remains, and a new player can finish a session without developer help.
