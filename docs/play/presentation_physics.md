# Presentation physics

The viewer adds three kinds of physical motion that the sim does not model.
They are drawn only, and they never change a recorded position or the sim's
state. The code is `thaw-viewer/src/fx/physics.rs`.

## What a viewer sees

- **Quake rubble.** When a quake (a `structure_damage` disaster) strikes a
  zone the view has in view at that moment, 18 rock chunks drop around that zone's middle
  over 0.7 s. Each one falls, bounces and settles, and puts up a dust puff
  where it first lands. The chunks lie about 9 s, then sink out of sight
  over 1.5 s. They use the art bible's warm rock albedo and are 0.1 to 0.25
  of a scientist across.
- **Cargo sway.** The cargo on a carrying scientist swings like a strapped
  load. It tips back when the scientist sets off, forward when they stop,
  and out to the side on a turn, then settles within a second or two. The
  swing peaks around 6 degrees at the recorded walking pace and never goes
  past 9. It fades out while the hands reach for a deposit.
- **Repel recoil.** A creature hit by a repel is shoved away from the
  scientist and stumbles (a roll that wobbles out and a short nose-up). The
  shove peaks 0.14 s after the hit and has died out by 1.2 s. The repel that
  drives a leviathan off gives the biggest shove, and it plays on the body as
  it begins to leave. The hits are a scientist's successful repel within 80
  units, a leviathan's repel count going up, and the `leviathan_repelled`
  event.

## How to see it

```
cd thaw-viewer
cargo run --release -- --frames tests/art_fixtures/art_quake.thawrec --camera full --at-tick 640
cargo run --release -- --frames tests/art_fixtures/art_repel.thawrec --camera follow --follow 0 --zoom 1.7 --at-tick 79
cargo run --release -- --frames tests/art_fixtures/art_pacing.thawrec --camera follow --follow 0 --at-tick 130
```

![Rubble settling a second after the quake, full camera at tick 640](shots/quake_rubble_640.jpg)

`art_quake.thawrec` is the only recording with a quake (at tick 570). It was
made with `tools/viewer/quake_demo.py`, which runs
`episodes/quake_repair_dev.toml` to tick 900 with scientist 0 walking into
the quake's zone. `ONLY=quake tools/viewer/record_art_fixtures.py` records
it again.

## Determinism and seat honesty

Every pose is a function of the replay tick alone:

- A rubble chunk is a small rigid body. Gravity is 98 units/s² (a scientist
  is 18.6 units, so 10 units to the meter). It bounces with restitution
  0.32, friction stops it on the ground, and it is stepped at a fixed
  1/120 s of world time from its release. Every frame re-runs it from the
  release and interpolates between the two steps around the playhead. Its
  start comes from a hash of the quake tick, the zone and the chunk index.
- The sway is a damped pendulum (1.3 Hz, damping 0.22). It is driven by the
  carrier's recorded path over the last 2 s, read only up to the playhead,
  and stepped at 1/60 s.
- The recoil is closed form.

Measured on October 5, 2026:

- **Scrubbing.** Tick 640 of `art_quake.thawrec` (full camera, 1280x720)
  was captured three ways: played from tick 560, played from tick 620, and
  loaded fresh as a paused still. The three frames are byte-identical.
- **Seeking in tests.** `a_seek_lands_on_the_same_rubble`,
  `a_seek_lands_on_the_same_cargo_sway` and `a_seek_lands_on_the_same_recoil`
  each run the real system at one tick, seek away and back, and compare
  every transform (and the rubble's dust) bit for bit with a fresh view. The
  sway test also checks that a carrier standing still after a swing has its
  cargo back at rest.
- **Determinism check.** `tools/viewer/determinism_check.sh` passes with
  `CAMERA=all`.

The triggers read only what the view saw:

- **Rubble** needs one of the quake's zones in view at the quake's tick,
  in the view's own fog for that tick (the seat's frames, or the focus and
  layers): a view that arrives after the quake sees none, and one that saw
  it keeps the rubble after walking away. In a seat, the frames hold only
  the events the seat observed.
- **Recoil** skips a creature that the fog hides. It counts only repels by
  scientists the view could see at the hit's tick (in that tick's own fog,
  as for rubble), and takes the shove's direction only from them; a hit
  with no visible scientist is not drawn, even if one comes into view
  within the recoil's 1.2 s. It reads hits only
  from the view's own frames, and a leaving leviathan only through the
  existing exit-ghost rule.
- **Sway** skips a dimmed teammate. It also skips a seat's teammate who is
  placed at a zone's center, since that position carries no motion. A view
  that may not read past the playhead holds each frame's position.

## Why not Avian

Avian 0.7 targets Bevy 0.19 (`bevy ^0.19.0`). It keeps body state from step
to step. Scrubbing backward would mean resetting and re-stepping each effect
from its start every frame through Avian's schedule, and every replay would
depend on its solver giving bit-identical results across native and wasm.

The bodies here are a few dozen chunks with no contacts between them, so a
fixed-step integrator of a few numbers per chunk does the same job:

- It restarts from any tick for free.
- It adds no dependency: the release wasm grows by 33 KB raw (29.102 to
  29.135 MB) and 12 KB gzipped (10.365 to 10.377 MB), measured against main
  at the same base on October 5, 2026.
- The sway costs about 7 µs per carrier per frame in a release build.

Avian is worth another look for stacking or colliding rubble, which this
does not attempt.

## Limits

- Chunks do not collide with each other, with scientists, or with
  buildings. They land on the drawn ground under the spot where they first
  come down, so one that slides off a slope can rest slightly above or
  below the surface.
- No more than 54 chunks are drawn at once, enough for three zones of one
  quake.
- Sway follows the recorded path, not the walk cycle, so footsteps do not
  bounce the load.
- The recoil shoves the creature's root and tilts its body. Its rig and
  clips are untouched.
