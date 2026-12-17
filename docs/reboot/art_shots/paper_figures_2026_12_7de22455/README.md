# Paper figures with the December viewer art

Native captures for the ICLR camera-ready and the arXiv paper, made with the
viewer art from #946 to #953. Every earlier paper screenshot predates that art.

## Build

- Source: `main` at `7de224554bf03dd7c8ba94611b3562b4a33656cd`.
- Command, from `thaw-viewer/`, with `PKG_CONFIG_PATH=~/thaw-art-pkgconfig/pkgconfig`
  (the wayland and alsa link stubs this workstation needs) and Git LFS assets pulled:
  `cargo build --release --locked --features expedition`
- Executable SHA-256: `d4a232e9197b85d1f75cdcd6cde3e6557a712023144bd9a13ccc35a89b67fc93`.
- Linux x86_64 (Fedora 43), native GPU renderer, `THAW_HEADLESS_CAPTURE=1`, which
  renders without a window, HUD included. No compositor was needed.

## Fixtures

| Fixture | SHA-256 |
|---|---|
| `thaw-viewer/tests/art_fixtures/art_fauna.thawrec` | `28d4bef35bbcfe65712b3a80e3163ed9dcadd058a7084b9d4c44740843ac5597` |
| `thaw-viewer/tests/art_fixtures/art_repel.thawrec` | `37e8698dcefd889a506377b8489f2b17876a0985852c07be2431ad78908fec0b` |
| `thaw-viewer/tests/seat_fixtures/session_fog_r60.jsonl` | `f7f7de21df61a128088196d1a8a68a1d5b407e2f66bc5d3683b9052a6413e1fa` |

These are the same fixtures and hashes as the October figures.

## Frames

Every command runs from `thaw-viewer/` as
`THAW_HEADLESS_CAPTURE=1 BIN ARGS --screenshot-size 1920x1080 --screenshot OUT.png`.
Each frame was captured once.

| File | Arguments | SHA-256 |
|---|---|---|
| `full_world_1920.png` | `--frames tests/art_fixtures/art_fauna.thawrec --at-tick 2000 --camera full --paused --wait-frames 30` | `998c96d3ed2f6f10de94571ea12bdbb7b8507a20f8783e415c1a3e0de5931964` |
| `full_world_world_only.png` | same, plus `--world-only` | `e1a2993fc53ca9852223c996086a31ebe81a0566f58201f63c2590d1dd2f924c` |
| `follow_s0_hud.png` | `--frames tests/art_fixtures/art_fauna.thawrec --at-tick 2000 --camera follow --follow 0 --zoom 2.3 --paused --wait-frames 120` | `e502fe137be21cae589f08979c37ea17ed1361f9afed1c873e75723631320527` |
| `follow_s0_world_only.png` | same, plus `--world-only` | `354f4c6c9a8f61b8b1828e5ea5f2f2c384a26797b3666d4782739dc8c0e0d409` |
| `fauna_scripted_replay.png` | `--frames tests/art_fixtures/art_repel.thawrec --at-tick 900 --camera follow --follow 1 --zoom 1.5 --paused --wait-frames 120` | `0e93c2e122264af28d4003c1344b413f750204bb76fa1199e3483f6b801f3486` |
| `human_seat_active.png` | `--seat-capture tests/seat_fixtures/session_fog_r60.jsonl --at-seq 3244 --seat-play --wait-frames 120` | `d611e160aa7f3ceabeb43a8c7531b0b7ad4cdd616e7aad34e4897c7544a608a9` |
| `first_person_seat.png` | `--seat-capture tests/seat_fixtures/session_fog_r60.jsonl --at-tick 3300 --camera ego --world-only --wait-frames 60` | `de817af2d8d2ff7aebc9135f1d277d840cdf98f6cadbcb0b64d390419366f611` |
| `replay_view.png` | composite, below | `caf8f20d96ce001707065b38e1ba5422a6f48c982c89d4e30966740ab49ee36e` |

The replay logs report capture tick 2000 for the `art_fauna` frames and 900
for the fauna frame. The seat capture snaps to recorded observations: sequence
3244 renders tick 3273, and `--at-tick 3300` renders tick 3295, inside the
xenoflora gather from tick 3290 to 3305, as in October.

Changes from the October framing:

- Fauna frame: zoom 1.5 instead of 1.7. The December leviathan is larger, and
  at 1.7 its head sat under the top edge with only the mouth showing. At 1.5 the
  head, a wing and the complete station are in frame, and the scientist and
  stalker still read.
- Everything else uses the October ticks, cameras and zooms.

`follow_s0_hud.png` is the replay follow camera with its HUD. It is the closest
bundled frame to the arXiv model-teammate screenshot, whose recording
(`fp2_gpt6_full_20260926/session.thawrec`) is not on this machine; it is a
scripted recording, not a model frame.

## ICLR Figure 1 composite

```
.venv/bin/python tools/viewer/figure_composite.py replay_view.png \
    full_world_world_only.png follow_s0_world_only.png
```

Two 800x450 panels with a 12 px white gap, 1612x450, the size of the
current `paper/figures/replay_view.png`: the full camera on the left and the
follow camera on the right, both world-only.

## Pass band

`measure_targets.py` from the art bible: the full-camera world-only frame holds
12 of 12 checks; the follow world-only frame holds 11 of 12 (center cool .085
against .048, above the 1.5x ratio because snow sits behind the station).
