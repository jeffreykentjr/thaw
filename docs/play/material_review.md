# Offline material review

October 3, 2026. This record explains what shipped and why, so asset authors
can reproduce the result without mistaking a successful bake for a visual pass.

![Existing and accepted game captures](shots/materials.jpg)

## Current sources and approach

Commit history confirms that the current 3D art did not come from one texture
generator. The earlier SVG atlas remains for classic presentation and UI.
Crystals, fungi, station pieces, and field instruments have authored Blender
builders followed by palette, scale, and surface restyles. Later fungus work
replaced image-derived sheets with fluted trumpet geometry, deeper cups, darker
undersides, and varied cap tint. Current scientists use the editable organic
Blender source and inherited CC0 astronaut rig and clips, followed by role-color,
visor, normal, and glow edits. See the source rows in
[LICENSES.md](../../thaw-viewer/assets/LICENSES.md).

The late restyles often collapse UVs onto palette swatches and retain vertex
shading. Painting a new spatial texture onto those UVs fails. The
[offline workflow](../../tools/viewer/MATERIALS.md) therefore starts static
bakes from raw authored geometry and creates UV islands. Rigged assets preserve
their skin, geometry, clips, and existing spatial UVs. No paid image generation
was used for these trials.

## Acceptance decision

Fresh independent reviewers inspected paired whole game frames, 900-pixel
versions, neutral lighting, close helmet views, and sequential motion samples.
The full four-prototype group was rejected: fungus caps gained black slits and
lost underside depth; the suit and tool showed no clear improvement at play
size. Preserving the fungus's explicit biological color gradient did not clear
the cap defects. Those prototypes remain in ignored staging.

A separate independent review accepted **only the crystal replacement** with
the three existing assets. Physical bevel catches and cooler facets improve
the old sharp flat planes. Follow measurements remain 11/12; neutral lighting
remains 10/12 as a diagnostic. The close helmet composition is not matched to
an art target and has no target pass claim. Sampled motion showed no new texture
swimming or flashing. Crystal faces still look fairly matte, rock cavities are
weak, and the lit tip remains too green. Existing suit joints and faces and
fungus gills still need geometry work.

Reproduce the crystal with the command in the material guide: raw crystal
builder, mineral profile, crystal material and swatch recipes, .008-meter bevel,
512-pixel atlases, accepted height. It has one PBR material, 16,144 triangles,
and a 1,029,096-byte GLB. The old model had 932 triangles and 95,372 bytes.
This cost is real; do not apply bevels indiscriminately to every asset.

The review uses `art_fauna.thawrec` at tick 2000, follow scientist 0 at zoom 2.3;
neutral sun/fill azimuths 45/225; and `session_fog_r60.jsonl` at tick 1890 in
helmet view. Motion uses ticks 1930 through 2018 at 15 frames per second and
30 simulation ticks per second. Native `--asset-override` stages candidates.
The material contact sheet contains only real rendered captures.

## Performance limits

On the local AMD Radeon 8060S with RADV/Mesa 25.3.6, a three-second native
follow sample at 480 simulation ticks per second measured the rejected group
at mean 7.22 ms, p99 18.51 ms versus baseline 7.30/16.87 ms. CPU work was
6.34 versus 6.40 ms and startup 1.40 versus 1.41 seconds. Process residency
rose from 834 to 964 MB, another reason not to ship the group. Linux DRM's
allocation pool peaks were unchanged, roughly 794 MiB requested VRAM and
139 MiB requested GTT; integrated-GPU residency mostly used GTT. These totals
cover all GPU resources, not isolated texture memory. One short sample is not
a benchmark claim or a performance guarantee on other devices.

The accepted crystal-only sample measured mean 7.85 ms, p99 17.03 ms, CPU
work 6.88 ms, startup 1.42 seconds, and process residency 829 MB. Requested
VRAM peaked at 856 MiB, requested GTT at 140 MiB; resident GTT/VRAM peaked
at 911/24 MiB. This is a roughly 62 MiB allocation-pool increase over the
short baseline sample, not a measured 62 MiB crystal texture.

Future migration should reuse material families, unwrap sources correctly,
repair the actual geometry, and accept a representative group before replacing
its family. More fine noise will not fix a cap hole, visor, or bent joint.


