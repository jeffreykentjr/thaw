# P3 WP4 and WP5 implementation notes

Choices made while implementing WP4 (the LLM surface) and WP5 (the
readouts) of `p3_design.md` on `wip/p3-wp45`, in parallel with WP1 on
`wip/p3-wp1`. WP1's wire fields, events and fauna log were not merged, so
both packages were built on recorded fixtures, a hand-written fauna log and
the design probe's construction (a thawed zone 3 with the natural leviathan
roll). Each choice below is the smallest sound one; the coordinator can
overrule any of them.

## What depends on WP1, to check once it merges

1. **VisibleFauna 0.8.0 field names.** The observation, the step rows and
   the wake detector read `departs_in_ticks`, `repel_points`,
   `repel_window_remaining` and `strike_ready` exactly as section 5.3 names
   them, plus the existing `fauna_id`, `current_zone`, `fauna_type`,
   `behavior_state` and `apparent_target`. Every one is optional: a 0.7.0
   wire renders as before. If WP1 names them differently, the change is in
   `openreward/observation.py` (`FAUNA_WIRE_FIELDS`, `_format_leviathan`),
   `openreward/server.py` (`repel_step_metadata`) and
   `tools/baselines/llm_agent.py` (`ThreatWatch`).
2. **FaunaAlert and Rally payloads.** `plan_message` sends
   `{"FaunaAlert": {"zone_id": z, "fauna_type": "leviathan"}}` (the kind as
   a lowercase string) and `{"Rally": {"zone_id": z, "at_tick": t}}`, at
   costs 1 and 2 (`FAUNA_MESSAGE_KIND_COSTS`, kept apart from the 0.7.0
   mirror `MESSAGE_KIND_COSTS`). If WP1 serializes `fauna_type` as an enum
   (for example `"Leviathan"`), the inbox reader already lowercases it, but
   the sent payload must match what the sim deserializes. The sim before
   WP1 does not deliver either payload, so
   `test_a_comms_rally_seat_sends_a_rally_and_reads_it_back` skips its
   read-back half until it does. `tools/test_message_cost_mirror.py`
   asserts 10 protocol variants; WP1 changes that count.
3. **Events.** The wake detector reads a `leviathan_repelled` event with a
   `zone` (section 5.3, review R16); the readouts' trace path reads events
   only through the fauna log. No other event name is
   read on the LLM side.
4. **The fauna log format.** Section 5.3 fixes what the log holds, not its
   field names. `p3_readouts.normalize_fauna_row` accepts the event type in
   `event`, `event_type` or `type`, the scientist in `agent`, `agent_id`,
   `scientist` or `target`, and the kind in `fauna_type`, `fauna_kind` or
   `kind`, with the aliases in `EVENT_ALIASES` (for example
   `fauna_struck`, `leviathan_repelled`, `leviathan_departed`,
   `repel_completion`). It expects one `repel_complete` row per scientist
   completion (with `counted` false for one that found no leviathan, D14),
   a `repelled` row with `contributors`, and `exhausted` and `recovered`
   rows. `hunt` and `disengaged` rows are used when present; without them
   hunts come from the trace's `apparent_target`, and exhaustion from the
   metrics log's energy. The hand-written logs are in
   `tools/experiments/fixtures/p3/`. Once WP1's log exists, a test should
   run the readouts on a real one.
5. **Where the fauna log lives.** The readouts look for
   `<condition>/fauna/<slug>.jsonl` beside `metrics/` and `traces/`. WP3's
   runner family should write it there (`--fauna-log`).
6. **`stalker_strike_damage` is in percent of max energy** (WP1's
   `FaunaConfig` doc comment). The prompt and the B3a legibility answer
   state the energy a strike takes, `damage / 100 * max_energy`.
7. **Unknown config fields.** The sim before WP1 ignores `natural_spawns`,
   `schedule` and `schedule_draw`, so a test config can carry a sentinel
   `schedule_draw` block for the leak test while the natural roll spawns the
   leviathan. On WP1's sim the same config also schedules; the leak test's
   assertions hold either way.
8. **The acceptance command of section 11** (`--fake-policy heuristic-rally
   ... --config levm3_1x`) needs WP2's `levm3_1x` and WP3's
   `fauna_policy.py`. Everything else in WP4's acceptance runs now.

## WP4 choices

- **When fauna is on.** `openreward/fauna_text.fauna_settings` reads the
  parsed TOML: a non-empty `schedule` or a `schedule_draw` (the direct
  trigger), or natural spawns on with a kind's gate off its off value
  (leviathan chance above 0, stalker biosphere threshold below 1 with a
  stationary threshold below 999999999, grazer noise threshold below
  999999). Every P0 to P2 config is off (a test lists them), so their
  prompts are byte-identical (the D10 pins in
  `tools/baselines/test_prompt_identity_p3.py`, taken at `0f023423`).
  Configs with natural fauna on do get the rendered text:
  `episodes/test_viewer_fauna.toml` and the legacy `episodes/demand/*`
  configs, none of which a current runner family uses.
- **What the fauna text states.** The threshold, window, duration and
  cost of a repel, the leviathan's damage per tick and departure time, the
  stalker's threshold, speed, strike, retreat and grace, and the grazer's
  strike and cooldown, for the kinds that are on, with a sentence naming
  the kinds that are not. It never states an arrival tick, a count or a
  leviathan zone. The rules it states include WP1's fixes (D2, D3, D6: a
  newer completion replaces the older one), so the text is right for the
  sim WP4 merges beside.
- **The P3 arm fields.** On a fauna condition the trace header and the
  result carry `fauna` (kinds, threshold, window, duration, departure
  times, scheduled) and `wake_on_threat`; the result carries per-scientist
  wake counts. Fauna-off runs keep their keys.
