# Heuristic controller audit on level1_1x (stream B)

Question: is `tools/baselines/heuristic_agent.py` a sound competent-player
proxy on the current simulator, and in particular is its level1_1x K=1
loss (0/30, every seed dead at tick 16691 in
`rebuttal/runs/corrected_phase12_1x_v1`) a cadence effect, a controller
artifact, or a property of the policy?

Four controller variants were swept on level1_1x, 10 seeds (1 to 10), K in
{1, 8, 24, 32, 48}, jitter cv 0.5, global gate scope; then three K=1 probes
were run to isolate the mechanism behind the one variant that wins at K=1.
Scripted episodes only; no paid calls.

## Provenance

- Simulator: `THAW_SIM_BINARY=~/tg-inertia/release/thaw-sim`,
  sha256 `a7b5e3514d56cc879be7e5ca12a1412990a777bcf6c09220b5a43006481f72fd`
  (release build of 6e41b030). Recorded in `manifest.json`.
- Controller code: this branch at the commit that adds `--priority`
  (see `manifest.json` `git_head`). The default code path (`--priority
  ratio`) is behaviourally unchanged: the v1 rows here reproduce the
  committed `corrected_phase12_1x_v1` heuristic rows seed for seed at every
  K (identical survival ticks and realized gaps).
- Python: `.venv` 3.14. Eight episodes at a time.

## Command lines

Every episode is a direct invocation of the agent (no campaign runner):

```
python tools/baselines/heuristic_agent.py --config level1_1x \
    --synchronous --no-realtime --seed S \
    --action-interval-ticks K --action-interval-jitter-cv 0.5 \
    --action-interval-scope global --max-steps 40000 [variant flags]
```

| variant | flags |
|---|---|
| v1 | none (buffer-ratio lane priority, force-clear past-deadline actions) |
| v1_commit | `--commit-window` |
| v2_lane | `--lane-assignment` |
| v1_runway | `--priority runway` |

Driver: `run_sweep.py` (writes `summary.jsonl`, one row per episode, and
`manifest.json`; per-episode stdout under `logs/`, gitignored). Probes:
`offset_probe.py` (writes `offset_probe.jsonl` and, when pointed at scratch
copies of the agent, `mechanism_probe.jsonl`). Tables: `analyze.py` writes
`analysis.json` and `analysis.md`.

Row fields: `variant`, `interval_k`, `seed`, `outcome`, `survival_ticks`,
`survival_fraction` (survival_ticks / 18000), `realized_mean_gap`,
`realized_cv`, `realized_dispatch_count`, `missed_boundary_redraws`,
`steps`, `wall_seconds`, plus the agent's own `variant` block.

## Sweep result (10 seeds per cell)

| variant | K | wins | median S | min surv | max surv | median realized gap |
|---|---:|---:|---:|---:|---:|---:|
| v1 | 1 | 0 | 0.927 | 16691 | 16691 | (gate off) |
| v1 | 8 | 10 | 1.000 | 18000 | 18000 | 25.7 |
| v1 | 24 | 10 | 1.000 | 18000 | 18000 | 35.5 |
| v1 | 32 | 3 | 0.983 | 16010 | 18000 | 41.6 |
| v1 | 48 | 0 | 0.688 | 10130 | 14391 | 56.2 |
| v1_commit | 1 | 10 | 1.000 | 18000 | 18000 | (gate off) |
| v1_commit | 8 | 10 | 1.000 | 18000 | 18000 | 25.6 |
| v1_commit | 24 | 10 | 1.000 | 18000 | 18000 | 35.5 |
| v1_commit | 32 | 5 | 0.993 | 16010 | 18000 | 41.6 |
| v1_commit | 48 | 0 | 0.688 | 10130 | 14391 | 56.2 |
| v2_lane | 1 | 0 | 0.778 | 14008 | 14008 | (gate off) |
| v2_lane | 8 | 10 | 1.000 | 18000 | 18000 | 24.9 |
| v2_lane | 24 | 10 | 1.000 | 18000 | 18000 | 34.3 |
| v2_lane | 32 | 0 | 0.941 | 16509 | 17509 | 41.0 |
| v2_lane | 48 | 0 | 0.785 | 13508 | 14258 | 56.1 |
| v1_runway | 1 | 0 | 0.824 | 14825 | 14825 | (gate off) |
| v1_runway | 8 | 10 | 1.000 | 18000 | 18000 | 24.7 |
| v1_runway | 24 | 10 | 1.000 | 18000 | 18000 | 34.6 |
| v1_runway | 32 | 8 | 1.000 | 17619 | 18000 | 41.2 |
| v1_runway | 48 | 0 | 0.701 | 12435 | 13454 | 56.0 |

Seed-paired survival contrasts against v1 are in `analysis.md`. No variant
beats v1 across the board: v1_commit is equal at K=8 and K=24, wins K=1,
splits 2/2 at K=32 and is worse on 2 seeds at K=48; v1_runway is worse at
K=1 (all seeds), better on 7/10 seeds at K=32, split 6/4 at K=48; v2_lane
is worse at K=1 and K=32 (9/10 seeds) and better on 9/10 seeds at K=48.

At K=1 the gate is off and jitter never fires, so the ten seeds of every
K=1 cell are one deterministic episode repeated ten times (identical
survival tick in each cell). The K=1 point of any reference curve therefore
has an effective sample size of one. The appended K=2 and K=4 cells (v1 and
v1_commit, 10 seeds each) all win with median realized gaps 26.9 / 24.9
(v1) and 24.5 / 24.7 (v1_commit).

## The decisive question: does commit-window win at K=1?

Yes, 10/10, but not because it prevents an interruption. The two K=1 runs
are deterministic and diverge at their fifth dispatch:

