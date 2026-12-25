# Offline surface materials

Use one physical material language across crystals, fungi, suits, tools, and
station props. Palette, silhouette, and large surface regions should read at
the actual isometric camera and in first person. Fine texture supports them.
The art bible in `tools/viewer/art_bible/README.md` defines the accepted
world palette and lighting.

This pipeline needs Blender, NumPy, and Pillow. It uses no image-generation
service or account. The existing optional generated textures are still usable;
new levels do not require new paid textures.

## Build Nansen and the survey line

Run the station recipe with NumPy and Pillow in the repository environment.

```sh
.venv/bin/python tools/viewer/finish_expedition_kit.py --station \
    thaw-viewer/assets/mesh target/expedition-preview/mesh
```

`polar_station.py` builds the habitat, raised workshops, boiler, condensers
and antenna. It reads the installed station for its light, named effect
anchors and power-controlled window material. It forms new pressure shells
and a sample receiver whose work face still matches the recorded contact.
The deep foundation courses support the modules on uneven ground.
`polar_survey.py` builds the tracked laboratory, field relay, sampler and
survey tripod. They use the same original panel and glass charts as the
station. The signs use the bundled Barlow Condensed font. Each GLB has two
draws so the lamps stay independent of the hardware.

Use `--asset-override target/expedition-preview` with the native viewer to
compare a candidate against the installed meshes. Check the hatch from the
helmet camera and the station at the normal play scale. The station panel
and door anchor are checked in `tools/viewer/test_procedural_surfaces.py`.
The viewer tests the station shell against its camera clearance volumes.

## Finish the expedition meshes

To rebuild the mineral and fungus finishes as well, copy their
November painted GLBs into a source folder with the five station and survey
models. Use the November versions of `thaw_cryo_outcrop.glb`,
`thaw_crystal_cluster.glb`, `thaw_geothermal_site.glb` and `thaw_moss_colony.glb`
from before the December 14 finish. The mineral maps and living pigments
layer onto those existing draws. Keep the input and output directories
separate.

```sh
.venv/bin/python tools/viewer/finish_expedition_kit.py target/art/launch-source target/expedition-preview/mesh
```

## Assemble the field equipment and ice

Run these recipes last. The second replaces both crystal files in the preview
directory with the current Glass Basin geometry.

```sh
.venv/bin/python tools/viewer/build_fieldworks.py target/expedition-preview/mesh
.venv/bin/python tools/viewer/build_basin_ice.py target/expedition-preview/mesh
.venv/bin/python tools/viewer/build_basin_colonies.py target/expedition-preview/mesh
```

The field kit uses a separate glTF scene per moving component. Keep the
scene order aligned with `Part` in `thaw-viewer/src/art/fieldworks.rs`.
Obsidian and silica have standalone models for the presentation pack.

The colony recipe replaces the earlier painted fungi. The gathering site
uses three scenes in one GLB. The work surface stays still in the first,
the second carries perennial roots and the last contains the regrowing
outer fruit. Update `MOSS_COLONY` in `art/work_surface.rs` with the printed
triangle centers when changing the crowns. The three decorative forms
are separate, single-scene meshes.

The ice recipe prints triangle centers for `art/work_surface.rs`. The last
point is the crown used when the working face is buried. Check both the
contacts and tangent frames with `tools/viewer/test_procedural_surfaces.py`.

## Build the airborne leviathan

The lofts, pigment, skin texture and glide clip are built together. The first
animation drives the fan tips, trailing membranes, feeding lobes, throat,
palate, attached fronds and tail. The hollow intake rolls back into the
trunk. Keep a nonzero radius at the buried roots of the filter folds.
The viewer banks the full model along a rising curve for 174 ticks after
an observed repel. A restricted seat must still see the last known zone.

```sh
THAW_BLENDER=blender \
  .venv/bin/python tools/viewer/build_leviathan.py \
    --out target/expedition-preview/mesh/thaw_leviathan.glb \
    --preview target/leviathan-views \
    --portrait target/expedition-preview/ui/fauna_leviathan_close.png
```

Only the optional review images and selected-fauna portrait need Blender.
The renderer imports the exported GLB and uses Cycles on the CPU. Check the
moving silhouette in Field Emergency and the gills from the helmet camera.

## November painted sources

These earlier recipes produce the source meshes for the December finish.
`paint_surfaces.py` takes a builder's raw,
flat-colored GLB and a recipe that describes each named material, and bakes
one base-color atlas and one occlusion-roughness-metallic atlas with Cycles
on the CPU. Everything comes from the geometry: value per facet and per
part, cavity dirt from ambient occlusion, grime rising from the ground,
run-off streaks, oxide and tarnish blotches, worn edges, snow settled on
upward faces and caught in creases, and gill lines and rim-to-throat
gradients from the fungus builder's lathe charts. It uses no image source.
Faces nothing can see are dropped before charting. The viewer builds the
mip chains when a mesh texture loads (`src/art/mesh_mips.rs`).

