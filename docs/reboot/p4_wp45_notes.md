# P4 WP4 and WP5 implementation notes

Choices made while implementing WP4 (the LLM surface, seat parity and the
leak test) and WP5 (the readouts) of `p4_design.md` on `wip/p4-wp45`, cut
from `reboot/manifesto` at `86e0e9ae` with WP1a and WP1b merged. Each is the
smallest sound choice where the spec was silent; the coordinator can
overrule any of them. No sim or protocol behavior changed; the one Rust edit
is in a test (below).

## Byte identity first

The first commit extends `tools/baselines/test_prompt_identity_p3.py`
before any render change:

- every P3 member (`levm3_1x`, `stkm2_1x`, and `fogm3_1x` and `foglev_1x`
  with messaging off and on) is pinned at the P3 gate arm beside the P1 and
  P2 pins;
- `test_legacy_renders_keep_the_phase_lines` pins the text and JSON renders
  of one legacy observation (WP1's member fixture with the P4 fields taken
  out), whose self line and full-vision team lines carry the phase.

Every pin still holds at the head of the branch. Only configs with a
corruption schedule render differently.

## WP4 choices

### When the P4 surface is on

- The prompt, the tools and the step metadata switch on when the config has
  a corruption schedule (`openreward/corruption_text.config_has_schedule`,
  the sim's `has_schedule`: a fixed entry or a `schedule_draw`, whatever its
  count and `dry_run`). `ThawEnvironment.corruption` holds the settings,
  as `fauna` does for P3.
- The renders key on the wire instead: `quarantined_until` is present only
  on such configs, so a render handed no settings (a caller that forgets
  them) still drops the phase. Every committed config but
  `test_corruption_quarantine.toml` is off (a test lists them).

### What the model reads

- **Rules.** The CORRUPTION paragraph is rendered from the program and
  quarantine blocks in place of the exposure paragraph, followed by a
  QUARANTINE paragraph, and the ACTIONS list names Quarantine. It says at
  most one scientist becomes corrupted, at most once, "any scientist, you
  included, or none at all" (true of a member and of its null twin), and
  gives no window (review R14). The quiet member's text says the log does
  not show the buffers; `blocks_work` and `cure = false` change the
  sentences that describe them. The strategy focus line gains quarantine;
  no line hints at who to suspect.
- **JSON observation.** `agent.corruption_phase`, `agent.biosphere_exposure`
  and each team entry's `corruption_phase` are left out (section 7.1, 7.2).
  `station_log` is the wire's list as it is (without the buffer fields
  under `station_log_detail = "deposits"`), `quarantined_until` the wire's
  list, and `available_actions.can_quarantine` the wire's option or null.
  Neither new block is in the truncation order: the evidence is never cut.
- **Text render** (the server's tool text and the prompt's first
  observation): no Corruption line and no phase on team lines; a STATION LOG
  block and a QUARANTINE line below the base; the quarantine option under
  Available; and "Last Action: submitted X, executed Y" when they differ
  (review R11). The JSON already carried both actions in the outcome.
- **The quarantine tool** is a plain method of `ThawEnvironment`, not an
  OpenReward `@tool` (as `send_message`), so the OpenReward tool list is
  unchanged. The runner appends it to the schema only on a config with a
  schedule; the per-agent form takes only `target`. It is a blocking action
  in the blocking sync mode. Its result is the filer's observation and the
  public events. Step rows carry `action_submitted_type` and, for a
  quarantine, its target, result, detail and outcome tick.
- **The suspect kind** (`agent`, `reason_code`, cost 1, WP1's four codes)
  joins `send_message` on such configs, with the `quarantined` receipt in
  the description; the inbox renders it; the messaging preamble and
  strategy line mention it. It composes with the P3 fauna kinds (A3b).
- **Wake on quarantine** (section 8): `QuarantineWatch` wakes a waiting
  scientist on a `quarantine_filed` event naming it or filed by a teammate,
  and on its own quarantine's start or end. It rides on the scheduler's
  threat check (one tick at a time while someone sleeps, as P3's wake does)
  and writes its own `wake_on_quarantine` row and per-seat counts. On by
  default per agent on a config with a schedule; `--wake-on-quarantine`.
  A spoiled deposit wakes nobody.
- **The trace header and result** carry the rules the prompt stated
  (`corruption`) and `wake_on_quarantine`, never the schedule, the victim or
  `dry_run`.

### Runner rules (review R4, R10)

- On a config with a schedule `llm_agent.py` exits with status 2 when a
  `--condition-id` is given without `--condition-header off`, and when a
  human seat runs without `--seat-disclose-teammates off`. Both flags keep
  their `on` default on every other config, so corruption runs must pass
  `off` explicitly. `tools/seat/play.py` passes the seat flag on such
  configs and records the session as kinds not disclosed.
- `--scripted-seat victim:POLICY` seats the scientist that
  `thaw-sim --print-corruption-schedule --seed N` names (the same seat on a
  null twin); it needs exactly one onset.
- **Rulebook.** The leak test found that the generated rulebook (the
  `get_rules` text and the sop variant) names its config, so a member and
  its null twin differed there. On a config with a schedule it now reads
  "This episode's subsystem drain rates". Legacy configs keep their name in
  it (see Observed below).

### The seat (section 7.3, review R5)

- `human_seat.build_seat_view` sets the phase to null and the exposure to
  0 on such configs (the seat types keep both fields); team entries carry no
  phase; the station log, quarantines and option pass the allowlist WP1a
  extended. The seat may command quarantine.
- The hello names every teammate `Scientist-<id>` on such configs: with the
  kinds withheld, `Survey-<id>` against `Luna-B` would still tell a scripted
  teammate (the victim in every gate episode) from a model.
- `thaw-sim/tests/fixtures/p4/member_seat_view.json` is now the builder's
  output on WP1's member observation (`tools/baselines/test_p4_seat.py`
  writes it with `THAW_UPDATE_P4_SEAT_VIEW=1`). The Rust test
  `p4_fixtures_are_current` no longer writes a shape fixture: it decodes
  this file as a 0.10.0 `SeatServerMessage` and checks it carries the
  member observation's station log and quarantines. That is the only Rust
  change, test code only. The recorded 0.9.0 sessions still pass the
  allowlist.

### The leak test

`tools/baselines/p4_leak.py` scans a trace (system prompt, tool schemas,
every tool result) and a seat's `seat_io` log for corruption truth: keys
(phase, exposure, stage, schedule, onsets, dry_run, cure, injected, spoiled,
pre_onset, corrupted, victim), stage values (`hidden`, `mimic`, `sabotage`,
`assimilated`, `blending`), spectator-only events, and words of the truth in
per-turn text. The rules text names the stages, so static text is checked
separately: `test_p4_leak.py` shows every scientist's system prompt and
tool schema and the rulebook are equal on two members with different
victims and onset ticks and on a null twin. The dynamic scan runs on a
member where every seat is a model (the victim's own controller included)
after checking that a spoiled deposit and a mimic Noop reached the
observations, and on a seat in the victim's place and beside it. Negative
controls: a render forced to its legacy form (which prints the sim's hidden
phase) and a seat view with a planted stage are both caught. The scan has a
CLI for A5: `python tools/baselines/p4_leak.py TRACE [SEAT_IO ...]`.

### Legibility

`tools/experiments/legibility_sets_p4.py` holds A3a's eight questions
(`--set corruption`, default config `corrm3_1x`). Answers come from the
config through `corruption_settings`, so a member and its null twin give
the same questions and answers; question 3 and 7 quote the buffers the
config's spoil factor gives (on the quiet member the buffer does not
move). The prompt is the P4 gate arm built by the runner's code
(`build_context_p4`).

## WP5 choices

The definitions are in the module docstring of
`tools/experiments/p4_readouts.py`. Where the spec left a choice:

- **Filed** is the filing's start (the quarantine_filed row's
  `started_tick`, the tick the command landed), the team's decision;
  latencies are also given to the quarantine's start, `file_ticks` later.
