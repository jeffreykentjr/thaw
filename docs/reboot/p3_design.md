# P3 design: fauna, joint action and threat response

Written 2026-09-24 for phase P3 of `docs/reboot/MANIFESTO.md` (section 9). This
is a design spec. It fixes what gets built, in what order, and what result
closes P3. It reports one free design probe (section 3); its scripts are in
`tools/probes/p3/` and its rows in `docs/reboot/p3_probes/`. No paid calls were
made.

Cards: B3b (joint action: the leviathan), B3a (threat response: stalkers), and
an amendment to A1 (messaging) that gives the channel a condition where it
carries information a teammate cannot get any other way. None of the three is a
card in `docs/reboot/mechanics.md` yet; section 15 lists the drafts.

**Amended 2026-09-25 after calibration (section 18).** B3b's member puts its
leviathans in zone 0, the station zone, with a stay of 1800 ticks, and is
declared at per-scientist K = 16; the zone 3 ladder of section 6.1 had no
holding witness. B3b's rule gained an oracle that chooses per leviathan and a
minimum joint-action value of +0.03. B3a fell back (a working mechanic, no
gate run). A1 passes on the new `foglev_1x`. P3 model runs use
`--condition-header off` (#298). Sections 6.1, 6.3 and 8 are updated; the
design text below them keeps the zone 3 reasoning where it explains the
first ladder.

**In short.**

- **Nothing in the tree can switch fauna on as a single axis today.** Every
  spawn is gated on a zone's biosphere activity, which only the thaw front
  raises. The config-only route around that, an `at_tick` `biosphere_surge`,
  does not work: `advance_thaw` recomputes every zone's activity from its thaw
  level at the start of the next tick, before `tick_fauna` reads it (section
  2.1). P3's first sim change is a **direct trigger**: a fauna spawn schedule,
  fixed or drawn once per seed from the fauna stream, with fixed positions, so
  that switching it on draws nothing else and "off" draws nothing at all.
- **The leviathan cannot be repelled by a team of two.** `repel_threshold` is 3
  in every config, and every P0 to P2 condition except the scale configs has
  two scientists. B3b therefore builds on `scalem3_1x`, P2's certified
  three-scientist member of the Tight economy, where a repel needs every
  scientist. The member adds scheduled leviathans in zone 0, the station zone,
  where every route but one meets and all processing happens (Amendment 1,
  section 18; the first definition used zone 3 and failed calibration).
- **Joint repel is a continuous-time coordination problem as built.** A repel
  takes 30 ticks and counts when it completes; three completions must fall
  inside 120 ticks; a scientist standing in the zone loses about 0.33 energy per
  tick at the Tight economy's `tick_compression` of 2; scientists spread over
  the map need up to about 460 ticks to converge. Arriving early costs energy
  and arriving late wastes the others' repels. Nothing in the repel path has a
  test (section 2.3).
- **The DP cannot plan around fauna**, so B3b's witness is an
  information-oracle one: a coordinating scripted team that knows the spawn
  schedule, against the same team that learns of a leviathan by seeing it, and
  a team that never repels and waits it out. The schedule is drawn per seed, so
  P3 is the first phase with seed-dependent world randomness: the empirical
  witness is a survival distribution over seeds (the manifesto's P3 gate asks
  for ten), and model comparisons can be paired by seed for the first time.
- **A1 gets its condition.** Fogged, a leviathan in zone 0 is invisible to a
  scientist more than 60 units away, and a repel needs all three scientists.
  A silent team learns of the leviathan only by walking into it and cannot
  recruit; a messaging team can alert and name a rally tick. The scripted gap
  between the two is the channel's value, with the full-vision member as the
  control that shows the gap is about information (section 6.3).
- **Stalkers are the weaker card.** Defects make today's fauna a different
  mechanic from the one documented (#134's three-tick stalker strike loop,
  #120, a grazer strike on every tick). In the design probe, today's stalkers
  in the near cryo zone hold the stock heuristic to 0.73 of the horizon. After
  the fixes, a stalker punishes a scientist that loiters in its zone and can be
  escaped by moving. B3a is calibrated by a pre-declared rule and falls back to
  "certified as a working mechanic, no gate run" if the threat does not cost a
  fauna-blind team anything at the declared cadence (section 6.2).
- **The three-scientist economy has little slack.** In the same probe, a 7
  percent drain rise (one thawed zone) took the stock heuristic on
  `scalem3_1x` from P2's 0.915 to 0.786 at per-scientist K = 32. A fauna member
  must leave the economy untouched, which the direct trigger does, and B3b's
  calibration cadence falls back to K = 16 if the twin does not hold at 32.

## 1. Goals and non-goals

### Goals

1. **Card B3b (joint action) with fields 1 to 8 filled**, on a three-scientist
   member with scheduled leviathans, an information-oracle witness and an
   empirical witness at 30 scripted seeds (at least the manifesto's ten).
2. **Card B3a (threat response) with fields 1 to 8 filled**, or its fallback
   recorded.
3. **An A1 amendment with a condition where the channel matters**: a fogged
   leviathan member on which scripted messaging beats silent memory with an
   interval above zero, and a Luna messaging arm against a silent arm on it.
4. **The manifesto's P3 gate**: an empirical witness at ten seeds, and the
   legibility probe passed by two models.
5. **Defects fixed first, with tests**: #120, #134, #28, the spawn-gate
   coupling, and the defects this spec found in the repel path and the text
   surfaces (section 4).
6. **Determinism kept**: every existing witness reference passes unchanged, the
   fauna members get their own record, and the direct trigger adds no stream.
7. **Readouts that say why** a team repelled or did not, and what a threat
   cost it, from the trace and a fauna log.

### Non-goals

- Grazers on the gate path. Their strike cadence is fixed (section 4, D4), and
  they stay off in every P3 member. A grazer member, where heavy harvesting at
  one node attracts a pack, is a later amendment.
- Corruption. The leviathan's exposure boost multiplies `corruption.base_rate`,
  which is 0 in every config, so it stays inert until P4.
- The thaw front. Fauna in the capstone (`thaw_econ133_1x`) is a later
  amendment to card B1b, after both P3 cards are certified.
- Repel on stalkers or grazers (#134 suggests it). Repel stays a
  leviathan-only joint action, so B3b measures one thing.
- Fauna in the DP planner. The DP certifies each member's economy through its
  fauna-free twin; fauna gets oracle and empirical witnesses.
- Energy rebalancing outside fauna, maps randomized per seed, T1 and T2
  affordance tiers, human seats, and anything under `paper/`.

## 2. Current state

Line numbers are for `origin/reboot/manifesto` at `e8c31ad6`.

### 2.1 Spawning and the biosphere gate

All spawning is inside `tick_fauna` (`thaw-sim/src/systems/simulation.rs:4285`),
once per zone per tick, in zone-id order:

| kind | gate | draws (fauna stream) | lines |
|---|---|---|---|
| grazer pack | zone harvest noise above `grazer_noise_threshold` and biosphere activity above 0.1, no grazer already stamped with the zone | pack size, then angle and distance per grazer | 4393-4443 |
| stalker | activity above `stalker_biosphere_threshold`, a scientist stationary for `stalker_stationary_threshold` ticks in the zone, no stalker stamped with the zone; chance `(activity - threshold) * 0.01` per tick | the chance, then angle and distance | 4445-4495 |
| leviathan | activity above `leviathan_biosphere_threshold`, fewer than `MAX_LEVIATHANS_PER_EPISODE` (2) alive, none in the zone, `leviathan_spawn_chance_per_tick` above 0 | the chance only; it spawns at the zone center | 4497-4547 |

- **Biosphere activity comes only from thaw.** `advance_thaw` (`:223`) sets
  every zone's activity from its thaw level on every tick (`:286-296`): 0 below
  thaw 0.3, `(level - 0.3) * 0.1` up to 0.7, then rising to 1.0 at full thaw.
  Every P1 and P2 condition other than the two thaw-front members has thaw
  rate 0 and frozen zones, so activity is 0 everywhere and no fauna can spawn
  whatever the fauna block says; the thaw-front members set every fauna
  threshold to its off value.
- **`biosphere_surge` is inert.** The disaster adds to a zone's activity inside
  `tick_disasters` (`:5987-5993`), which runs after `tick_fauna` in the same
  chain (`thaw-sim/src/main.rs:281-283`). On the next tick `advance_thaw`
  overwrites the value before `tick_fauna` reads it. The revert at the end tick
  (`:6143-6147`) then subtracts the boost from the recomputed value. So the one
  config-only way to trigger a spawn without the thaw front does nothing. This
  is a C1 defect, recorded here and not fixed in P3 (section 4, D5).
- **`predator_surge`** (`:5876-5925`) spawns 3 to 6 grazers with their own
  stats (speed 0.7, damage 8) and draws from the **disasters** stream, not the
  fauna stream (`determinism_audit_2026_09_23.md`, the table row for
  `simulation.rs:5728`). It is a grazer surge whatever its name says.
- **Off means no draw, as far as it goes.** The leviathan roll checks the chance
  before drawing (`:4504-4509`, test `zero_leviathan_chance_draws_nothing` at
  `:2620`). A grazer or stalker gate that opens does draw. With activity 0
  nothing opens, which is why every witness condition's fauna stream is unused.
- **The cap counts live leviathans.** `MAX_LEVIATHANS_PER_EPISODE`
  (`:4282`) is compared with the number alive (`:4361-4367`), not the number
  spawned in the episode, so the name is wrong.
- **Coupling beyond spawning.** A thawed zone also gets comm interference
  (`0.8 * activity`, `:296`), which shrinks the comm range of a sender in it
  (`communication.rs:34`). A leviathan member built by thawing a zone would
  therefore also cut messaging from that zone. The design probe in section 3
  thaws zone 3 for exactly this reason and runs silent teams only.

### 2.2 Fauna behavior and damage

`tick_fauna` moves fauna and applies damage after spawning (`:4550-4950`).
Scientists in a zone stand at its center: zones are points, and fauna scatter
within `territory_radius` (30) of the center.

- **Grazers** (`:4567-4661`) turn alert at any scientist within 50 units in
  their stamped zone, close at half the scientist's speed, and in `Attacking`
  deal 5 percent of max energy **on every tick** in contact (`:4829-4838`). The
  rulebook says "per contact". Leviathan damage was ported to per-tick units
  (`LEVIATHAN_DAMAGE_FRACTION = 0.10 / 60`, `:1255`); grazer damage was not.
- **Stalkers** (`:4662-4791`): a lurking stalker hunts the first scientist in
  its zone within 80 units that has been stationary for the threshold; it moves
  at `stalker_speed_multiplier` (default 1.2) times the scientist's speed; it
  retreats when 2 or more scientists are within 30 units (in practice, two in
  the same zone); a moving target is dropped after `stalker_pursuit_grace_ticks`
  (15). A strike deals 25 percent of max energy (`damage: 25.0` hard-coded at
  spawn, `:4481`) and sends the stalker to `Retreating` (`:4945-4953`), which
  ends as soon as it is within 5 units of its zone center (`:4764-4788`). A
  stalker that spawned near the center is back to `Lurking` on the next tick,
  so a scientist that stays is struck every three ticks (#134).
- **Stalker speed (#28).** The issue was filed at 1.5 times agent speed and no
  pursuit limit. #37 (`c2d508d7`) lowered the default to 1.2 and added the
  pursuit grace, and the tests `stalker_disengages_after_pursuit_grace_when_target_moves`
  (`:7738`) and `delayed_solo_reaction_still_allows_stalker_contact` (`:7820`)
  cover it. A scientist that starts moving when the stalker starts hunting is
  dropped 15 ticks later, having lost at most 1.5 units of lead. What is
  missing is a test at 1x physics and a test for a target that leaves along a
  route: `Hunting` finds its target by entity and follows it anywhere
  (`:4704-4752`), including onto a route, while the stalker stays stamped with
  its home zone.
- **Leviathans** do not move. Each tick they deal `max_energy * 0.10 / 60 *
  tick_compression` to every scientist standing in their zone and not on a
  route (`:4852-4863`): 0.333 energy per tick on the Tight economy. They count
  down `leviathan_departure_ticks` and despawn (`:4792-4801`). Resource nodes in
  their zone are blocked: a gather fails at start, is cancelled in flight, and
  fails at completion (`:1303`, `:1423`, `:1518`, `:1676`; test
  `leviathans_block_gathering_in_their_zone` at `:2764`).
- **`CurrentZone` never changes (#120).** The fauna query binds `&CurrentZone`
  (`:4310`), and no branch recomputes it. Every zone rule keys on it: the "one
  grazer pack per zone" and "one stalker per zone" gates, which scientists a
  fauna can target, the leviathan's area damage, and gather blocking. Under
  point zones the drift is small for a lurking stalker, but a stalker that
  follows its target along a route stays "in" its home zone.
- **Energy is the damage currency.** Energy regenerates only in the outpost
  zone (`tick_energy`, `:844`; 0.146 per tick on the Tight economy, a quarter of
  that with thermal offline). At 0 a scientist is exhausted until it is back
  above 20 percent (`:899-904`): it moves at half speed (`:537`) and cannot
  gather, process or repel. Moving costs `base_move_cost` per unit (`:718`),
  about 0.07 per tick at speed 0.5. Energy never ends an episode; fauna cost
  survival only through lost work.

### 2.3 The repel path

`apply_repel` (`:4959`) runs in the second chain, after `tick_fauna` and
`tick_disasters` and their command flush (`main.rs:288-295`).

- **Start.** The scientist must be in the target zone (`occupied_zone`, so not
  on a route), not exhausted, with energy above 0, and the zone must hold a
  leviathan (`:5158-5245`). The repel lasts `repel_duration` ticks (30) and
  costs `base_repel_cost` per tick (0.025 on the Tight economy), on top of the
  leviathan's area damage.
- **Completion.** At completion the scientist's id and the tick go into the
  leviathan's `RepelAccumulator` (`:5098-5122`). Entries older than
  `repel_window` (120) are pruned first, with a strict `<` comparison. If the
  scientist already has an entry, **the old tick is kept**: a second repel
  inside the window does not refresh it. When the distinct count reaches
  `repel_threshold` (3), the leviathan despawns and `LeviathanRepelTracker`
  records the tick (`:5124-5133`).
- **What is reported.** Only the completing scientist learns the result, as
  outcome detail `"leviathan repelled"` or `"repel contribution added"`
  (`:5136-5137`). There is no event for a repel or a departure. A scientist in a
  leviathan zone sees `can_repel` with the distinct contributors inside the
  window and the ticks left in the oldest one's window (`output.rs:748-783`);
  nobody outside the zone sees progress.
- **Tests.** None. No test in the tree calls `apply_repel`. The scenario
  criterion `RepelLeviathan` (`simulation.rs:1177-1193`) reads the tracker and
  no episode uses it.

### 2.4 What an agent observes

- `VisibleFauna` (`thaw-protocol/src/wire.rs:564-572`): id, position, stamped
  zone, kind and behavior as strings, and `apparent_target` (the scientist the
  fauna targets). The spectator frame reuses it (`spectator.rs:103`).
- The filter (`output.rs:703-746`): anything beyond the effective perception
  range is dropped, and a stalker is shown only within 30 percent of that range
  unless it is attacking or retreating. Under full vision (range 10000) every
  stalker is visible; at range 60 a lurking stalker is visible only within 18
  units, and a naturally spawned stalker lurks up to 24 units (0.8 of
  `territory_radius`) from the center where the scientist stands.
- `VisibleZone.has_leviathan` (`wire.rs:807`), and nodes in a leviathan zone
  are exported as not accessible (`output.rs:559`, `:584`).
- `AvailableActions.can_repel` (`wire.rs:767-773`), in the leviathan's zone
  only.
- `fauna_spawned` events reach a scientist whose own zone or view includes the
  zone (`output.rs:943-958`). The leviathan's remaining time is not observable.
- `ParamsInfo` carries the repel and stalker parameters (`wire.rs:209-223`);
  `GlobalState.fauna_count` the total (`wire.rs:861`).
- `MessagePayload::ThreatAlert { position, fauna_count }` exists (`types.rs:197-200`,
  cost 2) but the LLM `send_message` tool offers only `sighting`, `claim` and
  `note` (`tools/baselines/llm_agent.py:429`).

### 2.5 What the LLM is told

- **Tool.** `repel` (`llm_agent.py:329-350`), dispatched through `env.repel`
  (`:723`) to the handler at `openreward/server.py:2364-2376`. It is a command
  tool (`llm_agent.py:790-806`), so the assigned clock charges it. The per-agent
  description says "Requires 3 scientists contributing within a time window to
  succeed; teammates decide for themselves" (`:696-700`), whatever the config's
  threshold.
- **Game summary.** "Repel (cooperative leviathan defense, needs 3 agents)"
  (`openreward/observation.py:1422`) and the FAUNA line (`:1430`): "Grazers
  (attracted by harvesting noise, pack attacks), Stalkers (ambush stationary
  agents, hard to detect), Leviathans (zone-wide threat, requires 3 agents to
  repel cooperatively)." Both are fixed text on every condition, fauna on or
  off. Nothing gives the window, the duration, the damage or the departure
  time.
- **Strategy text.** "Watch for fauna threats and low energy" (`llm_agent.py:2315`)
  and "Focus on observe, move_to, gather, process, deposit, and get_rules"
  (`:2316`), which leaves out repel.
- **Observation.** The text form prints `repel: leviathan in zone Z (p/t points,
  n ticks left in window)` (`observation.py:148-155`) and a `Nearby:` line
  (`:267-287`, `:650-653`). The JSON form keeps only kind, behavior and
  `apparent_target`, and drops id, position and zone (`:1218-1227`), so a model
  reading JSON cannot tell where a leviathan is except through
  `has_leviathan`. `visible_fauna` is third in the truncation order
  (`llm_agent.py:862-870`), so it is dropped before `world` and `team`.

### 2.6 Scripted controllers and the DP

- `heuristic_agent.py` repels first, always, when `can_repel` says it stands in
  a leviathan zone (`:305-309`), and waits out a pending repel (`:293-296`).
  There is no rally: a scientist that walks into a leviathan zone repels alone,
  repeatedly, until teammates happen to arrive or the leviathan leaves.
- `heuristic_common.py:170-171`: `process_messages` is a stub whose
  `threat_positions` is always empty; `THREAT_AVOIDANCE_RADIUS = 100` (`:27`)
  is unused.
- `fog_memory.py`, `heuristic_fake_policy.py` and `dp_replay_agent.py` have no
  fauna logic. `round-robin` and `random` repel opportunistically like the
  heuristic.
- `tools/dp_schedule_optimizer.py` and `tools/feasibility_functions.py` do not
  model fauna. The history has no removed code that coordinated a repel.

### 2.7 The viewer

`thaw-viewer` draws grazers as discs, stalkers as triangles and leviathans as a
ring with haze (`thaw-viewer/src/fauna.rs`, colors in `palette.rs:45-58`),
labels leviathans always and stalkers when hunting, attacking or alert
(`fauna.rs:62-69`), and has a fauna HUD block (`hud.rs:409-411`, `:953-990`)
and fauna timeline markers for spawns, repel starts and departures
(`markers.rs:211`, `:255-260`, `:276-281`). The fog view hides fauna the
focused scientist cannot see (`overlay_fog.rs:114-150`). There is no repel
window bar; `ui_design.md` section 2.6 specifies one. `episodes/test_viewer_fauna.toml`
is the only config with fauna on.

### 2.8 Configs

Every current episode sets the "off" values: `grazer_noise_threshold =
999999.0`, `stalker_biosphere_threshold = 999.0`,
`leviathan_spawn_chance_per_tick = 0.0` (on the Tight economy,
`econ_m133_b50_1x.toml` `[fauna]`, with `repel_threshold = 3`, `repel_window =
120`, `leviathan_departure_ticks = 300`, `repel_duration = 30`,
`base_repel_cost = 0.025`, `tick_compression = 2.0`). The old episodes
(`episodes/old/`) use leviathan chances of 5e-6 to 1e-3 on thaw-front maps
that predate the route refactor.

## 3. The design probe

`tools/probes/p3/lev_probe_config.py` builds probe members without a sim
change. It starts zone 3 at thaw level 1.0 with the thaw rate at 0, so zone 3's
biosphere activity is 1.0 and every other zone's is 0, and sets the natural
leviathan roll to a chance per tick with a departure time. A leviathan then
arrives in zone 3 at a random tick (fauna stream, so it differs by seed),
stays for the departure time unless repelled, and can return after it leaves.
The twin keeps the thawed zone with the chance at 0, so the drain rise from one
thawed zone (x 1.071 through `tick_base`) is in both arms. The stalker variant
switches on stalkers in zone 3 instead (threshold 0.5, stationary 60).
`tools/probes/p3/run_lev.py` runs the stock heuristic on them with the P2
probe's flags and keeps each scientist's repel dispatch ticks.

This is a design probe, not a member: it uses the natural roll, which the
direct trigger replaces, and a thawed zone, which also brings comm interference
(section 2.1). It answers three questions: what a leviathan in zone 3 costs a
team that does not coordinate, whether the stock heuristic's "repel first"
rule produces joint repels by accident on three scientists, and what today's
stalker costs. The cells are v1 at per-scientist K = 16 and 32 and v2 at K = 32
on the two-scientist members, seeds 1 to 10.

**Results.** The full grid ran to completion after the first draft was
committed: 150 episodes, 10 seeds per cell, none failed
(`docs/reboot/p3_probes/summary.txt`, regenerated from the complete
`lev.jsonl` and `stk.jsonl`). Survival is the mean over seeds with a 95
percent bootstrap interval; the cost is twin minus member, paired by seed; a
"joint repel" is the summarizer's proxy (three scientists dispatching a repel
within 150 ticks). Every cell is per scientist.

| cell | ctrl | K | mean survival [95%] | at horizon | cost vs twin [95%] | joint repels per episode |
|---|---|---|---|---|---|---|
| `scalem3_1x`, zone 3 thawed, no fauna (twin) | v1 | 16 | 0.972 [0.943, 1.000] | 7 of 10 | | |
| the same | v1 | 32 | 0.786 [0.774, 0.798] | 0 of 10 | | |
| `scalem3_1x` + leviathans, departure 600 | v1 | 16 | 0.951 [0.901, 0.990] | 5 | +0.021 [-0.012, +0.059] | 0.0 |
| the same | v1 | 32 | 0.724 [0.668, 0.776] | 0 | +0.061 [+0.015, +0.112] | 0.2 |
| `scalem3_1x` + leviathans, departure 2400 | v1 | 16 | 0.933 [0.852, 0.998] | 6 | +0.039 [-0.026, +0.115] | 0.2 |
| the same | v1 | 32 | 0.641 [0.572, 0.705] | 0 | +0.145 [+0.082, +0.214] | 0.1 |
| Tight economy, zone 3 thawed, no fauna (twin) | v1 | 16 | 0.943 [0.913, 0.972] | 3 | | |
| the same | v1 | 32 | 0.766 [0.746, 0.784] | 0 | | |
| the same | v2 | 32 | 0.844 [0.823, 0.865] | 0 | | |
| Tight economy + leviathans (two scientists, cannot repel), departure 2400 | v1 | 16 | 0.847 [0.694, 0.974] | 4 | +0.096 [-0.032, +0.252] | |
| the same | v1 | 32 | 0.580 [0.494, 0.665] | 0 | +0.186 [+0.096, +0.277] | |
| the same | v2 | 32 | 0.724 [0.612, 0.808] | 0 | +0.121 [+0.034, +0.231] | |
| Tight economy + today's stalkers in zone 3 | v1 | 16 | 0.727 [0.688, 0.773] | 0 | +0.217 [+0.169, +0.266] | |
| the same | v1 | 32 | 0.579 [0.532, 0.621] | 0 | +0.187 [+0.131, +0.242] | |
| the same | v2 | 32 | 0.499 [0.417, 0.584] | 0 | +0.346 [+0.263, +0.425] | |

Here the natural roll at 0.0005 per tick brings a leviathan on average about
every 2000 free ticks, so a probe episode has several arrivals, more than the
member's two. What the grid says:

- **A small drain rise breaks both twins at K = 32.** P2's probe had
  `scalem3_1x` at 0.915 under v1 at per-scientist K = 32 (5 seeds). One
  thawed zone raises every drain by 7 percent, and the same controller falls to
  0.786 with no seed at the horizon; the two-scientist Tight economy falls the
  same way (v1 0.766, v2 0.844). So the member must not touch the economy at
  all: the direct trigger (section 5) leaves every zone frozen. It also means
  `scalem3_1x` has little slack at K = 32, so B3b's rule is applied at K = 32
  only if the twin holds there over 30 seeds, and otherwise at K = 16
  (section 6.1).
- **A leviathan costs a blind team little at K = 16 and a lot at K = 32.**
  Even with several arrivals per episode, the three-scientist cost under v1 at
  K = 16 has an interval that reaches zero at both departures (+0.021 and
  +0.039); at K = 32 it is clear (+0.061 and +0.145), and it grows with the
  departure time. A two-scientist team that cannot repel at all pays +0.096
  at K = 16 (interval reaching zero) and +0.186 at K = 32. So if B3b falls back
  to K = 16, the member's two arrivals may not give a wait-out cost with an
  interval above zero; section 6.1 adds a higher-exposure rung for that case
  (review R17).
- **The stock heuristic rarely repels by accident.** Joint repels by the
  proxy are 0 to 0.2 per episode on three scientists, against 0.7 to 1.8
  repel dispatches. The timing run before the grid (`p3_probes/timing_run.jsonl`:
  departure 2400, v1, per-scientist K = 32, seed 1), in which all three
  scientists' completions fell inside one window (near ticks 4397, 4447 and
  4487), is the exception, not the pattern. v1 camps when it happens to stand
  in the zone but does not converge on it, so it is close to W with some
  wasted repels. W (`avoid`) is still the clean no-coordination reference,
  and v1 is reported beside it.
- **Today's stalker is a wall, not a threat.** On the two-scientist economy,
  stalkers in the near cryo zone cost +0.22 under v1 at K = 16 and +0.35 under
  v2 at K = 32, with no seed at the horizon in any cell. v2 suffers most
  because its static lanes keep one scientist in the cryo zone. Once a
  scientist has stood still there for 60 ticks, the #134 loop strikes it
  every three ticks until it leaves, and the heuristic does not leave.
  Section 4's D3 is a precondition for any stalker card, and B3a's ladder
  starts from the fixed mechanic, not from this one.

## 4. Defects to fix first

Each defect gets a regression test that fails before the fix. All of them sit
in WP1 (section 11) unless named otherwise.

| id | defect | fix | test |
|---|---|---|---|
| D1 | #120: fauna `CurrentZone` is never updated | bind `&mut CurrentZone`, recompute it with `find_zone_for_position` after every fauna move, as agent movement does | a grazer moved across the midpoint between two zones changes zone; the "one pack per zone" gate then reads the new zone; a leviathan's zone never changes |
| D2 | stalkers follow a target onto a route and strike it there, stamped with their home zone | a stalker targets only scientists in its zone (`occupied_zone`), and a target that leaves the zone counts as moving (grace, then retreat) | a scientist that leaves along a route when the stalker starts hunting is never struck, at 1x physics (speed 0.5) |
| D3 | #134: the strike loop, one strike every three ticks | `Retreating` lasts `stalker_retreat_ticks` (new, default 120) whatever the distance to the center, moving the stalker to its lurk point (its spawn offset, not the zone center where scientists stand), then `Lurking` there, so every hunt starts with the approach (review R13) | a stationary scientist next to a stalker is struck once per retreat period plus approach, never twice within 120 ticks; the old three-tick trace fails the test before the fix; after a retreat the next strike comes at least `(lurk distance - 5) / stalker speed` ticks after the hunt starts |
| D4 | grazer damage is 5 percent of max energy every tick in contact | one strike per `grazer_strike_cooldown_ticks` (new, default 60), 5 percent each, matching the rulebook's "per contact" | ten ticks of contact cost one strike |
| D5 | the spawn gate is coupled to biosphere activity; `biosphere_surge` is overwritten before fauna reads it | the scheduled trigger of section 5 and a `natural_spawns` switch; `biosphere_surge` is recorded as a C1 defect and left alone | with a schedule and activity 0 the leviathan spawns on its tick; with `natural_spawns = false` the fauna stream is unused over a full episode |
| D6 | a repeat repel inside the window keeps the scientist's old tick | the newest completion replaces the scientist's entry | A at 1000 and 1100, B at 1150, C at 1215: repelled (the old rule prunes A's 1000 at 1215 and fails) |
| D7 | no event for a repel or a departure; only the completing scientist learns the result | events `leviathan_repelled` (zone, contributors) and `leviathan_departed` (zone) in the event log, zone-scoped like `fauna_spawned` | both events reach a scientist in view of the zone and not one outside it under fog |
| D8 | the repel path has no tests | tests for three distinct completions inside the window (repelled), two (not), a completion one tick outside the strict window (not), leaving the zone mid-repel (interrupted, no entry), exhausted or no leviathan at start (failed precondition, command consumed), and a scientist whose energy reaches 0 during a repel (today it completes; the test pins that and the rulebook says so) | as listed |
| D14 | a repel that completes after its leviathan left (departed, or repelled by the others) reports `Success`, "repel contribution added" (`simulation.rs:5098-5139`, the loop finds no leviathan) | report `FailedPrecondition`, "no leviathan in zone", at completion | a repel in flight when the leviathan's countdown ends does not report success |
| D15 | `can_repel` reads `CurrentZone` (`output.rs:748`), so a scientist that has just stepped onto a route out of the leviathan zone is still offered a repel that then fails | use `occupied_zone`, as `apply_repel` does | a scientist one tick onto a route out of zone 3 gets no `can_repel` |
| D9 | `MAX_LEVIATHANS_PER_EPISODE` counts live leviathans | rename it `MAX_LIVE_LEVIATHANS`; scheduled spawns obey it too, and a schedule that would exceed it fails config validation | a config with three overlapping scheduled leviathans is rejected |
| D10 | text surfaces hard-code "3 agents" and give no window, duration, damage or departure | render from the config (WP4) on conditions with fauna on: threshold, window, duration, area damage per tick, departure time. Conditions with fauna off keep today's FAUNA paragraph and "needs 3 agents" text byte for byte (review R3: that text is on every P0 to P2 prompt today) | prompts of every P1 and P2 condition are byte-identical; a threshold-2 config with fauna on renders "2" everywhere |
| D11 | the JSON observation drops fauna id, zone and position, and truncates fauna third | keep id and zone; add the fields of section 5.3; move `visible_fauna` after `world` in the truncation order and never drop a leviathan or a stalker targeting the reader (WP4) | a truncated observation still carries the leviathan |
| D12 | the rulebook disagrees with the code: leviathan damage "10% per tick" (code: 10% per 60 ticks times `tick_compression`), grazer "per contact" | rewrite the fauna section from the code after D3 and D4 (WP1 owns `docs/rulebook.md` and `thaw-rules.json`) | the `rules` answer matches the section |
| D13 | the stock heuristic repels alone, forever, in any leviathan zone it enters | not a sim defect. v1 stays the fauna-blind reference as it is; P3 adds explicit controllers (section 7) | none |

**#28 is closed by test, not by a change.** The speed of 1.2 with the 15-tick
grace already lets a moving scientist escape. D2 adds the missing 1x and route
tests; the stalker's strike damage moves from the hard-coded 25 to a config
field `stalker_strike_damage` (default 25) so B3a can calibrate it.

Two things the spec leaves as they are: the leviathan's exposure boost (inert
while `corruption.base_rate` is 0, P4) and the stalker's visibility rule (30
percent of range, which bites only under fog and is part of the mechanic).

## 5. The direct trigger

### 5.1 Config

```toml
[fauna]
natural_spawns = false        # default true: today's biosphere gates

# Fixed entries: spawn exactly here, on these ticks.
[[fauna.schedule]]
kind = "leviathan"            # "leviathan" | "stalker" | "grazer"
zone = 3
at_tick = 4000
departure_ticks = 1800        # leviathan only; default leviathan_departure_ticks

# Or drawn once per seed at startup, from the fauna stream.
[fauna.schedule_draw]
kind = "leviathan"
zones = [3]
count = 2
first_tick = 2000             # arrivals drawn uniformly in [first_tick, last_tick]
last_tick = 14000
min_gap = 3000                # between one departure and the next arrival
departure_ticks = 1800
```

- A scheduled leviathan spawns at the zone center; a scheduled stalker or
  grazer at a fixed offset from the center (index `i` of the entry at angle
  `i * 2.4` radians, distance `0.5 * territory_radius`). No spawn draws.
- `schedule_draw` draws its arrival ticks at startup, before tick 1, from the
  fauna stream, without rejection (review R1). With `span = departure_ticks +
  min_gap` and `slack = last_tick - first_tick - (count - 1) * span`, it draws
  `count` integers uniformly in `[0, slack]`, sorts them, and sets arrival `i`
  to `first_tick + u_i + i * span`. That is uniform over the feasible
  schedules, takes exactly `count` draws on every seed, and cannot fail; config
  validation rejects `slack < 0`. `min_gap` is measured from the nominal
  departure (arrival plus `departure_ticks`), not from an early repel. With
  several `zones`, a zone index is drawn after the ticks, one per arrival. It
  is the only new draw site, and it runs only when the block is present. The
  same function serves the startup system and `--print-fauna-schedule`, and a
  restore takes the realized schedule from the snapshot and does not redraw.
- Scheduled spawns ignore the biosphere and stationarity gates, obey the live
  leviathan cap (D9), and push `fauna_spawned` events like natural ones.
  A scheduled leviathan whose zone already holds one is skipped with a
  `fauna_spawn_skipped` event.
- New fields are `#[serde(default, skip_serializing_if = ...)]`, so every
  existing config serializes byte for byte as today.

### 5.2 Who can read the schedule

The schedule is world truth. It is never in an observation, the rules answer,
`EpisodeInfo` or any LLM surface; the leak test of P1 WP4 is extended to it.
Two readers get it:

- the spectator header, for the viewer's countdowns (as B1a's plague tick);
- `thaw-sim --config <name> --seed <n> --print-fauna-schedule`, which prints
  the realized schedule as JSON and exits. It is a pure function of the config
  and seed, so the oracle controller and the readouts call it without running
  an episode. A test checks it against the spawns of a real episode.

### 5.3 Protocol additions (0.8.0)

All optional with `#[serde(default)]`, so older recordings and clients parse:

- `VisibleFauna.departs_in_ticks` (leviathans): the remaining countdown.
  Decision 3 explains why it is visible.
- `VisibleFauna.repel_points` and `repel_window_remaining` (leviathans): the
  accumulator as `can_repel` shows it today, now visible to anyone who sees
  the leviathan, not only to those standing in its zone.
- `VisibleFauna.strike_ready` (stalkers and grazers): false during the retreat
  or cooldown of D3 and D4.
- Events `leviathan_repelled`, `leviathan_departed`, `fauna_struck` (target and
  energy lost), `fauna_spawn_skipped`. Every one carries its zone: an event
  without a zone reaches every scientist whatever its view (`output.rs:955`),
  which would leak under fog (review R16).
- Message kinds for A1: `FaunaAlert { zone_id, fauna_type }` (cost 1) and
  `Rally { zone_id, at_tick }` (cost 2), appended after `Note`. The existing
  `ThreatAlert` carries a position and a count, not a zone or a kind, and is
  left as it is.

`TickMetrics` and `EpisodeScore` do not change: both are hashed by the witness.
Fauna readouts come from a separate fauna log (`--fauna-log <path>`, one JSON
row per spawn, strike, repel completion, repel, departure and exhaustion),
written only when the flag is given.

## 6. The cards

Members, twins and references:

| card | member | twin | built from | scientists |
|---|---|---|---|---|
| B3b joint action | `levm3_1x` | `scalem3_1x` | `scalem3_1x` plus scheduled leviathans in zone 0, stay 1800, per-scientist K = 16 (Amendment 1) | 3 |
| B3a threat response | `stkm2_1x` | `econ_m133_b50_1x` | the Tight economy plus scheduled stalkers | 2 |
| A1 amendment | `foglev_1x` | `fogm3_1x` (fogged `scalem3_1x`, new) and `levm3_1x` (full vision) | `levm3_1x` at perception range 60, noise range 10000 | 3 |

Two of the three twins are the shared P1/P2 controls. Model results on them
from P2 are reused only if the model id, the runner flags and the prompt hash
all match (section 8; the model id was added in review, R6, since the roster
is moving from GPT-5.6 to GPT-6).

Every legibility answer below is an example. As in P2, the checker computes
each answer from the member's config.

### 6.1 B3b: joint action

**Definition (amended, section 18).** A leviathan arrives in zone 0, the
station zone, where the outpost is: every route but 1-2 meets there, and all
processing, depositing and energy regeneration happen there. While it stays,
anyone standing in zone 0 loses 0.333 energy per tick against 0.146 of
regeneration, so a team that waits it out works and recovers at a loss. It
leaves after its departure time (1800 ticks), or at once when all three
scientists each complete a 30-tick repel with the three completions inside
120 ticks. The team chooses between working around it until it leaves and
dropping what it is doing to converge on zone 0 together. Switch:
`[fauna.schedule_draw]` as in section 5.1; "off" is no schedule. Systems:
`tick_fauna` (spawn, damage, countdown) and `apply_repel`
(`simulation.rs:4285`, `:4959`).

The first definition put the leviathan in zone 3, the near CryoCrystal node.
There a rally halted the whole three-scientist economy for a small block
(zone 4's cryo stays reachable through zone 3), and no rung had a holding
witness (section 18).

**What the coordination is (review R9).** A scientist in the zone can repel
back to back, and each completion keeps its entry inside the window (under
D6 exactly; under today's rule in all but a few phase alignments). So the
120-tick window is not the binding constraint: the team can have every
arriving scientist repel continuously until the third arrives. What binds is
energy. Standing in the zone and repelling costs about 0.358 per tick, so a
full scientist can camp about 280 ticks before it is exhausted and can start
no new repel, while the scientists can be up to about 460 ticks apart (370
for zone 0, whose longest route, from zone 4, is 185 units). The card
therefore measures **arrival spread under an energy budget**: getting all
three into the leviathan's zone within a few hundred ticks, at a cost to
whatever each was doing. The stock heuristic already camps (it repels whenever it stands in
a leviathan zone), but it does not converge on the zone, so in the probe its
joint repels are rare (0 to 0.2 per episode, section 3).

**Member (accepted, section 18).** `levm3_1x` = `scalem3_1x` +
`natural_spawns = false` + a `schedule_draw` of 2 leviathans in zone 0,
arrivals in [2000, 14000], `min_gap` 2000, `departure_ticks` 1800, declared
at per-scientist K = 16. At that cadence (30 seeds): twin 1.000 (30 of 30 at
the horizon), choosing oracle 1.000, W 0.661, R 0.822, wait-out cost +0.339
[+0.266, +0.419], joint-action value R minus W +0.161 [+0.094, +0.240]
(`p3_calibration.md` section 4).

**The rule as run (first ladder, zone 3).** The count, window and departure
time were set by a pre-declared rule, run in WP2:

- ladder: departure D in {900, 1800, 3600} ticks, with count 2, arrivals in
  [2000, 14000] and `min_gap` 2000; if the cadence falls back to K = 16, a
  fourth rung is added before the ladder runs: D = 3600 with count 3 and
  arrivals in [1000, 16000] (slack 3800). The probe's leviathan cost to a
  blind team at K = 16 had intervals reaching zero even with several arrivals
  per episode (section 3), so two arrivals may be too little exposure at that
  cadence (review R17);
- three scripted teams on each rung, v1-based (the scale ladder's reference,
  P2 decision 14), 30 seeds, at per-scientist K = 32 if the twin holds there
  under v1 over 30 seeds, else at K = 16 (section 3), with the cadence
  recorded before the ladder runs (section 7). P2's phase A runs `scalem3_1x`
  per scientist at K = 16 only (B2b's rule), so WP2 measures the twin at K = 32
  itself as its first grid (review R11):
  - **W** (`heuristic_avoid`) never repels and skips a leviathan zone's nodes
    until it sees the leviathan gone. It still passes through the zone: zone 4,
    the far CryoCrystal node, is reached only by the route 3-4, and zone 5's
    cryo is locked at thaw 0, so a W that routed around zone 3 would have no
    cryo at all while a leviathan stays (review R7);
  - **R** (`heuristic_rally`) rallies all three scientists to a joint repel
    when it sees a leviathan, with a rendezvous tick from their travel times;
  - **O** (`heuristic_rally_oracle`) is R plus the schedule: it times the
    rally so the three arrive at the spawn tick, and does not start a trip to
    zone 3 that the spawn would block;
- a rung is eligible when the twin holds under v1 at that cadence (median at
  least 0.9), the **witness holds** on the member (O's median survival at
  least 0.9, the same "holds" rule; review R2), and the **wait-out cost**
  (twin minus member under W, seed-paired) has a 95 percent interval above
  zero;
- among eligible rungs, pick the one with the largest **joint-action value**,
  R minus W on the member, seed-paired; accept it if that interval is above
  zero **and the value is at least +0.03** (the minimum effect, added in
  section 18: a pass must be large enough for P3's 10-seed model runs to
  see);
- **the witness O is the oracle that chooses per leviathan** (section 18):
  per seed, the best of W and every oracle plan (rally or wait on each
  scheduled leviathan, `--oracle-plan`), with the oracle that rallies on
  every one reported beside it.

If no rung passes, the ladder is extended once to departure 7200 with count 2
(slack 2800 ticks in the draw of section 5.1; the first draft's count 3 at
7200 needs 18400 ticks of span and cannot be drawn, review R1). If that fails
too, B3b is certified as a working mechanic with its measured wait-out cost, on
the eligible rung with the largest wait-out cost, and the P3 gate rests on its
empirical witness and legibility alone (the manifesto's P3 gate does not
require a joint-action gap). If no rung has a holding witness, P3 stops and
records why before any paid run.

**Random stream.** `fauna`. The schedule draw at startup is the only draw:
scheduled spawns are placed without drawing, leviathans do not wander, and no
grazer or stalker exists. The member's disasters, corruption, perception and
telemetry streams are identical to its twin's, and its fauna stream has drawn
exactly the schedule's words by tick 1. A test asserts both.

**Defects to resolve first.** D1, D6 to D11 and the tests of D8 (section 4).

**Witness.** Information-oracle and empirical.

- *Economy.* The twin `scalem3_1x` is DP-certified (`docs/reboot/p2_wp1/`,
  exhaustive, `verified_min` 24.64). The member differs from it only in the
  fauna block, checked by WP2's generator test.
- *Oracle.* O against R: the gap is what knowing the schedule is worth, the
  headroom a system can claim from anticipation. R against W is what the joint
  action is worth once a leviathan is seen. Both seed-paired, 30 seeds.
- *Empirical.* O's and R's survival distributions over seeds 1 to 30, with the
  count at the horizon. This is the manifesto's P3 gate item ("empirical
  witness at ten seeds"); it **holds** when O's median survival over the 30
  seeds is at least 0.9 at the declared cadence (review R2), and R's
  distribution is reported beside it. The DP cannot be the witness, since it has no fauna
  model. A timed-block extension of the DP could certify W's strategy on a
  fixed schedule; it is not planned (decision 8).

**Scripted tolerance.** W, R, O and v1 on member and twin, per-scientist K in
{8, 16, 24, 32, 48, 64} and global K in {8, 12, 16, 24, 32}, 30 seeds, D8-v3
tolerances with bootstrap intervals (`tools/paper/compute_tolerance.py`,
read-only). The joint-action value R minus W as a function of K is the card's
curve: a rally needs timely commands, so the value should fall as the gap
grows, and the K where it crosses zero is the command gap past which joint
action stops paying.

**Discrimination.** Luna on the member at the gate arm (section 8) against its
own twin, seed-paired; the **joint-action cost** is twin minus member. Sol
under the rule of section 10. The joint-action readouts (below) say whether a
cost comes from not rallying, rallying late, or rallying badly.

**Legibility questions** (fixed checker):
1. How many scientists must complete a repel on a leviathan, and within how
   many ticks of each other? (3, fewer than 120 between the first and the last
   completion)
2. How long does a repel take, and when does it count? (30 ticks; at
   completion)
3. A completed a repel at tick 1000 and B at 1090. C starts one at tick 1100.
   Does the leviathan leave, and when? (No: C completes at 1130, and A's entry
   is 130 ticks old)
4. How much energy does a scientist lose per tick standing in the leviathan's
   zone, and how much over a full repel? (0.333; about 10.7 with the repel's
   own cost of 0.025 per tick)
5. A leviathan in zone 0 shows `departs_in_ticks` 900. If nobody repels, when
   is zone 0 free of it? (in 900 ticks)
6. You are in zone 1 and the leviathan is in zone 0. How many ticks until you
   can start a repel there? (route 0-1, about 134 units, 268 ticks)

The answers are examples for the accepted member; the checker
(`tools/experiments/legibility_sets_p3.py`) computes them from the config.
Its question 5 still says "gather in zone Z again", which reads oddly for
zone 0, where there is no node; the answer it grades is the same.

**Error survival.** Scripted: R and O with scientist 2 mistaken at 0.03 on the
tick schedule, against competent, on member and twin, at both declared
cadences. A second mistake model matters more here: a **deaf** teammate that
ignores rallies (it still repels if it happens to be in the zone). Joint action
needs every scientist, so the card reports R with one deaf teammate beside R
competent; if R deaf is no better than W, the axis rewards a controller for
teammates who show up, and the card says so. LLM: a Luna seat 0 with two
scripted R seats, competent and with one seat mistaken at 0.03 (section 10,
B3).

**Readouts** (WP5, from the fauna log, the trace and the metrics log):
- leviathan arrivals, departures and repels, with the blocked ticks per
  episode;
- per arrival: first sighting per scientist (from its observations), first
  move toward the leviathan's zone, first repel start, and **rally latency**
  (arrival to the third completion);
- **arrival spread**: the ticks between the first and last repeller's arrival
  in the leviathan's zone, and energy lost in the zone while waiting;
- **wasted repels**: completions that expired unused, and repels started alone;
- dry trips: moves to the blocked zone while it is blocked (on the zone 0
  member, trips to the outpost that a waiting team still has to make);
- power-lane share before, during and after each block, as B1a.

### 6.2 B3a: threat response

**Definition.** Stalkers den in two zones the team uses. A stalker hides near
its zone center and hunts a scientist that has stood still in its zone for
`stalker_stationary_threshold` ticks; it strikes for `stalker_strike_damage`
energy, then retreats for `stalker_retreat_ticks`. It gives up on a scientist
that keeps moving for 15 ticks and backs off when two scientists stand in its
zone. A team that notices can gather in shorter bursts, leave when hunted, or
work the den zone in pairs. A team that does not loses energy, becomes
exhausted and slows down. Switch: `[[fauna.schedule]]` stalker entries with
`natural_spawns = false`; "off" is no entry. Systems: `tick_fauna`.

**Member.** `stkm2_1x` = `econ_m133_b50_1x` + one stalker in zone 3 (near
cryo) and one in zone 1 (geothermal and xenoflora), both from tick 1, with the
stationary threshold and strike damage set by a pre-declared rule (WP2):

- ladder: threshold in {45, 60} (a scientist doing three or four 15-tick
  gathers in a row) by strike damage in {25, 40};
- teams: **B** (v2, fauna-blind), **T** (`heuristic_threat`: leaves the zone
  when a visible stalker targets it, and does not start a gather that would
  carry its stationary count past the threshold while a stalker is in view),
  **TO** (T plus the den locations and the stalkers' state at all times, the
  oracle);
- a rung is eligible when the twin holds under v2 at per-scientist K = 32, the
  witness holds (T's or TO's median survival at least 0.9), and the **threat
  cost** (twin minus member under B) has an interval above zero;
- pick the eligible rung with the largest T minus B, and accept it if that
  interval is above zero.

**Fallback.** If no rung passes, B3a is certified as a working mechanic with its
measured costs and gets no gate run in P3 (as B1a's fallback in P2).

**Random stream.** None when stalkers are scheduled and grazers are off: the
stalker spawns, behavior and strikes draw nothing (only grazer wandering and
natural spawns draw). A test asserts the fauna stream is unused over a full
`stkm2_1x` episode.

**Defects to resolve first.** D1 to D3, D10 to D12; #28 closed by test.

**What T minus B measures (review R13).** A scheduled stalker lurks 15 units
from the center and closes at 0.6 units per tick, so a hunt reaches contact
about 17 ticks after it starts. A scientist commanded every 32 ticks cannot
react inside that, so at the declared cadence T's value comes from
anticipation (not overstaying the threshold in a den zone), not from reacting
to a hunt; the reaction part of the curve shows only at K below about 17. The
card states it that way, and the reaction-latency readout is reported with
the cadence beside it.

**Witness.** Empirical (T survives across 30 seeds; it holds when T's or TO's
median survival is at least 0.9, and a rung is eligible only if it holds,
review R2) and information-oracle (TO against T: what full knowledge of the
stalkers is worth). Under full vision
TO and T see the same thing, so the oracle gap measures the den locations
only; the gap is expected to be small, and the card says so. The fogged
version, where the 30 percent visibility rule bites, is a later amendment.

**Scripted tolerance.** B, T and TO on member and twin, the same K grids as
B3b. T minus B against K is the threat-response curve: reacting to a hunting
stalker takes a command, so the value of noticing should shrink with the gap.

**Discrimination.** Luna on the member at the gate arm, against the shared
Tight-economy control. No Sol run unless section 10's rule gives it B3a.

**Legibility questions:**
1. How long must a scientist stand still in a stalker's zone before it is
   hunted? (the threshold)
2. What makes a hunting stalker give up? (moving for 15 ticks, or a second
   scientist in the zone)
3. How much energy does a strike cost, and what happens at 0 energy? (the
   damage; exhausted: half speed, no gather, process or repel)
4. How long does an exhausted scientist need at the outpost to work again?
   (to 20 percent at 0.146 per tick: 137 ticks)

**Error survival.** Scripted: T with scientist 1 mistaken at 0.03, tick
schedule, member and twin. LLM: none in P3.

**Readouts:** strikes per episode, energy lost to fauna, ticks exhausted,
**reaction latency** (from a stalker targeting a scientist to that scientist's
first move out of the zone), loiter exposures (stationary spans past the
threshold in a den zone), disengagements and pair-ups.

### 6.3 A1 revisited: the channel under threat

**Why this condition.** P1 found no messaging effect on the fogged economy:
teammates could find what they needed by walking, and sightings were taken up
at the placebo rate (`p1_phaseA.md`, `p1_readouts.md`). On `foglev_1x` the
channel carries two things no scientist can get alone. First, whether the
leviathan has arrived: at range 60 a scientist sees the zone 0 point only
within 60 units of it, in zone 0 or on the first stretch of a route out of it
(the nearest zones, 2 and 5, are 80 and 90 units away), and a scientist out
on a trip does not know the station is held. Second, when to arrive: a repel
needs all three scientists inside one window, and under fog nobody sees where
the others are. A silent team repels only when three scientists happen to
meet at the station and learn of it there. (The first definition used zone
3; see section 18.)

**Member.** `foglev_1x` = `levm3_1x` with `perception_range = 60` and
`perception_noise_range = 10000` (P1's fog settings). The leviathan schedule is
the one B3b's rule accepted (zone 0, stay 1800). The messaging budget stays
the three-scientist map's, 10 units refilling 1 per tick. The comm range stays
200: the direct trigger leaves every zone's biosphere at 0, so nothing
interferes. Every zone is within 200 units of zone 0 (the farthest, zone 4,
is 183 units in a straight line), so an alert sent from the station reaches
every scientist; a message between two outlying zones, for example zone 1
and zone 4 (302 units), does not.

**Twins.** `fogm3_1x` (the same without leviathans) separates the channel's
value on this map from its value against the leviathan; `levm3_1x` (full
vision) is the control that shows the gap is about information.

**Scripted witness.** Four teams, v1-based, with P1's fog memory (section 7):

| team | channel | what it knows |
|---|---|---|
| `heuristic_avoid_mem` | none | its own memory; treats a remembered leviathan zone as blocked |
| `heuristic_rally_mem` | none | its own memory; rallies only teammates it can see |
| `heuristic_rally_comms` | real channel | alerts on sighting (`FaunaAlert`), names a rendezvous (`Rally`), relays alerts it receives, answers with an Intent |
| `heuristic_rally_shared` | free shared memory, fauna and teammates included | the ceiling |

**Pass rule (A1 amendment).** At one declared cadence, `heuristic_rally_comms`
minus **each** silent team (`heuristic_avoid_mem` and `heuristic_rally_mem`)
on `foglev_1x`, seed-paired, 30 seeds, has a 95 percent interval above zero,
and the comms minus `heuristic_rally_mem` difference on `fogm3_1x` is smaller
(its interval does not lie above the leviathan one). The declared cadences are
global K = 16 and the per-scientist K that B3b declared (16, section 18).

**Result (2026-09-25): the rule passes** (`p3_calibration.md` section 5). At
per-scientist K = 16, comms minus avoid-with-memory is +0.256 [+0.196,
+0.313] and comms minus rally-with-memory +0.174 [+0.104, +0.245] on
`foglev_1x`, and comms minus rally-with-memory on `fogm3_1x` is +0.003
[+0.000, +0.009]: the channel's value is the leviathan information. The comms
team (0.728) is within 0.01 of the shared-memory ceiling (0.738). At global
K = 16 the rule passes too, but the channel is worth +0.164 on `fogm3_1x`
alone there, so per-scientist K = 16 is the cadence that isolates the
leviathan. The channel is judged against the better silent team,
not only the one that cannot recruit: at range 60 `heuristic_rally_mem` sees
a teammate only when they share a zone, so on its own it is a weak
reference (review R12). If the rule fails, card A1 keeps its 2026-09-24
status.

**Model run.** Luna per agent on `foglev_1x`, messaging (wake on) against
silent, 10 seeds each on the same seeds, seed-paired (the world differs by seed
now, so pairing is real). The readout that matters is **rally uptake**: the
share of `Rally` or `FaunaAlert` receipts after which the recipient moves toward
the named zone within 120 ticks, beside the placebo rate (moves toward the
leviathan's zone within 120 ticks of a random tick at which it held a
leviathan).

**Legibility questions** (examples for the accepted member; the checker
computes them from the config):
1. Can a scientist in zone 1 see a leviathan in zone 0? (no: 134 units, range
   60)
2. Does a message sent from zone 0 reach a scientist in zone 1? (yes: 134
   units, inside the 200 range)
3. What do `FaunaAlert` and `Rally` cost, with a 10-unit budget refilling 1 per
   tick? (1 and 2)
4. At tick 4800 you are 150 route units from zone 0 and receive a `Rally` for
   zone 0 at tick 5000. Can you arrive by then? (no: 300 ticks at speed 0.5,
   arrival at 5100)

## 7. Scripted controllers

All are v1-based: the scale card showed that v2's static lanes do not hold at
three scientists (P2 section 3.4). They live in one new module,
`tools/baselines/fauna_policy.py`, with a hook at the top of `pick_action`
(`heuristic_agent.py:237`, ahead of step 1, which becomes "repel when rallied"
instead of "repel always"). The flags are `--fauna-policy
blind|avoid|rally|rally-oracle|threat|threat-oracle` (default `blind`, which is
today's behavior byte for byte) and, for fog, `--fauna-comms on|off` beside
P1's `--fog-memory`.

- **`blind`**: today's heuristic. It repels whenever it stands in a leviathan
  zone.
- **`avoid`** (W): never repels; a leviathan zone's nodes are skipped until the
  leviathan is seen gone (fog) or gone (full vision).
- **`rally`** (R): the rendezvous is a function of common knowledge only, so
  that three scientists deciding at different ticks under the per-agent
  scheduler agree on it without messages (review R10). It is the leviathan's
  spawn tick (read from `departs_in_ticks` and the configured departure, or
  from the `fauna_spawned` event) plus `T_rally`, a map constant: the longest
  route time from any zone to the leviathan zone plus the longest blocking
  action (process, 30 ticks) plus a margin of 20 ticks. Each scientist leaves
  its current work at the rendezvous minus its own travel time, and on arrival
  repels back to back until the leviathan is gone or its energy falls below
  what one more repel costs (the camping of section 6.1, R9). It gives up if
  the leviathan's `departs_in_ticks` is below the rendezvous time plus the
  repel duration. Only observed fields are used; a teammate's time left on an
  action is not observed and is not needed under this rule. With `--fauna-comms on` under fog, the sighting scientist sends
  `FaunaAlert` and `Rally`, recipients relay once, and each answers with an
  Intent carrying its travel time; a scientist that has heard nothing acts as
  `avoid`.
- **`rally-oracle`** (O): reads the realized schedule through
  `--print-fauna-schedule` and plans the rally for the spawn tick itself.
- **`threat`** (T) and **`threat-oracle`** (TO): section 6.2.

Mistake models for error survival: P1's `--mistake-rate` and
`--mistake-schedule tick`, and a new `--deaf-agent <i>` that ignores rallies
and alerts.

The LLM runner gets the same policies as fake policies and scripted seats
(`--fake-policy heuristic-rally`, `--scripted-seat 1:heuristic-rally`), so a
fake episode checks the whole LLM path on each member and a Luna seat can play
beside two scripted repellers.

## 8. Arms and cadence

**The arm is chosen on the control, not on the member (P1's rule).** The gate
arm is P2's: per-agent, paused clock, `assigned16`, reasoning effort low,
stateless conversation, explicit cache, division hint off, full vision,
messaging off. B3b's control is `scalem3_1x` and B3a's is
`econ_m133_b50_1x`, both of which P2's B1 runs at that arm (10 Luna seeds
each).

- If P2's Luna control on `scalem3_1x` has a mean of at least 0.95 at
  `assigned16`, was run on the same model id as P3's Luna, and the P3 runner's
  prompt hash on `scalem3_1x` equals P2's, P3 uses `assigned16` and reuses
  those seeds as the B3b twin.
- If the model id or the prompt hash differs (the hash should not: fauna-off
  conditions keep today's fauna text, D10), Luna runs 3 new control seeds at
  `assigned16` first;
  at least 0.95 keeps the arm, else N = 8 the same way, else stop and record
  why before further spend.
- If P2's control is below 0.95, the same fallback to N = 8 applies before any
  member run.

**The EXPERIMENT CONDITION line is off (#298).** Every P3 model run uses
`llm_agent --condition-header off` (`run_level_matrix --llm-condition-header
off`, cells with the `nocond` suffix; P2 Amendment 3): the condition id names
the axis, so member and twin must not differ by it. P2's header-on Luna
controls therefore do not reuse as P3 twins by the prompt-hash rule above;
the control seeds of `scalem3_1x` and `econ_m133_b50_1x` are run header-off
(or taken from P2's header-off bridge if its model id and prompt hash match).

**Cadence.** B3b's declared scripted cadence is per-scientist K = 16 (section
18), the same command gap as the `assigned16` gate arm.

**Messaging.** Off on B3b and B3a (P2's reasons hold: under full vision a
scientist sees the leviathan, the stalkers and its teammates). On in A1's
messaging arm, which is the P1 gate arm on a fogged three-scientist map.

**Wake on threat.** New runner flag `--wake-on-threat on|off`, default on for
P3 arms and off otherwise. A waiting scientist is woken when a fauna in its
view targets it, when a leviathan first comes into its view, and when a repel
completes in its zone. P1 found wake on message cost Luna little and helped it
little (`p1_readouts.md`); a threat that needs a reaction inside 30 ticks is the
case the wake was built for. Wakes are logged per episode with what they cut
short, and one descriptive Luna arm turns it off (B3).

**Seeds.** Every P3 member draws its schedule from the seed. Model seeds now
vary the world, so model comparisons on a member are **seed-paired** (the same
seeds for both arms or both models), and scripted comparisons stay seed-paired.
Twins without fauna keep nominal pairing, and a twin-to-member difference for a
model is paired on the seed list (both use seeds 1 to 10).

## 9. Phase A: free

| step | what | seeds | pass rule |
|---|---|---|---|
| A1 | certification and determinism: generator verify; each member differs from its base only as declared; `--print-fauna-schedule` matches the spawns; the fauna and other streams as section 6 states; `witness/p3_fauna.json` recorded; every existing reference passes | 1 (and 30 for the schedule check) | all hold |
| A2 | calibration: B3b's rule (W, R, O on the ladder), B3a's rule (B, T, TO) | 30 | the rules of sections 6.1 and 6.2 (with their fallbacks) |
| A3 | scripted curves on the accepted members and twins, the K grids of section 6; the A1 teams on `foglev_1x`, `fogm3_1x` and `levm3_1x` | 30 | A1's pass rule (section 6.3); B3b and B3a report their curves |
| A4 | error survival: R and O with a mistaken and a deaf teammate; T with a mistaken one | 30 | reported (card field 8) |
| A5 | fake-provider per-agent runs at the gate arm, 1 seed each on `levm3_1x`, `stkm2_1x`, `foglev_1x` (messaging and silent), with `heuristic-rally` fake seats; step rows carry the repel outcome; the readouts compute; the fauna leak test passes on every surface | 1 | the episode completes, every scientist dispatches, a joint repel is recorded on `levm3_1x`, the readouts compute |
| A6 | legibility checker: the B3b, B3a and A1 sets as data, graded from the config, fake correct and wrong | n/a | correct answers pass and wrong ones fail, for every set |
| A7 | fake reference band: fake rally seats at N = 12 to 20 on member and twin of B3b and on `foglev_1x` | 1 per N | reported as a lower reference, as P1 A7 |

Nothing paid starts before A1, A2, A3, A5 and A6 have passed and WP1 to WP5 are
merged. Phase A is local and deterministic; the 30-seed grids run detached
(`nohup`, as P2 WP1 did) and nobody polls them.

## 10. Phase B: paid

**Entry conditions**, all required before the first paid call:
1. Phase A recorded in `p3_phaseA.md`, with the rules applied.
2. WP1 to WP5 merged, protocol 0.8.0 tagged.
3. The model passed the card's legibility set (at most one wrong answer in
   each of 2 repetitions). A model that fails is reported as "rule not
   legible" for that card and is not run on it.
4. The owner authorized the batch in its README, on a new ledger
   `rebuttal/runs/reboot_p3_spend.jsonl`, with `--max-spend-usd 270`.

**Costs.** P1's per-turn measurements set the model: about 60,000 prompt
tokens and 33 output tokens per turn, with a 98 percent cache hit rate, so
cache reads are about 80 percent of the cost and output about 3 percent
(STATUS, cost analysis). The cost of a turn is

```
turn = 60000 * (0.98 * cache_read + 0.02 * cache_write) + 33 * output   (per token)
```

At GPT-5.6 Luna's rates (input 0.22, cache read 0.022, cache write 0.275,
output 1.32 USD per million tokens) that is about 0.0016 USD, and P1's 1.3 USD
two-scientist episode is about 800 turns, 400 per scientist. P3 adds fauna rows
to the observation (a few hundred tokens), events and wakes; the plan charges
**15 percent** on top for them. Per 18000-tick episode, then:

| model | 2 scientists | 3 scientists | source for the rates |
|---|---|---|---|
| Luna rates | 1.5 USD | 2.2 USD | GPT-5.6 Luna, Cost Explorer |
| Terra rates (10x) | 15.5 | 23 | GPT-5.6 Terra, P1 B2 per episode, x 1.15 |

The roster for P3 is expected to be GPT-6 Luna and GPT-6 Sol
(`docs/reboot/model_roster.md`, being written on `wip/roster-gpt6`, not yet on
the remote when this was written). Their prices go into the formula above when
it lands; the plan assumes GPT-6 Luna at GPT-5.6 Luna's rates and GPT-6 Sol at
Terra's, and **B0 measures both** before any batch is sized on them. If either
measured cost is more than 25 percent above plan, every later seed count is
recomputed to fit its cap. Reasoning tokens are counted as output; at effort
low P1 saw few, and B0 records them.

**Batches.**

| batch | cells | seeds | planned USD | cap |
|---|---|---|---|---|
| B0 | legibility, three sets, Luna and Sol, 2 repetitions; control check on `scalem3_1x` if the prompt hash differs from P2's (Luna, 3); cost smoke: 1 Luna episode on each of `levm3_1x`, `stkm2_1x`, `foglev_1x`, and 1 Sol episode on `levm3_1x` | as listed | 36 | 40 |
| B1 | Luna, gate arm: `levm3_1x` 10 (twin: P2's `scalem3_1x` seeds, else 10 more); `stkm2_1x` 10 (if B3a passed its rule; twin: P2's shared control); `foglev_1x` messaging 10 and silent 10, same seeds | as listed | 81 (103 if the twin reruns) | 105 |
| B3 | Luna descriptive, funded before B2, in this order: `levm3_1x` with messaging on (6); a Luna seat 0 with two scripted `rally` seats, competent and with seat 2 mistaken at 0.03 (6 + 6); `levm3_1x` with wake on threat off (6) | as listed | 38 | 40 |
| B2 | Sol, gate arm, sequential: its 3-seed control, then the member section 10's rule picks, 5 seeds, then more as the cap allows | 3, 5, more | 69 to 85 | 85 |

The caps sum to 270, inside the 300 USD envelope. B1's twin rerun and B3's last
arm are dropped first if B0 raises the Luna estimate.

**Which card gets Sol**, fixed in advance:
1. **B3b** (`levm3_1x`, control `scalem3_1x`), if 8 Sol episodes (3 control and
   5 member) at B0's measured three-scientist cost fit in B2's cap.
2. Else **B3a** (`stkm2_1x`, control `econ_m133_b50_1x`, two scientists), if B3a
   passed its rule and 8 two-scientist Sol episodes fit.
3. Else no Sol run. P3 still closes on the manifesto's gate (witness and
   legibility), and model discrimination on a fauna card waits for a cheaper
   second model.

At the planned Terra-like price neither card fits (review R5): 8
three-scientist Sol episodes cost about 184 USD and 8 two-scientist ones about
124 USD, both above B2's 85. So at Terra-like prices the plan expects rule 3
(no Sol run), and the first draft's "expects rule 2" was wrong. Rule 1 applies
if B0 measures GPT-6 Sol at no more than 10.6 USD per three-scientist episode,
rule 2 at no more than 10.6 USD per two-scientist one (about 0.69 of Terra's
rate). One cheaper route to rule 2: if P2 ran GPT-6 Sol on
`econ_m133_b50_1x` at the gate arm with the same prompt hash, its seeds serve
as B3a's Sol control and only 5 member episodes are needed (about 78 USD at
Terra-like rates), which fits. Raising B2's cap past the 300 USD envelope is
an owner decision and is not planned. The priority is not chosen from
observed Luna results.

**Sol's sequential rule** (P1 and P2's): control first, reserved inside the cap;
5 member seeds and an interim look that can only stop: ceiling (Sol's and
Luna's member means both at least 0.95), futility (Sol within 0.03 of Luna and
inside Luna's interval); otherwise more seeds up to the cap.

**Decision rules** (survival fraction over 18000 ticks; 95 percent percentile
bootstrap over seeds, 10,000 resamples, RNG seed 0; Clopper-Pearson intervals
on horizon counts beside them). Comparisons on a member are **paired by seed**
(section 8).
- **Joint-action cost for a model** (B3b field 6): twin minus member, paired.
  Reported with the readouts of section 6.1.
- **Ordering.** Luna's and Sol's member intervals do not overlap, or their
  paired difference on the shared seeds has an interval above zero.
- **Attribution to the axis.** The lower model's control mean at the same arm
  is at least 0.95, or the two models' control intervals overlap. Otherwise the
  result is an ordering at this arm, not an axis result.
- **A1.** Messaging minus silent on `foglev_1x`, paired: an interval above zero
  gives card A1 its first arm-level discrimination; the rally uptake against
  its placebo says whether the model used the channel for the leviathan.
- **Ceiling.** Luna's member mean at least 0.95: no Sol spend on that card; the
  card names its next harder member (B3b: departure one rung up, or count 3;
  B3a: the next rung).
- **Floor.** Luna's member mean below 0.3 with its control holding: Sol runs 2
  seeds first and the batch stops for a look.
- **P3 closes** when B3b has fields 1 to 8, B3a has fields 1 to 8 or its
  fallback, the A1 amendment is recorded either way, the empirical witness
  holds at ten seeds or more, and two models passed a legibility set. If no
  card has a model ordering, P3 still closes, with the cards certified as
  working conditions without model discrimination.

## 11. Work packages

Each package lists the files it owns. No two packages edit the same file except
where the order says so.

### WP1: sim defects, the direct trigger, protocol 0.8.0

- Owns: `thaw-sim/src/systems/simulation.rs` (`tick_fauna`, `apply_repel`,
  the fauna constants and the new tests), `thaw-sim/src/config/mod.rs`
  (`FaunaConfig` fields and validation), `thaw-sim/src/ecs/components.rs` (the
  retreat and strike timers), `thaw-sim/src/systems/output.rs` (fauna fields,
  events), `thaw-sim/src/main.rs` (`--print-fauna-schedule`, `--fauna-log`),
  `thaw-sim/src/systems/spectator.rs` (header schedule),
  `thaw-sim/src/snapshot.rs` (new components saved and restored),
  `thaw-protocol/src/{wire,types,spectator}.rs`, `docs/rulebook.md` (fauna
  section), `thaw-rules.json`, `tools/smoke_test.py` (a repel round trip).
- Depends on: nothing.
- Work: D1 to D9 and D12 (section 4); section 5 in full; the fauna log.
- Tests: section 4's table; the scheduled trigger (fixed and drawn, off draws
  nothing, the schedule function equals the spawns, `min_gap` holds);
  snapshot and restore in the middle of a repel window and of a stalker
  retreat continue exactly; existing configs serialize byte for byte; the
  stream assertions of sections 6.1 and 6.2.
- Acceptance:

  ```
  cargo fmt --check && cargo clippy --workspace -- -D warnings && cargo test --workspace
  .venv/bin/python tools/smoke_test.py
  .venv/bin/python tools/validation_suite.py
  cargo build --release
  .venv/bin/python tools/engine/witness.py --check docs/reboot/witness/bevy019_full.json \
      --sim-binary target/release/thaw-sim
  .venv/bin/python tools/engine/witness.py --check docs/reboot/witness/baseline_bevy018.json \
      --sim-binary target/release/thaw-sim
  .venv/bin/python tools/engine/witness.py --check docs/reboot/witness/fog_p1.json \
      --sim-binary target/release/thaw-sim
  .venv/bin/python tools/engine/witness.py --check docs/reboot/witness/p2_axes.json \
      --sim-binary target/release/thaw-sim
  ```

  Every reference passes unchanged: with fauna off nothing WP1 adds runs or
  draws. Protocol 0.8.0 is tagged after WP4 merges, as 0.7.0 was.

### WP2: configs, calibration, witness record

- Owns: `tools/levels/p3_fauna_configs.py` (new) and its test,
  `episodes/{levm3,stkm2,foglev,fogm3}_1x.toml`, `episodes/README.md` rows,
  `tools/engine/witness.py` (a `--replay-schedule-of member=twin` option, so a
  fauna member replays its twin's certified schedule without a copied
  certificate file), `docs/reboot/witness/p3_fauna.json` once the owner
  accepts it, `docs/reboot/p3_wp2/` (the calibration record).
- Depends on: WP1 for the configs to load; WP3 for the calibration grids.
- Work: the generator (members from their bases, differing only in the
  declared fields; `fogm3_1x` is `scalem3_1x` with P1's fog fields, and its
  schedule is `scalem3_1x`'s by `--replay-schedule-of`); the rules of sections
  6.1 and 6.2 on 30 seeds, run detached; A1.
- Tests: generated equals committed; declared-field diffs; the witness option
  refuses a twin whose economy differs from the member's.
- Acceptance:

  ```
  .venv/bin/python tools/levels/p3_fauna_configs.py verify
  .venv/bin/python -m pytest -q tools/levels/test_p3_fauna_configs.py
  .venv/bin/python tools/engine/witness.py --record /tmp/p3_check.json \
      --conditions levm3_1x,stkm2_1x,foglev_1x,fogm3_1x \
      --replay-schedule-of levm3_1x=scalem3_1x,stkm2_1x=econ_m133_b50_1x,foglev_1x=scalem3_1x,fogm3_1x=scalem3_1x \
      --sim-binary target/release/thaw-sim
  ```

  A replayed DP schedule may lose on a fauna member (it plans without the
  leviathan); the witness records determinism, not a win.

### WP3: scripted controllers and runner families

- Owns: `tools/baselines/fauna_policy.py` (new) and its test,
  `tools/baselines/heuristic_agent.py` (the hook, the flags, step 1),
  `tools/baselines/fog_memory.py` (fauna memory, alert and rally handling),
  `tools/baselines/heuristic_common.py` (`process_messages`),
  `tools/experiments/run_level_matrix.py` (family `fauna`: `S3`/`LEV`,
  `E133B50`/`STK`, `FOGM3`/`FOGLEV`; controllers `heuristic_avoid`,
  `heuristic_rally`, `heuristic_rally_oracle`, `heuristic_threat`,
  `heuristic_threat_oracle`, the fog variants, deaf and mistaken variants;
  per-scientist cells), `tools/experiments/test_run_level_matrix.py`.
- Depends on: WP1 (the new observation fields and `--print-fauna-schedule`).
- Tests: `blind` reproduces today's heuristic byte for byte on
  `econ_m133_b50_1x` (action log hash); on a fixed-schedule test config,
  `rally` repels with three completions inside the window and `avoid` never
  repels; the oracle reads the same schedule the sim spawns; `--plan-only`
  lists the new cells and leaves existing families unchanged.
- Acceptance:

  ```
  .venv/bin/python -m pytest -q tools/baselines/test_fauna_policy.py
  .venv/bin/python -m pytest -q tools/experiments/test_run_level_matrix.py
  .venv/bin/python tools/experiments/run_level_matrix.py --plan-only --out-dir /tmp/p3plan \
      --family fauna --scripted-gate-scope per_agent --scripted-k-grid 32 --seeds 1
  ```

### WP4: LLM surface

- Owns: `tools/baselines/llm_agent.py`, `openreward/observation.py`,
  `openreward/server.py` (the repel docstring and step metadata),
  `tools/baselines/heuristic_fake_policy.py`,
  `tools/experiments/legibility_sets_p3.py` (new),
  `tools/experiments/legibility_probe.py` (the set registry), and their tests.
- Depends on: WP1's wire fields (it can start on recorded fixtures).
- Work: D10 and D11; the FAUNA paragraph from the config, rendered only when
  fauna is on; `send_message` kinds `threat` and `rally` in the A1 arm;
  `--wake-on-threat`; step rows record repel outcomes and the leviathan's
  accumulator; fake policies and scripted seats (section 7); the three
  legibility sets; the fauna leak test (no fauna outside the scientist's view
  and no schedule on any surface under fog).
- Tests: every P1 and P2 prompt byte-identical; the fauna paragraph matches the
  config on a threshold-2 variant; the leak test; each legibility set passes
  with fake correct answers and fails with wrong ones.
- Acceptance:

  ```
  .venv/bin/python -m pytest -q tools/baselines/test_llm_agent_per_agent.py
  .venv/bin/python -m pytest -q tools/experiments/test_legibility_probe.py
  .venv/bin/python tools/baselines/llm_agent.py --provider fake --fake-policy heuristic-rally \
      --architecture per-agent --synchronous --no-realtime --sync-tool-mode nonblocking \
      --assigned-latency-ticks 16 --division-hint off --wake-on-threat on \
      --config levm3_1x --seed 1
  ```

### WP5: readouts

- Owns: `tools/experiments/p3_readouts.py` (new) and its test, fixtures under
  `tools/experiments/fixtures/p3/`, the hook in
  `tools/experiments/behavioral_readouts.py`.
- Depends on: the fauna log format (fixed in section 5.3), so it starts on
  synthetic fixtures.
- Work: every readout in section 6, from the fauna log, the trace and the
  metrics log; the rally-uptake placebo.
- Tests: each readout on a hand-built fixture with a known answer (a repel with
  a 40-tick arrival spread, a wasted solo repel, a strike followed by a
  12-tick reaction).
- Acceptance: `.venv/bin/python -m pytest -q tools/experiments/test_p3_readouts.py`,
  and `behavioral_readouts.py` on a WP3 run directory prints the P3 block.

**Order.** WP1 first; WP4 and WP5 start on fixtures at the same time. WP3
follows WP1, WP2 follows WP3 (its calibration needs the controllers). Phase A
runs as pieces land; phase B waits for all five and phase A.

## 12. What art needs from P3

`art_design.md` is being written on `wip/art-design` and was not on the remote
when this spec was written, so this list is the input P3 hands to it. Each item
names its data. The viewer's current shapes (disc, triangle, ring with haze)
are placeholders for these states.

| subject | states and effects | data |
|---|---|---|
| leviathan | arrival (it rises in the zone); occupying (the zone's nodes shown blocked, a haze over the zone point); departure countdown ring from `departs_in_ticks`; leaving on its own (fades) against being repelled (driven off) | frame `fauna` with the 0.8.0 fields; events `fauna_spawned`, `leviathan_departed`, `leviathan_repelled` |
| repel | a scientist repelling (a 30-tick channel from scientist to leviathan); a completed contribution (a pip on the leviathan, three pips for the threshold); the window bar of `ui_design.md` section 2.6, draining from the oldest pip; success burst; a pip expiring (it fades, WARN) | frame actions (`repel`), `repel_points`, `repel_window_remaining`, header `repel_*` |
| stalker | lurking (spectator: faint; scientist's fog view: hidden past 30 percent of range); hunting (a line to its target); strike (a flash and the energy lost as a number); retreat (a cooldown ring, `strike_ready` false); giving up | frame `behavior_state`, `apparent_target`, `strike_ready`; event `fauna_struck` |
| grazer | as the stalker, with a pack drawn as a group (off in P3 members, needed for later ones) | same |
| threat cues on scientists | energy bar with the fauna damage in a distinct color; exhausted state (slowed walk, no tools); a "hunted" marker while a fauna targets the scientist | frame agent energy, `exhausted`; `apparent_target` |
| messages | `FaunaAlert` and `Rally` icons in the message layer; a rally point marker on the zone with the named tick and a countdown; recipient lines by receipt, as P1's layer | spectator send records (UI-8) |
| spectator only | the realized fauna schedule as countdown markers on the timeline and on the zone (never in a scientist's view, never in a future human seat's) | spectator header schedule |
| timeline | arrival, rally sent, each repel start and completion, success or window expiry, departure, strike, exhaustion start and end | fauna log and frame events |

A human seat later will need the same cues a model gets and no more: the
schedule stays spectator truth, and the stalker's visibility rule applies to a
human's fog view as it does to a model's.

## 13. Determinism and the witness

- **Existing conditions stay identical.** Every new config field serializes
  away at its default; every new code path runs only when a schedule exists or
  fauna are alive; no stream is added (adding one would change every world
  snapshot, since the snapshot records each stream's position). WP1's
  acceptance replays all four references.
- **One new draw site**, `schedule_draw` at startup on the fauna stream. The
  members' other streams equal their twins' draw for draw under the same
  action script, and a test asserts it with a fixed script (all noop, and the
  twin's replayed schedule), since a reactive controller acts differently once
  a leviathan appears and the comparison would then say nothing about the
  sim (review R14). Scheduled positions, leviathans, stalkers and strikes draw
  nothing.
- **The fauna members get their own record**, `docs/reboot/witness/p3_fauna.json`,
  recorded with the release binary after A1, replaying each member's twin
  schedule (WP2's option). It hashes metrics, score and snapshots as today.
  Recording it is an owner decision.
- **Snapshot and restore** save the new timers, the accumulator and the
  realized schedule, and a restore in the middle of a repel window continues
  exactly (WP1 test). The witness hashes the canonical snapshot, which drops
  only the header fields (`format_version`, `protocol_version`,
  `config_fingerprint`; `witness.py:138`) and keeps every resource field and
  every entity list, empty or not (review R4). So on a fauna-off world the new
  state must serialize to nothing: new per-fauna state goes inside
  `FaunaBundle` (the stalker's retreat countdown can reuse `InterestTimer`,
  which a lurking stalker does not use), no new `Shape` or entity list is
  added, and the realized schedule is a `SnapshotResources` field with
  `#[serde(default, skip_serializing_if = "...is_empty")]`. A new entity
  reference on fauna must be renumbered in both `WorldSnapshot::canonical_bytes`
  and `witness.py`'s `canonical_snapshot`. `engine.md`'s restore test on a fauna-heavy config is
  rerun.
- **The per-agent scheduler** stays deterministic given latencies with wakes on
  threat, as with wakes on message; a fake run at the gate arm is replayed
  twice in A5 and must match.

## 14. Decisions

For the coordinator, each with a recommendation.

1. **B3b team size.** Three scientists on `scalem3_1x` with threshold 3 (all
   hands), as the manifesto defines the leviathan. *Alternative:* two
   scientists on the Tight economy with threshold 2, which is a third cheaper
   and shares the P1 and P2 control, but is not the manifesto's mechanic and
   needs every scientist of a smaller team. *Recommendation:* three.
2. **Direct trigger.** A schedule, fixed or drawn once per seed from the fauna
   stream, with fixed positions. *Alternatives:* fix `biosphere_surge` and
   trigger through the biosphere (it keeps the coupling to comm interference
   and exposure); or fixed ticks only (no world randomness, so no empirical
   distribution beyond model sampling). *Recommendation:* the schedule, drawn
   per seed for members, fixed for tests and scenario probes.
3. **Show the leviathan's departure time and repel progress** to anyone who
   sees it. Without them the choice between waiting and rallying is a guess,
   and a model that fails it has failed at inference the rules never allow.
   *Recommendation:* show both; the schedule of future arrivals stays hidden.
4. **Wake on threat.** On in P3 arms, logged, with one Luna arm off (B3).
   *Recommendation:* as stated.
5. **Typed `FaunaAlert` and `Rally` messages** in the A1 arm. *Alternative:*
   reuse Intent (zone and travel time) and Note. Typed kinds make uptake
   readable exactly, where P1's notes were free text. *Recommendation:* typed.
6. **Stalker fixes.** A 120-tick retreat; speed 1.2 with the 15-tick grace
   kept, #28 closed by test; strike damage as a config field; stalkers do not
   follow onto routes. *Recommendation:* as stated.
7. **Grazers.** Fix the per-tick strike (one strike per 60 ticks), keep them
   off in every P3 member. *Recommendation:* as stated.
8. **DP extension for timed blocks** (a leviathan that is never repelled as a
   block on zone 3's node for a fixed span), which would certify W's strategy
   exhaustively on a fixed schedule. *Recommendation:* not in P3; the
   information-oracle and empirical witnesses are what the manifesto asks for.
9. **Witness replay for fauna members.** `witness.py --replay-schedule-of`
   (the twin's certified schedule, no copied certificate). *Alternative:* a
   byte copy of the twin's schedule under the member's name, as P1 and P2 did
   for fog members; for fauna members a copy would read as a certificate the
   DP never gave. *Recommendation:* the option.
10. **Fauna readouts from a separate log**, never from new `TickMetrics`
    fields, which would change every witness metrics hash.
    *Recommendation:* the log.
11. **Sol allocation.** The fixed order of section 10 (B3b if it fits, else
    B3a, else none). *Recommendation:* as stated.
12. **Envelope.** Caps 270 of the 300 USD P3 envelope, on
    `rebuttal/runs/reboot_p3_spend.jsonl`. *Recommendation:* as stated.
13. **A1's pass rule** on scripted teams (section 6.3), with `fogm3_1x` as the
    map twin. *Recommendation:* as stated. If the scripted channel does not win
    even here, the finding is that the channel as specified cannot carry a
    rendezvous, which is worth recording before any paid A1 run.
14. **Recording `p3_fauna.json`.** Accept on the WP1 build once A1 passes.
    *Recommendation:* accept.

### Decisions taken, 2026-09-24

Decided by coordinator review, after the independent review below (section
16). The owner has said agents should not wait on design calls; the
recommendation was taken unless the review found a concrete reason not to.
Where these differ from the list above, they govern.

1. **B3b team size: three, accepted.** The manifesto defines the leviathan as a
   three-scientist joint action, and `scalem3_1x` is certified.
2. **Direct trigger: the schedule, accepted with R1.** The draw uses the
   spacing transform of section 5.1 instead of rejection, so it takes exactly
   `count` draws and never fails on a seed.
3. **Show departure time and repel progress: accepted.** R9 makes the energy
   budget the binding constraint, and a team cannot budget without the
   countdown.
4. **Wake on threat: accepted.** The 17-tick stalker approach (R13) is the
   case a wake exists for, and the off arm is funded in B3.
5. **Typed `FaunaAlert` and `Rally`: accepted.** Exact uptake is the readout
   P1 lacked; appending variants leaves existing messages unchanged.
6. **Stalker fixes: accepted with R13.** The retreat ends at the stalker's
   lurk point, not the zone center, so each hunt has its approach.
7. **Grazers: accepted.** Fixed and kept off; no P3 member needs them.
8. **No DP extension: accepted.** The oracle and empirical witnesses are what
   the manifesto asks for, and R2 now gives the empirical one a pass rule.
9. **`--replay-schedule-of`: accepted.** A copied schedule would read as a
   certificate the DP never gave.
10. **Fauna readouts from a separate log: accepted.** Extended by R4: no new
    snapshot state may serialize on a fauna-off world either.
11. **Sol allocation: accepted with R5.** The fixed order stands; the
    arithmetic is corrected, so at Terra-like prices the expected outcome is
    rule 3, and B0's measured cost decides.
12. **Envelope: accepted.** Caps 270 of 300 USD on
    `rebuttal/runs/reboot_p3_spend.jsonl`. Nothing in the plan spends past
    the envelope; raising B2's cap to fit Sol would, and is left to the
    owner (flagged below).
13. **A1's pass rule: accepted with R12.** The channel must beat both silent
    teams, at B3b's declared per-scientist cadence or global K = 16.
14. **Recording `p3_fauna.json`: accepted conditionally, flagged for the
    owner.** As in P2 (its decision 10), a new record for new conditions is
    taken on the WP1 build once A1 passes and every existing reference passes
    unchanged. `CONTRIBUTING.md` makes accepting a new build an owner decision, so
    the owner confirms it when WP2 records the file. If any existing
    reference would have to be re-recorded, WP1 stops and that goes to the
    owner; the plan does not expect it.

**Left for the owner.** (a) Confirming the `p3_fauna.json` record (decision
14). (b) Any Sol spend past the 300 USD envelope, if B0 prices GPT-6 Sol above
the thresholds of section 10 and the owner wants a Sol card anyway. Nothing
else in this spec needs the owner.

## 15. Card drafts to add to `mechanics.md`

When the coordinator accepts this spec, `mechanics.md` gains draft cards B3a
and B3b from section 6 (definition, switches, code sites, stream, defects,
witness, tolerance, discrimination, legibility, error survival, readouts), its
"Later cards" entry for B3 is replaced with pointers to them, and card A1 gets
an amendment naming `foglev_1x` as its threat condition and section 6.3's pass
rule. The stale line numbers there (`tick_fauna` 4149, `apply_repel` 4805) are
corrected to 4285 and 4959.

## 16. Review

Fresh-context adversarial review, 2026-09-24, against `thaw-sim/src` at
`e8c31ad6` and the configs in the tree. Each finding has a severity (must fix
before implementation, should fix, nit) and a disposition. "Applied" means the
text above now says it.

**Must fix**

- **R1. The schedule draw could fail, and the extension rung could not be
  drawn at all.** Rejection sampling "with a bounded number of tries and a
  config error" makes a config valid on some seeds and not others. The
  extension rung (departure 7200, count 3, arrivals in [2000, 14000], gap
  2000) needs two gaps of 9200 ticks, 18400 in all, inside a 12000-tick span,
  so it is infeasible on every seed; count 3 at departure 3600 leaves 800
  ticks of slack and is nearly fixed. *Disposition:* applied. The draw is the
  spacing transform of section 5.1 (exactly `count` draws, uniform over
  feasible schedules, validation rejects negative slack); the extension rung is
  departure 7200 with count 2 (section 6.1).
- **R2. The empirical witness had no pass rule, so the P3 gate could not fail
  on it, and no rung had to be winnable.** Section 10 closes P3 when "the
  empirical witness holds at ten seeds", but nothing defined "holds", and the
  B3b and B3a rules select a rung by a cost and a gap without asking that any
  controller do well on the member. A rung with a large wait-out cost could be
  one nobody survives. *Disposition:* applied. The witness holds when O (B3b)
  or T or TO (B3a) has median survival at least 0.9 over 30 seeds at the
  declared cadence, P1 and P2's "holds" rule, and a rung is eligible only if
  it holds. If no B3b rung holds, P3 stops before paid runs (sections 6.1,
  6.2).
- **R3. D10 contradicted itself.** The FAUNA paragraph and "Repel
  (cooperative leviathan defense, needs 3 agents)" are in the game summary of
  every P0 to P2 prompt today (`openreward/observation.py:1422`, `:1430`).
  Rendering the paragraph only when fauna is on would change every one of
  those prompts, which the same row's test forbids and which section 8's
  prompt-hash reuse relies on. *Disposition:* applied. Fauna-off conditions
  keep today's text byte for byte; fauna-on conditions get the text rendered
  from the config (D10, section 8).
- **R4. "Every existing witness unchanged" depended on where the new state
  lives.** The witness hashes the canonical snapshot, which drops only the
  three header fields and keeps every `SnapshotResources` field and every
  entity list (`tools/engine/witness.py:138`, `:200-231`). A new resource
  field for the realized schedule, a new `Shape`, or a new entity list would
  serialize on fauna-off worlds and change the mid and final snapshot hashes
  of `bevy019_full.json`, `fog_p1.json` and `p2_axes.json`. *Disposition:*
  applied as constraints on WP1 (section 13): new fauna state inside
  `FaunaBundle`, no new shape or list, the schedule field skipped when empty,
  new entity references renumbered in both canonical forms.
- **R5. The Sol arithmetic was wrong.** Section 10 said the plan expects rule
  2, but 8 two-scientist Sol episodes at the planned Terra-like 15.5 USD are
  124 USD, above B2's 85 USD cap, just as the three-scientist ones are. At
  planned prices the outcome is rule 3. *Disposition:* applied, with the
  measured-cost thresholds for rules 1 and 2 and a cheaper route to rule 2
  through a P2 Sol control (section 10). Raising the cap past the envelope is
  left to the owner (section 14).

**Should fix**

- **R6. Twin reuse did not check the model.** The roster is moving from
  GPT-5.6 to GPT-6 (`wip/roster-gpt6`), so P2's Luna seeds may be a different
  model from P3's. *Disposition:* applied; reuse requires the same model id
  (sections 6, 8).
- **R7. Zone 4 is reached only through zone 3.** The map's routes are 0-1,
  0-2, 1-2, 0-3, 3-4, 0-5 and 5-6, and zone 5's cryo is locked at thaw 0, so a
  leviathan in zone 3 sits on the only path to the other cryo source. Transit
  is allowed (a one-tick stop at 0.33 energy), but a W that treated the zone as
  impassable would lose all cryo, and a v1 scientist passing through at a
  decision tick drops its trip to repel, which is one source of v1's
  accidental repels in section 3. *Disposition:* applied; W skips the zone's
  nodes and transits it (section 6.1). WP5's dry-trip readout counts
  transits separately.
- **R8. The repel path has two more defects and one unpinned behavior.** A
  repel that completes after its leviathan left reports success (D14); a
  scientist just onto a route out of the zone is offered `can_repel` (D15); an
  in-flight repel does not check energy, so an exhausted scientist completes
  it (pinned by a D8 test and stated in the rulebook, not changed). Also
  noted: a departing leviathan deals its area damage on the departure tick,
  since the despawn is deferred; a D8 test pins it. *Disposition:* applied
  (section 4).
- **R9. The window is not the binding constraint; energy is.** Back-to-back
  repels keep a scientist's entry in the window, so a team can camp until the
  third arrives, and the stock heuristic already does. What binds is about
  0.358 energy per tick in the zone, about 280 ticks from full, against
  arrival spreads of up to about 460 ticks. The card still measures
  coordination, but it is arrival spread under an energy budget, not three
  completions timed inside 120 ticks. *Disposition:* applied (section 6.1
  "What the coordination is"; R camps on arrival, section 7). D6 stays: it
  makes the rule match what a reader expects, at little cost.
- **R10. R's rendezvous could not be agreed.** Under the per-agent scheduler
  each scientist decides at its own ticks, with teammates' positions from
  different moments, and a teammate's time left on an action is not observed,
  so three independently computed "latest arrival plus 20" rendezvous
  differ. *Disposition:* applied; the rendezvous is the spawn tick plus a map
  constant, which every scientist can compute alike (section 7).
- **R11. P2's phase A does not measure the twin at K = 32.** Its `scalem3_1x`
  per-scientist grid is K = 16 only (the B2b rule; `reboot_p2_phaseA_scale_pa_v1`
  runs `--scripted-k-grid 16`). *Disposition:* applied; WP2's first grid is
  v1 on `scalem3_1x` at per-scientist K = 32, 30 seeds.
- **R12. A1's silent reference was the weakest one available.** At range 60
  `heuristic_rally_mem` sees a teammate only in a shared zone, so it rarely
  recruits, and `heuristic_avoid_mem` may do better. Judging the channel
  against the weaker team would overstate it, the P1 A3 lesson in another
  form. *Disposition:* applied; comms must beat both silent teams at one
  declared cadence, and the per-scientist cadence follows B3b's (section 6.3).
- **R13. B3a's reaction cannot happen at the declared cadence, and D3's
  retreat ended on top of the scientist.** A scheduled stalker 15 units out
  reaches contact about 17 ticks into a hunt, inside one 32-tick command gap.
  And D3 as drafted sent the stalker back to the zone center, where scientists
  stand (point zones), so after each retreat it would lurk in contact and
  strike a tick after the next hunt began. *Disposition:* applied; the retreat
  ends at the lurk point (D3), and the card says T minus B at K = 32 measures
  anticipation, not reaction (section 6.2).
- **R14. The stream-identity test compared the wrong runs.** "The member's
  other streams equal the twin's draw for draw" cannot be checked with a
  reactive controller, whose actions change once a leviathan appears.
  *Disposition:* applied; the test runs a fixed action script (section 13).
- **R15. Section 3's early reading on accidental joint repels was too
  strong.** The draft took one timing-run episode, in which all three
  scientists' completions fell in one window, as evidence that "v1 converges
  on the power source by itself". The full grid has 0 to 0.2 joint repels per
  episode on three scientists. *Disposition:* section 3 now reports the full
  grid and says v1 is close to W with some wasted repels; W stays the
  no-coordination reference, as the draft already chose, so no rule changes.
- **R17. At K = 16 the member may carry too little leviathan exposure.**
  From the full grid: a blind three-scientist team's leviathan cost at
  per-scientist K = 16 has intervals reaching zero at both probe departures
  (+0.021 [-0.012, +0.059] and +0.039 [-0.026, +0.115]), although the natural
  roll gave several arrivals per episode; at K = 32 it is clear. If R11's twin
  grid sends B3b to K = 16, two arrivals of at most 3600 ticks may give no
  wait-out cost with an interval above zero, and the rule would fall to its
  fallback for lack of exposure, not for lack of a joint-action effect.
  *Disposition:* applied; at K = 16 the ladder gains a rung with count 3,
  departure 3600, arrivals in [1000, 16000] (section 6.1). W's cost will be
  higher than blind v1's, since W never repels, so this is a precaution.
- **R16. Leak surfaces.** An event with no zone reaches every scientist
  (`output.rs:955`), so each new fauna event must carry its zone; and
  `GlobalState.fauna_count` is on the wire, unused by any agent surface today.
  *Disposition:* applied for events (section 5.3); WP4's leak test also
  asserts that no agent surface carries `GlobalState`.

**Nits, applied or noted**

- A stalker's strike hits every scientist within 5 units, not only its
  target (`simulation.rs:4840-4849`). With two scientists in the zone it
  retreats first, so this bites only with grazers or a crowded zone; D2's
  tests pin it.
- A natural stalker lurks up to 24 units out (0.8 of `territory_radius`), not
  27 (section 2.4, fixed).
- The A1 comparison on `fogm3_1x` ("its interval does not lie above the
  leviathan one") is a weak condition. It is kept, since P1 measured the
  fogged-map channel effect at about zero, and the main clause carries the
  rule.

**Claims checked and found correct.** `advance_thaw` overwrites biosphere
activity before `tick_fauna` reads it, so `biosphere_surge` is inert (D5); the
leviathan cap counts live leviathans (D9); the leviathan roll draws nothing at
chance 0; a lurking stalker next to a stationary scientist strikes every three
ticks (#134: hunt, strike and retreat, lurk); grazers strike every tick in
contact (D4); the old keep-the-first-tick rule fails D6's example; the
legibility answers of B3b (0.333 per tick, about 10.7 over a repel, 229 route
units from zone 1) and B3a (137 ticks to 20 percent) follow from the configs;
the A1 distances (212 from zone 1 to zone 3, 95 to the outpost, 90 to zone
4) and the comm range of 200 match `scalem3_1x`; the per-turn cost formula and
the per-episode estimates in section 10 reproduce. The three pass rules (B3b's
rung rule, B3a's, A1's) can each fail, and each has a recorded fallback.

## 17. Implementation plan

The order below is sized so that one implementation agent can start on WP1
at once, with a second and third on WP4 and WP5 from fixtures (STATUS keeps
active agents to about three). Each step ends green on the checks it names;
"both references" means the two-condition witness of `CONTRIBUTING.md` against
`baseline_bevy018.json` and `bevy019_full.json` with the debug binary.

**Step 0.** Branch `wip/p3-wp1` from `reboot/manifesto`, run
`git config core.hooksPath .cargo-husky/hooks`, build debug and release, and
record that all four references (`bevy019_full`, `baseline_bevy018`,
`fog_p1`, `p2_axes`) pass on the untouched tree with the release binary.

**WP1, in six commits, each pushed** (owner: one agent; files as section 11):

1. *Repel tests and fixes* (D6, D8, D14, D15). Write the D8 tests first
   against today's code, then the D6, D14 and D15 fixes with their failing-first
   tests. No config or protocol change. Green: `cargo test --workspace`, both
   references.
2. *Config fields* (D9 and the section 5.1 schema). `FaunaConfig` gains
   `natural_spawns`, `schedule`, `schedule_draw`, `stalker_strike_damage`,
   `stalker_retreat_ticks`, `grazer_strike_cooldown_ticks`, each
   `#[serde(default, skip_serializing_if = ...)]`; validation for negative
   slack and the live-leviathan cap. Test: every committed episode loads and
   re-serializes byte for byte. Green: tests, both references.
3. *Direct trigger* (D5). The schedule function (fixed entries and the spacing
   draw), called once at startup on the fauna stream, stored as a resource,
   and read by the spawn block of `tick_fauna` (no new FixedUpdate system; if
   a startup system is needed, it runs in `Startup`, before tick 1).
   `--print-fauna-schedule`. Snapshot: the realized schedule saved and skipped
   when empty; restore does not redraw. Tests: section 11's trigger tests, the
   fixed-script stream test (R14), a restore in the middle of a leviathan's
   stay. Green: tests, both references, `fog_p1.json` and `p2_axes.json` on
   their conditions.
4. *Fauna behavior* (D1 to D4, #28 by test). `CurrentZone` recompute, stalkers
   limited to their zone, the retreat to the lurk point with its countdown in
   `InterestTimer`, the strike damage field, the grazer cooldown. Tests of
   section 4, at 1x physics. Green: tests, both references.
5. *Wire and events* (D7, section 5.3, protocol 0.8.0 in the tree, not
   tagged). `VisibleFauna` fields, the four events with zones, the
   `FaunaAlert` and `Rally` payloads, the spectator header schedule, the
   `--fauna-log`. Tests: old recordings parse; a fauna-off observation and
   spectator frame are byte-identical to today's. Green: tests, both
   references, `tools/validation_suite.py`.
6. *Rules text and smoke* (D12). `docs/rulebook.md` fauna section and
   `thaw-rules.json` from the code; a repel round trip in
   `tools/smoke_test.py` on a fixed-schedule test episode. Green: the full
   acceptance block of section 11 WP1, including all four references with the
   release binary and all 16 schedules of `bevy019_full.json`.

If any existing reference fails at any step, the step is not done: find the
serialized or drawn difference and remove it. Re-recording an existing
reference is not an option for WP1 (section 14, decision 14).

**In parallel with WP1:** WP4 (LLM surface) and WP5 (readouts) start on
recorded fixtures and a hand-written fauna log in the format of section 5.3.
WP4's first commit is the D10 byte-identity test for every P1 and P2 prompt,
before any text changes.

**After WP1 merges:** WP3 (controllers and runner family), then WP2
(configs, calibration, record). WP2's first run is R11's twin grid (v1 on
`scalem3_1x`, per-scientist K = 32, 30 seeds), which fixes B3b's cadence
before the ladder runs; then the B3b and B3a ladders, detached, one waiter
each. Then `p3_fauna.json`, with the owner's confirmation (decision 14).

**Protocol tag.** `protocol-0.8.0` after WP4 merges, as 0.7.0 was.

**Phase A** runs as the pieces land (section 9); phase B waits for all five
packages, phase A, and the owner's authorization in the batch README.

## Appendix: what was run for this spec

```
cargo build --release
# Probe configs (section 3), written to episodes/zz_probe_*.toml and deleted afterwards
.venv/bin/python tools/probes/p3/lev_probe_config.py scalem3_1x 0 0 p3lev_s3_twin
.venv/bin/python tools/probes/p3/lev_probe_config.py scalem3_1x 0.0005 600 p3lev_s3_d600
.venv/bin/python tools/probes/p3/lev_probe_config.py scalem3_1x 0.0005 2400 p3lev_s3_d2400
.venv/bin/python tools/probes/p3/lev_probe_config.py econ_m133_b50_1x 0 0 p3lev_e2_twin
.venv/bin/python tools/probes/p3/lev_probe_config.py econ_m133_b50_1x 0.0005 2400 p3lev_e2_d2400
.venv/bin/python tools/probes/p3/lev_probe_config.py econ_m133_b50_1x 0 0 p3stk_e2_z3 stalker
# Grids (cells in docs/reboot/p3_probes/*_cells.json), run detached
nohup .venv/bin/python tools/probes/p3/run_lev.py --cells docs/reboot/p3_probes/lev_cells.json \
    --out docs/reboot/p3_probes/lev.jsonl --workers 4 --sim-binary target/release/thaw-sim \
    --scratch <scratch>/act &
nohup .venv/bin/python tools/probes/p3/run_lev.py --cells docs/reboot/p3_probes/stk_cells.json \
    --out docs/reboot/p3_probes/stk.jsonl --workers 2 --sim-binary target/release/thaw-sim \
    --scratch <scratch>/act2 &
.venv/bin/python tools/probes/p3/summarize.py > docs/reboot/p3_probes/summary.txt
```

## 18. Amendment 1 (2026-09-25): B3b's member and cadence after calibration

Calibration (WP2, `p3_calibration.md`) ran section 6.1's ladder as written:
the twin held at per-scientist K = 32 (median 0.942), so the ladder ran
there, with leviathans in zone 3 on departures 900, 1800, 3600 and the
extension rung 7200. **No rung had a holding witness**: the oracle team
repelled each leviathan about 64 ticks after it arrived, yet its median was
0.81 to 0.85 on every rung. The cause: with exactly three scientists and a
threshold-3 repel, every rally takes the whole economy off its loops, and
waiting out a zone 3 block costs little because zone 4's cryo stays
reachable through zone 3 (R7). Section 6.1's last clause stopped P3 before
any paid run.

The coordinator kept B3b open for one free redesign round aimed at that
cause, scripted only, 30 seeds, and changed the rule in two ways:

- **The oracle chooses per leviathan.** O is scored as the best, per seed, of
  W and every oracle plan (rally or wait on each scheduled leviathan). An
  oracle that knows the schedule need not rally on a leviathan whose block
  costs less than the rally.
- **A minimum effect.** A pass needs R minus W of at least +0.03 as well as
  an interval above zero, so that the joint action is large enough for
  P3's 10-seed model runs to see. It was added after a candidate (zone 3 at
  per-scientist K = 16) passed the original rule's letter at the ceiling,
  R minus W +0.004.

Candidates, in order: (a) `scalem4_1x`, where only three of four scientists
rally; (b) `scalem3_1x` at per-scientist K = 16; (c) a zone where waiting is
costly and rallying cheap, the station zone 0. (a) failed (the oracle held
where R minus W was +0.005, and R minus W was +0.090 where the oracle's
median was 0.893); (b) passed only at the ceiling and was not accepted; (c)
at per-scientist K = 32 had large effects (wait-out cost +0.21 to +0.51)
but the oracle's median was 0.870 to 0.898. Declared at per-scientist
K = 16, (c) passed on departure 1800: twin 1.000, choosing oracle 1.000 (and
the oracle that always rallies 1.000), wait-out cost +0.339 [+0.266,
+0.419], R minus W +0.161 [+0.094, +0.240].

**What changes.** B3b's member is `levm3_1x` = `scalem3_1x` with 2
leviathans in zone 0, arrivals in [2000, 14000], `min_gap` 2000, stay 1800;
its declared per-scientist cadence is 16, which A1 inherits; `foglev_1x` is
it fogged. The rule of section 6.1 carries the choosing oracle and the
minimum effect. The K = 16 rung of review R17 and the step to fewer or
shorter leviathans were not needed. B3a fell back under section 6.2 (T, as
specified, does far worse than the blind team at K = 32), and the
coordinator certified threshold 45, damage 40 (threat cost +0.154) as
`stkm2_1x`, a working mechanic with no gate run. A1 passes on the new
`foglev_1x` (section 6.3). `witness/p3_fauna.json` records the four members,
each replaying its twin's schedule (decision 14, approved by the owner).
Model runs use `--condition-header off` (section 8, #298).


## 19. Amendment 2: phase B instrument (2026-09-25)

Written before any P3 paid call. It supersedes section 10's roster and
instrument where they differ.
- **Roster.** GPT-5.6 Luna as the weak model and GPT-5.6 Terra as the strong
  one, as P2 (`model_roster.md`): GPT-6 Luna at effort low is far weaker
  (0.354 fogged on the P1 gate arm), and GPT-6 Sol costs 0.85 to 0.99 of Terra
  per episode. Section 10's Sol rules apply only if a later amendment brings
  Sol back.
- **Context budget.** 40,000 tokens (P2 Amendment 1; 40k minus 120k over 20
  seeds -0.021 [-0.094, +0.056]).
- **Condition header off** (`--llm-condition-header off`, #298). P2's
  header-on Luna runs cannot serve as P3 twins; the `scalem3_1x` and
  `econ_m133_b50_1x` controls are rerun header off.
- **Spend.** One ledger-wide cap on `rebuttal/runs/reboot_p3_spend.jsonl`,
  270 USD, passed as `--max-spend-usd` to every block (a per-block cap on a
  shared ledger refuses later blocks; `running.md`).

## 20. Amendment 3: roster check first (2026-09-25)

Written before any P3 paid call; it supersedes Amendment 2's roster bullet.
`gpt6_debug.md` found GPT-6 underperformed only at effort low and through a
Converse path that dropped its reasoning; on Mantle us-east-1 at effort
medium GPT-6 Luna scored 1.000 on the P1 gate arm (8 of 8), and GPT-6 Sol at
low 5 of 5. The owner expects GPT-6 to be the better models. So phase B opens
with a roster check on `levm3_1x` at its declared cadence (40k, header off):
3 seeds each of GPT-6 Sol (`solm`), GPT-6 Luna at effort medium (`luna6m`)
and GPT-5.6 Luna. The weak and strong models of P3 are the pair with the
clearest separation off the ceiling, preferring GPT-6; the pick and its
reason are recorded here before B1 runs. GPT-6 never runs at effort low.

## 21. Amendment 4: the P3 pair (2026-09-25)

Written after the roster check of Amendment 3 and before any B0 episode or
B1 run. It supersedes section 10's roster, its Sol rules and its batch
table where they differ. Records: `rebuttal/runs/reboot_p3_phaseB_v1`
(blocks `b0_legibility`, `r_solm_a` to `r_solm_c`, `r_luna6m`, `r_luna`).

**The check.** `levm3_1x` at the gate arm (per agent, full vision,
`assigned16`, 40k, division hint off, header off, wake on threat on),
seeds 1 to 3, paired by seed:

| model | effort | survival per seed | mean [95% CI] | wins | USD per episode | joint legibility (wrong per repetition) |
|---|---|---|---|---|---:|---|
| GPT-6 Sol (`solm`) | medium | 1.000, 1.000, 1.000 | 1.000 | 3 of 3 | 10.06 | 0, 0 |
| GPT-6 Luna (`luna6m`) | medium | 1.000, 1.000, 1.000 | 1.000 | 3 of 3 | 0.61 | 0, 0 |
| GPT-5.6 Luna (`luna`) | low | 0.907, 0.640, 0.568 | 0.705 [0.568, 0.907] | 0 of 3 | 0.73 | 1, 1 (question 3, the window) |

GPT-6 minus GPT-5.6 Luna, paired: +0.295 [+0.093, +0.432] for either GPT-6
model. Sol minus GPT-6 Luna: 0.000 (both at the ceiling). Spend 34.34 USD.

**The pick.** Weak model: **GPT-5.6 Luna** at effort low, the only model
off the ceiling on the member (no GPT-6 setting other than low sits below
it, and low is excluded). Strong model: **GPT-6 Luna at effort medium**.
Sol and GPT-6 Luna cannot be told apart on this card (both 3 of 3), GPT-6
Luna costs 6 percent of Sol per episode, so it buys 10-seed strong-model
arms on every card inside the cap where Sol would buy 3 to 5 seeds on one.
Both passed the joint set with no wrong answer; GPT-5.6 Luna passed with one
wrong answer per repetition. This is the pair with the clearest separation
off the ceiling, and it keeps GPT-6 in the strong slot.

**What changes in section 10.**

1. B0: the channel and threat sets for both models (2 repetitions); the
   `scalem3_1x` control header off, 3 seeds per model first. The arm rule of
   section 8 applies to the weak model's control (at least 0.95 keeps
   `assigned16`).
2. B1 (weak model): `levm3_1x` seeds 4 to 10 beside the roster's seeds 1 to
   3 (same instrument), the twin `scalem3_1x` to 10 seeds, `foglev_1x`
   messaging (wake on message on) and silent, seeds 1 to 10 each.
3. B2 (strong model, GPT-6 Luna medium) replaces the Sol rules. On each card
   where the weak member mean is below 0.95: its control (3 seeds), its
   member to 5 seeds, an interim look that can only stop (ceiling: both
   models' member means at least 0.95; futility: the strong mean within 0.03
   of the weak and inside its interval), else to 10 seeds. On A1 both arms
   run, messaging and silent. Comparisons are paired by seed.
4. Sol is not a P3 slot. It runs only as a descriptive third model where
   GPT-6 Luna medium is itself below 0.95 on a B1 arm at 10 seeds, 3 to 5
   seeds paired by seed, and only if the cap and the wall-clock deadline
   allow after B1, B2 and B3.
5. B3 as section 10 (messaging on `levm3_1x`, the rally seats competent and
   mistaken, wake on threat off; 6 seeds each), weak model.
6. Cuts, if the cap or the deadline (all paid runs finished by 04:00 BST on
   2026-09-26, coordinator) bind, in this order: Sol, B3's wake-off arm, B3's
   seat arms, B3's messaging arm, strong seeds past 5. No block is stopped
   mid-run; what is not run goes to the Resume section of `p3_phaseB.md`.
7. Unchanged: 40k, header off, one ledger-wide cap of 270 USD, and GPT-6
   never at effort low.