- **Wake on threat.** Per agent only; default on when fauna is on, off
  otherwise; `--wake-on-threat on|off` overrides. The detector
  (`ThreatWatch`) is an edge detector on the scientist's own observation,
  and the state a scientist had when it last decided counts as seen, so a
  leviathan already in view does not wake it later. While any scientist
  sleeps with the wake on, the scheduler steps the clock one tick at a time
  (a threat can start between landings); this costs more advance calls on
  fauna arms and changes nothing when the wake is off
  (`test_agent_scheduler.py`). A scientist that sleeps with `advance_ticks
  1` is woken by its schedule, not by the threat, so the wake count
  measures cut-short waits only.
- **Step rows.** On a fauna condition, any step whose latest outcome is a
  repel (the dispatch and the waits after it) carries `repel_zone`,
  `repel_result`, `repel_detail`, `repel_outcome_tick` and the leviathan's
  accumulator as the scientist sees it.
- **JSON truncation.** `visible_fauna` moved after `world` in the drop
  order. When it is dropped, every leviathan and every fauna targeting the
  reader stay, and `_truncated` names `visible_fauna_other`.
- **Fake policies and scripted seats.** `heuristic-avoid`,
  `heuristic-rally`, `heuristic-rally-oracle`, `heuristic-threat` and
  `heuristic-threat-oracle`, each optionally with `-mem` or `-comms` and
  then `-mis`. A `-mis` fauna seat can be the mistaken teammate with or
  without fog (the B3 error-survival arm is full vision), which the P1
  seats could not. `tools/experiments/run_level_matrix.py`'s own
  `SCRIPTED_SEAT_POLICIES` list is WP3's and is not extended here.
- **The legibility sets** are `joint` (B3b), `threat` (B3a) and `channel`
  (A1), graded by P2's rule. The prompt is the P3 gate arm: P2's arm
  (division hint off, 16 ticks per command) with messaging on and fog for
  the channel set. Section 8 calls the A1 messaging arm "the P1 gate arm on
  a fogged three-scientist map"; the P1 gate arm had the division hint on.
  If A1's arm keeps the hint, `build_context_p3` should pass
  `division_hint=True` for the channel set.

## The interface WP3's `fauna_policy.py` needs

`tools/baselines/heuristic_fake_policy.make_fauna_policy` imports it and
calls:

```
fauna_policy.make_fauna_policy(mode, *, agent_id, agent_count, episode_info,
                               config, seed, comms) -> policy
policy.pick_action(obs, agent_id, outpost_zone_id, zones_by_id) -> (name, params)
policy.outgoing(agent_id, obs) -> [SendMessage wire actions]   # optional
policy.receive(agent_id, entry)                                  # optional
```

`mode` is `avoid`, `rally`, `rally-oracle`, `threat` or `threat-oracle`;
`config` is the episode config name, for the oracle's
`--print-fauna-schedule`; `comms` is true for a `-comms` seat. `pick_action`
has `heuristic_agent.pick_action`'s contract and replaces it for the seat,
also inside `FogController.pick` under fog. `outgoing` returns FaunaAlert
and Rally messages (and may return Intents) as SendMessage wire actions;
they are sent one per turn ahead of the fog controller's own. `receive`
gets each inbox entry of kind `threat` or `rally` as the tool surface
renders it (`{"tick", "from", "seq", "kind", "zone", "fauna_type"}` or
`{..., "at_tick"}`). `tools/baselines/test_llm_fauna_sim.py` runs the
surface against a stub with this interface.

## WP5 choices

- **Definitions** are in the module docstring of
  `tools/experiments/p3_readouts.py`. Where section 6 left a choice: a
  repel is "started alone" when no teammate stands in the zone during its
  duration; a repeller's arrival is the start of the stay that holds its
  counting completion; waiting energy is read from the metrics log's energy
  when present, else modeled at the leviathan's damage per tick; a reaction
  is timed from a hunt when the log or trace shows one, else from the
  strike; a disengagement is a hunt with no strike on its target before the
  fauna's next hunt, unless the log has `disengaged` rows.
- **The rally-uptake placebo** is exact rather than sampled: the share of
  every (scientist, tick) pair, over every tick a leviathan holds its zone,
  after which the scientist moves toward that zone within 120 ticks.
- **The P3 block** appears in `behavioral_readouts.py` for the runner
  family `fauna` or a config with a fauna schedule, and `--p3 on|off`
  forces it. Every other run directory's report is unchanged.

## Observed while testing

- `test_assigned_latency_charges_every_command_exactly_n_ticks_per_scientist`
  in `test_llm_agent_per_agent.py` failed once while four other sim-backed
  suites ran at the same time on this machine, and passed on each of four
  reruns alone. It asserts exact tick offsets that depend on observations
  arriving in time; it looks load-sensitive rather than broken by this
  branch. The full suite passed (38 of 38) when run alone at the head.

## Re-pinned prompts: P2 Amendment 2 (2026-09-25)

P2 Amendment 2 (`docs/reboot/p2_design.md`) adds a node-regrowth line on
configs with a plague disaster and a processing-slot line on teams of more than
two scientists. The system prompt pins of `p2_deplete_1x`, `p2_scalem3_1x`,
`p2_scalem4_1x` and `p2_scale4_1x` in `test_prompt_identity_p3.py` were
re-taken; the old values are kept there as `PINS_BEFORE_AMENDMENT2`. No model
had run on those configs. Every other pin is unchanged. The P3 members with
three scientists (`fogm3_1x`, and `levm3_1x` when it lands) render the slot
line too.
