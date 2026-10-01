# Lighting and contact trial, 2026-09-27

Decision: reject all five candidates. No viewer code or new assets from this
trial are retained. The accepted scene-form work continues separately.

The matched native captures use `art_fauna.thawrec` at tick 2000 in the full
and S0 follow cameras, 1920 x 1080, AMD Radeon 8060S/Vulkan. The integrated
baseline was `e6ee8df2`, binary SHA-256
`904f45bd2e7d4e9fc8ebc86b5a9a20a927ef7dc8b9800b883536c4f89c02d583`.
The replay SHA-256 was
`28d4bef35bbcfe65712b3a80e3163ed9dcadd058a7084b9d4c44740843ac5597`.
The [full baseline](art_shots/commercial_contact_rejected/baseline_world.png)
and [follow baseline](art_shots/commercial_contact_rejected/baseline_follow.png)
are from `tools/viewer/commercial_review.py`. The restricted seat used
`session_fog_r60.jsonl` at seq 3244, SHA-256
`f7f7de21df61a128088196d1a8a68a1d5b407e2f66bc5d3683b9052a6413e1fa`.

| Candidate | Change isolated from baseline | Review finding |
| --- | --- | --- |
| V1 | Lower cool ambient fill from 130 to 72, raise warm sun from 9,500 to 13,000 lux, and lower its angle | [Full frame](art_shots/commercial_contact_rejected/v1_world.png): glacial and ridge edges acquire black seams; follow-scale material gain is minor. |
| V2 | Restore original light and extend directional shadow cascades from Bevy's default 150 to 950 world units | [Follow frame](art_shots/commercial_contact_rejected/v2_follow.png): vegetation and station cast hard black blobs; the leviathan becomes cut out in the full frame. The stronger contact makes the image worse. |
| V3 | Restore original shadow range; enable Bevy screen-space contact shadows on the 3D camera, with an eight-step 2.5-unit ray | [Follow](art_shots/commercial_contact_rejected/v3_follow.png) and [seat](art_shots/commercial_contact_rejected/v3_seat.png): dense black stipple appears on ice, stone, foliage, suits, and station. |
| V4 | Add a batched, feathered transparent ground mesh under the four exact station foundation footprints, at alpha 0.18 to 0.20 | Full and follow changed only around the station; zero pixels differed from baseline by more than 15 of 255 RGB levels. Invisible at play scale. |
| V5 | Widen those four foundation shadows and raise alpha to 0.40 to 0.44 | [Follow frame](art_shots/commercial_contact_rejected/v5_follow.png): still no perceptible scene-level improvement. Only 1,042 full-map and 1,468 follow pixels differed by more than 15 RGB levels out of 2,073,600. |

The shadow-range failure has a concrete cause worth preserving: the isometric
3D camera is placed 640 world units behind its target in `camera.rs`, while
Bevy 0.19's `CascadeShadowConfigBuilder::default()` limits directional
shadows to 150 units. Thus the existing enabled shadow map does not reach most
of Thaw's ground. Extending its range proves real shadows are possible, but
the current caster geometry, filtering, and broad overhead view make them
visually unacceptable. Bevy's screen-space path also requires a depth prepass
and rendered badly at this camera scale. Neither is a quick lighting fix.

No WebGL2 or frame-cost check was run for these candidates because each failed
the native visual gate. A future contact pass should be judged at the actual
follow camera with controllable soft occlusion tied to visible geometry and
measured against the browser budget. This trial gives no reason to change the
current global lighting.
