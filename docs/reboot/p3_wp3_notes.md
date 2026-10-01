# P3 WP3 and WP2 implementation notes

Choices made while implementing WP3 (scripted fauna controllers and the
runner family) and WP2 (configs, calibration, witness record preparation) of
`p3_design.md`, where the spec was silent or needed a small correction. Each
is the smallest sound choice; the coordinator can overrule any of them. The
calibration itself is recorded in `p3_calibration.md`.

## WP3: the controllers (`tools/baselines/fauna_policy.py`)

- **One policy object, per-scientist knowledge.** `heuristic_agent` builds
  one `FaunaPolicy` for the team; each scientist has its own knowledge store
  (what it saw, or was told), so a scientist never acts on a teammate's
  observation. `--fog-memory shared` gives the whole team one store (the free
  ceiling of section 6.3). The fake-policy seats of WP4 build one object per
  seat through `make_fauna_policy`, with the interface of
  `p3_wp45_notes.md`.
- **Blind builds nothing.** `--fauna-policy blind` (the default) constructs no
  policy, so every run without the flag is byte for byte as before. Every
  other policy is the stock heuristic exactly on a config without fauna: the
  sim-backed test compares the action logs of v1, blind, avoid and rally (and
  v2 against threat) on the Tight economy.
- **The observation feed.** The policy reads every observation the bridge
  receives (the fog memory's listener feed), so sightings and the stationary
  count between decisions are kept.
- **Taking a scientist back (`wants_interrupt`).** The scripted runner never
  re-decides a scientist while its move, gather or process is in flight. A
  fauna policy may now release one early: a move that a rally overrides (the
  leave tick has come and the move is not to the leviathan's zone), a move to
  a zone that is now blocked, a gather under a hunting stalker, or a comms
  scientist with an alert due and a teammate in range. The released
  scientist still waits for its own command slot (the K gate).
- **A scientist on a route cannot turn back.** The sim moves a scientist on a
  route to the zone it is heading for (`apply_movement_on_route`), so travel
  time on a route is measured through that zone, read from the velocity.
  A rallying scientist before its leave tick therefore starts no trip that
  would bring it to the leviathan's zone after the rendezvous (it waits
  instead); without this rule the first probe had two of three scientists
  leave for zone 1 a few ticks before the leave tick and arrive 500 ticks
  late.
- **Camping has an energy budget.** R repels back to back in the zone
  (section 7) only while its energy covers the wait until the rendezvous
  plus two repels; a scientist caught in the zone at the spawn steps out and
  comes back. At the rendezvous itself this is the spec's rule (repel while
  one more repel is affordable).
- **Leaving for a rally.** A scientist goes at its leave tick when it has the
  energy for the trip and two repels and is not below the heuristic's 20
  percent threshold; one that can deposit does so first (one tick).
- **The oracle.** O reads `thaw-sim --print-fauna-schedule` once per episode,
  plans each rally so the team is in the zone 40 ticks before the spawn (a
  scientist commanded every K ticks may leave late), and waits there. It keeps
  working the zone until the spawn: an earlier draft blocked the zone from
  T_rally before the spawn, which only cost work, since a scientist in the
  zone is already where the rally will be. "Does not start a trip that the
  spawn would block" is the no-late-trip rule, looking twice T_rally ahead.
- **Give up.** R and O give up on a leviathan that departs before the
  rendezvous plus one repel (section 7); the ladder's departures are all long
  enough that this never fires on them.
- **Comms (A1).** A scientist that sees a leviathan queues a broadcast
  `FaunaAlert` and a `Rally` naming the common-knowledge rendezvous; one that
  learns of it from a message queues one relay of the `Rally` and an `Intent`
  with its travel time. They go out on decision turns within the bandwidth,
  only with a teammate in range, before the fog controller's own sightings
  and claims (which plan within what is left). A recipient of a `Rally`
  derives the spawn and departure from the rendezvous and the configured
  departure; an alert alone blocks the zone for at most one departure time.
- **Deaf.** A deaf scientist plays the base heuristic unchanged, so it still
  repels whenever it stands in a leviathan zone, and reads no fauna message.
- **B3a's base is v2.** Section 7 says every controller is v1-based, but
  section 6.2 runs B (the fauna-blind team) and its twin under v2, so T and
  TO are v2-based to make T minus B a comparison of one rule. The runner's
  B3a cells are `heuristic_v2`, `heuristic_threat` and
  `heuristic_threat_oracle`, all with `--lane-assignment`.
