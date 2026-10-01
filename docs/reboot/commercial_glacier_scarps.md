# Glacier scarps and elevated actor labels, 2026-09-27

Status: accepted incremental presentation pass. This adds interrupted shear
belts to the already integrated outboard ice shelf. It also fixes a preexisting
misalignment between elevated 3D scientists and their 2D identity labels.
There is no simulation, visibility rule, action, or replay-format change.

## Matched review

The [full-map before and after](art_shots/commercial_glacier_scarps/README.md)
use the same `art_fauna.thawrec` at tick 2000, full camera, 1920 x 1080,
native Vulkan on AMD Radeon 8060S. The baseline is the integrated ridge-only
viewer at `221a5397`, binary SHA-256
`61776295f955cc1fe2ea8b8859288429ec0522ec0faa5da1301ea18729cb748f`.
The candidate binary SHA-256 is
`9c5e10f795d9a11be14ce5cb43a2ed7484947c535f1547d5f25987287f7e6b42`.
The replay SHA-256 is
`28d4bef35bbcfe65712b3a80e3163ed9dcadd058a7084b9d4c44740843ac5597`.
`tools/viewer/commercial_review.py` captured the normal follow, thaw front,
fog, and seat views at the same fixed ticks and resolution.

The new scarps read as three broken, angled shear belts with shadowed faces,
light pressure folds, and blue-grey ice interiors. They change the large
outboard silhouette without filling it with small shards. Relief and color
come from the same deterministic world-coordinate field. The existing route
and zone clearance still cuts the shelf. The regular and restricted-seat
captures show no path obstruction or hidden-zone reveal. No external art
asset or texture was added.

The first, uncommitted version looked like parallel snow dunes and was
rejected. The selected version is a scene-composition gain, not a finished
realistic glacier: broad slopes still need a stronger, coherent material
response at game scale. The companion terrain-material experiment was
reviewed separately.

## Actor alignment defect

The old `scientist_stage.json` at tick 105 placed S0 and S1 on elevated ice.
The 3D rigs stood near the ice, but their 2D identity labels remained at
unraised map coordinates, hundreds of screen pixels below; an offscreen S2
also left a label in the camera. This defect predates the scarp geometry. The
[stage before and after](art_shots/commercial_glacier_scarps/README.md) use
the same S1 follow camera at zoom 4. The fixture SHA-256 is
`d66ecb57740df9eb53b5a4c884d590a8c03979c8b5892eff04b167c276fa75f7`.

Actors now sample the same clipped six-meter shelf triangles that are drawn
on screen, with barycentric interpolation inside each triangle. A shared
visible co-location offset keeps 3D rigs, markers, labels, and message
bubbles together. The label anchor projects the rendered ground height into
the 2D isometric plane. The region list is filtered by the same seat fog
memory as the 3D world. The flat-art view retains its original positioning.
In the accepted stage frame S0 and S1 labels follow their rigs and the false
S2 label is gone. Normal replay and seat captures remain legible.

## Runtime and reproducibility

Three alternating native runs of the same full-map tick 2000 showed
ridge-only means of 3.33, 2.95, and 3.12 ms per frame, versus 3.40, 3.15,
and 3.15 ms for the scarp candidate. Both had approximately 23 to 24 ms p99
spikes; RSS ranged 500 to 509 MB before and 506 to 520 MB after. This is no
clear steady-state regression at this sample size, and it is not a 60 fps
worst-case guarantee. The captured seat fixture is
`session_fog_r60.jsonl`, SHA-256
`f7f7de21df61a128088196d1a8a68a1d5b407e2f66bc5d3683b9052a6413e1fa`.

An optimized Trunk build succeeded. Chromium opened the built viewer at
1920 x 1080, reported a WebGL2 context, and rendered the bundled replay in
the [browser frame](art_shots/commercial_glacier_scarps/browser.png). The WASM
file is 35 MB on disk. The only browser console error was the absent
`/favicon.ico`; the renderer and assets loaded. This checks browser viability,
not sustained browser frame rate.
