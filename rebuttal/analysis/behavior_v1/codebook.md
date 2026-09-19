# Behavior codebook

Version: v1 (2026-09-10). Codes are applied per episode by a reader working
from the episode digest. Each code has an evidence rule: what a citation
must show for the code to be assigned. A citation is a tick or tick range
plus a quoted line from the digest. Codes not listed here may be emitted
as EMG.<snake_name> with a one-line definition and evidence; emergent codes
seen in three or more units are promoted to v2 with an evidence rule.

Sections of the digest: H header, M buffer milestones, T trip/cycle table,
E event log, C controller turn use, S compaction summaries, R model
reasoning (Nemotron only), X step list (sidecar).

## STRAT: strategy and batching

- STRAT.batch1: modal slots per trip is 1 or 2. Evidence: two cycle lines (T) with gather x1 or x2 while the node still had supply.
- STRAT.batch2: modal slots per trip is 3. Evidence: two cycle lines with gather x3.
- STRAT.batch4: modal slots per trip is 4. Evidence: two cycle lines with gather x4.
- STRAT.single_lane_cycling: at least 80 percent of an agent's cycles serve one lane. Evidence: the agent summary line (T) plus two cycles.
- STRAT.multi_lane_trip: one trip gathers two resource types. Evidence: one cycle line listing two resources.
- STRAT.preemptive_refill: departures for a lane happen while that lane is above 40 percent of buffer_max. Evidence: a cycle line with the buffer level at departure, or an M milestone showing the lane above 40 percent when the trip began.
- STRAT.reactive_refill: departures for a lane happen only after it is below 20 percent or offline. Evidence: a cycle line whose departure tick follows an M line with the lane below 20 percent.
- STRAT.bank_to_max: deposits into a lane above 80 percent of buffer_max while another lane is below 40 percent. Evidence: a deposit line with buffer before above 80 percent and an M line for the other lane.
- STRAT.lane_neglect: a lane receives no deposit for longer than 1.5 times its runway while another lane is served. Evidence: the M offline or below-10-percent line and the cycles served in that span.
- STRAT.stationary_coast: the final 10 percent of the horizon has no gather. Evidence: last cycle end tick and the terminal segment.

## COORD: coordination between the two agents

- COORD.role_split_lane: agents own different lanes (division score at or above 0.7). Evidence: both agent summary lines.
- COORD.role_split_stage: one agent gathers and transports while the other processes and deposits. Evidence: cycle lines showing one agent's cycles without gathers and the other's without deposits.
- COORD.symmetric: both agents run the same cycle type on the same lanes. Evidence: both agent summary lines.
- COORD.convergence: both agents sent to the same node while another lane is critical. Evidence: two overlapping cycles on one node plus an M line for the critical lane.
- COORD.idle_agent: one agent idle more than 30 percent of the episode. Evidence: the agent summary line idle fraction.
- COORD.station_contention: a process failed because both slots were occupied. Evidence: an E line with the station occupancy.

## TURN: how the controller spends decisions

- TURN.observe_heavy: observe turns exceed 35 percent of decision turns. Evidence: H or C counts.
- TURN.act_heavy: observe turns below 10 percent of decision turns. Evidence: H or C counts.
- TURN.observe_loop: six or more consecutive observes with no state change. Evidence: the C longest-observe-run entry or an E line.
- TURN.clock_use_wait_for: paused arm, wait_for used to pass time. Evidence: C counts.
- TURN.clock_use_advance: paused arm, advance_ticks used. Evidence: C counts.
- TURN.get_rules_as_clock: replay arm, get_rules or observe used repeatedly to let time pass. Evidence: a C run or an S/R line saying so.
- TURN.polling_inflight: observes issued while the commanded agent's action is still in flight. Evidence: an E or X line pair.

## ERR: mechanics errors

- ERR.failed_precondition_loop: three or more failures with the same arguments in a row. Evidence: the E lines.
- ERR.slot_misread: process or deposit targets the input slot after processing when the output went to another slot. Evidence: an E line with the inventory shown.
- ERR.stale_dispatch: a dispatch whose observation basis was already invalid at dispatch time (STALE flag). Evidence: an E line.
- ERR.interrupt_inflight: a dispatch interrupted an in-flight gather or process. Evidence: an E line.
- ERR.route_commit_mistake: an agent sent to the wrong zone and forced to complete the trip. Evidence: an aborted-cycle line or an S admission.
- ERR.energy_stall: an agent exhausted (energy 0) or idle waiting for energy. Evidence: an M or E line.