- **T's rules.** T leaves a den zone when a stalker there targets it
  (hunting or attacking), and does not start a gather that would carry its
  stationary count (ticks since its position last changed) past the
  threshold while a stalker is in view in its zone. Leaving means what the
  base would do with the den zone's nodes out of reach (take the load home,
  or fetch the raw elsewhere), else the outpost. TO adds the den zones from
  the schedule; under full vision a stalker is always in view, so TO and T
  see the same thing (as section 6.2 expects).
- **Mistaken and deaf teammates.** B3b's are scientist 2 (section 6.1), B3a's
  scientist 1 (section 6.2), at 0.03 on the tick schedule with P1's 64
  nominal ticks per turn.

## WP3: the runner family (`run_level_matrix.py --family fauna`)

- Levels S3 / LEV (B3b), E133B50 / STK (B3a), FOGM3 / FOGLEV (A1), the
  members conditional on their configs. The base controller is the stock
  heuristic only: the members have no DP schedule of their own.
- Every cell of the family, scripted or LLM, has the sim write its fauna log
  to `<condition>/fauna/<slug>.jsonl` (through `THAW_SIM_EXTRA_ARGS`, after
  any flags already there), where `p3_readouts.py` reads it. Heuristic cells
  also write the action log.
- Every earlier family enumerates byte for byte as before (digests in
  `test_run_level_matrix.py`).

## WP2: configs and witness

- **No member is committed before its rule accepts a rung.** `levm3_1x`,
  `foglev_1x` and `stkm2_1x` are built from `LEV_RUNG` and `STK_RUNG` in
  `tools/levels/p3_fauna_configs.py`, which stay None until the calibration
  accepts a rung. `fogm3_1x` needs no rung and is committed.
- **The fog members keep the map's messaging budget.** `foglev_1x` and
  `fogm3_1x` set only `perception_range = 60` and `perception_noise_range =
  10000`. P1's fog members also refill one unit every 10 ticks; section 6.3
  and the A1 legibility set state a 10-unit budget refilling 1 per tick, so
  the three-scientist map keeps its own.
- **`--replay-schedule-of`.** A member may replay its twin's exhaustive
  schedule only if its config differs from the twin's in nothing but the
  fauna trigger and stalker fields and the two perception fields. The replay
  uses the twin's overrun tolerance and the divergence policy "report", since
  a schedule planned without the leviathan may lose on the member and the
  gate policy would exit 1 and fail the record. `fogm3_1x` replays
  `scalem3_1x`'s schedule and matches its outcome, metrics hash and score
  hash exactly; its snapshot hashes differ, as `frontfog_1x`'s did, because
  perception is saved state.
- **Calibration grids** run through `tools/probes/p3/run_calib.py` on
  uncommitted candidate configs (`p3_fauna_configs.py candidate`), keeping
  one compact row per episode and no logs; the rules are
  `p3_fauna_configs.py lev-rule` and `stk-rule`.

## The B3b redesign round and A1 (2026-09-25)

- **Rally subsets.** On a team larger than the repel threshold only the
  threshold's lowest ids answer a rally, so the rest stay on the economy
  (candidate (a), `scalem4_1x`).
- **Oracle plans.** `--oracle-plan` gives the oracle R (rally) or W (wait)
  per scheduled leviathan; `lev-rule --choosing-oracle` scores O as the best
  of W and every plan per seed, and `--min-effect` adds the coordinator's
  +0.03 minimum on R minus W.
- **Fixes found on the way.** After its leave tick a scientist that cannot
  rally may go home; a scientist that missed a rally (more than one repel
  window past the rendezvous, with no count it could still join) does not
  go alone; the fauna policy has the last word over the fog controller's
  exploration (`filter_decision`), which had overridden the no-late-trip
  rule; and a comms message no longer releases a scientist's move early.
  The first two did not change any full-vision R result; they matter under
  fog.
- **Dens.** Threat teams remember the den zones they have seen or been
  struck in, and with comms alert them (`FaunaAlert` with `fauna_type`
  stalker). This was built for A1's fallback on the stalker member, which
  was not needed once B3b had a member.
- **The accepted member** puts the leviathans in zone 0. Section 6.1's
  text, its legibility answers 5 and 6, and A1's distances assume zone 3;
  the WP4 checker computes answers from the config, but the spec text and
  the example answers are the coordinator's to update.
