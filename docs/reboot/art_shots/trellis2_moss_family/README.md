# Local TRELLIS.2 Moss family

This is an accepted partial Moss Hollow art pass. Three original concepts were
reconstructed locally on the AMD Radeon 8060S, then graded and reduced for
Bevy WebGL2. Adult, juvenile, and spent forms replace the old three authored
colony placements and add nearby satellites. The viewer reuses each mesh and
keeps route, resource, and focused-seat fog clearance. The generated images
are production inputs, not displayed in the game.

## Fixed-camera review

The exact baseline is the integrated connected-corridor viewer at `e221a1fb`,
binary SHA-256 `b0af5977807329f4256a7a2d33b5036164c02b55c2beacb5dd78cc8dfecc8a84`.
The final family binary SHA-256 is
`e167735b8aff0ee812e5f151ac3e871757ec1d7a96e824ac849fa70bdb686b96`.
Both used the same `art_fauna.thawrec` recording, tick 2000, scientist 0,
1920 by 1080 viewport, full-map and follow zoom 2.3 cameras.

| View | Baseline | Graded family |
| --- | --- | --- |
| Follow | [before](before_follow.webp) | [after](after_follow.webp) |
| Full map | [before](before_world.webp) | [after](after_world.webp) |
| Human seat fixture | [before](before_seat.webp) | [after](after_seat.webp) |
| Focused fog fixture | Pixel-identical | [after](after_fog.webp) |
| Chromium WebGL2 bundled replay | | [full map](browser_full.webp) |

The torn cup rims, porous cores, and fused root substrate remain readable at
play zoom. The first [single ungraded adult](rejected_single_follow.webp)
looked pasted among flat procedural cups. [Its raw four-view sheet](first_raw_four_view.webp)
showed the form advance, but that did not justify shipping it alone. A shared
ochre and olive grade and the juvenile and spent forms made the final colony
coherent enough to accept. The flat green procedural plants and broad terrain
still limit the scene's material consistency. This pass does not resolve the
larger biome, animation, or commercial-quality target.

The focused fog capture is byte-identical to the baseline PNG at tick 3308.
The human-seat fixture is in another zone and shows no Moss geometry. The
remaining seat-image difference is top UI timing, not hidden colony content.
No live-play or simulation mechanic changed.

## Rebuild recipe and provenance

The three shipped inputs are the [adult](../../art_concepts/trellis_moss_hero_matte_input_2026_09_27.png),
[juvenile](../../art_concepts/trellis_moss_juvenile_input_2026_09_27.png), and
[spent](../../art_concepts/trellis_moss_spent_input_2026_09_27.png) concepts.
They were generated for this repository from its Moss Hollow lore and earlier
concept. The [first glossy input](../../art_concepts/trellis_moss_hero_input_2026_09_27.png)
was a rejected control. No downloaded image, third-party mesh, or paid API
contributed data to the shipped GLBs.

The C++ Vulkan port was `pwilkin/trellis.cpp` v0.8.1 at commit
`c0bed38c1578f7e36e3e50c8ff1e38fa0d47583f`. The inspected Linux
release archive SHA-256 was
`8c2ed7f76ab9f09d3e24dae82b1a52a75d308e853bdfd289e26d57b1f422f33b`.
The model conversion came from `ilintar/trellis2-gguf` revision
`a57397bd3d351599d9729fc144b3f87c3f87d65b`. The original model is
`microsoft/TRELLIS.2-4B`, revision
`af44b45f2e35a493886929c6d786e563ec68364d`. Weights and the 143K-face
raw GLBs remain outside Git. The ten GGUF files occupy about 16 GB locally.
No remote installer was executed.

For each input, run `trellis-cli` with the same options, changing the input
and raw output paths:

```sh
trellis-cli --image INPUT.png --output RAW.glb --models MODELS_DIR \
  --backend Vulkan --require-gpu --res 512 --seed 42 --steps 12 \
  --atlas 1024 --tex-res 512 --webp off --dump-bg
.venv/bin/python tools/viewer/grade_trellis_moss.py RAW_base.png GRADED.png --size 512
blender --background --python tools/viewer/convert_trellis_moss.py -- \
  RAW.glb GRADED.png thaw-viewer/assets/mesh/OUTPUT.glb 8000 8
```

Use `--size 1024`, `20000 19` for the adult; `--size 512`, `8000 8` for the
juvenile; and `--size 512`, `8000 6` for the spent form. Blender 5.2.1 was
used. The [grade script](../../../../tools/viewer/grade_trellis_moss.py)
shifts saturated cups toward ochre and lifts olive root midtones with one
shared color rule. The [conversion script](../../../../tools/viewer/convert_trellis_moss.py)
sets roughness to 0.75 and metallic to 0.05, decimates, scales, and exports
ordinary PNG glTF textures with no `EXT_texture_webp` dependency.

| Form | Raw inference | Peak process RSS | Shipped triangles | Shipped bytes |
| --- | ---: | ---: | ---: | ---: |
| Adult | 5m 16s | 2.63 GB | 20,000 | 2,739,308 |
| Juvenile | 2m 39s | 1.43 GB | 8,000 | 817,344 |
| Spent | 3m 19s | 1.74 GB | 8,000 | 853,132 |

Peak process RSS is not GPU memory usage. Inference timing includes mesh
extraction and atlas baking on this machine. The three embedded assets total
4,409,784 bytes, with one material primitive each. The source GLBs have
roughly 141K to 149K faces each; broad automatic decimation harms isolated
rim detail in close turntables, but it remained subpixel in the 1080p follow
shot. Future variants should preserve boundaries if they are shown closer.

The [original TRELLIS.2 model and code](https://github.com/microsoft/TRELLIS.2)
are MIT licensed, as is the [C++ port](https://github.com/pwilkin/trellis.cpp).
The port also uses DINOv3 by Meta AI as an image encoder, under its
[separate model license](https://github.com/facebookresearch/dinov3/blob/main/LICENSE.md),
including a publication acknowledgement condition for research results.
No model weights, third-party library, or upstream source is redistributed in
this repository. The input concepts and downstream Thaw edits are recorded in
the [asset ledger](../../../../thaw-viewer/assets/LICENSES.md). The GGUF
conversion's metadata calls its license `other`, so the pipeline is not
described as wholly MIT.

## Runtime and remaining work

The optimized Trunk WebGL2 bundle was 41,643,925 bytes raw. Chromium created a
1920 by 1080 WebGL2 canvas and rendered the Moss family in the bundled replay,
with no page, failed-request, or HTTP errors. A single 180-frame browser
display-cadence sample measured 16.63 ms mean and 18 ms p99. The console
reported the preexisting missing-favicon 404. This is a load and rendering
check, not a cold-network or GPU-headroom benchmark.

The quiet native release samples used the same AMD GPU, replay, camera, zoom,
and five-second window at 480 replay ticks per second:

| Measure | Baseline | Family |
| --- | ---: | ---: |
| Mean frame interval | 2.88 ms | 2.82 ms |
| P99 frame interval | 14.06 ms | 14.11 ms |
| Opaque GPU pass | 0.616 ms | 0.620 ms |
| Resident memory | 491 MB | 510 MB |
| Load time | 0.13 s | 0.13 s |

The small frame-time differences are run variation. The family costs about
19 MB of resident memory in this sample. A larger next pass should share the
same matte input brief, seed policy, atlas grade, LOD budget, and fog-safe
placement across at least five to ten Moss and Vent growth types. It should
also replace the remaining flat plants, add contact and seasonal variation,
and retain a fixed full/follow/seat/browser acceptance gate.
