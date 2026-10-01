# P3 WP1 implementation notes

Choices made while implementing WP1 of `p3_design.md` where the spec was
silent or needed a small correction. Each is the smallest sound choice; the
coordinator can overrule any of them.

## Step 1: repel tests and fixes

- **Two completions on one tick.** When the completion that repels a
  leviathan and another scientist's completion fall on the same tick, the
  second finds the leviathan gone (its despawn is queued) and reports
  `failed_precondition`, "no leviathan in zone", the D14 outcome. Before, it
  was added to the despawning leviathan's accumulator and queued a second
  despawn.
- **D14 consumes the command.** The failed completion sets the action buffer
  to Noop, as every other repel failure does, so the scientist does not start
  a new repel next tick.
- **D6 keeps the list in tick order.** The newest completion removes the
  scientist's old entry and appends the new one, so `can_repel`'s "oldest
  entry" (the first) stays the oldest.
- **An existing test was failing on the branch head.** `switched_off_mechanics_draw_nothing`
  exempted only `fog_r*` conditions from the "observation noise was drawn"
  check, and P2's `frontfog_1x` (range 60) failed it. The exemption now
  reads the config's perception range (below 1000 is fogged).
- **Spectator byte identity.** `fauna_wire_tests.rs` pins the FNV hash of
  every spectator message of a 300-tick fauna-off run, recorded on
  `c3f7f1f0` before any WP1 change. The header is republished on a
  wall-clock period, so only the first header is hashed, with its protocol
  version and run id blanked.

## Step 2: config fields

- **Byte-for-byte check.** `thaw-sim/tests/fixtures/episode_reserialize_c3f7f1f0.txt`
  holds, for each of the 111 episode configs that parsed on `c3f7f1f0`
  (before the new fields), the hash of its TOML and JSON re-serialization.
  The test checks every listed config, so configs added later (WP2) do not
  break it.
- **Draws are leviathan-only.** `schedule_draw` accepts only
  `kind = "leviathan"`: its spacing uses a stay, which only leviathans have.
  Stalkers and grazers are scheduled with fixed entries (B3a's member does
  that).
- **The live cap in validation.** Fixed leviathans are checked by sweeping
  their nominal stays `[at_tick, at_tick + stay)`; a draw counts as one more
  live leviathan, since its arrivals are spaced by at least their stay.
  Natural spawns are not counted (they obey the cap at run time).
- **Ticks start at 1.** A fixed entry on tick 0 or a draw with
  `first_tick = 0` is rejected, since no tick 0 runs.

## Step 3: the direct trigger

- **Where the draw runs.** `insert_sim_resources` (main.rs) realizes the
  schedule right after it builds the random streams, before Startup, so no
  new system is added. The resource `FaunaSchedule` is always inserted
  (empty on every existing config).
- **Spawns are keyed by tick.** A scheduled spawn fires when the clock
  equals its `at_tick`; the realized list is saved in the snapshot (skipped
  when empty) and a restore takes it from there, so there is no progress
  counter to save.
- **Order within a tick.** Natural spawns first, then scheduled ones in
  list order (by tick; fixed entries before drawn ones).
- **A skipped leviathan.** Besides the occupied zone of the spec, a
  scheduled leviathan that would exceed the live cap (possible only with
  natural spawns on) is also skipped with a `fauna_spawn_skipped` event.
- **A scheduled grazer** is one grazer, reported as "grazer pack of 1
  spawned", with the natural grazer's stats. It still draws from the fauna
  stream when it wanders, as natural grazers do.
- **`--seed`** is accepted only with `--print-fauna-schedule` (clap
  `requires`), so it cannot silently change a run's seed. `--config` takes a
  path, as it does for runs. The output is
  `{"seed": n, "spawns": [{"kind", "zone", "at_tick", "departure_ticks"}]}`
  (`slot` for fixed stalkers and grazers).
- **R14 stream test.** The test uses the all-noop script only (no agent
  connected). The replayed-twin-schedule variant needs `dp_replay` and is
  left to WP2's `--replay-schedule-of` witness record.

## Step 4: fauna behavior

- **New per-fauna state.** `FaunaMemory { lurk_point, strike_cooldown }` is
  a component in `FaunaBundle` (section 13 puts new fauna state there). The
  lurk point is the spawn position for every kind; only stalkers use it. The
  stalker's retreat countdown reuses `InterestTimer`, as section 13
  suggests (it also holds the pursuit grace while hunting).
- **Every retreat lasts `stalker_retreat_ticks`.** The spec states it for the
  post-strike retreat (D3). The other ways into `Retreating` (two scientists
  close, the grace running out, the target gone) use the same countdown, so
  the state has one meaning.
- **D2, zone membership.** "In the stalker's zone" means the scientist's
  `CurrentZone` is the stalker's and the scientist is not on a route (the
  rule `occupied_zone` states). A target that leaves the zone counts as
  moving; the stalker holds still while the grace runs and then retreats.
  A strike hits every scientist within contact range standing in the
  stalker's zone (the review's nit pinned the multi-target strike; one on a
  route is not hit).
- **D1.** Grazers and stalkers get the zone nearest their position after
  each tick's movement (`find_zone_for_position`); a leviathan's never
  changes. Grazer targeting still uses `CurrentZone` alone, as before.
- **D4.** The grazer's first strike lands on first contact, then one per
  `grazer_strike_cooldown_ticks`.
- **Failing-first.** D1, D4 and the stalker tests were checked to fail
  against a variant of the new code (the D3 test with a 1-tick retreat
  fails), not by rebuilding the old code for each.