```sh
B=~/.local/opt/blender-5.2.1-linux-x64/blender   # or THAW_BLENDER
P=.venv/bin/python
M=target/art/launch-source   # copy the November sources here before matching heights

$B -b --python tools/viewer/build_station_kit.py
$P tools/viewer/paint_surfaces.py target/art/thaw_station_kit_raw.glb $M/thaw_station.glb \
    --recipe tools/viewer/materials/station_paint.json

$B -b --python tools/viewer/build_transect_family.py -- --output $PWD/target/art/raw_transect
$B -b --python tools/viewer/build_traced_crawler.py
for n in crawler hub pylon sampler; do
  $P tools/viewer/paint_surfaces.py target/art/raw_transect/thaw_transect_$n.glb $M/thaw_transect_$n.glb \
      --recipe tools/viewer/materials/props_paint.json --match-height $M/thaw_transect_$n.glb
done

$B -b --python tools/viewer/build_fungus_family.py
# adult -> thaw_trellis_moss_adult (the recipe's 16,000 triangles); juvenile,
# spent and colony (thaw_moss_colony) add --tri-budget 10000.
$P tools/viewer/paint_surfaces.py target/art/thaw_fungus_adult_raw.glb $M/thaw_trellis_moss_adult.glb \
    --recipe tools/viewer/materials/fungus_paint.json --match-height $M/thaw_trellis_moss_adult.glb

$B -b --python tools/viewer/build_crystal_growth.py
$P tools/viewer/paint_surfaces.py target/art/thaw_crystal_growth_raw.glb $M/thaw_cryo_outcrop.glb \
    --recipe tools/viewer/materials/crystal_paint.json --match-height $M/thaw_cryo_outcrop.glb
```

The crystal-field dressing cluster (`thaw_crystal_cluster.glb`) keeps its
reviewed `bake_materials.py` bake with a tangent-space normal map, which
`test_procedural_surfaces.py` holds it to.

`--match-height` keeps the scale chart: it sizes the output to the height of
the GLB it replaces. The station is authored at its final size. A recipe
entry with `"keep": true` stays its own material for the viewer to drive
(`station_windows`), with a small glow texture that gives each window a hot
core and a dimmer rim. The look's emissive rule multiplies that texture by its own amber, so the
texture stays near white. Snow albedo is a cool white (`snow_color`): the warm
key renders a neutral albedo cream, and the follow camera's cool-light check
leaves little room for a stronger blue. Check a repaint at the game cameras with
`--asset-override`, never from the atlas alone. The 2k station bake takes
about three minutes.

The three scientist uniforms use `paint_suits.py` (NumPy and Pillow).
Repaint the current GLBs, including any fitted equipment, from the project
root. Use `--role surveyor`, `--role engineer` or `--role biologist` to
select saffron, oxide red or teal.

```sh
.venv/bin/python tools/viewer/paint_suits.py \
    thaw-viewer/assets/mesh/thaw_scientist_surveyor.glb \
    target/art/suits/thaw_scientist_surveyor.glb --role surveyor
```

The painter uses the bind-pose position at each texel to wrap seams,
guards and ripstop threads across the existing UV charts. It bakes the
base color, roughness and metalness. Only the chest indicator emits
light. On a shipped suit it keeps the entire mesh, UVs, rig, clips and
attached gear. Check the result with the viewer's asset override before
replacing a bundled file.

For a new vertex-colored export, the painter first separates the UV
charts and turns the vertex colors white. Only new exports need the
following equipment step. Do not substitute an old character export for
a fitted suit.

The surveyor's and biologist's attached equipment is painted next, in
place, by `paint_gear.py` (same inputs, no Blender):

```sh
.venv/bin/python tools/viewer/paint_gear.py thaw-viewer/assets/mesh/thaw_scientist_surveyor.glb \
    thaw-viewer/assets/mesh/thaw_scientist_surveyor.glb --sheet /tmp/gear.png
```

Each part keeps its geometry, skin, node and mesh, which
`test_scientist_equipment.py` holds. Its UV chart moves into one tile of a
shared atlas and the tile is painted from the texel's position on the part:
panel lines, bolts, slats, ribs, glass readouts and worn bevels. It refuses
a file it has already painted, so run it once, after `paint_suits.py`.

Carried goods are described under "Carried goods and the raw cache". The older
sections below describe the earlier bakes and optional previews.

## Static authored assets

Start from an untextured authored GLB, before palette-collapse restyling. Several
older restyles reduce triangle UVs to swatch coordinates. Those UVs cannot
support a spatial normal map. A texture painted over them will fail.

Build raw sources from committed authoring code using the Blender resolved by
`tools/viewer/blender_path.py` (or `THAW_BLENDER`):

```sh
blender -b --python tools/viewer/build_crystal_growth.py
blender -b --python tools/viewer/build_fungus_family.py
blender -b --python tools/viewer/build_transect_family.py -- --output target/art/raw_transect
```

```sh
.venv/bin/python tools/viewer/bake_materials.py target/art/thaw_crystal_growth_raw.glb target/my_pack/assets/mesh/crystal.glb --profile mineral --materials tools/viewer/materials/crystal_profiles.json --swatches tools/viewer/materials/crystal_swatches.json --bevel-meters .008 --match-size thaw-viewer/assets/mesh/thaw_cryo_outcrop.glb --size 512
```

The baker applies world transforms, joins static meshes, creates nondegenerate
UV islands with margins, and bakes local color, tangent normals, emission, and
packed occlusion/roughness/metalness. Original flat swatches set the color. `--pigment-attribute COLOR_1` can
explicitly bake an authored biological pigment gradient from an extra glTF
color set. Never select a lighting or AO mask as pigment. Extra color sets can
be discarded by importers; the baker selects the named set before import. It
preserves source emissive energy. It refuses rigs and existing image textures
because replacing their UVs could break skinning or existing painted maps.
`--match-size` matches the accepted model's height, useful when an old restyle
also changed units. Check width and ground contact in the game afterward.
Static baking welds coincident vertices before UV generation.
Decorative colony support authoring has a separate opt-in
[hierarchy-preserving workflow](../../docs/play/colony_supported_parts.md).
`--bevel-meters` adds physical edges before
unwrapping. Mineral faces use their palette and physical reflections rather
than a crackle overlay. `--swatches` accepts linear RGBA colors by material name;
`--materials` assigns physical profiles. Recipes under `materials/` are reusable
authoring inputs. `--emission-fraction` preserves an accepted low biological
emission, expressed as a fraction of the source swatch, when rebuilding a raw
source that predates its restyle. It defaults to zero and must not replace
proper normals or lighting.

