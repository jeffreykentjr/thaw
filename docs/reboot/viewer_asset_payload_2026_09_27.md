# Embedded GLB PNG payload pass

The viewer embeds its complete mesh set in native and browser binaries. This
pass keeps every decoded texture pixel and PNG color/source metadata byte the
same, and changes only the PNG IDAT compression stream and the offsets needed
to repack its GLB container. It does not change image dimensions, texture GPU
memory, scene geometry, animation, material assignments, simulation, or replay
behavior.

`tools/viewer/optimize_glb_png.py` is the reproducible post-export stage. The
station, Moss rock, traced crawler, and TRELLIS conversion builders call it
after writing their GLBs. The builder calls use the repository `.venv` and
accept `THAW_ASSET_PYTHON` when the virtual environment lives elsewhere. A
rebuild from the already committed GLBs needs no Blender or source download:

```sh
.venv/bin/python tools/viewer/optimize_glb_png.py thaw-viewer/assets/mesh/*.glb
```

The command is idempotent. It keeps an image unchanged if Pillow cannot make
it smaller. Seventeen GLBs are embedded by `include_bytes!` in the viewer;
seven carry the 13 PNG images below. There are 18 GLBs on disk, but
`thaw_moss_colony.glb` (379,040 bytes) has no viewer source registration and
does not enter the browser bundle. At base `674c5429`, the 17 embedded GLBs
totaled 20,607,636 bytes; after repacking they total 20,228,144 bytes. The
seven changed GLBs are produced by these checked-in builders:

The measured run used Python 3.14.6, Pillow 12.3.0, and zlib-ng 1.3.1. An
encoder version can change compressed bytes without changing decoded pixels;
the checked-in GLBs are the distribution artifacts, and the optimizer checks
pixel and structure invariants on every rebuild.

| GLB family | Builder | PNGs | Raw GLB bytes saved | GLB gzip bytes saved |
| --- | --- | ---: | ---: | ---: |
| Moss rocks | `build_moss_rocks.py` | 3 | 256,876 | 259,018 |
| Station | `build_station_mesh.py` | 5 | 44,948 | 42,973 |
| Traced crawler | `build_traced_crawler.py` | 1 | 15,808 | 15,797 |
| TRELLIS Moss adult, juvenile, spent, frond | `convert_trellis_moss.py` | 4 | 61,860 | 60,781 |
| **Total** | | **13** | **379,492** | **378,569** |

The gzip column sums separately gzipped GLBs at level 9. It is a directional
payload measure; the actual browser WASM is measured below. These numbers
compare against `674c5429` on `reboot/manifesto` before the pass.

## Verification

For every changed GLB, the optimizer reparses its output and compares the
complete glTF JSON document after normalizing only buffer lengths and offsets.
It checks all non-image buffer views byte for byte, including mesh and
animation data. For all 13 PNGs it checks dimensions, pixel mode, decoded
bytes, and all non-IDAT chunks against the source. The original sRGB, gamma,
chromaticity, Exif, offset, and pixel-density chunks therefore survive. A
second run changed no file. Independently, applying the checked-in optimizer
to all 18 on-disk original GLBs from `674c5429` regenerated exactly the seven
candidate files and left the other 11 unchanged.

## Native capture check

Two native release builds used the same viewer source at `d8f1c2ac`, with only
the seven GLBs switched between the original `674c5429` bytes and the
repacked bytes. Both builds used the local Fedora development SDK and the same
Cargo target cache. Their binary SHA-256 hashes were
`855e0b4d39796377eb757178e2dfb7b268d1223ac44a78efb1d662ecc9055686`
and `7dae37d2c706854b79f484e5f67d53a9baa9cc4129fc511f8d30b769beb1e694`,
respectively. The native binary shrank from 179,831,696 to 179,450,640 bytes.

The full and follow views used `tests/art_fixtures/art_fauna.thawrec` at tick
2000 (fixture SHA-256
`28d4bef35bbcfe65712b3a80e3163ed9dcadd058a7084b9d4c44740843ac5597`).
The seat view used `tests/seat_fixtures/session_fog_r60.jsonl` at sequence
3244 (fixture SHA-256
`f7f7de21df61a128088196d1a8a68a1d5b407e2f66bc5d3683b9052a6413e1fa`).
All captures were 1920 by 1080, waited 120 frames, and ran on the same AMD
Radeon 8060S Vulkan adapter. Baseline and candidate PNGs were byte-identical:

| View | SHA-256 of both PNGs |
| --- | --- |
| Full map | `5a29652bfdbe9b2ff98d98cba0f2abd9cc3d07f1474ca7036915a9dffa59fd31` |
| Scientist 0 follow, zoom 2.3 | `f4f9b2a6f86c829b638896d8a8f195dd61cbda9b8fa697e9d11526dd6790e9d7` |
| Restricted seat | `93ec5006d99785adc4e89504aa050aa5a1dd10cbdcece12423dcb5d09b624256` |

The exact commands, run from `thaw-viewer/` with `BIN` set to each release
binary, were:

```sh
BIN --frames tests/art_fixtures/art_fauna.thawrec --at-tick 2000 --camera full --paused --screenshot OUT --screenshot-size 1920x1080 --wait-frames 120
BIN --frames tests/art_fixtures/art_fauna.thawrec --at-tick 2000 --camera follow --follow 0 --zoom 2.3 --paused --screenshot OUT --screenshot-size 1920x1080 --wait-frames 120
BIN --seat-capture tests/seat_fixtures/session_fog_r60.jsonl --at-seq 3244 --screenshot OUT --screenshot-size 1920x1080 --wait-frames 120
```

## Delivered browser bundle

The same original-GLB and repacked-GLB source pair was built with
`trunk build --release`, which uses the viewer's `wasm-release` profile and
`wasm-opt -Oz` from `index.html`. This measures the delivered file in `dist/`,
after WASM optimization. Both files used `gzip -9 -n` for the transfer-size
estimate:

| WASM in `dist/` | Raw bytes | Gzip bytes | SHA-256 |
| --- | ---: | ---: | --- |
| Original GLBs | 43,701,098 | 19,320,874 | `e761038eaba69879109e0ac09a46eda2181e785cbf1ca88791efb40576d90381` |
| Repacked GLBs | 43,321,000 | 18,950,087 | `e0888403fe7243a52018a9ba97d01586d58c74930854348bb8804f079c2efc28` |
| **Saved** | **380,098** | **370,787** | |

The JavaScript loader remained 109,162 raw bytes in both builds. The HTML
remained 1,338 bytes. The WASM reduction is about 1.92% of the original gzip
payload. This pass does not address the much larger growth from 3D assets:
the 5.77 MB figure in the September 25 human-seat record predates those
assets, while the September 27 traced-crawler record measured about 19.3 MB
with this same delivery pipeline. PNG repacking saves download bytes but does
not reduce decoded image sizes or make out-of-view assets unload.