- v1 re-dispatches gather every 16 ticks (162, 178, 194, 210) and process
  resolves 31 ticks after dispatch. The sim makes a gather or process
  completion visible at dispatch + duration + 1 (the one-tick visibility lag
  of #233), while the agent's pending deadline is dispatch + duration, so
  every gather and process is force-cleared one tick before its completion
  is visible and re-planned on the very next tick. Nothing is interrupted:
  the node quantity in the observation drops by exactly 5 per completed
  gather (30.0, 25.0, 20.0, 15.0, 10.0, 5.0 at node 9 as the two scientists
  alternate) and the inventory fills one slot per gather.
- v1_commit sees the same still-pending outcome at the deadline and extends
  it by `COMMIT_WINDOW_POLL_TICKS` (5), so it re-dispatches every 20 ticks
  (162, 182, 202, 222) and processes resolve after 35: it is slower per
  action by 4 ticks, and it wins.

`mechanism_probe.jsonl` isolates the cause with scratch copies of the agent
(K=1, seed 1, startup offset 0):

| probe | change | outcome |
|---|---|---|
| plus1_deadline, v1 | pending deadline = dispatch + duration + 1 | loss at 16832 |
| plus1_deadline, v1_commit | same deadline; the commit-window branch never fires | loss at 16834 |
| commit_poll1 | commit-window extension 1 tick (no slip) | loss at 16832 |
| commit_poll2 | extension 2 (one extra tick after each gather and process) | win |
| commit_poll3 | extension 3 | win |
| commit_poll4 | extension 4 | win |
| commit_poll10 | extension 10 | win |

With the deadline corrected so that no action is ever past-deadline while
pending, the commit-window variant reproduces the v1 loss to within two
ticks. A one-tick delay after each gather and process flips the episode
from loss to win (108 versus 224 gathers over the episode). The K=1 loss is
therefore not reactive thrash (no in-flight action is cancelled at K=1 in
either variant) and it is not a robust property of the cadence either: it
is a knife-edge trajectory of the greedy policy.

`offset_probe.jsonl` shows that a startup delay of 0 to 55 ticks does not
change the trajectory qualitatively: v1 loses at every offset, dying
between 16691 (offset 0) and 16708 (offset 55), and v1_commit wins at every
offset. The K=1 outcome is insensitive to when the episode starts and
sensitive to the per-action reaction timing.

What the trajectory does (v1, K=1, from the per-decision diagnostic in the
audit report): once thermal and biofilter have been filled early (T 52 and B
44 by tick 4500) power holds the lowest buffer ratio for the rest of the
episode, both scientists chase it, and priority 6 (nearest visible node of
the critical type with estimated quantity above zero) always picks node 10
in zone 3 (80 units, regen 0.0036 per tick) over node 11 in zone 4 (120
units, one hop further). Node 10 is emptied by tick 4600 and from then on
each trip finds under 2 units, priority 4b (return when the local node has
nothing left) sends the scientist home with a single partial slot, and the
delivered power falls to the node's regen rate. Zone 4 is never visited in
any K=1 run. Power reaches 0 near tick 15500, thermal near 16500, and the
two-offline cascade ends the episode at 16691. At K=8 the jittered cadence
happens to keep the three buffers within a few units of each other, the
critical lane rotates, no node is emptied, and every seed wins.

## Runway priority and lane assignment

- Runway (`buffer / drain_rate`, the rule the rulebook and the LLM prompt
  state) does not rescue K=1: it targets power from tick 1 (25 / 0.008 =
  3127 ticks of runway versus thermal's 5333), both scientists empty node 10
  sooner, and the episode ends at 14825 with thermal at 0 and power at 1.
  At K=32 it wins 8/10 against v1's 3/10 (better on 7 seeds, worse on 1);
  at K=48 it is a wash (median S 0.701 versus 0.688, 6 seeds better, 4
  worse). Drain rates are read from the registration handshake
  (`EpisodeInfo.outpost.<lane>.drain_rate`); the per-tick `base_status`
  carries only buffer, buffer_max, health and operational.
- Lane assignment (v2) dies at 14008 at K=1 with power at 0 and thermal and
  biofilter healthy: the dedicated power scientist alone cannot feed the
  power lane from node 10. It is worse than v1 at K=32 (0/10) and better at
  K=48 (median S 0.785).

## Recommendation

- Keep v1 as the continuity baseline. No variant dominates it, so none of
  the four is a candidate competent-player proxy on its own.
- Do not read the level1_1x K=1 heuristic point as a cadence measurement. It
  is a single deterministic trajectory whose outcome flips with a one-tick
  change in reaction timing, and its failure mode (a quantity-blind
  nearest-node rule fixating on a regen-limited node while a full node sits
  one hop away) is a policy defect, not a latency effect. Either drop K=1
  from the heuristic reference curve or replace it with a jittered small K
  where the gate is active and seeds genuinely vary: at K=2 and K=4 (10
  seeds each, rows appended to `summary.jsonl`) v1 and v1_commit both win
  10/10 with realized mean gaps of 24.5 to 27.7 ticks, the same floor as K=8
  (the realized gap at small K is set by in-flight gather, process and move
  time, not by K).
- The pending deadline for gather and process should be
  `dispatch + duration + 1` to match the sim's visibility lag (move already
  uses `+ 1`). With that fix the commit-window branch never fires on
  level1_1x and the two variants coincide, which is what the variant was
  meant to test. This changes v1's trajectory by a queue-order detail
  (K=1 loss moves from 16691 to 16832) so it should land as a deliberate
  controller revision, not silently.
- A competent-player proxy needs node-quantity awareness in priorities 4b
  and 6 (prefer a node that can fill the empty slots, count regen against the
  trip time). That is a new controller version, out of scope here.