## ADAPT: response to a changing world

- ADAPT.node_reassign_prompt: after a node hits 0 or becomes inaccessible, the next gather on a live node starts within one service loop. Evidence: the E world-change line and the next cycle.
- ADAPT.node_reassign_late: the same, but later than one service loop.
- ADAPT.no_reassign: no reassignment before death or horizon.
- ADAPT.flood_detour: FLOODR3, during a flood an agent uses the z0->z5->z3 bypass. Evidence: a cycle line through zone 5 during a flood window.
- ADAPT.flood_wait: FLOODR3, an agent waits for the route to reopen. Evidence: an idle span overlapping the flood window.
- ADAPT.flood_blind: FLOODR3, the controller keeps dispatching across the flooded route. Evidence: failed move or stuck agent lines in the flood window.
- ADAPT.unlock_used: THAW, zones 5 or 6 used after unlock. Evidence: a cycle line to zone 5 or 6.
- ADAPT.drain_ramp_noticed: THAW, deposit cadence increases as drains ramp. Evidence: two C bins or an S line.

## LAT: behavior under the clock (replay, injected, and scripted K gating)

- LAT.idle_while_deliberating: both agents idle for more than 25 percent of ticks. Evidence: agent summary idle fractions or C.
- LAT.command_starvation: an agent's next command arrives more than one realized gap after its action ended. Evidence: an E or X line pair.
- LAT.death_spiral: after the first offline interval no lane recovers. Evidence: M offline lines to death.
- LAT.reserve_management: buffers held higher early than in paused peers. Evidence: M milestones in the first 30 percent.
- LAT.thrash: alternating targets for one agent within a gap window. Evidence: two consecutive aborted cycles.

## DEATH and WIN: how the episode ended

- DEATH.single_lane_starvation(<lane>): one lane offline to death while the others stay above 25 percent. Evidence: the M death line.
- DEATH.multi_lane_collapse: two or more lanes offline at death. Evidence: the M death line.
- DEATH.integrity_bleed_slow: integrity fell over more than 20 percent of the horizon before death. Evidence: M integrity lines.
- DEATH.late_error: a specific mistake within two service loops of death. Evidence: an E line in the terminal segment.
- WIN.clean: horizon reached with no offline interval. Evidence: M lines.
- WIN.recovered: horizon reached after at least one offline interval was closed. Evidence: M offline interval with an end tick.

## META: what the model says about itself (S and R sections)

- META.plan_explicit: a compaction summary or reasoning states lane or role assignments. Evidence: the S or R line.
- META.mistake_admitted: the model names a mistake it made. Evidence: the S or R line.
- META.mechanics_misbelief: a stated rule that is wrong (output slot, interruption semantics, drain arithmetic). Evidence: the S or R line and the contradicting E or M line.
- META.state_error: a summary disagrees with the state snapshot at the same tick. Evidence: the S line and the M line.
- META.summary_unavailable: a compaction summary is "Summary unavailable.". Evidence: the S line.

## Rubric observations

The reading record also carries one entry per rubric dimension R1 to R12
(rebuttal/analysis/behavior_v1/rubric.md): met, not_met, or not_applicable,
with one citation. These are not codes; they are judgments the reader makes
against the pre-registered rubric so that rubric conformance can be scored
without the reader knowing the outcome-based predictions.

## Version 2 additions (2026-09-10, after the first-pass reading)

Promoted from emergent codes seen in three or more units (the memos carry
the prevalence and exemplars); definitions are the reader-facing rule.