## Atlas coverage follow-up

October 4. Local controls isolated the cap slits in the rejected fungus bake:
they remained with normal maps removed, backface culling changed, and lighting
removed, but disappeared when the baked base color was replaced by a constant.
A fresh export from the committed fungus builder has the same biological color
values as the earlier source. That rules out an accidental AO mutation in the
staged raw asset for this sample.

The dense cluster's relative UV padding left many triangles with too little
atlas coverage. On the same 27,346-triangle adult, fungus profile, explicit
`COLOR_1` pigment, family swatches, matched height, and 1024-pixel atlas, changing
from the old relative margin to four-pixel padding and two-pixel extension
increased median UV triangle area from 0.87 to 4.55 square pixels. Sampling
nearest atlas texels at triangle centroids found 410 entirely dark samples
before and 133 afterward. This is a local diagnostic, not a guarantee that
all seams are repaired; narrow triangles and roots still need inspection.

Reproduce the current layout with the raw fungus builder, then the static bake
command in [the material guide](../../tools/viewer/MATERIALS.md), leaving out
`--tri-budget` and using `--size 1024` for this comparison. The preceding baker
used relative padding `.015` and bake margin 8. The current baker prints coverage
and allows an optional static triangle budget. A separate 14,000-triangle,
512-pixel authoring preview completed but still warned about subpixel coverage.
The candidate that restored cap emission also lost too much cup depth.

The comparisons use the same native follow fixture and camera recorded above,
plus neutral lighting. None of these fungus trials replaced the bundled assets
or cleared the family acceptance gate. Pixel padding improves the reusable
workflow; source UV design, biological depth, and geometry remain part of the
next art pass. No image API was used.

## Continuous fungus UV charts

October 4. The raw fungus builder now authors one continuous chart per lathed
cup or stalk. The baker can retain these charts with `--uv-layout source`,
project only unmapped pieces, and pack them at consistent island density.
Generated projection remains the default, and no bundled asset changed.

The controlled adult comparison uses the same 27,346 triangles, raw `COLOR_0`
biological gradient, family swatches, matched height, and 1024-pixel maps.
Generated projection gives a median triangle area of 4.55 square pixels,
7,583 subpixel triangles, and 131 black centroid samples. Source charts give
11.77 square pixels, 696 subpixel triangles, and zero black centroid samples.
The GLB sizes are 2,143,268 and 2,425,704 bytes respectively. These are local
coverage diagnostics, not a guarantee of seam removal or a runtime budget.

