# Follow camera composition, 2026-09-27

Decision: accept a modest follow-view improvement. The full map and HUD keep
their existing fit, dimensions, and information. A larger full-map zoom would
crop named zones, so it is not suitable for the overview.

When a scientist is followed, the camera now places it slightly away from
the exact center, toward the side opposite the map's public center. This
leaves more of the surrounding route and outpost in view. The displacement
is at most 145 screen pixels and at most 35% of the map area's shorter half
axis, so the selected scientist remains comfortably visible on small windows.
The camera uses only the map bounds already used by the full-map fit. It does
not query unseen entities, change seat visibility, or alter simulation state.

## Matched 1920 x 1080 review

The [follow before](art_shots/commercial_camera_composition/follow_before.webp)
and [follow after](art_shots/commercial_camera_composition/follow_after.webp)
show `art_fauna.thawrec` at tick 2000, S0 follow, zoom 2.3. The complete
outpost and more of the Rime approach fit alongside S0. The
[seat before](art_shots/commercial_camera_composition/seat_before.webp) and
[seat after](art_shots/commercial_camera_composition/seat_after.webp) show
`session_fog_r60.jsonl` at sequence 3244. The return route and more of the
outpost are visible, with S0 and the move preview still legible. The tradeoff
is that S0 sits lower and farther left in the frame, especially in the seat
view. This is a framing change, not a larger rendering of the actor or a
commercial-quality art upgrade by itself.

The baseline is integrated commit `e6ee8df2`, binary SHA-256
`904f45bd2e7d4e9fc8ebc86b5a9a20a927ef7dc8b9800b883536c4f89c02d583`.
The candidate native binary SHA-256 is
`38765f841a72278e2faea43f427e2f91418fefc5567aa3315c32323f43155454`.
The fauna replay SHA-256 is
`28d4bef35bbcfe65712b3a80e3163ed9dcadd058a7084b9d4c44740843ac5597`;
the seat capture SHA-256 is
`f7f7de21df61a128088196d1a8a68a1d5b407e2f66bc5d3683b9052a6413e1fa`.
`tools/viewer/commercial_review.py` captured all scenes with the same native
renderer, camera settings, and fixed ticks. The full-map and focused-fog
PNG files were byte-identical before and after. The encounter and repel
captures retain the focused subjects and all panel text.

Two sequential, three-second native Vulkan runs on the AMD Radeon 8060S
measured 3.08 ms mean frame time and 2.64 ms mean main-world work before,
versus 3.03 ms and 2.61 ms after. Resident memory was 510 MB before and
508 MB after. This short sample does not establish a throughput gain, but
shows no material cost from the camera math.

Viewer format and focused camera unit tests passed, including the new
small-window displacement limit (8 camera tests). Viewer Clippy passed with
`-D warnings`.

An optimized Trunk build succeeded. Chromium loaded the built viewer at
1920 x 1080, reported a WebGL2 context, and rendered the bundled sample
replay in the [browser follow frame](art_shots/commercial_camera_composition/browser_follow.webp).
The sample replay is live, so its tick is not the fixed native tick 2000.
The WASM file is 36,403,622 bytes. In a two-second sample of 120 browser
animation frames, mean interval was 16.61 ms and p99 was 16.8 ms. These
intervals show display cadence, not total GPU frame time. The only browser
console error was the absent `/favicon.ico`; WASM and assets loaded.
