# Game-look sprint handoff, 1 October 2026

> Superseded on 2026-11-10 by the [viewer sprint handoff](VIEWER_HANDOFF_2026_11_10.md),
> which records the current look, how to check it and the open items.

The viewer's game-look sprint ran from 29 September to 1 October 2026 as one
team against owner-approved target frames, with independent judges at each
checkpoint. It closed at checkpoint 9, which merged into the reboot branch and
reached `main` with the reboot merge on 2026-10-01.
This replaces [the 29 September handoff](ART_HANDOFF_2026_09_29.md) as the
current state of the viewer's look.

## Where it stands

The final build (`wip/game-look` 05edd6f7, merged as `2b7b30dd`) scores 46 of
48 on the art bible's pass band, against 19 of 48 for the pre-sprint frames
under the same bands:

| Camera | Before the sprint | Final |
|---|---|---|
| Full map | 2 | 12 |
| Follow camera | 2 | 12 |
| Seat, vent pass (`seat_3244`) | 9 (re-derived band) | 10 |
| Seat, camp (`seat_1040`) | 6 (re-derived band) | 12 |

The final independent judges put the full map at about 70 to 75 percent of the
way to a shippable commercial look and the vent-pass seat at about two thirds.
Lighting, the value structure, the station kit and the HUD glass read as a real
game; terrain materials, vent drama and mid-distance rock still read as
prototype. Their full reports are in the team's shared judge folder for
checkpoint 9.

The scores are the art bible's pass band: 12 measured checks per review
camera, on world-only frames, against the approved targets in
`docs/reboot/art_shots/game_look_targets/`. The bible is the project skill
`tools/viewer/art_bible/` (`SKILL.md` and `measure_targets.py`).
Captures repeat run to run (`tools/viewer/determinism_check.sh`: stills within
its 16-byte allowance, clips within the documented bloom tolerance),
and both web bundles (WebGPU and WebGL2) load with no failed requests,
exceptions or panics (`tools/viewer/web_check.py`).

What changed for a player since the sprint began: a lit, graded world (HDR,
bloom, a warm key with a cool fill, a sun-corner glare on the full map),
layered terrain with snow, ice, rock, ochre and moss, baked landform sections,
the bright modular station kit, saturated and shaded role suits, fungus
bushes, deterministic particles and action beats, the frosted instrument
glass HUD with title, pause and debrief screens, and a mixed sound bank.

## Decisions on record

- Owner, 29 September: stylized PBR direction, frosted instrument glass HUD,
  WebGPU first with a WebGL2 fallback, the game camera as the default, lean
  evidence (milestones only).
- Owner, 30 September: saturated role colors (lit-side saturation at least
  .40); the repo `.venv` numpy pinned to 2.3 or later.
- Owner, 1 October: the seat pass bands re-derived from the repainted
  targets. Seats are scored on the full frame with no compound masks, and
  `seat_3244`'s eight sun-dependent checks score a render of the same build
  with the sun mirrored (`--sun-azimuth 100 --fill-azimuth 280`), because that
  target was painted with the key on the other side. Under it the pre-sprint
  world frame scores 9 at the vent-pass seat and the final build 10; the
  remaining gap is real (its snow and midtones are brighter than the target). History is in `SKILL.md`.
- Coordinator exceptions, each a visible defect fixed at the cost of one
  check: the seat key moved off yellow to fix a green dome (`seat_3244`), and
  removing a grey steam blob over the follow snow (`follow_s0` center.cool by
  .001).

## How to continue the loop

The full method, the commands and the guide for adding visuals for new content
are in the [visual work playbook](VISUAL_PLAYBOOK.md). In short:

1. One worktree and `CARGO_TARGET_DIR` per change; base on the integration
   tip.
2. Capture and score with `tools/viewer/shotset.sh BIN OUT --no-clip --no-hud`;
   A/B a candidate branch with `tools/viewer/ab_merge.sh BRANCH LABEL`. No
   camera may lose a check without a logged reason.
3. After merging a batch, measure the combined tip: changes that pass alone
   can stack across a band edge (it happened several times this sprint).
