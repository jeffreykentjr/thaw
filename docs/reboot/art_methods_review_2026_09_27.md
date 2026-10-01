# Scene material and asset methods review, 2026-09-27

This review checked source code, asset records and fixed Thaw captures behind
recent browser game showcases. It records two rejected terrain material spikes.
Neither shader nor atlas files were merged. The next art pass should start
from the integrated glacier and organic scene, and address form and contact.

## Methods worth adapting

1. **One terrain system from near field to horizon.** [Fable Cities' terrain
   shader](https://github.com/rawprogress/fable-cities/blob/main/src/modules/terrain/TerrainMaterial.js)
   blends material layers using slope, curvature, shore distance and control
   masks, samples rock on steep faces, and uses close and distant texture
   scales. Its [terrain chunks](https://github.com/rawprogress/fable-cities/blob/main/src/modules/terrain/TerrainChunks.js)
   apply the same rules to the distant ring; its [vegetation](https://github.com/rawprogress/fable-cities/blob/main/src/modules/terrain/Vegetation.js)
   is placed deterministically and instanced by kind and level of detail. The
   [asset credits](https://github.com/rawprogress/fable-cities/blob/main/public/assets/CREDITS.md)
   identify CC0 ambientCG, Poly Haven and Kenney sources. Thaw needs the
   shared near-to-horizon landform and biome-specific geometry first. Its
   current material colors are already visible at full-map scale, but the
   ground under them remains broad and smooth.
2. **Build related assets together, then verify in engine.** The [BLOCKS
   Blender asset log](https://github.com/Nipale-ai/blocks-openworld/blob/main/vorgehen/BAUPROTOKOLL-assets.md)
   describes headless scripted GLB families, one texture atlas per family,
   stable pivots and names, level-of-detail variants, four-view sheets, and a
   re-import contract check. Its [lightmap log](https://github.com/Nipale-ai/blocks-openworld/blob/main/vorgehen/BAUPROTOKOLL-lightmaps.md)
   records UV2 district bakes and eight KTX2 AO/lightmap files totaling about
   25.8 MB on disk and about 75 MB in video memory. This is a useful production
   pattern for Thaw's geology, growth and field-equipment families. BLOCKS has
   no repository license at the reviewed commit, so copy the method, not its
   code or assets. Thaw's sources should remain original or clearly licensed
   CC0; [Poly Haven's license](https://polyhaven.com/license) explicitly permits
   commercial use and redistribution.
3. **Model the edges that light reveals.** [Night Street's geometry](https://github.com/StarKnightt/night-street/blob/main/src/world/geometry.ts)
   puts camber, gutters, settled slabs and fixture depressions in the mesh,
   while its [surface baker](https://github.com/StarKnightt/night-street/blob/main/src/world/bake.ts)
   derives albedo, normal and packed occlusion/roughness/metalness from one
   material description. The [project README](https://github.com/StarKnightt/night-street)
   reports a 35 to 40 second first frame on an RTX 4060 from runtime shader
   compilation. Thaw should favor offline source-controlled asset baking and
   small shaders on WebGL2. Material detail cannot create a road cut, a rock
   face, or contact shade where the geometry has none.

## Thaw A/B result

The baseline was the accepted integrated viewer at `35bda0fd`. Both candidates
used the same 1920 by 1080 native AMD Vulkan capture settings: fauna replay
tick 2000 in full and Scientist 0 follow cameras (zoom 2.3), and restricted
seat fixture `session_fog_r60.jsonl` at sequence 3244. Each candidate ran in
the viewer without a shader validation error after its iteration. The local
review images are `/tmp/thaw-terrain-pbr-before-{world,follow,seat}.png`,
`/tmp/thaw-terrain-pbr-after-{world,follow,seat}.png`, and
`/tmp/thaw-terrain-pbr-multi-{world,follow,seat}.png` on the review machine.

| Candidate | Visual result | Decision |
|---|---|---|
| One CC0 snow texture sampled at two scales with slope-based value and roughness | Full, follow and seat images were nearly indistinguishable from baseline. Flat state-colored ground remained. | Reject. |
| Four-material snow, rock, soil and grass albedo plus normal/roughness atlases, prefiltered macro atlas, public known-region/state masks | Mineral slopes gained visible grain, but the full map grew brighter and the follow ground became a broad mustard field. Orange and olive state areas remained smooth in the follow and seat views. The gain did not justify three new texture bindings, atlas sources and shader maintenance. | Reject. |

The second candidate used a reproducible generator with pinned SHA-256 sources:
Poly Haven Snow Field Aerial and ambientCG Rock030, Ground054 and Grass004,
the latter identified in [Fable Cities' CC0 credits](https://github.com/rawprogress/fable-cities/blob/main/public/assets/CREDITS.md).
Its three 512-pixel atlases totaled about 1.5 MB. Masks used only regions
already known to the seat and terrain state currently visible to it. Neither
candidate changed simulation or live-play behavior. No browser or frame-time
run followed because both failed the fixed-image gate.

## Next experiment

Work on the integrated scene, not another isolated texture tweak. Shape one
station-to-biome transect with continuous vent and moss relief, a road shoulder
cut into the ground, and repeated mid-scale rock, flora and field-equipment
families that meet the ground. Keep heights shared with actors and props,
route clearance, and seat visibility. Compare fixed full, follow and seat
captures first; accept only when the scene reads as a continuous place at all
three scales. Then measure native frame time, browser startup and WebGL2 frame
time before committing the art pass.

## September 2026 follow-up: how the recent code-built games get their form

This follow-up checked projects published from July through September 2026,
their source or creator production notes, and Thaw's integrated 1920 by 1080
world and follow captures in `art_shots/combined_2026_09_27/`. The captures now
fill the camera, but the Moss trees repeat one angular silhouette, the Vent
spires and loose stones read as separate objects placed on smooth ground, and
the route shoulders have little graded transition into the terrain. The
specific deficit is connected form at several scales. A sharper texture on
the existing flat areas would leave those silhouettes and contacts unchanged.

### Ranked choices for the next production pass

1. **Build one complete landform and asset family around Moss Hollow and Vent
   Ridge.** [Operation Blackout's technical account](https://github.com/kelvincai522/operation-blackout/blob/main/docs/technical-writeup.md)
   and its [level sources](https://github.com/kelvincai522/operation-blackout/tree/main/src/world)
   show how many simple pieces become a rich place: beveled and relieved shape
   primitives, geometry merged into material buckets, repeated parts instanced,
   and grime, wetness and exposed edges painted into vertex colors. The author
   reports adding 84 percent more triangles to one level with only two more
   draw calls. Its finding that stains only resolve as finely as the vertex
   spacing is particularly useful for thaw edges. Thaw should use this method
   for a continuous route cut and bank, eroded vent strata, root-bearing soil,
   varied trunks and crowns, fallen growth, and small equipment bases, all
   sharing public ground-height and biome inputs. Author and bake the family
   offline so viewer startup remains short. The repository has no top-level
   license at the reviewed revision; this is a method reference, not a source
   for copied code or meshes.
2. **Use authored and CC0 form for the few silhouettes code handles poorly.**
   [3AGameFactory's actual asset review](https://github.com/OpenDCAI/GameFactory-3A/blob/main/agent_skills/asset_qa/3d_object/SKILL.md)
   routes exact rigid assemblies to code, licensed packs to reuse, and
   inseparable faces, creatures and trees to generation. It records a generated
   rifle scope at nearly 20,000 triangles that a short lathe profile made more
   cleanly, and models that would not omit wheels when prompted. Apply the
   same boundary here: station machinery, road fixtures and vehicles need
   authored parts with known pivots; one prominent organic trunk or root arch
   is a reasonable generated-mesh trial after a clean-rights source is chosen.
   A [Meshy Smart Topology GLB](https://docs.meshy.ai/en/api/image-to-3d)
   could supply 4,000 to 8,000 faces and PBR maps, followed by five-view mesh
   inspection, pivot and scale repair, one 1K material atlas, and lower-detail
   variants. [Meshy's free output is CC BY 4.0](https://docs.meshy.ai/en/webapp/pricing),
   which needs attribution and the project's approval before shipping. Do not
   use free [Tripo output, whose provider retains the rights](https://www.tripo3d.ai/help/privacy-policy/how-to-use-tripo-models-commercially),
   or local [Hunyuan3D-2.1, whose license excludes UK use and output](https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1/blob/main/LICENSE).
   This is a selective shape source, not a way to generate the whole landscape.
3. **Make light and contact a single scene decision after the geometry works.**
   [HITSCAN's asset pipeline](https://github.com/james-see/hitscan/blob/main/tools/assets/README.md)
   downloads CC0 Poly Haven material sources, processes them offline and keeps
   a provenance manifest. Its [renderer review](https://github.com/james-see/hitscan)
   distinguishes contact and cavity occlusion from a blanket dark overlay and
   records that frame-time and capture determinism defects defeated its first
   visual measurements. For Thaw, ground contact, station work lights, sun/fill
   balance and value contrast should be tuned in one fixed full/follow/seat
   scene. Add only the light and material detail that survives that comparison.
   HITSCAN's source is AGPL-3.0; its CC0 acquisition pattern is reusable, but
   copying renderer code would create an avoidable license obligation.

The [Fable 5.1 worlds source and production note](https://github.com/PhiloLabs/fable51-worlds)
show a further useful discipline: asset kits are assembled against scene data,
then fixed camera views are compared with reference images. Its source is MIT,
but its OSM-derived real-world geometry and photographed references are not a
drop-in rights-clean Thaw asset library. The transferable part is the
camera-matched review of a whole place. [Claude of Duty's source and retrospective](https://github.com/KenTokyo/Claude-of-Duty)
also warn against treating code-only graphics as a commercial shortcut: even
with 19 procedural materials, modular buildings and a large effects pipeline,
its authors scored their own frames at 5.05 of 10 against their target and
identified mannequin-like characters, weak close materials and about 28 to
30 fps at Retina resolution. Its useful tool is the fixed shot set, not its
claim to have eliminated art assets.

### One implementable experiment

Make a single Moss-to-Vent transect in the existing Bevy renderer. Export
editable Blender source for three related families: a bank and erosion mesh
joined to the route, organic trunks and fallen roots with several distinct
crowns, and vent rock with fractured strata. Give every repeated object a
ground-footprint or foundation, scale and rotate from seeded public map data,
merge static geometry by material where visibility allows it, and instance
small repeated parts. Use vertex colors for broad staining and wear; reserve
texture maps for surface detail that is visible at follow distance. Keep
separate visibility groups so the seat camera cannot see unknown objects.

Review the same replay tick 2000 world and Scientist 0 follow cameras plus the
restricted seat fixture at sequence 3244 before adding any other biome. Accept
the scene only if its silhouette, landform and object contacts improve in all
three 1080p frames, its scientist and threat cues remain legible, and no fog
leak appears. Then measure Chromium WebGL2 first frame, moving p95 frame time,
draw calls and asset bytes on the AMD machine against the current integrated
viewer. A model sheet or a Blender beauty render alone does not pass this
gate. No paid service or uncertain-rights asset is required for the first
transect.
