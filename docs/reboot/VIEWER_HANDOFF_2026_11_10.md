# Viewer and game-gaps sprint handoff, 10 November 2026

This is the current state of the viewer's look and of the game and viewer
gaps closed between 9 and 10 November 2026. It replaces
[the 1 October game-look handoff](ART_HANDOFF_2026_10_01.md) as the starting
point for viewer art work. It is written for whoever picks the work up next,
person or agent, and assumes no access to the previous session's files.

## Seat correctness follow-up

The seat now keeps observations strictly at or before the playhead, shows an
observed slowed route even between unseen endpoints, and requires sight of
the event and its preceding state before drawing a cleanup transition.
Construction cues require matching kind and placement; an ambiguous first
sighting stays quiet. This conservative rule can omit a real build cue when
an observation carries no construction target.

The mission panel includes throughput, plague recovery, and any-research
objectives, including mixed alternate groups. Throughput and recovery show
the requirement, not invented progress; research uses observed unlocks.
Protocol 0.13.0 is untagged, and runner, bridge, and viewer must be deployed
together because older strict decoders reject the added variants.

The team log includes released and expired notes. Short checks cover seat 0
and seat 1 tool isolation. A free live bridge check exercises interaction,
message delivery, and quarantine, including a later opened route and active
quarantine observation. It is automated client validation, not a new-player
Training playthrough.

Validation: viewer gate passes with 917 tests (12 ignored), workspace tests
and clippy pass, and the four affected Python files pass separately (77
tests). Smoke, validation suite, and both two-condition witnesses pass.
The first workspace test attempt exhausted the service's open-file limit;
the successful retry used a 65536 file limit and eight test threads.

## What is on main

Four pull requests, all squash-merged with CI green:

| PR | What it does |
|---|---|
| #916 | Pins `agent-client-protocol<1` in CI. Its 1.0 release removed `acp.helpers`, which inspect-ai imports, and broke `openreward/test_inspect_team.py`. |
| #917 | Scenario missions. Opt-in `scenario.end_on_success` (default off, so existing configs and witnesses are unchanged). `any_of` takes every goal kind. `detect_corruption` and `recover_from_plague` no longer pass when the event never happened. Leviathan repel is tracked per spawn and survives snapshot restore. Every `maintain_throughput` goal is evaluated. |
| #918 | The sim answers `rules` from the running episode's config. `give_raw` and `publish_route` tools for models. Extraction requirements can name registry goods (`required_goods`). Seven dev episodes with scripted checks for mechanics no episode used: direct raw handoff, shared routes, team markers, outpost maintenance, payload corruption, range limit, grazer flee group size. |
| #919 | The viewer sprint and the human seat actions (below). |

#919 in more detail:

- Station kit, fungus, suits, crawler and grazer rebuilt from their Blender
  build scripts in `tools/viewer/build_*.py`; GLBs and `thaw-viewer/assets/LICENSES.md` rows updated.
- Terrain shader (`thaw-viewer/src/art/iso_thermal_material.{rs,wesl}`):
  bedded, faceted rock on steep ground; snow that follows the facets with soft
  edges; lit rock back on the warm rock token; no first-person snow stripes.
- Per-biome seat camera balance: `scene_biomes` in `thaw-viewer/assets/look.ron`.
- First person: authored leviathan, cloud sky, glove and tool surfaces,
  near-field ground detail.
- The viewer now draws sim state it used to discard: weather cells,
  pollution source and cleanup, flood water, structure damage and repair,
  station outages, and corruption cues for spectators. A restricted seat
  draws only what that seat observed. `--world-only` frames carry no overlays.
- The human seat gains seven actions: store raw, take raw, give raw, team
  note, claim task, release task, share route. Only the seated scientist gets
  the extra tools; model teammates' tools are unchanged, and the run header
  records `human_seat_tools`.
- thaw-protocol is 0.12.0 in the tree for the seat view's `can_give_raw`.
- `tools/baselines/seat_bot.py` pings on connect. Before this,
  `test_nothing_sent_to_the_seat_leaks_under_fog` failed on main on a fast
  machine because the episode ended before the first ping at 5 s.

Before and after stills at the four review cameras: [sprint_2026_11_10.md](../play/shots/sprint_2026_11_10.md).

## Measured state at merge (559f4bd54)

| Check | Result |
|---|---|
| Pass band, `tools/viewer/shotset.sh` | full 12/12, follow 12/12, seat camp (`seat_1040`) 12/12, seat vent pass (`seat_3244`) 12/12. Before the sprint: 12, 12, 12, 10. |
| `tools/viewer/check_viewer.sh` | GATE_OK, 911 tests |
| `tools/viewer/determinism_check.sh` | stills 0 bytes differ, clip 0 px |
| `tools/viewer/motion_check.sh` | MOTION_OK |
| `tools/viewer/web_check.py` | WebGPU and WebGL2 both load with 0 failed requests, exceptions or panics |
| Sim | fmt, clippy, workspace tests, smoke test 7/7, validation suite, two-condition witness on both CI references |