4. Gate every merge with `tools/viewer/check_viewer.sh` (rustfmt, native and
   wasm32 clippy, tests), and run `web_check.py` when the app schedule or
   `main.rs` changes.
5. Judge with fresh-context reviewers against the targets and the bible's
   rubric; route fixes per track.

## Known issues

- Clip determinism: under Bevy 0.19.1 bloom, a run lands in one of two GPU
  states about 1 time in 15, moving a few hundred bright pixels by 1 to 4
  levels. Effect and simulation state hash identical; stills repeat within the
  check's 16-byte allowance.
  `determinism_check.sh` tolerates it for clips.
- The vent-pass seat's snow and midtones are brighter than its target
  (`frame.L_p95` and `L_p50`). Both seats share one scene camera, and their
  targets pull opposite ways on several checks.
- Thin margins at the final build: `seat_3244` center checks sit close to
  their limits after the ice cliff, and `follow_s0` center.cool sits at its
  ceiling. Measure the combined tip after any lighting or terrain change.
- The bloom variance can reach a still: one Figure 5b run in six moved 77
  pixels around a glowing window. The committed figure is the majority frame.
  Rendering the paper's stills without bloom would remove the risk.
- Shadow pop on fast pans (found making the promo clips): when the follow
  camera pans quickly, a large dark cloud or shadow band appears for one to a
  few frames and mean brightness jumps 15 to 23 levels. Repro:
  `art_pacing.thawrec --at-tick 1100 --camera follow --follow 0 --zoom 2.3
  --clip-speed 60`, frames 48 to 68; also the full camera at
  `--clip-speed 120`. Stills and slow pans do not show it.
- Fauna pass through scientists: a stalker's body can overlap a scientist
  (`art_repel` vents near ticks 330 and 800). Fauna have no avoidance in the
  viewer.
- The `seat_3244` review camera captures a watch-only seat, so its frame shows
  no command bar by design; a watcher's clock reads "RECORDED TURN".

## Open work, in order of value

1. Terrain form on the big snowfields: drift and ridge relief with cerulean
   cavity shading, and the brown blotches removed. A cleanup patch exists
   (off by default, `TerrainParams.slope_edge.w`), but it costs full 1 and
   follow 2 checks until lighting and the band are rebalanced around it.
2. Vent drama: the target's Vent Ridge is a glowing canyon with steam. The
   fissures and two steam columns are in; a V canyon in the landform, a
   contained warm light pool and brighter plumes (capped today by
   `seat_3244`'s center highlight band) remain. The leviathan hovers over the
   Vent Ridge vent at the full capture tick and hides its column.
3. Rock and landform: broad lit and shadow facets on the lower-left massif and
   Vent Ridge flanks, faceted planes on the vent-pass ice cliff (needs a finer
   shelf mesh there), and snow peaks framing the top of the follow camera.
4. `seat_3244` brightness: its frame p95 and p50 stay above the target.
   Darkening the shared seat camera costs `seat_1040`, so this needs content
   (ice-shelf snow) or a per-seat exposure.
5. `seat_1040` lit snow sits in the tonemapper's shoulder (L 91 against 82);
   albedo cannot move it, exposure or the key can.
6. Assets: the surveyor's lemon still drifts toward chartreuse under the seat
   key and toward ochre on the full map; the fungus wants denser clusters.
7. Motion: crossfade between animation clips at stops (two weighted nodes per
   suit); camera shake runs at 12 Hz because 30 fps clips alias 18 Hz.
8. HUD: capture the hero seat frame in play mode so its command bar shows;
   nudging world labels off props needs a prop screen-bounds source.
9. Determinism: the root cause of Bevy 0.19.1's bloom variance is unknown
   (evidence in the team's determinism notes).

## Where things are

- Art bible and pass band: `tools/viewer/art_bible/`.
- Targets: `docs/reboot/art_shots/game_look_targets/`.
- Tooling: `tools/viewer/shotset.sh`, `determinism_check.sh`,
  `web_check.py`, `clip_metrics.py`, `blender_path.py`.
- Look file (live-reloaded in dev builds): `thaw-viewer/assets/look.ron`.
- arXiv figures: refreshed from each checkpoint build with no text change;
  provenance in `paper/arxiv/README.md`.