Profiles cover mineral, ice, fungus, rock, fabric, ceramic, metal, rubber, and
glass. For a tool with several surfaces, supply `--materials FILE.json` with
material names mapped to profiles. Do not give canvas or frost a metal profile.
Patterns use object coordinates in the repository's ten-units-per-meter art
convention. They are baked once, so the runtime uses ordinary glTF PBR textures.

Base color has no baked lighting. Tangent normals use the OpenGL convention.
ORM has white occlusion, roughness in green, and metalness in blue. The viewer
provides ambient shading; do not multiply a second strong AO bake into color.
Roughness varies within a narrow range for each physical family. Emission
belongs to specific lamps, seams, and living accents, with small bloom.

## Optional grazer tissue finish

This example starts with the earlier grazer and its constant-coordinate
palette atlas. For the bundled animal with painted UV0 maps and tangents, see
[Rebuild the bundled grazer](ANIMATION.md#rebuild-the-bundled-grazer).
`grazer_surfaces.py` stages an original color and roughness finish on UV1 while
preserving the existing geometry, indices, normal and shading data, UV0,
hierarchy, skin, clips, motion metadata, and amber eye emission. It retains the
original binary as a byte-identical prefix. The bundled GLB is unchanged.

```sh
.venv/bin/python tools/viewer/rig_quadruped.py tools/viewer/rigs/source/thaw_grazer.glb target/grazer-surface-preview/palette.glb --profile tools/viewer/rigs/grazer.json
.venv/bin/python tools/viewer/grazer_surfaces.py target/grazer-surface-preview/palette.glb target/grazer-surface-preview/assets/mesh/thaw_grazer.glb
.venv/bin/python -m pytest -q tools/viewer/test_grazer_surfaces.py
```

Use a fresh output path; the tool refuses existing output and repeated finishing.
`materials/grazer_surfaces.json` selects the seven original palette tissues,
component-local projection planes, growth bands, and physical roughness ranges.
Six shell plates have two broad growth boundaries; hide has two sparse crease
fields; horns have three age bands and tip polish; hooves have a contact tide
mark. The pigment contrast is designed for the small plate footprint in a
gameplay view, with paired roughness separating worn shell from flexible skin.
No image API,
external photograph, baked illumination, AO addition, or random noise is used.

Each existing connected component receives a padded tile in two 512-pixel
atlases. Opposite faces intentionally share projected pigment and roughness.
These are material projections, not unique anatomical UV charts. Edge-on faces
can compress detail; front/back-specific paint needs another authoring design.
The original emissive texture continues to use UV0. Base color and MR declare
UV1, supported independently by the Bevy glTF material loader.

There is no normal map in this preview. The animal has no tangents, and Bevy's
automatic tangent generation reads its collapsed UV0. A normal texture with
`texCoord=1` alone would not establish a correct tangent frame.

For a paired native capture, add
`--asset-override target/grazer-surface-preview/assets` to the same viewer,
recording, tick, camera, and look arguments used for the baseline. This also
replaces custom species that reuse the bundled grazer file. Browser comparison
must stage a pack whose existing fauna entries retain their names and scales
and select this candidate, using the existing presentation-input workflow.
Native overrides do not change browser assets.

Authoring and preservation checks pass after fresh independent review. The
revised native comparison has eight matched stills and two complete eight-second
movies, with all 480 frames decoded and matching camera/fauna motion. A fixed-eye
close view shows the whole foreground animal and visible shell growth rings.
Skin and silhouette remain simple; the original station partly obscures the
small movie subjects. All capture and audit process groups are closed.
See the [matched review record](../../docs/play/grazer_surface_review.md)
for commands, inputs and local images and movies. The earlier weak-detail comparison and
failed replacement startup remain preserved separately. Browser frames,
feeding, whole-rig contact, official camera checks and rendered art acceptance
remain before default replacement. The candidate stays optional.

## Atlas coverage and geometry budgets

The default `--uv-margin-pixels 4` requests a four-pixel gap between UV islands.
Bake dilation fills half that gap from each side. Padding stays tied to the
texture size; the old relative margin could leave a dense cluster with many
triangles sampling empty atlas pixels. Two pixels is the minimum; use wider
padding only when the camera or mip levels show a seam, because wider gaps
leave less room for the actual surfaces.

The baker prints triangle count, median UV area in square pixels, and how many
UV triangles cover less than one pixel. A warning is guidance for inspection,
not a visual pass or a guarantee of a defect. A narrow triangle can still
render correctly through neighboring texels; an atlas with adequate area can
still have bad seams or material choices. Try a simpler cluster or separate
atlases before increasing every family to 1024 pixels.

`--tri-budget 14000` optionally decimates a static mesh after welding and
beveling, before unwrapping. It keeps the source material regions and pigment
attributes. Check thin stalks, rims, silhouettes, and seams after reduction.
It never applies to a rig. For example, build the raw fungus family above, then
stage its adult without replacing the bundled asset:

```sh
.venv/bin/python tools/viewer/bake_materials.py target/art/thaw_fungus_adult_raw.glb target/fungus_preview/mesh/thaw_trellis_moss_adult.glb --profile fungus --pigment-attribute COLOR_0 --swatches tools/viewer/materials/fungus_swatches.json --tri-budget 14000 --match-size thaw-viewer/assets/mesh/thaw_trellis_moss_adult.glb --size 512
```

This command uses the accepted family swatches and the source emission. It is an authoring preview;
it has not passed the family acceptance review. The bundled crystal and fungi
stay unchanged when the baker changes. Review regenerated atlases again before
replacing them. [The material record](../../docs/play/material_review.md)
explains the observed failure and the limits of the diagnostic comparisons.

## Continuous source charts

The fungus builder now exports continuous UV charts around each lathed cup
and stalk. A seam closes each chart; roots, pods, and other pieces without
charts can still use generated projection. Baking with `--uv-layout source`
keeps the valid charts, projects only faces with zero UV area, normalizes
island density, and packs the atlas with the requested pixel padding.
It requires an existing source UV map. The default `generated` mode still
projects the entire mesh.

```sh
.venv/bin/python tools/viewer/bake_materials.py target/art/thaw_fungus_adult_raw.glb target/fungus_source_preview/mesh/thaw_trellis_moss_adult.glb --profile fungus --pigment-attribute COLOR_0 --swatches tools/viewer/materials/fungus_swatches.json --match-size thaw-viewer/assets/mesh/thaw_trellis_moss_adult.glb --uv-layout source --size 1024
```

The fresh raw builder's biological gradient is `COLOR_0`; earlier intermediate
exports used `COLOR_1`. Select the actual source attribute rather than assuming
the intermediate name. This comparison uses 1024 pixels to match the earlier
seam diagnostic, not as a new default. Compare at 512 before choosing a shipped
budget. A source chart can still have distortion or seams, and topology changes
from beveling or decimation still need inspection. The bundled fungus family
is unchanged.

## Close-view field equipment

Run `.venv/bin/python tools/viewer/build_expedition_glove.py` to rebuild
the bundled gauntlet and sample probe. The handle sits at an angle to
the probe. The back of the hand bridges the wrist seal and four knuckles.
Three hinges per finger close around the handle, with the thumb braced
on the other side. The sample vessel uses this same grip. Keep the handle
axis and center in sync with `GRIP_AXIS` and `CARGO_IN_HAND` in `ego.rs`.
For console work the index straightens and presses the panel with the
tip of the glove. A native test checks the pad vertices in this pose.

During a gather the viewer sweeps the probe shoes, neck and housing against
visible fungal surfaces and retracts the wrist to the first contact.
This affects only the rendered pose.
The thumbnail in the scene is too small to check that fit. Run the tool grip
and recorded gather tests.

### Earlier equipment prototype

The October family below is a separate offline preview. It still supplies
the cartridge and interface studies. The [equipment record](../../docs/play/first_person_equipment.md)
describes the gameplay limits.

The retained first October 5 preview decodes to 5,564 forearm triangles and 3,052 instrument
triangles, with 34 and 21 nodes, three embedded images each, and 354,000 and
184,220 bytes. The current fast surface suite passes 102 checks. A local
raw/export audit also checks the original hinge, pad and joint transforms,
moving parents, UV area, unit normals/tangents and physical contact rim center.
Paired native ore, crystal and Process originals at 1920 by 1080 and exact
900-pixel downscales are preliminary inspection. Full action chronology,
cartridge fit, role pigments, low sun, native rendering gates, four official
camera comparisons and both browser renderers remain before acceptance.

Generate the four raw models from one construction recipe, then finish their
packed charts without replacing the bundled assets:

```sh
blender -b --python tools/viewer/build_field_instrument.py -- --output target/art/equipment_family/raw
.venv/bin/python tools/viewer/equipment_surfaces.py target/art/equipment_family/raw/thaw_field_forearm_raw.glb target/art/equipment_family/preview/mesh/thaw_field_forearm.glb
.venv/bin/python tools/viewer/equipment_surfaces.py target/art/equipment_family/raw/thaw_field_instrument_raw.glb target/art/equipment_family/preview/mesh/thaw_field_instrument.glb
.venv/bin/python tools/viewer/equipment_surfaces.py target/art/equipment_family/raw/thaw_cargo_vessel_raw.glb target/art/equipment_family/preview/mesh/thaw_cargo_vessel.glb
.venv/bin/python tools/viewer/equipment_surfaces.py target/art/equipment_family/raw/thaw_station_interface_raw.glb target/art/equipment_family/preview/mesh/thaw_station_interface.glb
```

`materials/equipment_family.json` owns sleeve stations, cuff dimensions, finger
guard thickness, housing dimensions, physical material factors and atlas
padding. `--recipe PATH` selects another offline recipe in both commands.
Material roles resolve by their explicit authored names and all six roles
must be present. Reordering the JSON materials leaves Blender's exported
part bindings and role pigment unchanged.
The station additionally resolves `station teal enamel` by name; it uses the
existing ceramic, rubber and alloy roles. The full builder checks required
materials and the vessel/socket fit before exporting any part.
The builder forms tapered insulation panels, visible binding, a compact open
cuff, a curved palm and guards, a split service shell and a recessed sampling
throat. Geometry uses ten viewer units per meter. The sleeve and soft parts
have continuous charts whose longitudinal coordinates use physical distance;
caps have independent planar islands. Formed shell parts are projected after
beveling. All charts are averaged to a common surface density and packed
together by area. No part is reduced to a color swatch.

The finisher reads actual material regions and spatial charts and appends one
shared base, tangent-normal and ORM atlas per GLB. Construction binding and
guards are geometry; restrained yarn, fitting-edge polish and a small service
mark support them. There is no baked directional light, occlusion or emission.
The original base-color, roughness and metallic factors are retained: ORM
channels multiply those factors rather than replacing the authored alloy with
a generic profile. Relief heights use meters; their physical gradients are
projected into the exported tangent frame. The normal map contains that
response directly because Bevy ignores the glTF normal scale. The helper refuses every core or extension material texture
binding in a raw source, including partial normal, ORM, occlusion and emissive
bindings. It also refuses collapsed charts, charts outside the atlas, unknown
material regions and absent tangents.
Charts with different mesh or material ownership must not overlap, including
different material primitives within one mesh. The finisher rejects those
inputs before replacing an existing output. Shared triangle boundaries in
one part and material remain usable when their physical position and authored
normal/tangent frame agree across the complete range of shared samples. A
chain of individually close samples must not exceed the total tolerance.
Their result is independent of traversal order.
The ownership repair preserved its original quiet-map previews byte-identically.
The construction fields below generate a different surface preview; they do
not improve the bundled assets or establish finished texture quality.
Independent source review also checks all chart sample orders and tolerance
boundaries. This accepts the authoring workflow; finished assets remain
unaccepted.

Keep `insulated role enamel` as the runtime pigment tag. Keep the existing
`finger N`, `finger N tip` and `opposing thumb` names, their knuckle/middle/thumb
origins, identity rotations and moving parent relationships. The builder keeps
those contracts; finishing asserts byte-identical geometry, accessors, nodes,
scenes and animation. Do not pass these assets through the static baker,
which joins objects and removes the hinges.

The sampling contact remains `(-0.3, 0.42, -1.9)` in view-model space, matching
`ego::VM_TIP`; the palm, grip and cargo attachment contracts remain the viewer's
existing ones. Gather and repel expose the tool independently of the forearm;
process and deposit use the glove. New art cannot correct the inherited
Process reach: the target correction moved the logged target, while the actual
glove contact stayed unchanged.

Start at 256 pixels. The two loaded GLBs each embed three maps, approximately
2 MiB combined if decoded as RGBA with mipmaps. A 512-pixel comparison would
use about 8 MiB combined. PNG bytes are not GPU allocation. Increase only if
paired real-camera frames show a concrete loss. Preserve raw sources and
inspect open/closed fingers, cartridge fit, panel seams and shell normals in
complete chronology, whole originals and exact 900-pixel downscales. Native
`--asset-override target/art/equipment_family/preview` loads these two mesh
names. A native override does not test embedded browser assets.

### Sample vessel and station transfer panel

The October 7 continuation adds two offline parts to the same family. They are
unaccepted previews. The forearm and instrument retain the preceding recipe's
geometry, chart packing and attachments. The sealed vessel has cream ceramic,
metal pressure caps, rubber seals and retaining webbing. The station panel has
cream construction, teal socket housings and open metal/rubber input and output
rims. Physical registration bars distinguish the ports without inventing a
successful process or deposit.

All source meshes still use ten authoring units per meter. The two new GLBs
have a named root with scale 0.1 so their exported scenes load in meters, as
the existing cargo vessel does. Do not remove that root or apply another 0.1
scale when attaching them. Finishing retains it unchanged. The vessel is
upright along +Y, centered at the existing cargo origin; its radius is 0.122 m,
height 0.355 m, and latch extends to -Z = -0.141 m. It retains the existing
first-person `CARGO_SCALE` and `CARGO_IN_HAND` contract. No runtime attachment
change accompanies these authoring sources.

The station panel faces +Z. Input and output socket entrances are at
`(-0.22, 0, 0)` and `(0.22, 0, 0)` in exported meters. The inner radius is
0.160 m and depth 0.120 m. The vessel cap's +Y end inserts along -Z; rotate
the vessel -90 degrees about X. At full geometric insertion its center is
`(port_x, 0, 0.0575)`. These are local asset placement points, not observed
simulation targets. The runtime owner must place the panel on the station's
accessible workface and use one observed target/outcome for reach and goods.
`validate_transfer_fit` rejects nonfinite or nonpositive dimensions, closed
walls, colliding ports, overhanging sockets, missing body/cap overlap and a
socket that catches the latch corners even when it admits the circular cap.
Clearance uses the apothem of the actual 24-sided bore, rather than its vertex
radius. The builder and validator share the collar side count. Cap, latch and
webbing envelopes must all fit inside every bore face; this remains
conservative when a vessel rotates during insertion. A 0.122 m cap therefore
does not fit a 0.1222 m vertex-radius socket. The default 0.160 m bore is
unchanged.

The provisional exports contain 1,156 vessel triangles and 1,904 panel
triangles, with eight and eleven nodes. Each embeds three shared 256-pixel
maps. Loading all four parts adds approximately 4 MiB of decoded RGBA textures
with mipmaps; measure actual device allocation after integration.

The existing native asset override can load the vessel under
`mesh/thaw_cargo_vessel.glb` along with the forearm and instrument. The new
station panel can load through the optional
[station-service presentation pack](../../docs/play/field_kit_authoring.md#optional-station-service-preview).
It remains external preview art. Loading only the first three does not review
the panel or establish station contact. Keep the panel's own filename.
Before accepting the family, integrate and capture complete gather, carry,
process, pickup and deposit sequences with the actual workfaces, all roles,
neutral and game light, normal and low sun, both cameras, native, WebGPU and
WebGL2. Review original and exact 900-pixel frames plus normal-speed motion.

### Physical construction surfaces

The same recipe's `surfaces` fields describe sewn reinforcement, compressed
fabric, grip inserts, cover marks and fitting wear. Widths, pitches and relief
heights ending in `_m` use meters. Source geometry uses ten viewer units per
meter. `surface_derivative_step_m` controls physical gradient evaluation; it
does not change texture resolution. Use the raw-to-preview commands above
with a fresh output directory for each recipe.

`equipment_surface_fields.py` evaluates each field in geometry coordinates,
interpolates the exported normal and tangent frame, and projects physical
gradients into tangent space. Geometry-derived part centers make compensated
local-origin changes preserve the surface. Source axes retain semantic palm
and cover orientation. Circular parts use a stable radial frame. Geometric
feature edges drive fitting wear; UV island boundaries do not create relief.
Normal pixels extend into atlas gutters after relief is evaluated.

Keep three shared 256-pixel maps per GLB, approximately 2 MiB decoded RGBA
with mipmaps for both loads. Inspect the actual chart density before choosing
fine detail: the current visible glove charts have about 2.3 to 3.1 mm per
texel, so 4.5 mm yarn is mostly filtered. Broad seams, inserts and shape must
carry the construction when the atlas cannot resolve weave. Pigment and
metalness stay in source factors; base maps modulate grayscale, occlusion
stays white, and there is no emission or baked directional light.

Only indexed triangles with finite positions and valid normal/tangent frames
are accepted. Existing texture bindings, incompatible shared chart samples
and invalid handedness are rejected before output replacement. The CLI
atomically replaces a completed preview and preserves prior output on invalid
input. Independent source review checks origin compensation, normal fields,
geometry preservation and chart tolerance boundaries. All 102 registered
surface tests pass. This approval covers the authoring source.

Finished equipment art remains unaccepted. Earlier paired whole native
ore, biological and Process previews expose mottled glove reinforcement and
a soft service-jacket band; those images retain their original source bindings
at `target/art/equipment_surfaces_coverage_candidate/` in the equipment-surfaces
checkout. They do not depict the later source repairs. Review complete grip,
cargo and recovery chronology, every role, low sun, the four official cameras,
native and both browser renderers before replacing bundled assets. A measured
material range or passing source test does not establish visual quality.

## First-person near surfaces

The stones and crust that first person scatters inside the zones
(`thaw-viewer/src/art/iso_eye_zone.rs`) carry a finer surface than the
terrain's 256 px layers, because the eye sees them from a few units away and
no isometric camera draws them. `build_near_surfaces.py` bakes it from one
CC0 scan, ambientCG Rock030, pinned by the zip's SHA-256:

```sh
.venv/bin/python tools/viewer/build_near_surfaces.py thaw-viewer/assets/terrain
```

It keeps only relative grain: the albedo is the scan's luminance with its
contrast cut to 45% around a mean of 0.8, and the mesh's vertex colors (the
art bible's rock tokens, divided by that mean) set the hue; the normal map's
tilt is cut to 60%. No AO or lighting is baked in. The license rows are in
`thaw-viewer/assets/LICENSES.md`.

## Scientists and other rigged GLBs

Keep the authored geometry, bone order, skin weights, bind pose, and clips.
Use real existing UVs and add local material tiles without a Blender round trip:

```sh
.venv/bin/python tools/viewer/procedural_surfaces.py thaw-viewer/assets/mesh/thaw_scientist_surveyor.glb target/my_preview/mesh/thaw_scientist_surveyor.glb --size 256
```

The tool appends embedded tile images and material bindings while preserving
all geometry, skin, and animation bytes. Existing spatial base-color textures
are preserved. Material-name heuristics pick families; `--materials FILE.json`
overrides them. Check unusual names explicitly. Ceramic, fabric, rubber, glass,
and metal must remain distinct. A suit's role hue comes from its authored color.

Each override can be a family name or a recipe such as
`{"profile": "fabric", "normal_strength": 0.025}`. The normal strength controls relief
without changing the shared tile or UVs. Inspect it at the actual closest
camera: visible alternating weave highlights are excessive at helmet distance.
Strength is baked into the tangent normals because Bevy 0.19 ignores the glTF
normal scale. Omitting it keeps the established tile strength of one; values
must be finite and between zero and two. Existing textured materials remain intact.

A poor face, silhouette, attachment, or surface normal needs geometry work.
For the existing scientist body, `clean_rig_surfaces.py --role surveyor`
removes painted lighting variation and repairs smooth normals by welding only
coincident positions for shading. Pass a source and an ignored preview output
as its positional arguments. Positions, skin weights, bind poses, UVs, and
animation bytes remain intact; selected normal and color bindings change.
Material generation cannot repair it. Do not accept a textured suit merely
because the new pipeline ran successfully.

## Reuse and budgets

Start with 256-pixel shared tiles and 512-pixel static atlases. Use 1024 only
when the real first-person view shows a concrete loss at 512. Four uncompressed
RGBA 512 maps with mipmaps occupy about 5.3 MiB; at 1024 they occupy about
21.3 MiB. Embedded PNG file size is not GPU memory. glTF meshes sharing a
material should share its textures. Reuse families across sites and use scale,
cluster composition, growth, depletion, and terrain to create variation.

Measure the actual native and both browser builds: startup to first complete
frame, peak texture allocation, frame time, and scene counts. Use the viewer's
`--frame-stats SECONDS`; record the device and camera.
`profile_native.py -- VIEWER ARGS...` also samples Linux DRM allocation and
residency peaks. These totals include all GPU resources; integrated GPUs
can place them in GTT. `web_check.py --frame-sample` measures browser frame
intervals, not GPU execution time, and samples Linux DRM totals for Chromium's
GPU process when available. Those totals include resources beyond textures.
`--expect-asset PATH` requires a successful response for that file path;
a matching filename in the page query does not count. These tools establish an
offline workflow, not an automatic visual or performance pass.

## Acceptance

Preview with native `--asset-override DIR`; the accepted bundled names stay
under `DIR/mesh/`. Compare the crystal, fungus, scientist, and tool together
against the current accepted set. Include neutral inspection, the real game
light, both camera distances, and motion. Compare whole frames and downscaled
900-pixel frames. Check UV seams, detail scale, roughness, role colors, ground
contact, thaw, depletion, and moving joints. Seek back to the same tick and
check that pose and material state agree.

Capture quick native comparisons with the same viewer binary and a graphical
or owned headless display. Run each command for the bundled assets, then again
with the preview directory as the third argument:

```sh
tools/viewer/asset_review.py thaw-viewer/target/release/thaw-viewer target/material_before
tools/viewer/asset_review.py thaw-viewer/target/release/thaw-viewer target/material_after target/fungus_preview
tools/viewer/ego_review.py thaw-viewer/target/release/thaw-viewer target/ego_before
tools/viewer/ego_review.py thaw-viewer/target/release/thaw-viewer target/ego_after target/fungus_preview
```

The small set captures full map, follow, and the restricted seat. The first-person
set captures six positions in stock and low sun, with HUD and world-only frames
at full and small sizes. Set `PYTHON` to the repository environment when running
from another checkout. `tools/viewer/shotset.py` is the larger fixed art-bible
set with clips and optional browser checks; it accepts `--asset-override DIR`.
These scripts fail if a requested render fails or its image is missing. The
larger set also fails on decoding errors, clip encoder failure, or a movie whose
decoded frame count differs from the requested count. Fixed native captures
keep their requested dimensions when a desktop clamps the visible window.
The scripts replace their named images
before rendering so cached files cannot count as a successful new capture.
A successful batch proves artifact production. Inspect the actual frames and
motion before accepting the look.

The October 4 native check reproduced a desktop reducing a requested 1920x1080
frame to 1920x1045. FFmpeg exited successfully but decoded only 290 of 300 frames
and wrapped the image rows. The fixed batch in `target/capture-fixed-shotset`
used the stock fixtures, `--no-hud --no-compare --jobs 2`, and produced 1920x1080
frames and complete 300- and 195-frame clips. This checks capture integrity,
not new material or animation acceptance.
Independent inspection accepted capture integrity at both sizes and in the
motion strips. It found no new clipping or blank bands; existing actor/scrubber
occlusion and vent-frame edge cuts remain.

The art bible requires a fresh-context independent visual judge before a group
is accepted. Rejected trials stay in ignored local staging. Commit only accepted
assets and a short record with commands, inputs, limits, and a contact sheet.
Add a source/license row for every shipped asset in
`thaw-viewer/assets/LICENSES.md`. Use CC0, OFL, or owned source artwork. The
separately authorized generated radio clips have their account terms recorded
there; they are not CC0 sound recordings.

## Work contact on custom resource scenes

An optional `contacts` array in a version 1 presentation appearance identifies
points on its exported GLB surface. The viewer uses these for gathering contact
and effects, applying the scene's actual placement, scale and observed resource
growth. Observed empty stock hides the replacement scene and rejects contact
on that absent asset. Old appearances without this array keep their generic
work point; old recordings without quantities retain their fallback.
This protects creators replacing a crystal or rock: equipment must not keep
striking the bundled asset's footprint after the visible asset changes.

Pick points on the material a scientist should sample. Coordinates use the
exported scene's Y-up convention before appearance scale. The offline helper
chooses actual triangle centers near one or more requested positions:

```sh
.venv/bin/python tools/viewer/asset_contact_points.py assets/sample.glb \
    --near 2,1,0 --near=-2,1,0
```

Copy the emitted points into the appearance:

```json
{
  "scene": "sample.glb#Scene0",
  "scale": 0.5,
  "contacts": [[2.0, 1.0, 0.0], [-2.0, 1.0, 0.0]]
}
```

These example coordinates illustrate the format; use the helper's points for
your own asset. A pack accepts at most 64 finite points per appearance. Review
an entire legal gathering sequence in both cameras, with the HUD, at the
original dimensions and 900 pixels wide. Verify anticipation, physical contact,
observed stock and cargo changes, and recovery. A short tool-to-target distance
alone does not establish that the gesture or the asset reads correctly.

Bundled resource scenes retain their existing gathering fallback while the
camera approach is developed separately. Optional points are presentation
geometry, not a simulation location or a claim about unseen resource state.

## Overgrown ground

`thaw-viewer/src/art/overgrowth.rs` drapes one leaf cover over each overgrown
zone in sight and stands a few taller clumps in it. Roads and the
station stay bare, and only scattered flat leaves grow around a resource. Clumps sink under anyone drawn on them, so feet and threat
rings show. Rebuild the clumps and the two tiling leaf maps together:

```sh
.venv/bin/python tools/viewer/build_overgrowth.py \
    thaw-viewer/assets/mesh/thaw_overgrowth.glb \
    --tissue thaw-viewer/assets/materials
```

## Biosphere surge

`thaw-viewer/src/art/surge.rs` raises pods and low creep over a zone whose
observed activity runs above what its thaw explains, and `surges` in
`thaw-viewer/src/fx/world.rs` adds the ground stain, mist and spores. The creep
and stain cross roads, because standing on the road is no safer. A fully thawed
zone is already at the top of the activity scale, so a surge there cannot be
seen. The observation gives no warning before a surge, so none is drawn.

```sh
.venv/bin/python tools/viewer/build_surge_pods.py \
    thaw-viewer/assets/mesh/thaw_surge_pods.glb
```

## Field control console

The console, its signal arm and its lamps are scenes 16 to 18 of
`thaw_fieldworks.glb`. One stands by the zone marker for each control the player
has been offered. The arm is up and the lamps are lit until the control is used.
The observation gives a control's zone but no position, so the viewer picks the
spot. Spectator recordings carry no controls and draw no console.

## Carried goods and the raw cache

```sh
.venv/bin/python tools/viewer/build_cargo.py thaw-viewer/assets/mesh/thaw_cargo.glb
```

One scene per good, in the order of `Cargo` in `thaw-viewer/src/art/cargo.rs`,
then the stand. Goods differ in outline first and color second. Raw material
rides in an open tub. A pack shows one model per occupied slot, and an item
without a model rides in a closed tub.

The station's cache shows the seat's observed `raw_cache`: one stand per slot
and one tub per unit, up to six on a stand. The observation gives the cache no
position, so the viewer picks level ground in the yard. Spectator recordings
carry no cache and draw none.

## Departure depot

```sh
.venv/bin/python tools/viewer/build_depot.py thaw-viewer/assets/mesh/thaw_depot.glb
```

A mission with a departure shows its pod in the yard. Each loaded unit stands on
a step and each unit still owed is a pale bracket. A good gets its own step when
it fits. Past 18 units the goods share the places, and a good's last bracket
fills only when all of it is loaded. `STEPS` and `COLUMNS` in the builder and in
`thaw-viewer/src/art/cargo.rs` must match. Missions that also ask for custom
goods show those too; spectator recordings carry only the three standard goods.

## Blighted sites

`thaw-viewer/src/art/blight.rs` turns a site gray over 60 ticks once its blight
is reported. It copies the site's own materials, so it needs no extra model. An
empty site that was not blighted still shows bare rock.

## Crystal dressing growth fields

The shared dressing cluster uses its own static source. The resource outcrop
keeps its existing source and published GLB. Build a candidate pack offline:

```sh
blender -b --factory-startup --python tools/viewer/build_crystal_growth.py -- --part cluster --output target/crystal_source
.venv/bin/python tools/viewer/bake_materials.py target/crystal_source/thaw_crystal_cluster_raw.glb target/crystal_preview/mesh/thaw_crystal_cluster.glb --profile mineral --materials tools/viewer/materials/crystal_dressing_profiles.json --swatches tools/viewer/materials/crystal_swatches.json --uv-layout source --metric-uv --crystal-fields tools/viewer/materials/crystal_fields.json --bevel-meters .008 --bevel-segments 1 --tangents --height-units 14.880319952964783 --size 512
```

The builder charts each prism around its circumference and along its growth
axis in asset units. The baker preserves those coordinates in a separate metric
layer while packing the exported UV atlas. The recipe uses 14 cm axial striation
spacing, 3 cm width, 1.2 mm relief, and restrained transverse mineral inclusions.
These are material fields, with no baked illumination or speckle noise. Ten asset
units represent one meter in the authoring recipe. Instance scaling also scales
the finished fields.

The fixed height is the original cluster's size before beveling, in asset units.
Beveling slightly reduces its final bounds. Keep this recipe value stable when
regenerating; matching against the last beveled output would shrink every new
generation. Size matching also scales the separate metric chart, preserving
the recipe's physical spacing. `--height-units` and `--match-size` are exclusive.

Pack polygon islands before triangulation. Any collapsed bevel triangle gets
its own planar chart at the existing density. Explicit tangent export refuses
nonfinite, nonunit, nonorthogonal, incorrectly handed, or collapsed frames.
Changing this shared asset changes dressing in every world that uses it; it
does not change the separate procedural talus plates. Review whole frozen,
close, follow, and art reference views before accepting a candidate. The
current branch candidate has local mapping and frame checks; visual acceptance
and browser and motion coverage remain separate requirements.

## Crew and pressure helmets

Wegener wears ivory and carries a route drum. Rebuild the cartographer
from the same rig as the three original crew. Run these commands at the
repository root with Blender 5.2 and the Python environment from the viewer
tools. Keep the painted intermediate so a visor revision only needs the
last two steps.

```sh
mkdir -p target/suits
blender -b -t 1 --python-exit-code 1 --python tools/viewer/build_scientist_organic_trio.py -- cartographer target/suits/raw.glb
.venv/bin/python tools/viewer/paint_suits.py target/suits/raw.glb target/suits/painted.glb --role cartographer
.venv/bin/python tools/viewer/pressure_helmet.py target/suits/painted.glb thaw-viewer/assets/mesh/thaw_scientist_cartographer.glb --role cartographer
blender -b -t 1 --python-exit-code 1 --python tools/viewer/render_scientist_portraits.py -- cartographer
```

Curie and Dewar have portraits and no suit models. `-- curie dewar` renders the
surveyor's and engineer's suits with their cloth dyed, so render them again when
those suits change.

For each original role, run the helmet step on the painted suit before
rendering the portrait. The shell follows Head. The surveyor's lenses
follow Chest with the sensor rack. The wrist readers follow LowerArm.R.
Check the attachments with `.venv/bin/python -m pytest -q tools/viewer/test_scientist_equipment.py`.
