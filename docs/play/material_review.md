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
