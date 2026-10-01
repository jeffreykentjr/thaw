# Cryo outcrop resource-site slice

The first `cryo_crystal` node in a crystal-field region now has an authored
outcrop instead of the region's repeated cone dressing. This is one site,
not a new resource mechanic. Glass Basin still uses the cones so both forms
can be reviewed in the same full-map replay. The outcrop is two fractured
ice banks around an eight-meter clear trail and sampling center. Its yaw
comes from the routes touching the node. It contains 1,521 triangles and
uses restrained green-blue ice, pale fracture faces, warm grey bedrock and
a small mineral seam.

The source is [build_cryo_outcrop.py](../../tools/viewer/build_cryo_outcrop.py).
It uses Blender 5.2.1 and Python's fixed-seed random generator, with no
third-party models, textures or generated images. The committed GLB is
`thaw-viewer/assets/mesh/thaw_cryo_outcrop.glb` (155,932 bytes, SHA-256
`f5cf2229839dce30de9fc08bfdf52bbef0e51216e46f85ee38efb79c8bf06f53`).
Rebuild it from the repository root with:

```
blender --background --python tools/viewer/build_cryo_outcrop.py
```

The scene is static visual dressing. It changes no simulation state,
collision, route cost, resource quantity, or text controller observation. The
spectator viewer places it at the recorded node coordinate. Seat messages
omit exact node coordinates, so seat mode uses the already published zone
center and reveals the mesh only while that seat's current `obs.world`
contains the resource. The invariant is in `iso_resource_site::update_sites`:
seat frames set `NodeFog::InView` only from current `obs.world` resources;
`known_nodes` produces `Remembered` and cannot reveal the outcrop.

## 1080p review

All images below were captured at 1920 by 1080 on the AMD Radeon 8060S
native Vulkan viewer. The spectator fixture is `art_fauna.thawrec`. The
human-seat fixture is `session_fog_r60.jsonl`.

| Scene | Previous | Outcrop |
|---|---|---|
| Full map, tick 2000 | [PNG](art_shots/cryo_outcrop/full_before_1080.png) | [PNG](art_shots/cryo_outcrop/full_after_1080.png) |
| Follow scientist 0, tick 217, zoom 2.1 | [PNG](art_shots/cryo_outcrop/follow_before_1080.png) | [PNG](art_shots/cryo_outcrop/follow_after_1080.png) |
| Human seat, sequence 1820, node 10 currently in view | [PNG](art_shots/cryo_outcrop/seat_before_1080.png) | [PNG](art_shots/cryo_outcrop/seat_visible_1080.png) |
| Human seat, sequence 2104, node 10 remembered but outside current view |  | [PNG](art_shots/cryo_outcrop/seat_remembered_1080.png) |

The follow and seat views keep the route and scientist readable. The
remembered-only seat capture omits the outcrop. The localized scene reads
more like a fractured deposit than the old repeated cones; other resource
biomes still need their own site pass.

The release binary changed from 162,415,928 to 162,453,200 bytes. In a
five-second follow replay at tick 2000, one pre-outcrop run had 436 MB
resident memory, 3.64 ms mean and 8.84 ms p99 frame work, and about
231,500 visible 3D primitives. The outcrop run had 432 MB, 2.86 ms mean,
4.42 ms p99 and about 201,200 primitives. Those two runs share a machine
with other builds and captures, so timing differences are not a measured
speedup. The primitive count drops because the cone cluster is removed.
