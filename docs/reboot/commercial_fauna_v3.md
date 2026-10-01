# Fauna form review, 2026-09-27

Status: accepted visual spike for coordinator integration. The first
Blender-authored fauna used broad triangular plates and fins that read as
origami in the actual follow camera. The three replacements use continuous,
smoothly shaded body volumes, formed limbs and closed wing membranes.
This is an art change only: the simulator, fauna states, transforms, replay
clock, and fog visibility gate were not changed.

## Real replay review

The [prior frame](art_shots/commercial_fauna_v3/before_follow900.png)
and [new follow frame](art_shots/commercial_fauna_v3/after_follow900.png)
are native 1920 by 1080 captures of `art_repel.thawrec` at tick 900,
paused, following scientist 1 at zoom 2.3. Both use the same replay fixture,
SHA-256 `37e8698dcefd889a506377b8489f2b17876a0985852c07be2431ad78908fec0b`.
The prior binary was `/tmp/thaw-integrated-cryo-normal`, SHA-256
`71e59501d34e12af85859ab2e628cb750910970ccb224ed9eee46b654eb37390`.
The v3 native review binary was `/tmp/thaw-viewer-fauna-v3b`, SHA-256
`9350ed9ab7e101784eb40958ace0f3fed7579252044a7f38bf5f1a177703e08f`.
The [full map](art_shots/commercial_fauna_v3/after_full900.png) checks
recognition at tactical scale, while the
[outpost encounter](art_shots/commercial_fauna_v3/encounter71.png)
shows the leviathan over the station at a different camera position.

The leviathan now reads as one dark teal ray-like creature with broad
pectoral membranes, a tapered thorax, a flexible tail, and restrained
cartilage/gill highlights. The stalker has a distinct head and jaw, four
grounded limbs, hooked toes, capture sickles, and a tail. The grazer has
a barrel torso, browsing neck, and pale folded leaf sails. The
[nine-pose detail sheet](art_shots/commercial_fauna_v3/motion_detail.png)
comes from fixed leviathan ticks 31/71/121, stalker ticks 479/489/499,
and grazer ticks 1533/1537/1541, captured by
`tools/viewer/fauna_review.py`. The scripted fixture is visual review
evidence, not a model result.

## Source, rights, and budget

`tools/viewer/build_fauna_meshes.py` is the editable Blender 5.2.1
source for all three meshes and materials. It uses no external model,
image, generated texture, or paid asset. The vertex-color variation is
a fixed trigonometric function of model coordinates; it consumes no
simulation random stream. The output is opaque and uses four to seven
mesh nodes per creature, with 6,936 grazer, 7,812 stalker, and 8,588
leviathan triangles in the exported GLBs. All three files total about
676 KB raw. The asset ledger is `thaw-viewer/assets/LICENSES.md`.

The available prior integrated native binary, on the same 480-tick/s
full-map fixture, measured 2.92 ms mean frame time and 474 MB RSS over
three seconds on this AMD Vulkan host; v3b measured 2.83 ms and 478 MB.
These short sequential runs establish viability, not a precise performance
delta. Trunk `wasm-release` built successfully. The complete bundle's
WASM was 36,111,585 bytes raw and 13,572,172 bytes with gzip. Chromium
opened it with one WebGL2 canvas, no page exceptions, and 16.7 ms median,
16.8 ms p95 animation-frame intervals over 120 frames at 1440 by 860
on the AMD ANGLE path. The [browser frame](art_shots/commercial_fauna_v3/browser.png)
uses the bundled sample without fauna; this checks WebGL2 load and
rendering, while the native frames above check the fauna themselves.

The [restricted seat frame](art_shots/commercial_fauna_v3/seat.png)
is the recorded fogged seat fixture at message sequence 3244. It contains
no visible fauna, and the new meshes do not appear there. This is a
negative presentation check, not a new proof of no leakage. The existing
fog gate still hides a model before its transform is updated.

## Remaining limits

The leviathan partly reaches the top edge of the scientist-1 follow
composition at tick 900, as the prior mesh also did. It may cover part of
the station deck during an outpost encounter. The new creatures are
articulated in silhouette but still use the viewer's existing whole-body
bob, pitch, and roll rather than skeletal gait or wing deformation.
The smooth materials and coordinate-color drift improve form but do not
yet provide the close-view surface detail of a finished commercial creature.