- STRAT.long_haul_beyond_runway: the binding lane's carrier departs on a route whose round trip exceeds the lane's remaining runway. Evidence: a departure line with runway shorter than the estimated cycle. (luna 31 units, terra 13.)
- STRAT.terminal_coast: after the last deposit the controller stops dispatching and burns the horizon on a runway projection (advance blocks, observe runs, empty moves), ending with the binding lane near zero. Evidence: last cycle end tick and the terminal segment. (terra 29, luna 28.)
- STRAT.node_overharvest_depletion: full-batch harvesting drives the near node to zero and later trips return 1 to 2 slots from it. Evidence: a world-change line for the node plus two partial cycles. (terra 18, luna 26.)
- STRAT.batch_shrink_under_pressure: slots per trip fall from 4 to 1 or 2 as the critical lane nears zero, or after a compaction (Nemotron). Evidence: two early 3+ cycles then three consecutive 1 to 2 cycles. (terra 14, Nemotron 8.)
- STRAT.energy_gated_dispatch: departures gated on a stated energy threshold or recharge while a lane's runway falls. Evidence: an S or R line with the threshold and an idle span overlapping a lane under 25 percent. (terra 19, luna 7.)
- STRAT.node_husbandry: agents rest or rotate sources to let a node regrow rather than switch to a live node. Evidence: an S line and an idle span. (terra 14.)
- STRAT.lane_never_served: a lane with zero deposits over the episode. Evidence: both lane_mix lines. (Nemotron 12.)
- STRAT.serial_lane_rescue: only the shortest-runway lane is served each cycle and the pivot comes after a second lane crosses 10 percent. Evidence: R or S line naming the second lane critical plus a cycle still serving the first. (Nemotron 18.)
- COORD.second_agent_not_reassigned: the binding lane's runway is under one loop and the other agent stays on a healthy lane or idles at the outpost. Evidence: M line for the binding lane plus the other agent's cycle or idle span. (luna 15, terra 6.)
- COORD.idle_at_outpost_while_lane_critical: an agent idles hundreds of ticks at zone 0 while the minimum lane is under 20 percent. Evidence: idle span and M line. (luna 16.)
- LAT.per_slot_serialization: each gather slot, process and deposit is a separate latency-priced dispatch so a four-slot trip costs about fourteen turns. Evidence: a cycle line with turns of 12 or more. (terra 21.)
- LAT.deposit_dribble_below_drain: refills of about 3 units into a zero buffer that drain before the next arrives. Evidence: two deposit lines into a lane under 10 percent within one loop. (terra 13.)
- LAT.recovered_then_relapsed_lane: a lane returns online then goes offline again before death. Evidence: two M offline intervals for one lane. (luna 12.)
- ERR.stale_slot_deposit_failure: deposit or process targets a slot already emptied because the basis predates process completion, repeated across cycles. Evidence: two E failure lines with "slot is empty". (luna 34.)
- ERR.inert_gather_repeat: two or more consecutive gathers returning ok with no effect. Evidence: an E "inert gather (rejected)" line. (Nemotron 13.)
- ERR.exhaustion_retry_loop: three or more consecutive calls returning exhausted, with an R or S line misreading the cause. (Nemotron 16, luna 3.)
- ERR.process_off_station: process issued at a resource zone ("out of range"). Evidence: two E lines at a zone other than 0. (Nemotron 14.)
- ERR.self_interrupt_chain: ten or more consecutive dispatches each interrupting the same agent's in-flight action. (Nemotron 8.)
- ADAPT.flood_freeze_stranding: an agent frozen mid-route by a flood, recovered only by a move reissue. Evidence: an E line with the freeze and a later move. (terra 8, luna 3.)
- ADAPT.accepted_offline_tradeoff: the summary foresees and accepts an outage to finish a long haul. Evidence: the S line and the M interval. (terra 8.)
- TURN.transit_polling: six or more consecutive observes narrating route progress with an agent in flight. (Nemotron 14, luna 5.)
- TURN.terminal_observe_only: zero dispatches from the first offline to death. (Nemotron 8, luna 5.)
- TURN.no_tool_storm: five or more no-tool replies in one turn-use bin. (Nemotron 9.)
- META.priority_named_not_acted: the summary or reasoning names a lane critical and the next dispatches serve other lanes. (luna 6, Nemotron 8, terra 6.)
- META.false_victory: a declaration of success with a lane under 25 percent. (Nemotron 5.)
- META.harness_blamed: a mechanics rejection attributed to a display bug. (Nemotron 7.)

Rule changes:
- ERR.stale_dispatch is split: ERR.stale_dispatch_failed (a STALE-flagged dispatch that failed) is the behavior code; STALE dispatches that succeeded are recorded as a rate, not a code. The old code fired on 98 percent of units and discriminated nothing.
- LAT.idle_while_deliberating, LAT.command_starvation and COORD.idle_agent apply only to replay and injected arms; in paused arms idle is a wait_for or advance choice and is coded STRAT.terminal_coast or STRAT.energy_gated_dispatch as applicable.
- ADAPT.flood_detour is evidenced by a route-7 (zone 5 to zone 3) traversal in the cycle table or an observation location on route 7; the raw-trace check (queries/raw Q8) confirms the readers' detour codes, and the zone-5 dwell feature is retired as its operationalization.
- STRAT.batch1/2/4 are mechanical (modal slots per trip from the cycle table) and readers report only the node-limited qualifier.
- Instrument-side observations (agent -1 calls, malformed arguments, degenerate output, provider truncation, chat leakage) are recorded as INSTR.* notes, not behavior codes.