## Step 5: wire, events and the fauna log (protocol 0.8.0)

- **`FaunaKind` moved to thaw-protocol.** It appears in the `FaunaAlert`
  payload and the spectator header, so it is a wire type; `config` re-exports
  it (as it does `ExtractionConfig`). It serializes as `"leviathan"`,
  `"stalker"`, `"grazer"`, so `{"FaunaAlert": {"zone_id": 3, "fauna_type":
  "leviathan"}}` is exactly what WP4 sends. An unknown kind is refused.
- **`departs_in_ticks`** is the countdown plus one: the leviathan departs
  (is gone) on tick `observation tick + departs_in_ticks`, unless repelled
  first. A leviathan with `departure_ticks = D` spawned on tick `t` is
  present through tick `t + D` and gone on `t + D + 1`, as before WP1.
- **`repel_points` and `repel_window_remaining`** count as `can_repel` does:
  the distinct entries inside the window, and the ticks left in the oldest
  one's window (absent when no entry counts). **`strike_ready`** is false
  for a retreating stalker and for a grazer in its cooldown.
- **Positional MessagePack.** The four fields skip when absent, so, like
  `AgentLocationInfo` already, a fauna entry does not round-trip positional
  (unnamed) MessagePack. JSON and named MessagePack (the harness, the
  spectator stream, recordings) are unaffected.
- **Events.** `leviathan_repelled`, `leviathan_departed`, `fauna_struck` and
  `fauna_spawn_skipped` each carry `zone`, so the existing view filter scopes
  them. Two carry structured fields in a new `data` key (present only on
  these): `leviathan_repelled` has `data.fauna_id` and `data.contributors`
  (scientist ids); `fauna_struck` has `data.fauna_id`, `data.fauna_type`,
  `data.agent` and `data.energy_lost`. A leviathan's area damage is not a
  strike and makes no event. Every other event serializes as before.
- **Message costs.** `FaunaAlert` 1, `Rally` 2, and neither carries text.
  `thaw-rules.json`, `docs/api.md` and `tools/test_message_cost_mirror.py`
  (now 12 kinds) list them.
- **The fauna log** (`thaw-sim --fauna-log <path>`): one JSON object per
  line, every row with `tick` and `event`. The rows and their fields, named
  as WP5's fixtures name them:

  | event | fields |
  |---|---|
  | `spawn` | `fauna_id`, `fauna_type`, `zone`, `departs_at` (leviathans: the tick it is gone unless repelled; null otherwise) |
  | `spawn_skipped` | `fauna_type`, `zone`, `reason` |
  | `hunt` | `fauna_id`, `fauna_type` (stalker), `zone`, `agent` (the target) |
  | `disengaged` | `fauna_id`, `fauna_type`, `zone` (a stalker whose grace ran out or whose target left the zone) |
  | `fauna_struck` | `fauna_id`, `fauna_type`, `zone`, `agent`, `energy_lost` |
  | `repel_complete` | `fauna_id` (null when none was left), `zone`, `agent`, `counted` |
  | `leviathan_repelled` | `fauna_id`, `zone`, `contributors` |
  | `leviathan_departed` | `fauna_id`, `zone` |
  | `exhausted` | `agent` |
  | `recovered` | `agent` |

  Rows within a tick follow the system order (spawns, hunts and
  disengagements, departures, strikes, then repels, then exhaustion).

## Step 6: rules text and smoke

- **Rules.** `docs/rulebook.md` (the Repel action and the Fauna section) and
  `thaw-rules.json` (`actions.repel`, `fauna`) are rewritten from the code
  after steps 1 to 5. `thaw-rules.json` keeps its keys and numeric types
  (the repel `energy_cost` is now the per-tick default, 5/60, with an
  `energy_cost_unit`; it said 5.0), and adds `fauna.spawning`,
  `damage_unit`, `strike_cooldown_ticks`, `retreat_ticks` and `retreat`. A
  test checks its fauna and repel numbers against the code's defaults. The
  rules name no schedule, arrival tick or zone (section 5.2).
- **Smoke.** `tools/smoke_test.py` gains `test_repel_round_trip`, which
  starts its own sim on the new `episodes/test_fauna_repel.toml` (a smoke
  fixture derived from `econ_m133_b50_1x`: natural spawns off, repel
  threshold 2, one leviathan in the outpost zone from tick 30), repels with
  both scientists and checks the event, the outcome and the leviathan's
  absence afterwards. The four existing smoke tests are unchanged.

## After merging WP4 and WP5

- WP4's names match WP1's wire: the four `VisibleFauna` fields, the
  `leviathan_repelled` event with its zone, and the `FaunaAlert` and `Rally`
  payloads (`fauna_type` as a lowercase string). The fauna log uses the
  event names of WP5's fixtures (`spawn`, `fauna_struck`, `repel_complete`
  with `counted`, `leviathan_repelled` with `contributors`,
  `leviathan_departed`, `exhausted`, `recovered`, `hunt`, `disengaged`).
- **One WP4 test relied on D15.** In `tools/baselines/test_llm_fauna_sim.py`
  the stub fauna policy handed a pending move back to the stock heuristic,
  which only broke out of it because the old sim offered `can_repel` to a
  scientist on a route out of the leviathan's zone (D15). On WP1's sim the
  heuristic kept redirecting the move and nobody repelled. The stub now lets
  its own move or repel finish while a leviathan is in view. The same fix
  removes the stock heuristic's "drops its trip to repel" while passing
  through zone 3 (review R7): on WP1's sim that no longer happens, which WP3
  and WP2 should expect when they compare v1 with the design probe.