The [source-chart command](../../tools/viewer/MATERIALS.md#continuous-source-charts)
reproduces the candidate; omit `--uv-layout source` for the generated control.
Blender 5.2.1 completed both bakes. Captures under the ignored
`.cache/playable-worlds/fungus-uv-review` use the preceding follow fixture,
neutral lighting, and a close helmet camera at normalized position
`0.480769,0.470588`, yaw 218. Accepted, generated, and source frames share the
same viewer binary and capture inputs; full-size and 900-pixel versions exist.

Fresh independent review accepts the source-chart workflow as a modest seam
improvement over generated projection. All three follow frames retain 12/12
pass-band checks, with p95 82.50 against target 84.51 and center p95 80.50
against 81.49. The accepted family still wins: its broader interior shading
communicates cup depressions better. The source bake retains dense striping
and abrupt patches, and its broad undersides do not resolve gill anatomy.
Neutral and close cameras are diagnostics without target acceptance claims.
The next family pass needs those shape and material repairs, not more noise.

## Generated terrain dressing

![Previous and revised terrain in overview, follow, and helmet views](shots/terrain-dressing.jpg)

Generated landscapes use the same mesh surface for dressing and scientist
contact. Repeated upright ice bars and their snow bases have been removed.
Ice ridges sample that surface at every foot and crest, and their bottoms and
ends are closed. Small spires sample their own footprint center. Reference
map placement remains the accepted authored version.

Ground swatches subdivide their original outline to at most two-unit edges,
sample the surface at every vertex, and use the terrain's existing layered
material. Their smooth normals, heat colors, and material weights interpolate
from the drawn terrain rather than inventing another texture family. A slight
feathered conversion from snow to ice emphasizes wind-scoured centers; thawed
rock cannot acquire that accent. Mesh asset events refresh swatch shading when
the observed ground changes. This requires no new bitmap or paid generation.

The development review caught two distinct failures: exposed ridges had open
ends and sampled the old analytic ground internally; coarse ground triangles
cut through curved relief and looked like broken shells. Closing the ridges
and subdividing the swatches resolved the sampled geometry. Flat patch shading
was then rejected because it differed from the textured snow. The shared
material revision passed independent whole-frame review in the sampled
generated full, follow, and helmet views at 1920 pixels and 900 pixels. The
patches read as continuous textured terrain, with grounded ridge volumes and
no visible shell openings. All five official captures remain byte-identical
to the accepted baseline, retaining 46 of 48 checks. Thin outline seams remain
at full resolution; the fixed shots do not establish grazing sheen in motion.

Local paired captures use the living-colony granted-seat record at sequence
850, in full, follow, and helmet views, 1920 by 1080 and 900-pixel previews.
For a matching captured session, run the release viewer with
`--seat-capture PATH/seat.jsonl --at-seq 850 --camera follow --follow 0 --zoom 2.3
--world-only --screenshot-size 1920x1080 --wait-frames 30 --screenshot PATH/view.png`.
The official four review cameras and prescribed vent mirror check reference
appearance separately. These samples do not prove every generated seed's
placement quality, animation, or human play; equipment foundations remain open.

## Shared dressing cluster continuation

![Previous and revised crystal dressing on native and both browser renderers](shots/crystal-dressing.jpg)

October 6. Independent source and visual reviews accept the shared
`thaw_crystal_cluster.glb` dressing improvement. This is separate from the
previously accepted resource outcrop. Short termination facets, physical
chamfers, continuous prism charts and restrained axial growth fields improve
close planar highlights. Detail remains subtle at follow scale, and the root
plates remain simple. Only this dressing GLB replaces a bundled asset.

The first review rejected the published regeneration recipe: matching raw
geometry to its already beveled output caused about 0.97% height shrink.
The [corrected creator command](../../tools/viewer/MATERIALS.md#crystal-dressing-growth-fields)
uses a fixed prebevel height in asset units. Fresh independent bakes, including
one without the bundled reference, reproduce captured positions, normals and
indices exactly. Default authoring and baking products remain byte-identical
to the parent. Atlas, tangent and a few one-level texture differences across
fresh executions remain; this is geometry reproducibility, not universal
byte-deterministic Blender packing. The source suite passes 116 cases, with
nine additional independent CLI rejection probes.

Final packaged checks use the same actual recorded filtered player view and
unchanged camera, Look and surrounding assets within each pair. The candidate
uses the bundled GLB; the before side replaces only that GLB. Review covers
two paired native still views, neutral five-angle sheets, paired follow and
first-person approach/gather/return clips, and five actual Home/End rewind
views. Each clip retains 90 raw frames over six seconds at 15 fps; sampled
sequences show no new dressing instability in that selected sequence.

Eight packaged WebGPU/WebGL2 stills cover both cameras, with four additional
first-person gathering views at an exact 1280 by 763 browser client size.
All twelve verify the actual asset fetch and report no load or renderer errors.
The browser fixture serves verbatim recorded filtered-seat prefixes through
the production read-only transport; it does not establish a live mission win
or human server. Earlier reference frames without this asset, old motion
samples that mostly exclude it, and an invalid first-person body-visibility
oracle are retained and excluded from acceptance.

WebGPU contact views show sparse dark speckling on both old and new crystals
and nearby unchanged objects. Its cause is unestablished; this asset does not
cure it. WebGL2 contact views do not show that pattern in this sample. Floating
colony bases, distant label stacks, station-shell camera clipping during return,
and unfinished glove/instrument surfaces remain open. Procedural talus is
unchanged. No full action matrix, browser motion, performance or all-world
placement claim is made. No image API was used.

Exact commands, builds, inputs, failed attempts and independent reviews are in
`~/Documents/scratch/thaw-crystal-dressing-surfaces-work/README.md`,
with final renderer artifacts in `packaged-current-main/`. The bundled asset
has one PBR material, 1,366 triangles, four 512-pixel maps and 420,592 bytes.
Neutral-sheet generic bounds labels are asset units for this recipe.
