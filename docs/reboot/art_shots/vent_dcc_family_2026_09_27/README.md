# Vent DCC family trial: rejected

This was a bounded original Blender experiment for a connected Vent Ridge
landmark. It is an archive, not shipped viewer art. The production Vent props
and viewer behavior are unchanged. The editable source is
`tools/viewer/source/thaw_vent_dyke.blend`; the generating script is
`tools/viewer/build_vent_dyke.py`. Blender 5.2.1 LTS produces the source,
five stage views and a temporary `thaw_vent_dyke.glb`. The exported GLB was
removed after the visual rejection. The geometry, materials and 512 by 512
mineral albedo are original local work. No third-party mesh, scan or image
was imported, and no paid image generation was used.

## Method and fixed gate

The 78 m parent rock volume uses overlapping sheared beds, a buried toe,
embedded talus and an in-rock heat aperture. The revision broke up the
initial row of rectangular monoliths. Its final export measured 1,637,556
bytes in GLB form, including a 1,633,700-byte binary chunk, 42,184 triangles,
three scene nodes, three materials and one 512 by 512 PNG. The decoded
albedo would occupy about 1 MiB of RGBA8 GPU memory, about 1.33 MiB with a
full mip chain, before mesh buffers. Frustum culling would not remove this
resident asset when the camera points away. Because the visual gate failed,
we did not spend time on native frame/RSS or WebGL2 measurements; the GLB is
not embedded in the accepted viewer.

The final eight images below were captured at 1920 by 1080 from one exact
native binary, with `THAW_VENT_DYKE_TRIAL` off and on. Their lossless captures
and the five stage PNGs were encoded as quality-92 WebP for this rejected
archive, reducing 20,179,065 image bytes to 2,080,048. This format is for
visual review, not pixel-exact regression comparisons. Binary SHA-256:
`590f215530a161c5ede258b60dd8183ce4745f4b82285c7c7b17c5ef109a44a5`.
The replay is `thaw-viewer/tests/art_fixtures/art_fauna.thawrec`, SHA-256
`28d4bef35bbcfe65712b3a80e3163ed9dcadd058a7084b9d4c44740843ac5597`,
at tick 2000. The seat file is
`thaw-viewer/tests/seat_fixtures/session_fog_r60.jsonl`, SHA-256
`f7f7de21df61a128088196d1a8a68a1d5b407e2f66bc5d3683b9052a6413e1fa`,
at sequence 3244. Full uses the default camera; follow uses scientist 0 and
zoom 2.3; Vent close uses the same follow camera and a public target at
`70,-140`. All captures waited 120 render frames after loading.

| View | Baseline | Candidate |
| --- | --- | --- |
| Full | [full baseline](final_baseline_full.webp) | [full candidate](final_candidate_full.webp) |
| Follow | [follow baseline](final_baseline_follow.webp) | [follow candidate](final_candidate_follow.webp) |
| Restricted seat | [seat baseline](final_baseline_seat.webp) | [seat candidate](final_candidate_seat.webp) |
| Vent close | [Vent baseline](final_baseline_vent_close.webp) | [Vent candidate](final_candidate_vent_close.webp) |

The stage sheet shows the [approach](01_approach.webp),
[frontal](02_frontal.webp), [toe](03_low_contact.webp),
[side](04_side.webp) and [plan](05_plan.webp) views.

The candidate improves the broad Vent silhouette over isolated cone props in
the full map and close view. It still reads as a freestanding dark ridge on
a smooth slope. Its toe is visible as a separate edge, and the small amber
aperture that works in the Blender stage does not register in either game
view. The follow camera cuts off most of the ridge at the top, leaving a
dark cropped mass above the station. The restricted seat at this fog state
shows no new Vent geometry, which is correct for this distant location; its
original lossless paired images differed by only 28 pixels in a narrow
HUD/label region. That single frame does not certify every fog state, so no
runtime integration was
accepted. Earlier trial wiring picked the first Vent biome, which is Ember
Flats, and briefly removed Vent props without spawning the replacement; the
route pair was corrected before the final A/B.

The next attempt should own the Vent section of terrain, route shoulder and
heat-source composition together, with camera-space dimensions fixed before
detail. A standalone GLB over the current smooth heightfield cannot supply
the contact and context the play views need. The five stage views are kept as
editable form evidence, not proof of an acceptable game scene.
