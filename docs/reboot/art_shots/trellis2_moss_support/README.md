# Moss Hollow support foliage

This accepted partial environment pass replaces the twelve tall faceted Moss
Hollow plants with ten rooted frond stands and low procedural ground contact.
The adult, juvenile, and spent cup family remains the warm focal point. The
fronds use original Thaw concept input and a local TRELLIS.2 reconstruction;
the concept image itself is not displayed in the game. This is a foliage and
contact pass, not a complete terrain or commercial presentation pass.

## Fixed camera gate

Both binaries render `art_fauna.thawrec` at tick 2000, 1920 by 1080, with
the same full camera or scientist 0 follow camera at zoom 2.3. The baseline is
the accepted Moss family binary with SHA-256
`e167735b8aff0ee812e5f151ac3e871757ec1d7a96e824ac849fa70bdb686b96`,
which is visually identical to `reboot/manifesto` at `a648f73d`. The support
candidate binary has SHA-256
`60d6f2c0542b77b04858807a1c19a182ca2357786604d0e633dd26e859cf9324`.

| View | Baseline | Support fronds |
| --- | --- | --- |
| Full map | [before](before_world.webp) | [after](after_world.webp) |
| Scientist follow | [before](before_follow.webp) | [after](after_follow.webp) |
| Restricted human seat | [before](before_seat.webp) | [after](after_seat.webp) |
| Focused fog and messages | Pixel-identical | [after](after_fog.webp) |
| Chromium WebGL2 bundled replay | | [full map](browser_full.webp) |

The [first candidate](rejected_v1_follow.webp) had bright yellow crowns and
too many near the station. It was rejected after the same-camera review. The
final offline grade darkens those leaves toward olive. Fronds within 24 world
metres of a public route also render at 73 percent of their nominal scale.
The root webs and frond
silhouettes give the biome a more coherent second layer behind the three cup
ages. Bare soil, route details, and surrounding zones still need a larger
world pass.

The focused fog PNG is byte-identical to baseline at tick 3308. An initial
human-seat capture differed by one pixel on the scientist suit, outside the
Moss Hollow. Two fresh baseline and two fresh candidate captures were
bit-identical across runs and variants, so the single pixel was transient
raster noise. The committed seat image is from a clean repeat. Each frond and
its low roots are tagged with the Moss Hollow `DressingZone`; the existing
restricted-seat zone visibility gate applies to both. Route and resource
clearance checks are unchanged.

## Rebuild and rights

The [original concept](../../art_concepts/trellis_moss_frond_input_2026_09_27.png)
was made for Thaw from its Moss lore and the already accepted matte family.
It has a broad root web, veined olive/gold fronds, and no adult trumpet cup.
No downloaded image, third-party mesh, or paid API contributed to this GLB.
The generation versions and license distinctions are the same as the
[accepted Moss family](../trellis2_moss_family/README.md): TRELLIS.2 and its
C++ port are MIT licensed, while the DINOv3 image encoder has its separate
[Meta license](https://github.com/facebookresearch/dinov3/blob/main/LICENSE.md).
The model weights and raw mesh remain outside Git. Acknowledgment is required
for research results that use DINOv3 materials.

The local AMD Radeon 8060S run used pinned `pwilkin/trellis.cpp` v0.8.1,
`microsoft/TRELLIS.2-4B` revision
`af44b45f2e35a493886929c6d786e563ec68364d`, seed 42, Vulkan, 512
resolution, 12 steps, 1024 atlas, 512 texture, and standard PNG output. It
took 2m 27.70s and 1.60 GB peak **process RSS**, not GPU memory. The raw mesh
had 139,408 triangles and a 9,593,604-byte GLB. The shipped GLB was
decimated to 12,000 triangles, scaled to 14 m high, and reduced to a 512 px
atlas. It is 1,034,548 bytes, has one material primitive, a standard PNG
texture and no `EXT_texture_webp`. The material is metallic 0.05 and
roughness 0.75. The original concept SHA-256 is
`c7b8056e6eb4993de2832ae815c6ffa2f6c96f3240b90376b79950c39f4b4f8a`;
the shipped GLB SHA-256 is
`3037b4dee2792ab2482dd70128ef07cb3d5efe464c3b149d2aed428a9128a93c`.

```sh
trellis-cli --image docs/reboot/art_concepts/trellis_moss_frond_input_2026_09_27.png \
  --output RAW.glb --models MODELS_DIR --backend Vulkan --require-gpu \
  --res 512 --seed 42 --steps 12 --atlas 1024 --tex-res 512 --webp off --dump-bg
.venv/bin/python tools/viewer/grade_trellis_frond.py RAW_base.png GRADED.png
blender --background --python tools/viewer/convert_trellis_moss.py -- \
  RAW.glb GRADED.png thaw-viewer/assets/mesh/thaw_trellis_moss_frond.glb 12000 14
```

The [frond grade script](../../../../tools/viewer/grade_trellis_frond.py)
is deterministic and preserves the source atlas's local relief and dark
stems. The [Blender converter](../../../../tools/viewer/convert_trellis_moss.py)
sets the common PBR grade and exports the WebGL2-compatible GLB. See the
[asset ledger](../../../../thaw-viewer/assets/LICENSES.md) for attribution.

## Runtime check

The optimized Trunk build succeeded. Chromium opened the bundled replay on a
1920 by 1080 WebGL2 canvas and displayed the fronds. There were no page,
failed-request, or application HTTP errors; the console reported only the
preexisting missing-favicon 404. The wasm file was 42,296,553 bytes raw and
18,631,460 bytes gzipped. Its 180-frame browser display-cadence sample measured 18.15 ms
mean and 33.4 ms p99 while other local build work was active. This is a load
and rendering check, not a cold-network or GPU-headroom benchmark.

Two paired quiet native release samples used the same AMD GPU, replay, follow
camera, zoom, and five-second frame-stats window at 480 replay ticks per
second. Earlier samples coincided with other work and were excluded: one
candidate run rendered only two measured frames. The quiet pairs measured:

| Measure | Baseline 1 / 2 | Support 1 / 2 |
| --- | ---: | ---: |
| Mean frame interval | 2.88 / 2.80 ms | 2.83 / 2.84 ms |
| P99 frame interval | 13.89 / 14.09 ms | 14.10 / 14.21 ms |
| Opaque GPU pass | 0.588 / 0.556 ms | 0.641 / 0.638 ms |
| Resident memory | 503 / 516 MB | 535 / 533 MB |
| Load time | 0.13 / 0.13 s | 0.13 / 0.13 s |

The short samples show about 0.07 ms more opaque GPU time and roughly 25 MB
more resident memory. Mean frame time did not regress in this gate. The
rendered family is still a partial art improvement, with broader terrain and
other biomes needing a similar fixed-camera review.