The pass band is 12 measured value and palette checks per camera against the
target frames. It does not measure form or surface. In this sprint the band
scored the first integration 48/48 while an independent visual review found
real regressions (snow cut-outs, murky rock, a dish hiding the scientist).
Do not treat 12/12 as approval; look at the frames against the targets.

## How to reproduce and check

The rules for the look are in `tools/viewer/art_bible/README.md`, a
plain Markdown file despite its location, with `measure_targets.py` beside it.
Target frames are in `docs/reboot/art_shots/game_look_targets/`.

Machine setup that is not obvious:

- The viewer needs the wayland-client and alsa development files through
  pkg-config. On the owner's workstation they are not installed system-wide;
  use `export PKG_CONFIG_PATH=~/thaw-art-pkgconfig/pkgconfig`.
- Captures need a display. Use a private headless compositor rather than the
  desktop session, for example
  `mutter --headless --wayland --no-x11 --virtual-monitor 2560x1600 --wayland-display thaw-x &`,
  then run captures with `WAYLAND_DISPLAY=thaw-x`. Record its PID and stop it
  by PID when done; never kill mutter by name, the desktop runs one too.
- If several capture jobs share one GPU, serialize them (for example with
  `flock` on one lock file). Parallel captures on one GPU have produced
  false determinism and motion failures.
- Unset any shared `CARGO_TARGET_DIR` and build into the checkout's own target.

Commands, from the repository root:

```sh
(cd thaw-viewer && cargo build --release)
B=thaw-viewer/target/release/thaw-viewer
tools/viewer/check_viewer.sh                       # tests, lints, wasm check
tools/viewer/shotset.sh $B OUT --compare BEFORE     # frames, pass band, compare sheets
tools/viewer/ego_review.sh $B OUT/ego               # first-person stills
tools/viewer/determinism_check.sh $B OUT/det
tools/viewer/motion_check.sh $B OUT/motion
(cd thaw-viewer && trunk build --release)
uv run --no-project --with websocket-client python tools/viewer/web_check.py thaw-viewer/dist OUT/web
```

`shotset.sh` defaults its comparison folder to `$THAW_LOOK_SHARED`
(see [VISUAL_PLAYBOOK.md](VISUAL_PLAYBOOK.md)); pass `--compare` explicitly.

### Lost artifacts

The sprint's working frames, judge reports and review notes were kept in a
temporary session folder that no longer exists. Nothing was archived to S3.
To get a before set, build the viewer at `48dc320d3` (main just before #919)
and run `shotset.sh` and `ego_review.sh`; the captures are deterministic, so
this reproduces the baseline exactly. The after set is any build of
`559f4bd54`. The findings below are recorded here so they are not lost.

## Open items

Each item names where to start. None of them is a regression against the
pre-sprint build unless it says so.

### Visual

- Lit snow is 4 to 6 L* brighter and flatter than the snow.lit token; drift
  shading is flatter than the pre-sprint build. `iso_thermal_material.wesl`.
- Snow shadow at the camp seat measures about L* 29 against a target near 44.
- The rock shadow side is darker than its token (L* about 13 against 24 to 25).
- A soft brown mottle shows where thin snow lies over gravel on the full map.
- The ochre ground is fairly uniform at eye level.
- First person: small painted pebble stones read as pimples
  (`thaw-viewer/src/art/iso_eye_zone.rs`); a floating cream card or
  cardboard-looking horizon appears in some views; fungus can clip the
  scientist.
- Crew equipment and crystals improved less than the station. Brass has no
  true metallic highlight.
- Seat-camera windows barely glow.
- Pollution and structure damage read only modestly at the overhead cameras.
- Bloom occasionally settles in one of two states in long clips. The cause is
  not known. A `fix/bloom-determinism` branch exists from earlier work and was
  not evaluated.

### Seat honesty and presentation

- Thermal state, noise, and quarantine have observation-backed render paths;
  their visual readability remains part of the visual follow-up.

### Seat actions and tests

- The legacy run header's `tool_schema` describes agent 0. For another
  human seat use its hello tools and per-agent schema hash.

### Game

- Flooded-route retreat is not implemented; it needs a design first.
- `openreward/server.py` registers the give and publish-route tools on every
  episode, not only those that enable them.
- Three dev configs with a nonzero exposure rate were left as they are;
  changing them alters recorded dev missions.

## Decisions for the owner

- **Tag `protocol-0.12.0`.** The crate is 0.12.0 in the tree; the newest tag
  is `protocol-0.11.0`. Seat messages use `deny_unknown_fields`, so a bridge or
  client built against 0.11 rejects seat views that carry `can_give_raw`
  (episodes with direct raw handoff). The bridge now logs this case clearly.
- **Repository name.** GitHub reports the repository as `jeffreykentjr/thaw`;
  the git remote, docs and downstream dependency pins use
  `jeffreykentjr/thaw` and work only through GitHub's redirect.

## Spend and resources

No paid model calls, no image generation (0 of a 20 USD cap), and no AWS
hosts. All sprint worktrees and branches are removed.
