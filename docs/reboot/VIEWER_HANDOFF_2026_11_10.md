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

Seat follow-up validation passed with 917 viewer tests (12 ignored),
workspace tests and clippy, and the four affected Python files separately
(77 tests). Smoke, validation suite, and both two-condition witnesses passed.
The first workspace test attempt exhausted the service's open-file limit;
the successful retry used a 65536 file limit and eight test threads.

## Visual finish

The follow-up improves frozen edges, snow and rock shading, scientist
clearance and survey equipment, first-person ground and horizon, and modest
station and world-state cues. All four production cameras retain 12/12
with separate independent visual approval. The mast moves west while the
first-person camera keeps its established clearance, and large fungus moves
beside the work stance without moving the public action target.

The [comparison, checks and remaining limits](../play/shots/viewer_finish_2026_11_10.md)
are the current visual record.

## Original sprint on main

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
mkdir -p OUT/web
.venv/bin/python tools/viewer/web_check.py thaw-viewer/dist OUT/web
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

Remaining limits:

- The HUD-only gallery stalls before its first capture on both the handoff
  and current build. Its readiness wait needs repair; full-frame HUD states
  have independent regression review.
- The ochre ground remains fairly uniform at eye level. Crystals and fungus
  still have more mechanical repetition than the targets.
- Tank-body highlights remain weaker than the illustrated target despite
  physically metallic bands and caps. Equipment is smaller but still bulky.
- Snow values still differ from some material-specific target samples.
  The old camp "snow shadow L* 29" classification included rock; it was not
  a reliable measurement of snow. Identify the actual material before tuning.
- Pollution and structure damage remain modest at overhead scale.
- Bloom's reported long-clip two-state variance has not been reproduced or
  fixed. On the before build, twenty repeated stills per mode were identical
  with bloom both on and off. This bounded probe does not close the long-clip report.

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

- **Protocol release tag.** The crate is now 0.13.0, including the mission
  variants above; the newest tag is `protocol-0.11.0`. Seat messages use
  `deny_unknown_fields`, so older strict clients reject added fields or goal
  variants. Release runner, bridge and viewer together. No tag was pushed.
- **Repository name.** GitHub reports the repository as `jeffreykentjr/thaw`;
  the git remote, docs and downstream dependency pins use
  `jeffreykentjr/thaw` and work only through GitHub's redirect.

## Spend and resources

No paid model calls, no image generation (0 of a 20 USD cap), and no AWS
hosts. All sprint worktrees and branches are removed.
