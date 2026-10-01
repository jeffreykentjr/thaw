# Terrain material and role-color review

Status: presentation A/B, 2026-09-27. This changes viewer materials and
authored scientist colors only. It does not change simulation state, action
vocabulary, replay records, or visibility rules.

## Play-size target

At 1920x1080 full-map scale, the glacier should read as pale ice, exposed
terrain as darker mineral ground, vent zones as warm basalt, and moss as a
separate living region. At follow and human-seat scale, surface grain should
provide depth without looking like a photographic overlay or hiding paths.
The amber, coral, and teal scientists should remain distinguishable against
both dark ground and pale ice.

## Iterations

All comparisons use the real native viewer and the fixed scenes in
`tools/viewer/commercial_review.py`, with a paused tick and 120 frames for
asset loading. The previous committed gallery is
`docs/reboot/art_shots/commercial_landscape/`.
The final 1920x1080 captures are
[full world](art_shots/commercial_material_style/world.png),
[scientist follow](art_shots/commercial_material_style/follow.png), and
[human seat](art_shots/commercial_material_style/seat.png).
The [three-role stage](art_shots/commercial_material_style/scientist_roles.png)
uses `thaw-viewer/tests/art_fixtures/scientist_stage.json`, an authored visual
fixture with all three roles on pale ice. It is not a model episode.
The [warm-ground role stage](art_shots/commercial_material_style/scientist_roles_warm.png)
uses the same fixture with agent positions moved to (-143, 60), (-120, 60),
and (-97, 60) for a material contrast check. It is also authored art review,
not a simulation result.

1. A neutral ice, warm vent, and olive moss palette with a warm key light and
   cool ambient fill removed the nearly uniform saturated blue wash. The
   ice shelf and biome states became readable from the full map. The smooth
   surfaces still looked flat.
2. The unmodified 1K diffuse map from Poly Haven's Snow Field Aerial was
   tried on the base terrain. It produced black, busy ground that conflicted
   with the authored low-poly props and cut-out state patches. The direct
   diffuse treatment was rejected.
3. A monochrome, low-contrast grain mask from the same source was tested on
   base terrain and shelf with matching world UVs. It adds quiet large-area
   variation without moving biome information into the texture. The old
   scratch-triangle mesh was removed. Broad role-colored torso, helmet, arm,
   and thigh panels make the scientists easier to identify in the full-map
   and seat captures. Dark triangular slashes across the glacier were the
   underlying curved terrain poking through the shelf because the two meshes
   used different bounds and tessellation. Matching their grids removed the
   slashes in the final full-map and seat captures. The glacier plates keep
   their shallow top facets without unnecessary side faces.

The source texture is [Snow Field Aerial](https://polyhaven.com/a/snow_field_aerial),
by Rob Tuytel. Poly Haven's [license](https://polyhaven.com/license) states
its assets are CC0 and may be redistributed in commercial products. The
downloaded 1K JPG matches the Poly Haven API MD5
`62563cb0342c3428295342cb2b9f593b`. The committed 299 KiB PNG8 mask
was made with `magick SOURCE -colorspace Gray -evaluate multiply 0.20
-evaluate add 80% -colors 64 PNG8:OUTPUT`. No generated imagery is used.
`thaw-viewer/assets/LICENSES.md` records the source and transformation.

The UVs are a static projection of world position. The texture never encodes
zones, terrain transitions, or hidden state. The existing fog projection
continues to decide which biome colors and state patches a seat may see.

## Measurements and limits

An AMD Radeon 8060S native Vulkan run of the fauna fixture at tick 2000,
using `--frame-stats 3`, measured mean 2.83 ms and p99 3.77 ms for the
palette-only build. The low-contrast textured build measured mean 2.86 ms
and p99 3.88 ms, with the same replay and machine. An earlier run overlapped
another release build and is excluded. These are native frame-time probes,
not browser WebGL2 or 1080p live-play acceptance measurements. The final
integrated browser build should be profiled after merging.

The material palette and role colors are a substantial step, but the scene
still needs richer terrain geometry and prop construction. The warm biome
state patches remain authored color meshes rather than PBR surfaces, and the
current orthographic camera and road geometry have separate active fixes.