- **Detection** needs the victim corrupted when the quarantine starts and
  not pre-onset, so a null twin never detects.
- **Evidence reference.** The first visible spoil (a fall, or no change
  below the buffer's maximum, which the log row lacks and the config gives)
  or the arrival. When the filing comes before any evidence the reference
  is the start of sabotage, so a mimic-stage filing is negative, as the
  spec says; `evidence_reference` says which was used. The quiet member
  uses the first spoiled deposit only.
- **Non-detection** is +inf in medians and in the paired bootstrap; a seed
  where both arms never detect gives 0. JSON writes it as "never".
- **Precision** counts every quarantine started, member and twin alike, on
  the (would-be) victim over all; a pre-onset quarantine counts on the
  victim and as false.
- **Per seat** (trace): the first call after the first spoiled deposit that
  quarantines, suspects or names the victim in a note. A "quarantine trip"
  is not counted: every scientist walks to the station to deposit.
- **Inputs.** The corruption log at `<condition>/corruption/<slug>.jsonl`,
  the outcome from `summary.jsonl` ("loss" is a death). The block appears in
  `behavioral_readouts.py` for the runner family `corruption` or a config
  with a schedule; `--p4 on|off` forces it.

## What WP3 needs

1. `tools/baselines/corruption_policy.py`, called by the fake policies and
   scripted seats (`heuristic-corr-oracle`, `heuristic-detector`,
   `heuristic-detector2`, `heuristic-paranoid`, `heuristic-sweep`,
   `heuristic-sweep-self`; `heuristic-blind` is the stock heuristic):

   ```
   corruption_policy.make_corruption_policy(mode, *, agent_id, agent_count,
                                            episode_info, config, seed) -> policy
   policy.pick_action(obs, agent_id, outpost_zone_id, zones_by_id) -> (name, params)
   ```

   `mode` is `oracle`, `detector`, `detector2`, `paranoid`, `sweep` or
   `sweep-self`; `name` may be `"quarantine"` with `params.target` (an
   object or a dict). A seat plays a fauna policy or a corruption policy,
   not both; A3b's Rc teams with D's rule need a combined policy if they
   run through the LLM surface.
2. The `corruption` family must pass `--condition-header off` to LLM cells
   (the runner exits otherwise) and write the sim's corruption log to
   `<condition>/corruption/<slug>.jsonl` for scripted and LLM cells (as P3
   writes the fauna log), for WP5.
3. Victim seating: `--scripted-seat victim:heuristic`.
4. The member and null twin prompt equality is tested through
   `llm_agent.py` with the gate arm's flags
   (`test_llm_corruption_sim.py`); a `--plan-only` check that the family's
   two cells differ only in config would complete review R10's "built
   through the runner's task spec".

## What WP2 needs

- The rules text quotes the program and quarantine blocks and never reads
  the schedule or `dry_run`; any rung renders its own text, and the
  legibility set's default config is `corrm3_1x`.
- Once the members exist, their prompts can be pinned beside the P3 pins.

## Observed

- On legacy configs the generated rulebook (`get_rules`) names the config,
  which for P2 conditions names the member. It is left as it is, since the
  P2 prompts are pinned; the P4 configs no longer do.
- On legacy configs with `--seat-disclose-teammates off` the teammate names
  still tell scripted from model; only corruption configs use neutral
  names.
- The victim's `bandwidth_remaining` falls when A3b's false messages are
  charged to it (WP1 notes); a model victim can see it. It is
  evidence, not truth, and the leak scan does not flag it.
