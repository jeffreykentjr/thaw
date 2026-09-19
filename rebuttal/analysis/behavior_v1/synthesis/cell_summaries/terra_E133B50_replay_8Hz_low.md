# Cell terra|E133B50|replay_8Hz|low

Units read: 1 (keeper-cell 0); wins 1/1; mean survival 1.000

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.node_reassign_prompt | 1.00 | 0.00 |
| COORD.idle_agent | 0.00 | 1.00 |
| COORD.role_split_lane | 1.00 | 1.00 |
| ERR.failed_precondition_any3 | 0.00 | 1.00 |
| ERR.stale_dispatch | 1.00 | 1.00 |
| META.mechanics_misbelief | 1.00 | 0.00 |
| META.mistake_admitted | 1.00 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| META.summary_capped | 0.00 | 1.00 |
| STRAT.batch4 | 1.00 | 1.00 |
| STRAT.multi_lane_trip | 1.00 | 0.00 |
| STRAT.preemptive_refill | 1.00 | 0.00 |
| TURN.observe_heavy | 1.00 | 1.00 |
| TURN.observe_loop | 1.00 | 1.00 |
| WIN.clean | 1.00 | 1.00 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 1 | 0 | 0 |
| R2 | 1 | 0 | 0 |
| R3 | 1 | 0 | 0 |
| R4 | 0 | 1 | 0 |
| R5 | 0 | 1 | 0 |
| R6 | 1 | 0 | 0 |
| R7 | 0 | 1 | 0 |
| R8 | 0 | 0 | 1 |
| R9 | 0 | 1 | 0 |
| R10 | 1 | 0 | 0 |
| R11 | 1 | 0 | 0 |
| R12 | 0 | 0 | 1 |

## Emergent codes

- EMG.terminal_safe_coast (1): near the horizon, controller intentionally stops productive dispatches once buffers are judged sufficient to survive without further gathering.
- EMG.output_slot_uncertainty (1): the model repeatedly notes uncertainty about which inventory slot a processed output lands in, guessing and inspecting rather than tracking deterministically.

## Instrument concerns (most frequent)

- (1) E.19 notes a no_tool_call event at t=12503 (model replied without a tool call), which may have cost simulated time without producing an acti
- (1) S.13 compaction summary is marked CAPPED at t=14783, truncating plan detail at a point where lane assignments were still being tracked.
- (1) The digest's step list is moved to a sidecar (per header 'compressed=X step list moved to sidecar'), so per-tick STALE flag detail behind th

## Metric ideas (normalized names, count)

- stale_basis_dispatch_rate (1)
- terminal_coast_onset_tick (1)

## Exemplars

### win: misc/econ-probe-s3-terra/econ_probe_s3-terra/terra_E133B50_replay_f3/s0_a1 (outcome win, survival 1.0)

The controller settled into a stable two-lane division early, with A0 running the power (crystal) lane and A1 running a mixed thermal/biofilter lane out of Z1, as stated explicitly in the compaction summary at t=12632 ('A0 is power courier: Z4 node11 CryoCrystal q=.8 → Z0 process/deposit FuelRods.'). Node depletion forced route changes, notably ore node 7 hitting zero at t=10224 ('node 7 (ore, Z1) depleted to 0.0'), after which A1 was later sent to Z2 for ore at t=16976 ('A1.C17 Z0>Z2 162t | gather x4 node9x4 ore 20u'). Mechanical friction appeared as stale-basis deposit failures at t=5867, t=5945, and t=13851, all traced to the model issuing deposits based on outdated observation snapshots (STALE basis flagged in each). The episode ended in a clean win at t=18000 with integrity never leaving 100 (t=19 floor 100.00), and the controller coasted through the final stretch, issuing a long observe-only run of 32 turns spanning t=17574 to t=17998 once it judged survival assured at t=17066 ('so survival is already assured even if both agents idle'). Overall the run shows heavy reliance on observe polling (dispatch=436 dispatch_all=436 observe=865) but no lane ever approached zero, with power bottoming out at 11.4/50 at the t=18000 milestone.

Notable failure (t=[5867, 13851]): Repeated failed_precondition deposit attempts caused by stale observation bases: A0 at t=5867 ('A0 deposit(target=0,slot=3) -> failed_precondition [slot is empty] valid=false'), A1 at t=5945, and A1 again at t=13851, each targeting a slot the model believed still held processed goods when the process had already completed and moved output elsewhere. Why: The controller dispatched deposit commands using an observation snapshot ('basis') that was already outdated by the time the dispatch executed, per the aggregate figure 'STALE-basis dispatches: 76/439 dispatch turns', reflecting a structural mismatch between decision latency and the fast-completing process/deposit cycle.

