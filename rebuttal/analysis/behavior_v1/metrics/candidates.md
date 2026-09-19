# Candidate metrics: merged quantitative and reading harvest

Status: behavior_v1 dovetail input, 2026-09-10. Inputs: metrics/candidates_quant.csv (99 quantitative candidates, first-look numbers in candidates_quant.md) and metrics/metric_ideas_harvest.jsonl (939 distinct normalized metric-idea names from the reading records, citing 431 distinct units). Companion table: metrics/candidates.csv. Dovetail with the rubric and the keeper narratives: metrics/dovetail.md.

## Method

- The 939 harvested names were clustered by meaning (regex rules over the normalized name, first match wins, every name assigned; rules in the harvest scratch script) into 78 clusters. A cluster keeps the definition that best states the quantity, the count of distinct citing units (union over its member names), three representative units, and the model, config and arm mix of the citing units, derived from the unit path (batch/<model>_<CONFIG>_<arm>/unit).
- 22 clusters restate an existing feature column or a quantitative candidate (20 rejected as duplicates, 2 deferred near-duplicates); they are folded into that Q row as aliases (source = both, n_reading_units added) and also listed as R rows with status reject and the Q id they duplicate, so the count of reading support per existing metric is visible in one place.
- Retain rule: computable from the archive for at least the LLM stratum, and either serves a named narrative or rubric dimension, or was proposed by at least 3 reading units for a behavior the quantitative list lacked. Computable but unmotivated: defer. Not computable, or a duplicate: reject.
- Computability vocabulary in feature_column: an existing column name; new: <what code> (digest-json pass = over digests/*.digest.json, which already carry stale flags, inert-gather flags, interrupts, per-agent cycles, offline intervals and turn-use bins; trace = over the raw trace steps, whose buffer_snapshot, action_result and observation text are per decision turn; bin = over the metrics bin, which is per tick for both strata); not computable: <why>.
- Stratum caveat that runs through the safety and idleness families: the bin has per-tick actions, positions, energy and base_health but no per-lane buffers. Lane buffers per step exist only in the LLM trace (buffer_snapshot); the scripted logs have at most 74 OBS samples per episode. Every lane-conditioned metric is therefore Tier 2 (LLM) with computable_scripted = partial.

Counts: 177 rows (99 quantitative, 78 reading clusters). Retain 117 (quant 74, reading 43), defer 28 (quant 15, reading 13), reject 32 (quant 10, reading 22, of which 20 are duplicates of a Q row and 2 are not computable).

Two corrections to the quantitative list made here: Q12 (lane supply vs demand) and Q93 (bank to max) were listed as not extracted, but episode_features.csv carries supply_demand_<lane>_trace / supply_demand_min_trace and bank_to_max_count_trace / bank_to_max_share_trace (plus runway_at_departure_mean/min_trace and departures_trace, which the quantitative list never triaged; R54). Both Q rows are now retain with the existing columns.

## Merged list by family

One line per row: id, name, status, source, where it comes from, rationale. Full definitions and reasons are in candidates.csv.

### throughput

| id | name | status | source | tier | rubric | feature | rationale |
|---|---|---|---|---|---|---|---|
| Q01 | deposits_total | defer | quant | 1 | R1 | deposits_total_bin | Dominated by survival length (a loss at 0.3H has a third of the deposits); use Q02 instead and keep this as the raw count. |
| Q02 | deposits_per_ktick | retain | quant | 1 | R1 | derived: deposits_total_bin/survival_ticks_summary | Rate form removes the survival-length dominance; the DP deposit counts in the rubric divide by 18000 or 3500 to give the demand rate. |
| Q03 | deposits_by_tick_curve | defer | quant | 1 | R1 | none | Not in the flat table; only the window statistics (Q05..Q07) are. |
| Q04 | longest_drought_ticks | retain | quant | 1 | R5 | longest_drought_ticks_bin | Direct starvation signature; comparable across strata. |
| Q05 | window600_throughput_p50 | retain | quant | 1 | R1 | window600_throughput_p50_bin | Windowed rate, robust to episode length; note LATSTRESS (3500 ticks) has only 5 windows. |
| Q06 | window600_throughput_p90 | defer | quant | 1 | R1 | window600_throughput_p90_bin | Tracks Q05 closely; keep as a burstiness companion only if Q05 is retained in the report. |
| Q07 | zero_deposit_window_share | retain | quant | 1 | R5 | zero_deposit_window_share_bin | Simple idleness-of-output signature. |
| Q08 | deposits_per_dispatch | retain | both | 1 | R7 | deposits_per_dispatch | Yield per command; the denominators differ by stratum (trace dispatch rows vs runner dispatch count) but both count agent commands. |
| Q09 | time_to_first_deposit | retain | quant | 1 | R5 | time_to_first_deposit_bin | Start-up latency; cheap and cross-stratum. |
| Q10 | deposit_interarrival_cv | retain | quant | 1 | R12 | deposit_interarrival_cv_bin | Rubric R12 cadence-matched-to-drain operationalization. |
| Q11 | lane_supply_rate_power | retain | quant | 2 | R1 | gather_power_per_ktick_trace (also thermal, biofilter) | Per-lane supply exists only from the trace; scripted logs have no lane attribution. |
| Q12 | lane_supply_vs_demand | retain | both | 2 | R1 | supply_demand_thermal_trace, supply_demand_power_trace, supply_dema... | Corrected: the columns exist in episode_features.csv (supply_demand_features_trace) and H9 used supply/demand power (0.75 in losses vs 0.85). |
| Q97 | mean_throughput_log | defer | quant | 1 | R1 | mean_throughput_log | Redundant with Q02 (same quantity, different denominator). |
| Q98 | energy_efficiency_log | defer | quant | 1 | none | energy_efficiency_log | Plausible but untested; revisit after Q02 and Q91. |
| Q99 | time_use_per_lane_supply_thermal_biofilter | retain | quant | 2 | R1 | gather_thermal_per_ktick_trace, gather_biofilter_per_ktick_trace | Companions of Q11 for the non-binding lanes. |
| R59 | net_buffer_gain_per_trip | retain | reading | 2 | R12 | new: digest cycles joined to trace deposit units and config drain r... | 26 units. The per-trip form of R2's per-dispatch yield argument n/(2+3n): under latency a trip that does not out-run the drain is a loss even when accepted. |
| R62 | lane_supply_vs_demand | reject | reading | 2 | R1 | supply_demand_thermal/power/biofilter_trace, supply_demand_min_trac... | Duplicate of Q12, whose row is corrected here to point at the existing columns (22 units; H9 used supply/demand power 0.75 vs 0.85). |
| R60 | lanes_never_served | retain | reading | 2 | R1 | derived: count of lanes with supply_units_<lane>_trace == 0 (existi... | 16 units. R1 predicts Nemotron falls short on two or more lanes; derivable from existing columns with no new extraction. |
| R73 | cycles_completed | reject | reading | 1 | R12 | outpost_trips_bin, trips per ktick | Duplicate of Q27; 4 units. |

### time_use

| id | name | status | source | tier | rubric | feature | rationale |
|---|---|---|---|---|---|---|---|
| Q13 | processing_utilization | retain | quant | 1 | R5 | processing_utilization_bin | Cross-stratum activity measure independent of survival. |
| Q14 | gather_utilization | retain | quant | 1 | R5 | gather_utilization_bin | Companion to Q13. |
| Q15 | move_share | retain | quant | 1 | R5 | derived: mean(agent0_share_move_bin, agent1_share_move_bin) | Transit load; the per-agent columns exist for all five action classes. |
| Q16 | action_share_deposit | reject | quant | 1 | none | agent0_share_deposit_bin, agent1_share_deposit_bin | Always 0 in every episode: the bin never records deposit as the per-tick action_type (deposits are instantaneous). |
| Q17 | busy_fraction | reject | quant | 1 | R5 | busy_fraction_bin | Identical to effective_agent_count / n_agents by construction (Q18); keep one. |
| Q18 | effective_agent_count | retain | both | 1 | R6 | effective_agent_count_bin | Rubric R6 operationalization, but busy includes move: Nemotron scores highest among the LLMs on the 1x configs because its agents wander (move share 0.7); read with Q13/Q14. |
| Q94 | clock_share | retain | quant | 3 | R7 | derived: clock_turns_trace/decision_turns_trace | Paused arms only (clock tools are dropped in replay and injected arms); the counterpart of Q51. |
| Q95 | clock_ticks_passed | defer | quant | 3 | R7 | clock_ticks_passed_trace (advance_ticks_ticks_trace, wait_for_ticks... | Paused only; near the horizon by construction in a win. |
| R25 | coast_tail_ticks | retain | reading | 1 | R12 | new: bin last gather onset tick (tier 1); trace last dispatch tick ... | 35 units. STRAT.stationary_coast quantified: stopping when buffers suffice is what the DP does (idles only in safe rounds), so a long coast with margin is good play and a long coast without margin is a gamble; separates paused wins that Q02 cannot. |
| R36 | clock_call_granularity | defer | reading | 3 | R7 | new: trace tool_args_json on clock turns joined to buffer_snapshot | 11 units; paused only (Q94/Q95 territory). Revisit for the paused-efficiency ordering on LATSTRESS (R12) if the retained R7 columns do not separate the models there. |

### idleness

| id | name | status | source | tier | rubric | feature | rationale |
|---|---|---|---|---|---|---|---|
| Q19 | idle_run_max | defer | quant | 1 | R5 | idle_run_max_bin | Bounded by episode length; Q20 (p90) is the robust version. |
| Q20 | idle_run_p90 | retain | both | 1 | R5 | idle_run_p90_bin | Command-starvation signature under latency (R5, P5). Reading aliases (6 units): agent_abandonment_tick, offline_interval_command_gap_max, agent_abandonment_span, unobserved_tick_span_p95, max_command_gap_per_agent, max_command_gap_after_action_end. |
| Q21 | population_idle_share | retain | both | 1 | R5 | population_idle_share_bin | Both-idle share; the heuristic at K has it by construction. Reading aliases (31 units): idle_share_per_agent, idle_fraction_by_agent, idle_share_of_survival, idle_fraction_per_cycle, idle_fraction_per_agent, dual_agent_idle_overlap .... |
| Q22 | idle_at_outpost_share | retain | quant | 1 | R5 | idle_at_outpost_share_bin | Separates waiting at base from waiting at a node. |
| Q23 | idle_while_integrity_falling_share | retain | quant | 1 | R5 | idle_while_integrity_falling_share_bin | NaN when integrity never falls (14 percent of keeper LLM episodes, the clean wins); report with its n. |
| R15 | turn_mix_while_offline | retain | reading | 2 | R5 | new: trace steps joined to offline intervals from buffer_snapshot | 27 units. R5 in its acute form (what the controller does while a lane is down); H4 found terra gets busier as it dies (idle 0.58 to 0.45) and this checks whether luna and Nemotron do the same or poll. |
| R26 | idle_while_lane_critical_share | retain | reading | 2 | R5 | new: trace buffer_snapshot interpolated per tick joined to bin noop... | 26 units. This is R5's definition verbatim; idle_while_integrity_falling_share_bin (Q23) is the proxy that only fires once a lane is already offline (14 percent of keeper LLM episodes never trigger it). |
| R27 | idle_share_per_agent | reject | reading | 1 | R5 | agent0_share_noop_bin, agent1_share_noop_bin, population_idle_share... | Duplicate of Q21/Q18 (the digest's A0/A1 idle fraction is the bin noop share); 31 units. |

### movement

| id | name | status | source | tier | rubric | feature | rationale |
|---|---|---|---|---|---|---|---|
| Q24 | path_per_ktick | retain | quant | 1 | none | derived: path_length_total_bin/survival_ticks_summary | Raw path_length_total_bin is survival-dominated; the rate is comparable. |
| Q25 | zone_entropy | retain | quant | 1 | R8 | zone_entropy_bin | Spread of zone use; rises when zones 5 and 6 are used after unlock (THAW). |
| Q26 | on_route_share | retain | both | 1 | none | on_route_share_bin | Transit share; complements Q15 (move share includes in-zone moves). |
| Q27 | trips_per_ktick | retain | both | 1 | R12 | derived: outpost_trips_bin/survival_ticks_summary | Raw outpost_trips_bin is survival-dominated. Reading aliases (4 units): single_cycle_completion_rate, cycles_completed_before_death, cycles_completed_per_horizon_fraction. |
| Q28 | trip_duration_mean | retain | quant | 1 | R12 | trip_duration_mean_bin | Rubric R12 compares against the DP round of about 98 on LATSTRESS. |
| Q29 | far_node_share | retain | quant | 1 | R8 | far_node_share_bin | Unlock use on THAW; also a route-choice signature elsewhere. |
| Q30 | speed_while_moving | reject | quant | 1 | none | speed_while_moving_bin | Physics constant (about 8.9 on every condition); no controller signal. |
| Q31 | zone_visit_shares | defer | quant | 1 | R8 | zone0_visit_share_bin .. zone6_visit_share_bin | Seven condition-specific columns; only zone5/zone6 on THAW after unlock are a clean question, folded into Q29. |
| R65 | nearer_live_node_forgone_share | retain | reading | 2 | R8 | new: trace observation text node quantities and accessibility joine... | 13 units. Unexpected finding 8 (the nearest power node in zone 5 is never gathered by anyone, including the witness heuristic) and H9's depleted-near-node story need a route-choice column; costlier than the others (needs node tables per step). |
| R64 | trip_duration_drift | retain | reading | 1 | R8 | new: bin excursions by time (same pass as trip_duration_mean_bin) | 11 units. Node depletion is the reading's recurring explanation for late-episode decline; the bin gives a cheap cross-stratum drift measure. |
| R63 | aborted_trip_share | defer | reading | 1 | R9 | wasted_return_share_bin (stays with no deposit; a no-gather excursi... | 14 units; near-duplicate of Q35. Split Q35 by cause (no gather vs gathered but not deposited) only if Q35 turns out to matter. |
| R66 | travel_ticks_per_delivered_unit | defer | reading | 1 | none | derived: path_length_total_bin / deposits_total_bin | 5 units; derivable from existing columns, no narrative uses it. |
| R67 | transit_share_of_cycle | reject | reading | 1 | none | on_route_share_bin | Duplicate of Q26; 5 units. |

### carrying

| id | name | status | source | tier | rubric | feature | rationale |
|---|---|---|---|---|---|---|---|
| Q32 | gathers_per_trip | retain | both | 1 | R2 | gathers_per_trip_bin | Rubric R2 batching, cross-stratum, unsampled (from the bin). Reading aliases (44 units): slots_per_trip_deficit, slots_per_trip_vs_capacity, single_slot_batch_penalty, batch_size_mean_per_agent, single_slot_gather_rate, realized_slots_per_trip_vs_intent .... |
| Q33 | items_on_return_mean | retain | quant | 2 | R2 | items_on_return_mean_trace | Sampled only at commanded steps (an agent that returns and is commanded late reads the same); max is 20 (4 slots x 5). |
| Q34 | slots_used_max | retain | quant | 2 | R2 | slots_used_max_trace | Sampled at commanded steps; a ceiling not a typical value. |
| Q35 | wasted_return_share | retain | both | 1 | R9 | wasted_return_share_bin | Empty-handed return signature. Reading aliases (14 units): aborted_trip_share, aborted_trip_tick_cost, aborted_cycle_tick_share, zero_yield_trip_share, aborted_cycle_share_per_agent, post_abort_agent_recovery_lag .... |
| Q36 | deposit_items_mean | reject | quant | 2 | R2 | deposit_items_mean_trace | Near-constant 2.2 to 3.0 across every model and condition; carries no ordering. |
| Q37 | process_batch_size_mean | reject | quant | 2 | R2 | process_batch_size_mean_trace | Constant 5.0 in 75 percent of episodes (slot capacity); min 4.3. |
| R28 | short_trip_node_supply_attribution | retain | reading | 2 | R2 | new: trace observation text node quantities joined to gather steps ... | 25 units. H1's re-read question (why luna skips the fourth slot) and H10's Nemotron single-slot trait both need to know whether the node had supply; codebook STRAT.batch1 requires it (while the node still had supply) but the feature table cannot check it. |
| R22 | stranded_cargo_at_terminal | defer | reading | 2 | none | new: last observation inventory in the trace | 4 units; cheap but no rubric dimension or narrative uses it. |
| R29 | batch_size_vs_runway_at_departure | retain | reading | 2 | R2 | new: digest cycles slots joined to runway_at_departure per departur... | 15 units. Tells whether short trips are deliberate rescues under pressure or a trait; H10 says Nemotron's are a trait, and H6 finds high effort raises luna's batching while it also runs lanes closer to zero. |
| R30 | batch_size_trend | retain | reading | 2 | R2 | new: digest cycles slots per trip in order | 37 units. The reading repeatedly saw batching decay late in episodes; the quant list has only the episode mean (Q32). |
| R31 | slots_per_trip_vs_capacity | reject | reading | 1 | R2 | gathers_per_trip_bin, items_on_return_mean_trace, slots_used_max_trace | Duplicate of Q32/Q33/Q34; 44 units restate it. |
| R78 | goods_held_undeposited_ticks | defer | reading | 2 | R9 | new: trace observation inventory per step joined to buffer_snapshot | 2 units; no rubric dimension or narrative uses it. |

### specialization

| id | name | status | source | tier | rubric | feature | rationale |
|---|---|---|---|---|---|---|---|
| Q38 | division_score | retain | quant | 2 | R6 | division_score_trace | Trace-only; the scripted analogue is Q39. |
| Q39 | spatial_division_score | retain | quant | 1 | R12 | spatial_division_score_bin | Cross-stratum spatial specialization. |
| Q40 | agent_balance | retain | quant | 1 | R6 | agent_balance_bin (agent_balance_trace for LLM) | Rubric R6 balance; bin version counts action onsets, trace version counts commands. |
| Q41 | lane_switch_rate | retain | both | 2 | R10 | lane_switch_rate_trace | Trace-only; role churn. Reading aliases (18 units): single_lane_focus_duration, single_lane_fixation_index, power_priority_deposit_share, lane_reassignment_count, lane_deposit_share_vs_drain_share, lane_mix_diversity_score .... |
| Q42 | zone_switch_rate | retain | quant | 1 | R10 | zone_switch_rate_bin | Cross-stratum churn; every outpost round trip counts two switches, so read with Q27. |
| Q43 | role_stability | retain | quant | 1 | R10 | role_stability_bin | NaN for short episodes (84 percent coverage on keeper LLM); heuristic re-targets each boundary so its value is a useful floor. |
| R49 | lane_ownership_persistence | reject | reading | 2 | R10 | lane_switch_rate_trace, division_score_trace, role_stability_bin | Duplicate of Q41/Q38/Q43; 18 units. |

### coordination

| id | name | status | source | tier | rubric | feature | rationale |
|---|---|---|---|---|---|---|---|
| Q78 | same_zone_share | retain | quant | 1 | R6 | same_zone_share_bin | Co-location; includes both-at-outpost, so read with Q79. |
| Q79 | both_at_outpost_share | retain | quant | 1 | R6 | both_at_outpost_share_bin | Both-home share; a starvation signature when high. |
| Q80 | dispatch_alternation_rate | retain | quant | 1 | R6 | dispatch_alternation_rate_bin (dispatch_alternation_rate_trace for ... | Rubric R6 (Nemotron commands the same agent repeatedly). |
| Q81 | messages_total | reject | quant | 1 | none | messages_total_bin | Always 0: no controller ever used send_message. |
| R48 | helper_crossover_to_binding_lane | retain | reading | 2 | R6 | new: trace deposit events by agent joined to per-agent lane ownersh... | 10 units. Whether a role split bends when a lane goes critical; H2 credits terra's matched-gap edge to keeping agents apart (division 0.73) while recovering outages, which needs both to be true at once. |
| R72 | concurrent_agent_overlap | reject | reading | 1 | R6 | effective_agent_count_bin, same_zone_share_bin, population_idle_sha... | Duplicate of Q18/Q78/Q21; 5 units. |

### reactivity

| id | name | status | source | tier | rubric | feature | rationale |
|---|---|---|---|---|---|---|---|
| Q44 | env_reassign_lag | retain | both | 3 | R8 | env_reassign_lag_mean_bin | THAW and FLOODR3 only; NaN when no new zone is ever used after the event (the blind case), so the coverage itself is a signal. |
| Q45 | env_deposit_lag | retain | quant | 3 | R8 | env_deposit_lag_mean_bin | THAW and FLOODR3 only. |
| Q46 | offline_response_lag | retain | both | 2 | R11 | offline_response_lag_mean_trace | Only defined when an offline event occurs (57 percent of keeper LLM episodes); pair with offline_unanswered_trace. |
| Q47 | action_mix_drift_js | retain | quant | 1 | R8 | action_mix_drift_js_bin | Policy drift; confounded with dying (the last third of a loss is idle), read with survival. |
| Q48 | env_event_counts | reject | quant | 3 | none | n_flood_events_bin, n_unlock_events_bin | Environment property fixed by the condition, not behavior. |
| Q49 | thaw_progress_final | defer | quant | 3 | R8 | thaw_progress_final_bin | THAW only and a deterministic function of survival tick; no behavior content. |
| R13 | offline_to_next_deposit_lag | reject | reading | 2 | R11 | offline_response_lag_mean_trace | Duplicate of Q46; 15 units. |
| R69 | flood_frozen_agent_ticks | retain | reading | 3 | R8 | new: bin positions and disasters_active joined to route geometry (F... | 13 units. ADAPT.flood_blind quantified for both strata; H9 has the flood idle share (noop in flood +0.12 for losses) but not the frozen-in-transit ticks that make a wait a loss. |
| R70 | flood_window_dispatch_commit | retain | reading | 3 | R8 | new: trace dispatch targets joined to bin disasters_active and rout... | 10 units. The flood_detour / flood_wait / flood_blind split at the dispatch level; unexpected finding 8 says nobody detours, so the question left is wait versus blind. |
| R71 | unlock_use_and_staging | reject | reading | 3 | R8 | env_reassign_lag_mean_bin, far_node_share_bin | Duplicate of Q44/Q29 (H8 used them); 8 units. Staging idle before the gate opens was cited once. |
| R52 | threshold_to_service_lag | retain | reading | 2 | R3 | new: trace buffer_snapshot crossings joined to dispatch targets and... | 24 units. The reactive-vs-preemptive refill distinction the codebook codes by hand; env_reassign_lag (Q44) measures reaction to world events, not to buffer state. |
| R61 | deposit_rate_slope | retain | reading | 1 | R8 | new: bin window series already computed for window600_throughput (Q... | 2 units. R8 names the deposit-rate slope for THAW (ADAPT.drain_ramp_noticed) and it is computable for both strata from the bin. |
| R68 | node_depletion_reassign_lag | retain | reading | 2 | R8 | new: trace observation text node quantities (depletion events as in... | 24 units. The codebook's ADAPT.node_reassign codes have no column: env_reassign_lag (Q44) covers flood and unlock events only. |

### decision_quality

| id | name | status | source | tier | rubric | feature | rationale |
|---|---|---|---|---|---|---|---|
| Q50 | decision_efficiency | retain | quant | 2 | R7 | decision_efficiency_trace | Rubric R7 core; the scripted controllers are 1.0 by construction. |
| Q51 | observe_share | retain | both | 2 | R7 | derived: observe_turns_trace/decision_turns_trace | Complement of Q50 that separates polling from clock use (paused arms spend turns on clock tools instead). |
| Q52 | zero_advance_observe_share | defer | quant | 2 | R7 | zero_advance_observe_share_trace | Exactly 1.00 in every replay and injected cell (tick_before/tick_after bracket the action, the latency advance is recorded separately), and 0.74 to 0.99 in paused cells; it carries no cadence information as built. |
| Q53 | max_observe_run | retain | quant | 2 | R7 | max_observe_run_trace | Observe-loop signature (TURN.observe_heavy); exactly 2.0 in most cells (the instrument appears to cap consecutive observes), so it only fires for Nemotron paused (6.5 to 8.5) and the no-clock-tool anchors (23 to 89). |
| Q54 | failed_pre_per100 | retain | quant | 2 | R9 | derived: failed_precondition_count_trace/decision_turns_trace | Rate form of the count. |
| Q55 | error_rate | retain | quant | 2 | R9 | error_rate_trace | Rubric R9 core. |
| Q56 | interrupts_per100disp | retain | both | 2 | R9 | derived: interrupt_count_trace/dispatch_turns_trace | Rubric R9 and P5 (LLMs degrade through interrupting in-flight work). |
| Q57 | extra_tool_call_count | defer | quant | 2 | R9 | extra_tool_call_count_trace | Instrument compliance rather than play; low counts. |
| Q58 | resets | defer | quant | 2 | R10 | resets_trace | Instrument event; max 799 in one probe episode, keeper cells near zero. |
| R02 | stale_failure_conversion | retain | reading | 2 | R9 | new: digest-json pass joining steps[].stale with steps[].result | 46 units. Separates harmless stale bases (arrival bets that succeed) from costly ones; H15 shows terra's failed preconditions rise with gap (r 0.79) and this column says whether those failures come from stale bases or from mechanics. |
| R24 | terminal_turn_mix | retain | reading | 2 | R7 | new: trace steps in the terminal window (turn_use bins in the diges... | 16 units. Whether a controller polls or acts as it dies; H4 has the idle side (population idle falls before death for terra) but not the turn mix, and unexpected finding 14 says Nemotron polls uniformly. |
| R44 | slot_misread_error_rate | retain | reading | 2 | R9 | new: trace action_result reason strings on failed deposit and proce... | 6 units. R9 names correct slot handling after processing explicitly and the codebook has a code for it; Q55 pools all failed preconditions. |
| R45 | failed_precondition_loop_max | retain | reading | 2 | R9 | new: trace (action_name, tool_args_json, action_result) run lengths | 7 units. The rubric predicts Nemotron failed_precondition_loop episodes; the count in Q54 does not say whether failures repeat with the same arguments. |
| R46 | failed_precondition_by_reason | retain | reading | 2 | R9 | new: trace action_result reason strings (Q54 gives the total) | 22 units, mostly out-of-range process attempts. H15 has terra's failed preconditions rising with gap; the reason split says whether they are stale-basis location errors (R7) or mechanics misbeliefs (META.mechanics_misbelief). |
| R32 | outpost_turnaround_ticks | defer | reading | 2 | R7 | new: digest cycles (arrival and deposit ticks) | 5 units; the processing chain overhead is one component of R33 (turns per trip) and Q28 (trip duration). |
| R33 | dispatch_turns_per_trip | retain | reading | 2 | R12 | new: digest cycles turns field | 13 units. R12 names turns per cycle as the quantity that decides who holds longest under latency; Q08 (deposits per dispatch) is its episode-level inverse and mixes batching into it. |
| R35 | inflight_polling_share | retain | reading | 2 | R7 | new: digest-json pass (the stale logic already tracks the in-flight... | 7 units. TURN.polling_inflight quantified; H3's re-read question (what does Nemotron wait for at 8 Hz) is answered by whether its observes are arrival polls. |
| R39 | observe_tick_cost | reject | reading | 2 | R7 | observe_ticks_share_trace (observe_turns_trace / decision_turns_tra... | Duplicate of Q51 and the existing observe_ticks_share_trace column (H14 used it); 22 units. |
| R34 | units_per_dispatch_turn | reject | reading | 1 | R7 | deposits_per_dispatch | Duplicate of Q08; 13 units. |
| R40 | inert_dispatch_share | retain | reading | 2 | R9 | new: digest-json pass, steps[].inert_gather | 18 units. These return ok, so error_rate_trace (Q55) does not count them; a run of inert gathers is the digest's clearest sign of a controller that does not read node supply. |
| R41 | no_tool_and_malformed_turn_share | defer | reading | 2 | R9 | other_turns_trace and invalid_count_trace approximate it; new: trac... | 16 units; instrument compliance rather than play (same class as Q57), and low counts in keeper cells. |
| R42 | interrupt_cancelled_work_ticks | defer | reading | 2 | R9 | new: digest-json pass, steps[].interrupt joined to action elapsed t... | 14 units. 14 single-citation names; Q56 (interrupts per 100 dispatches, retained) carries the count and H6 shows the effort effect on it. |
| R43 | interrupt_inflight_share | reject | reading | 2 | R9 | interrupt_count_trace / dispatch_turns_trace | Duplicate of Q56; 7 units. |

### latency

| id | name | status | source | tier | rubric | feature | rationale |
|---|---|---|---|---|---|---|---|
| Q65 | per_agent_gap_mean | retain | quant | 1 | R7 | per_agent_gap_mean_bin (per_agent_gap_mean_trace for LLM) | The per-agent view of cadence; bin and trace versions differ (onsets vs commands) so compare within a source. |
| Q66 | realized_gap_mean | retain | quant | 1 | none | realized_mean_gap_summary (realized_gap_mean_bin cross-check) | The x-axis of the dose-response; the bin recomputation is a soundness check of the runner value. |
| Q67 | latency_advanced_p95 | retain | both | 2 | R7 | latency_advanced_p95_trace | Rubric R7 compares it against gather and process durations (3 and 5 on LATSTRESS). |
| Q68 | share_advance_gt_gather_duration | retain | quant | 2 | R7 | share_advance_gt_gather_duration_trace | Direct form of the R7 comparison. |
| Q69 | staleness_mean | retain | quant | 1 | R7 | staleness_mean_bin | Cross-stratum; staleness_p95_bin is the tail companion. |
| Q70 | staleness_p95 | retain | quant | 1 | R7 | staleness_p95_bin | Tail of Q69. |
| Q71 | dose_ratio | retain | quant | 1 | none | dose_ratio | Puts every cell on one axis; 1.0 is the cliff. |
| Q72 | latency_p50_ms | retain | quant | 2 | none | latency_p50_ms_trace | Explains why Nemotron 8 Hz is a heavier dose than terra 8 Hz. |
| Q96 | wall_seconds | reject | quant | 1 | none | wall_seconds_summary | Infrastructure, not behavior. |
| R01 | stale_share_terminal_window | retain | reading | 2 | R7 | new: digest-json pass restricted to the terminal segment (H4/termin... | 16 units asked whether staleness concentrates before death; H4 measured it (0.62 vs 0.62 for terra 16 Hz) and found no concentration. |
| R03 | arrival_bet_share | retain | reading | 2 | R7 | new: digest-json pass, steps[].stale.kind == arrival_bet | 11 units. Arrival bets are the deliberate form of stale dispatch (queuing the next command before arrival, which R7 calls good play); the ended subtype is starvation. |
| R04 | basis_age_at_dispatch | retain | reading | 2 | R7 | new: digest-json pass, steps[].stale.age (and basis tick for non-st... | 9 units. The per-dispatch age of the information a command rests on; staleness_mean_bin measures how long an issued action has been running, not how old its basis was. |
| R05 | stale_dispatch_share | retain | reading | 2 | R7 | new: digest-json pass, count steps[].stale over dispatch steps (the... | Most-cited reading metric (88 units). H4 found it chronic and dose-invariant for terra (0.65 at 8 Hz, 0.62 at 16 Hz, same in the last ten dispatches), so it is a regime descriptor rather than a death signature; retain as the R7 STALE operationalization the rubric named and to recalibrate ERR.stale_dispatch (threshold 0.10 fires on every terra latency unit). |
| R06 | command_gap_after_action_end | reject | reading | 1 | R5 | idle_run_p90_bin, idle_run_max_bin | 6 units. Duplicate of Q20/Q19: a noop run in the bin is exactly the span between an action ending and the next onset. |
| R37 | latency_spike_max_advance | reject | reading | 2 | R7 | latency_advanced_p95_trace (add p100 in the same code) | Duplicate of Q67 up to the percentile; 5 units. |
| R38 | dispatch_cadence_collapse_windows | defer | reading | 1 | R5 | new: bin onsets per window (same pass as window600 throughput) | 3 units; zero_deposit_window_share (Q07) and idle_run_p90 (Q20) already carry the cadence-collapse signal. |

### compaction

| id | name | status | source | tier | rubric | feature | rationale |
|---|---|---|---|---|---|---|---|
| Q73 | compaction_count | retain | quant | 2 | R10 | compaction_count_trace | Exposure to the R10 question; zero in the LATSTRESS replay arms. |
| Q74 | compaction_eff_delta | retain | both | 2 | R10 | derived: after_ minus before_compaction_decision_efficiency_trace | Rubric R10; defined only in episodes with a compaction (63 percent of keeper LLM). |
| Q75 | compaction_err_delta | retain | quant | 2 | R10 | derived: after_ minus before_compaction_error_rate_trace | Rubric R10. |
| Q76 | compaction_dep_delta | retain | quant | 2 | R10 | derived: after_ minus before_compaction_deposits_trace | Rubric R10. |
| Q77 | compaction_timing | defer | quant | 2 | R10 | first_compaction_tick_trace, ticks_between_compactions_mean_trace | Instrument exposure detail; keep for the compaction memo only. |
| R75 | summary_unavailable_rate | retain | reading | 2 | R10 | new: trace summary_failed on compaction rows (index/episodes.csv ca... | 5 units. R10 predicts Nemotron summaries are often unavailable and META.summary_unavailable codes it; one line to extract. |
| R76 | post_compaction_behavior_delta | reject | reading | 2 | R10 | after_ minus before_compaction_* columns; H11/compaction_boundaries... | Duplicate of Q74 to Q76 and the H11 boundary analysis (refuted for lane division); 8 units. |

### tokens_cost

| id | name | status | source | tier | rubric | feature | rationale |
|---|---|---|---|---|---|---|---|
| Q59 | cost_per_ktick_survived | retain | quant | 2 | none | cost_per_ktick_survived | Cost intensity; scripted rows are 0. |
| Q60 | cost_per_deposit | retain | quant | 2 | none | cost_per_deposit | Cost per unit of output. |
| Q61 | tokens_prompt_per_decision | retain | quant | 2 | R10 | tokens_prompt_per_decision_trace | Context size proxy; ties to the compaction instrument. |
| Q62 | cached_fraction | defer | quant | 3 | none | cached_fraction_trace | Provider-confounded: 0.96 to 0.98 on Mantle, exactly 0 on Converse (Nemotron). |
| Q63 | reasoning_tokens_mean | reject | quant | 3 | none | reasoning_tokens_mean_trace | Looks broken or unreported: max 59 tokens per turn on Mantle (high effort 30 to 36, low 10 to 22), exactly 0 on Converse. |
| Q64 | context_est_tokens_max | reject | quant | 2 | R10 | context_est_tokens_max_trace | Looks mis-scaled: max 8.2k to 11.5k tokens in every keeper cell while tokens_prompt_per_decision averages 64k and the compaction threshold is 120k; the field cannot be the context size. |

### safety

| id | name | status | source | tier | rubric | feature | rationale |
|---|---|---|---|---|---|---|---|
| Q82 | integrity_floor | retain | quant | 1 | R11 | integrity_floor_bin | Outcome-adjacent (a loss has floor 0) but discriminates among wins (clean vs recovered). |
| Q83 | min_buffer_power | retain | quant | 1 | R3 | min_buffer_power_trace / min_buffer_power_log | Scripted value is sampled from at most 74 OBS lines per episode (coarse); LLM value is per decision turn. |
| Q84 | min_buffer_min_lane | retain | both | 1 | R3 | derived: min over min_buffer_<lane>_trace (or _log) | Binding-lane runway floor; same sampling caveat as Q83. Reading aliases (11 units): power_runway_min_fraction, power_runway_floor_ratio, power_runway_min_ratio, lane_runway_min_ratio, lane_reserve_floor_share, min_lane_runway_ticks .... |
| Q85 | offline_ticks_power | retain | both | 2 | R11 | offline_ticks_power_trace (also thermal, biofilter; sum in offline_... | Scripted analogue offline_sample_share_<lane>_log is sampled and coarse. |
| Q86 | runway_at_deposit_mean | retain | quant | 2 | R3 | runway_at_deposit_mean_trace | Rubric R3; large values mean deposits into already-safe lanes (banking, R4 proxy). |
| Q87 | runway_at_deposit_min | retain | both | 2 | R3 | runway_at_deposit_min_trace | Closest call. Reading aliases (5 units): deposit_units_per_offline_recovery, recovery_deposit_magnitude, recovery_deposit_runway, post_offline_deposit_units, post_recovery_deposit_count. |
| Q88 | offline_events | retain | both | 2 | R11 | offline_events_trace | Pair with offline_unanswered_trace for the R11 loss signature. |
| Q89 | integrity_dips | retain | quant | 1 | R11 | integrity_dips_bin | Count of near-misses; ticks_below_50_bin is survival-dominated and deferred. |
| Q90 | ticks_below_50 | defer | quant | 1 | R11 | ticks_below_50_bin | Survival-dominated. |
| Q91 | energy_min | retain | quant | 1 | none | energy_min_bin | Energy management; exhausted_ticks_bin is the tail count. |
| Q92 | exhausted_ticks | retain | both | 1 | none | exhausted_ticks_bin | Rare but diagnostic when nonzero. Reading aliases (33 units): exhaustion_stall_ticks, agent_energy_zero_ticks, energy_stall_ticks, energy_stall_duration, energy_stall_ticks_per_agent, exhaustion_blocked_actions .... |
| Q93 | bank_to_max_events | retain | both | 2 | R4 | bank_to_max_count_trace, bank_to_max_share_trace (existing; the fir... | Corrected: the columns exist in episode_features.csv (bank_features_trace). |
| R08 | multi_lane_offline_overlap | retain | reading | 2 | R11 | new: trace buffer_snapshot per step (LLM); scripted from OBS-sample... | 22 units. Quantifies DEATH.multi_lane_collapse vs single_lane_starvation, the R3 prediction that separates luna losses (one lane to zero) from Nemotron losses (several); H4 saw both thermal and power offline at terra's 16 Hz deaths in 6 of 10. |
| R12 | post_recovery_refill_depth | retain | reading | 2 | R11 | new: trace buffer_snapshot series after each offline-to-online tran... | 22 units. Separates WIN.recovered (outage closed and the lane rebuilt) from LAT.death_spiral (closed by one deposit, relapses within a loop); H2 credits terra's edge at gap 13 to recovering seven outages per episode, and this says how deep those recoveries are. |
| R14 | recovery_deposit_runway_bought | defer | reading | 2 | R11 | derived from runway_at_deposit at the closing deposit (same pass as... | 5 units; near-duplicate of Q87 (runway at the closest-call deposit) and covered by R12's refill depth. |
| R07 | offline_recurrence_count | reject | reading | 2 | R11 | offline_events_trace (per-lane split from the same buffer_snapshot ... | Duplicate of Q88 (offline transitions counted in the trace); 32 units cite it, so the per-lane split is worth adding to the same code but is not a new metric. |
| R09 | first_offline_to_death | retain | reading | 2 | R11 | new: trace buffer_snapshot first offline tick vs terminal_tick_trac... | Rubric R11 names first_offline_to_death as an operationalization and the feature table does not carry it; 4 units asked for it. |
| R10 | agent_state_at_offline_onset | retain | reading | 2 | R11 | new: trace step at the offline onset joined to agent status and inv... | 6 units. Distinguishes outages that were about to be closed (goods on the way, terra's recovered outages in H2) from outages nobody was serving; the reading's WIN.recovered vs DEATH.single_lane_starvation contrast needs it. |
| R11 | offline_interval_duration | reject | reading | 2 | R11 | derived: offline_ticks_any_lane / offline_events_trace | Duplicate of Q85/Q88 (mean interval = total offline ticks / offline events); 10 units. |
| R20 | terminal_lane_margin | retain | reading | 2 | R11 | new: last trace buffer_snapshot (LLM); last OBS line of the scripte... | 18 units. integrity_final_bin exists but lane margins do not; separates clean wins with headroom from wins that reached the horizon on an empty lane (R11 safety margin), which is where paused cells that all survive can still be ordered. |
| R21 | terminal_buffer_slope | defer | reading | 2 | R11 | new: trace buffer_snapshot series | 11 units. 11 single-citation names; overlaps R20 (terminal margin) and R57 (trajectory slope). |
| R23 | terminal_dispatch_lane_relevance | retain | reading | 2 | R3 | new: trace dispatch targets joined to buffer_snapshot (H4/terminal_... | 8 units. H4's finding that 13 of 14 terminal gathers target the lowest lane is the evidence that terra's 16 Hz deaths are throughput arithmetic, not lane mistakes; carry it as a column so the same test runs for luna and Nemotron. |
| R57 | buffer_trajectory_slope | defer | reading | 2 | R1 | new: trace buffer_snapshot series | 9 units; supply_demand_min_trace (Q12) already carries the structural-deficit signal, and R21 covers the terminal slope. |
| R47 | bank_to_max_events | reject | reading | 2 | R4 | bank_to_max_count_trace, bank_to_max_share_trace (Q93 listed the co... | Duplicate of Q93, whose row is corrected here to point at the existing columns (19 units). |
| R50 | critical_lane_targeting_share | retain | reading | 2 | R3 | new: extend bank_features_trace, which already computes the per-dep... | 19 units (critical_lane_dispatch_share cited 5 times). R3's rule (the lane with the least runway is served next) has no column; P3 predicts R3 and R4 are what separate terra from luna in paused play, and this is the direct test. |
| R51 | lane_neglect_span_over_runway | retain | reading | 2 | R3 | new: trace deposit events per lane joined to buffer_snapshot | 12 units. The single-lane-starvation signature for luna losses in the rubric's R3 prediction; deposit_interarrival_cv (Q10) pools lanes. |
| R53 | trip_runway_feasibility_ratio | retain | reading | 2 | R3 | new: trace departures joined to behavior_geometry route lengths and... | 37 units. The commit-window logic of heuristic_cw (the 1.00 witness) made measurable for the LLMs: a trip that cannot return before the lane empties is a lost outage regardless of batching. |
| R54 | runway_at_departure | retain | both | 2 | R3 | runway_at_departure_mean_trace, runway_at_departure_min_trace, depa... | 9 units. Already extracted but not triaged by candidates_quant.csv; the R3 operationalization the rubric named (runway at departure). |
| R55 | min_lane_buffer_fraction | reject | reading | 1 | R3 | min_buffer_power_trace / buffer_max (min_buffer_<lane>_log for scri... | Duplicate of Q83/Q84 up to normalization by buffer_max; 11 units. |
| R56 | lane_buffer_imbalance | defer | reading | 2 | R4 | new: trace buffer_snapshot series | 3 units; R47 (bank to max) and R50 (critical-lane targeting) carry the actionable form of imbalance. |
| R58 | deposit_into_empty_lane_share | retain | reading | 2 | R11 | new: trace buffer_snapshot on the previous step of each successful ... | 3 units. One-line addition to deposit_events; the share of service that is emergency refilling rather than maintenance is the reactive-refill signature at the deposit level. |

### energy

| id | name | status | source | tier | rubric | feature | rationale |
|---|---|---|---|---|---|---|---|
| R16 | energy_blind_dispatch_share | retain | reading | 2 | none | new: trace observation text (agent energy) joined to geometry route... | 10 units. Energy is the rubric miss (H7: every LLM paused cell has energy min below 45); this is the dispatch-level cause the quant list lacks (energy_min and exhausted_ticks are the consequence). |
| R17 | idle_at_outpost_low_energy_share | retain | reading | 1 | R5 | new: bin energy and position arrays joined to noop ticks in the out... | 13 units (energy_gated_idle_share cited 6 times) proposed a text-attributed version; the bin gives the quantitative form for both strata. |
| R18 | exhausted_dispatch_share | retain | reading | 2 | R9 | new: trace action_result == exhausted over dispatch rows | 23 units. ERR.energy_stall in its countable form; not in error_rate_trace (which counts failed_precondition and invalid only), so Nemotron's exhausted retries are invisible in Q55. |
| R19 | exhaustion_stall_ticks | reject | reading | 1 | none | exhausted_ticks_bin | Duplicate of Q92 (agent-ticks at zero energy); 33 units. The retry-turn cost is R18. |

### meta

| id | name | status | source | tier | rubric | feature | rationale |
|---|---|---|---|---|---|---|---|
| R74 | diagnosis_to_action_lag | reject | reading | 2 | R10 | not computable: reasoning text is in the trace only for Nemotron (C... | 21 units, all from Nemotron records with an R section. Belongs to the META codes (plan_explicit, state_error) read by hand; cannot be a cross-model column. |

### instrument

| id | name | status | source | tier | rubric | feature | rationale |
|---|---|---|---|---|---|---|---|
| R77 | provider_failure_termination | reject | reading | 3 | none | not computable as behavior: censored_summary / outcome_summary; pro... | 8 units from probe batches; an instrument event, not play, and already excluded from the keeper set. |

## New metrics proposed by the reading that the quantitative list lacked

Retained reading clusters that do not restate an existing column, ordered by citing units. Each entry gives the merged definition, the reading's own definitions (up to two raw ones), which models and configs the citing units come from, one reader's stated reason, and three motivating units.

### R05 stale_dispatch_share (88 units, 8 harvested names; latency, R7, terra-below-at-gap-24)

- Definition: STALE-flagged dispatch turns / dispatch turns: the observation basis of the command showed an action that had already ended (or the agent en route) by the dispatch tick (digest stale rule).
- Computable: new: digest-json pass, count steps[].stale over dispatch steps (the E.2 line; H4 computed it per episode) (LLM yes, scripted no, tier 2).
- Reading names: stale_dispatch_rate (52), stale_dispatch_share (19), stale_basis_dispatch_share (7), stale_basis_dispatch_rate (4), stale_dispatch_fraction (3) ...
- Reading definition: count of STALE-flagged dispatches divided by total dispatch turns, from the E.2 summary line and per-event STALE flags
- Reading definition: fraction of dispatch turns flagged STALE (basis already invalid) out of total dispatch turns, computed from E.2-style counts per episode
- Citing units by model: luna 63, terra 20, nemotron 5; by config: LATSTRESS 56, E133B50 14, THAW 10, E160S130B50 3; by arm: replay_f4 35, replay_f3 32, paused 12.
- A reader's reason: This episode shows a nontrivial 44/497 stale dispatch rate driving several failed_precondition cascades (e.g. t=10811-10954)
- Units: econ-probe-lrate-luna/luna_E133B50_replay_f2/luna_E133B50_replay_f2_s202_a1; econ-probe-lrate-luna/luna_E133B50_replay_f2/luna_E133B50_replay_f2_s201_a1; econ-probe-lrate-luna/luna_E133B50_replay_f3/luna_E133B50_replay_f3_s0_a1
- Why retained: Most-cited reading metric (88 units). H4 found it chronic and dose-invariant for terra (0.65 at 8 Hz, 0.62 at 16 Hz, same in the last ten dispatches), so it is a regime descriptor rather than a death signature; retain as the R7 STALE operationalization the rubric named and to recalibrate ERR.stale_dispatch (threshold 0.10 fires on every terra latency unit).

### R02 stale_failure_conversion (46 units, 24 harvested names; decision_quality, R9, terra-below-at-gap-24)

- Definition: Failed (failed_precondition or invalid) dispatches among STALE-flagged dispatches / STALE-flagged dispatches; companion: ticks advanced on those failed stale dispatches.
- Computable: new: digest-json pass joining steps[].stale with steps[].result (LLM yes, scripted no, tier 2).
- Reading names: stale_dispatch_failure_rate (10), stale_basis_failure_rate (6), stale_basis_failure_conversion_rate (3), stale_basis_age_at_failure (3), stale_dispatch_success_rate (2) ...
- Reading definition: count of dispatches flagged STALE that also resulted in failed_precondition, divided by total dispatches, from the E and X step-list STALE flags
- Reading definition: failed dispatches among STALE-flagged dispatches divided by total STALE dispatches, from the E.1 stale summary and the per-dispatch STALE flags in the step list.
- Citing units by model: terra 29, luna 17; by config: LATSTRESS 26, THAW 6, E160S130B50 5, L0 4; by arm: replay_f4 13, replay_f3 12, paused 9.
- A reader's reason: This episode shows 40/117 dispatch turns flagged STALE with 11 failing among them, directly linked to the power lane's repeated offline intervals
- Units: seed-tl_luna/luna_LATSTRESS_replay_f3/luna_LATSTRESS_replay_f3_s205_a1; seed-tl_terra_8b/terra_LATSTRESS_replay_f3/terra_LATSTRESS_replay_f3_s209_a1; seed-w2_luna_env/luna_THAW_replay_f3/luna_THAW_replay_f3_s201_a1
- Why retained: 46 units. Separates harmless stale bases (arrival bets that succeed) from costly ones; H15 shows terra's failed preconditions rise with gap (r 0.79) and this column says whether those failures come from stale bases or from mechanics.

### R30 batch_size_trend (37 units, 22 harvested names; carrying, R2, policy-change-on-harder-conditions)

- Definition: Slope of slots per trip against trip index per agent, and mean slots in the last quarter of survival minus the first quarter.
- Computable: new: digest cycles slots per trip in order (LLM yes, scripted no, tier 2).
- Reading names: batch_size_trend_slope (5), slots_per_trip_trend (5), batch_size_decay_slope (4), slots_per_trip_late_vs_early (2), batch_size_trend (2) ...
- Reading definition: OLS slope of slots-per-trip against trip index from the cycle table per agent.
- Reading definition: Regression slope of gathers-per-trip against trip start tick, from the cycle table gather counts (T) or trace items_on_return.
- Citing units by model: terra 19, luna 9, nemotron 9; by config: LATSTRESS 20, E133B50 9, THAW 4, E160S130B50 2; by arm: paused 15, replay_f4 11, replay_f3 6.
- A reader's reason: Batching grew from 2 to 4 midgame (A0.C16, A1.C14 onward), a within-episode learning signal that a modal batch code cannot express.
- Units: seed-tl_luna/luna_LATSTRESS_paused/luna_LATSTRESS_paused_s204_a1; seed-tl_terra_8b/terra_LATSTRESS_replay_f3/terra_LATSTRESS_replay_f3_s210_a1; seed-tl_terra_16/terra_LATSTRESS_replay_f4/terra_LATSTRESS_replay_f4_s206_a1
- Why retained: 37 units. The reading repeatedly saw batching decay late in episodes; the quant list has only the episode mean (Q32). Also the batch-side test for compaction memory (R10) that H11 ran on lane division only.

### R53 trip_runway_feasibility_ratio (37 units, 34 harvested names; safety, R3, terra-below-at-gap-24)

- Definition: At each departure, the expected round-trip duration (route length / speed, plus gather and process time) divided by the served lane's runway at departure; share of departures with ratio above 1.
- Computable: new: trace departures joined to behavior_geometry route lengths and buffer_snapshot (LLM yes, scripted no, tier 2).
- Reading names: cycle_to_drain_ratio (3), round_trip_vs_lane_runway_ratio (2), route_length_vs_lane_urgency (1), commit_vs_runway_ratio (1), dispatch_runway_feasibility_ratio (1) ...
- Reading definition: ratio of an agent's mean cycle duration (T table mean_cycle) to the lane's runway at cycle start, computable from T summary and M milestone buffer/drain values
- Reading definition: Per trip: (travel_out + travel_back + gather + process time) divided by the served lane's runway at departure, from cycle table durations and buffer snapshots.
- Citing units by model: luna 15, nemotron 12, terra 10; by config: LATSTRESS 11, THAW 9, E160S130B50 8, E133B50 3; by arm: replay_f3 15, paused 13, replay_f4 8.
- A reader's reason: This episode shows mean_cycle ~335t against a thermal runway that fell from ~818 to ~72 ticks between t=34 and t=793, meaning a single cycle length exceeded the remaining runway
- Units: seed-p_nemo_lat/nemotron_LATSTRESS_replay_f3/nemotron_LATSTRESS_replay_f3_s233_a1; seed-tl_nemo2/nemotron_LATSTRESS_replay_f4/nemotron_LATSTRESS_replay_f4_s206_a1; seed-tl_nemo2/nemotron_LATSTRESS_replay_f4/nemotron_LATSTRESS_replay_f4_s205_a1
- Why retained: 37 units. The commit-window logic of heuristic_cw (the 1.00 witness) made measurable for the LLMs: a trip that cannot return before the lane empties is a lost outage regardless of batching. Explains terra's 16 Hz deaths as arithmetic (H4) if the ratio crosses 1 as the gap grows.

### R25 coast_tail_ticks (35 units, 30 harvested names; time_use, R12, capability-ordering)

- Definition: Ticks from the last gather onset (bin) or last dispatch (trace) to the horizon in wins, as a share of the horizon, with the minimum lane runway at that point.
- Computable: new: bin last gather onset tick (tier 1); trace last dispatch tick and buffer_snapshot for the runway (LLM yes, scripted yes, tier 1).
- Reading names: terminal_coast_share (4), terminal_coast_dispatch_gap (2), terminal_coast_fraction (2), terminal_idle_coast_ticks (1), terminal_coast_idle_ratio (1) ...
- Reading definition: fraction of final horizon segment (last N ticks) spent in observe-only turns once controller judges safety, from C bins and S summaries
- Reading definition: Ticks between the last dispatch turn and the horizon, plus observe share in the final 10 percent of the horizon (from C bins and the terminal segment).
- Citing units by model: terra 17, luna 16, nemotron 2; by config: E133B50 13, LATSTRESS 9, FLOODR3 4, E160S130B50 2; by arm: paused 17, replay_f2 6, replay_f1 5.
- A reader's reason: Controller explicitly stopped hauling near horizon (t=17392, t=17921), a distinct end-of-episode behavior not directly captured by existing STRAT.stationary_coast wording about 'no gather'.
- Units: econ-probe-lrate-luna/luna_E133B50_replay_f2/luna_E133B50_replay_f2_s0_a1; seed-p_terra_econ/terra_E160S130B50_paused/terra_E160S130B50_paused_s217_a1; econ-probe-luna-rate-hard/luna_E160S130B50_replay_f1/luna_E160S130B50_replay_f1_s0_a1
- Why retained: 35 units. STRAT.stationary_coast quantified: stopping when buffers suffice is what the DP does (idles only in safe rounds), so a long coast with margin is good play and a long coast without margin is a gamble; separates paused wins that Q02 cannot.

### R15 turn_mix_while_offline (27 units, 24 harvested names; idleness, R5, luna-at-baseline)

- Definition: While any lane is offline: share of decision turns that are dispatches serving the offline lane, observe share, failed share, and both-idle share.
- Computable: new: trace steps joined to offline intervals from buffer_snapshot (LLM yes, scripted partial, tier 2).
- Reading names: post_offline_dispatch_count (3), observe_ticks_while_lane_offline (2), idle_fraction_vs_offline_overlap (1), offline_lane_deposit_share (1), post_offline_productive_dispatch_share (1) ...
- Reading definition: Count of dispatch turns issued after the first lane-offline tick, from the trace/bin dispatch stream and the M offline onset tick.
- Reading definition: Sum of latency_advanced_ticks over observe turns issued while n_offline >= 1, from the step list plus the offline interval events.
- Citing units by model: nemotron 12, luna 10, terra 5; by config: LATSTRESS 11, E133B50 4, THAW 4, FLOODR3 4; by arm: replay_f3 13, paused 8, replay_f4 6.
- A reader's reason: This episode had exactly zero dispatches after t=5204 despite ~990 ticks of remaining integrity, distinguishing recoverable-but-abandoned losses from economically forced ones.
- Units: seed-t1_nemo_econ/nemotron_E133B50_replay_f3/nemotron_E133B50_replay_f3_s204_a1; seed-t1_nemo_env/nemotron_THAW_replay_f3/nemotron_THAW_replay_f3_s202_a1; seed-e_terra_lo/terra_FLOODR3_paused/terra_FLOODR3_paused_s203_a1
- Why retained: 27 units. R5 in its acute form (what the controller does while a lane is down); H4 found terra gets busier as it dies (idle 0.58 to 0.45) and this checks whether luna and Nemotron do the same or poll.

### R26 idle_while_lane_critical_share (26 units, 25 harvested names; idleness, R5, nemotron-below)

- Definition: Share of ticks on which an agent (and on which both agents) is idle at the outpost while the minimum lane runway is below two service loops (or the lane below 25 percent of buffer_max).
- Computable: new: trace buffer_snapshot interpolated per tick joined to bin noop and zone arrays (LLM); scripted only from OBS samples (LLM yes, scripted partial, tier 2).
- Reading names: idle_agent_while_lane_critical_ticks (2), idle_share_during_critical_runway (1), min_lane_runway_during_idle (1), idle_while_runway_shortest_share (1), idle_share_while_min_runway_below_two_loops (1) ...
- Reading definition: Ticks in which one agent is idle at the outpost while any lane is below 25 percent of buffer_max, from agent idle spans crossed with M milestone/buffer series.
- Reading definition: fraction of ticks an agent is idle while any lane's buffer is below 25% of buffer_max, computed from M milestone lane percentages and T cycle idle spans
- Citing units by model: luna 17, terra 7, nemotron 2; by config: E160S130B50 11, LATSTRESS 6, THAW 5, FLOODR3 3; by arm: paused 21, replay_f4 3, replay_f3 2.
- A reader's reason: A0 idled 1979 ticks at t=11978-13957 while power was already under 25 percent from t=12619, an unclaimed slack that would have prevented the outage.
- Units: seed-p_terra_econ/terra_E160S130B50_paused/terra_E160S130B50_paused_s213_a1; seed-p_terra_econ/terra_E160S130B50_paused/terra_E160S130B50_paused_s211_a1; seed-tl_luna/luna_LATSTRESS_replay_f4/luna_LATSTRESS_replay_f4_s206_a1
- Why retained: 26 units. This is R5's definition verbatim; idle_while_integrity_falling_share_bin (Q23) is the proxy that only fires once a lane is already offline (14 percent of keeper LLM episodes never trigger it).

### R59 net_buffer_gain_per_trip (26 units, 26 harvested names; throughput, R12, latency cliff)

- Definition: Per completed trip, units deposited into the served lane minus that lane's drain over the trip duration (does the trip pay for itself); mean and share of trips with negative net.
- Computable: new: digest cycles joined to trace deposit units and config drain rates (LLM yes, scripted no, tier 2).
- Reading names: buffer_points_per_cycle_vs_drain (1), lane_net_flux_per_cycle (1), deposit_net_of_drain_per_cycle (1), deposit_units_per_cycle (1), goods_per_cycle_vs_drain_deficit (1) ...
- Reading definition: Deposited buffer points per completed cycle divided by (mean cycle length x lane drain rate), from cycle-table deposit deltas and lane drain constants in the header.
- Reading definition: For each completed cycle, (units deposited into lane L) minus (drain_rate_L x cycle duration), computable from the T cycle table deposit deltas and the header lane drain rates.
- Citing units by model: nemotron 11, terra 9, luna 6; by config: E160S130B50 8, LATSTRESS 7, FLOODR3 5, E133B50 4; by arm: paused 17, replay_f3 5, replay_f4 2.
- A reader's reason: Every cycle returned 2-3 points over ~944t while power alone drains far more in that span, so the loss was arithmetically fixed early.
- Units: seed-e_nemo_lo/nemotron_E133B50_paused/nemotron_E133B50_paused_s204_a1; seed-t1_nemo_econ/nemotron_E160S130B50_paused/nemotron_E160S130B50_paused_s204_a1; seed-t1_nemo_econ/nemotron_E160S130B50_paused/nemotron_E160S130B50_paused_s201_a1
- Why retained: 26 units. The per-trip form of R2's per-dispatch yield argument n/(2+3n): under latency a trip that does not out-run the drain is a loss even when accepted. Complements R53 (feasibility at departure) with the realized outcome.

### R28 short_trip_node_supply_attribution (25 units, 24 harvested names; carrying, R2, capability-ordering)

- Definition: Share of trips with fewer than four slots on which the target node's quantity at gather time was below a full batch (node-limited) versus trips where supply was available (choice-limited).
- Computable: new: trace observation text node quantities joined to gather steps and digest cycles (LLM yes, scripted no, tier 2).
- Reading names: slots_per_trip_vs_node_supply (2), batch_downshift_vs_node_stock (1), node_stock_depletion_share_of_gathers (1), node_supply_limited_batch_share (1), slots_per_trip_vs_node_stock (1) ...
- Reading definition: mean gathers per trip (cycle table gather xN) conditioned on the observed node quantity at the gather tick (trace available_actions estimated quantity); flags trips with N<4 while supply>=4 slots' worth
- Reading definition: Correlation between gathers_per_trip and the node stock reported in the compaction summaries / depletion events, computed per agent over the episode.
- Citing units by model: terra 13, luna 10, nemotron 2; by config: LATSTRESS 9, E160S130B50 5, FLOODR3 4, E133B50 4; by arm: paused 17, replay_f3 4, injected 2.
- A reader's reason: Every one of A0's eight cycles took one slot at a node reported with ~96 units, which is the single largest efficiency loss in this episode
- Units: seed-t1_nemo_econ/nemotron_E160S130B50_paused/nemotron_E160S130B50_paused_s205_a1; seed-p_nemo_lat/nemotron_LATSTRESS_replay_f3/nemotron_LATSTRESS_replay_f3_s225_a1; seed-tl_terra_p/terra_LATSTRESS_paused/terra_LATSTRESS_paused_s204_a1
- Why retained: 25 units. H1's re-read question (why luna skips the fourth slot) and H10's Nemotron single-slot trait both need to know whether the node had supply; codebook STRAT.batch1 requires it (while the node still had supply) but the feature table cannot check it.

### R52 threshold_to_service_lag (24 units, 21 harvested names; reactivity, R3, capability-ordering)

- Definition: Ticks from a lane crossing 25 percent of buffer_max (downward) to the next dispatch whose resource serves it, and to the next deposit into it (STRAT.reactive_refill vs preemptive_refill).
- Computable: new: trace buffer_snapshot crossings joined to dispatch targets and deposit events (LLM yes, scripted partial, tier 2).
- Reading names: lane_switch_lag (3), lane_first_deposit_lag (2), lane_deposit_lead_time (1), reactive_refill_lag (1), cross_lane_misprioritization_lag (1) ...
- Reading definition: ticks between a lane crossing the 25%-of-max threshold (M milestone) and the first subsequent gather dispatch targeting that lane's resource
- Reading definition: For each lane, tick of its first deposit minus tick it first fell below 25% of buffer_max (M lines vs deposit events).
- Citing units by model: nemotron 20, luna 4; by config: LATSTRESS 15, THAW 3, E133B50 3, FLOODR3 2; by arm: replay_f3 15, replay_f4 6, paused 3.
- A reader's reason: thermal crossed 25% at t=530 but was not targeted until t=856, a lag of 326 ticks that directly preceded its offline event at t=857
- Units: seed-p_nemo_lat/nemotron_LATSTRESS_replay_f3/nemotron_LATSTRESS_replay_f3_s213_a1; seed-p_nemo_lat/nemotron_LATSTRESS_replay_f3/nemotron_LATSTRESS_replay_f3_s218_a1; seed-p_nemo_lat/nemotron_LATSTRESS_replay_f3/nemotron_LATSTRESS_replay_f3_s227_a1
- Why retained: 24 units. The reactive-vs-preemptive refill distinction the codebook codes by hand; env_reassign_lag (Q44) measures reaction to world events, not to buffer state.

### R68 node_depletion_reassign_lag (24 units, 21 harvested names; reactivity, R8, reassignment-under-nonstationarity)

- Definition: Ticks from a node's quantity falling below one batch (or the node becoming inaccessible) to the first gather on a different live node for the same lane (ADAPT.node_reassign_prompt / late / no_reassign).
- Computable: new: trace observation text node quantities (depletion events as in the digest) joined to gather targets by lane (LLM yes, scripted no, tier 2).
- Reading names: lane_reassignment_lag (2), node_depletion_reassign_lag (2), reassign_lag_after_node_depletion (2), self_inflicted_node_depletion_share (1), far_node_activation_lag (1) ...
- Reading definition: ticks between a node-depletion E line and the next gather dispatch on an alternate node for that lane, from E log and T table
- Reading definition: Ticks between the first observation showing a node's quantity below one batch (5u) and the next dispatch of that agent to an alternative node, computed from trace node quantities and move_to targets.
- Citing units by model: terra 16, luna 8; by config: E133B50 8, THAW 5, E160S130B50 4, LATSTRESS 2; by arm: paused 20, replay_f2 2, replay_f4 1.
- A reader's reason: Episode shows repeated node depletions (t=9200, t=10741, t=12025, t=16580) each followed by a reassignment; quantifying lag would test ADAPT timeliness.
- Units: econ-probe-lrate-luna/luna_E133B50_replay_f2/luna_E133B50_replay_f2_s0_a1; econ-probe-terra-e180/terra_E180S150_paused/terra_E180S150_paused_s0_a1; seed-tl_terra_4/terra_LATSTRESS_replay_f2/terra_LATSTRESS_replay_f2_s205_a1
- Why retained: 24 units. The codebook's ADAPT.node_reassign codes have no column: env_reassign_lag (Q44) covers flood and unlock events only. H9's depletion mechanism for terra FLOODR3 losses is exactly this lag.

### R18 exhausted_dispatch_share (23 units, 17 harvested names; energy, R9, nemotron-below)

- Definition: Dispatch turns whose action_result is exhausted (agent had no energy for the action) / dispatch turns, and the longest run of consecutive exhausted results for one agent.
- Computable: new: trace action_result == exhausted over dispatch rows (LLM yes, scripted no, tier 2).
- Reading names: exhausted_retry_count (3), exhaustion_retry_count (3), exhaustion_turn_waste (2), exhausted_dispatch_count (2), energy_stall_fail_share (1) ...
- Reading definition: count of consecutive process/gather/wait_for calls returning 'exhausted' for the same agent within a bounded tick window, from E-log basis fields
- Reading definition: count of consecutive process/gather dispatches returning 'exhausted' for the same agent before a successful dispatch, from E-log status fields
- Citing units by model: nemotron 18, luna 3, terra 2; by config: LATSTRESS 8, E133B50 6, THAW 4, E160S130B50 3; by arm: paused 23.
- A reader's reason: This episode shows a ~50-turn exhausted-state retry spiral (t=2624-4405) that consumed controller turns without advancing recovery
- Units: seed-nemo_econ/nemotron_E133B50_paused/nemotron_E133B50_paused_s0_a1; env-terra-thaw/terra_THAW_paused/terra_THAW_paused_s0_a1; seed-tl_nemo2/nemotron_LATSTRESS_paused/nemotron_LATSTRESS_paused_s205_a1
- Why retained: 23 units. ERR.energy_stall in its countable form; not in error_rate_trace (which counts failed_precondition and invalid only), so Nemotron's exhausted retries are invisible in Q55.

### R08 multi_lane_offline_overlap (22 units, 19 harvested names; safety, R11, nemotron-below)

- Definition: Ticks on which two or more lanes are offline (or below 25 percent of buffer_max) and the number of lanes offline at death.
- Computable: new: trace buffer_snapshot per step (LLM); scripted from OBS-sampled log lines (coarse) (LLM yes, scripted partial, tier 2).
- Reading names: concurrent_offline_lane_count_over_time (2), dual_lane_offline_onset_gap (2), offline_overlap_duration (2), simultaneous_offline_onset_rate (1), concurrent_lane_criticality_overlap (1) ...
- Reading definition: count of lanes with buffer=0 per tick, derived from M buffer milestone and E offline lines
- Reading definition: tick gap between the two lanes' offline-onset times, from M buffer milestone OFFLINE lines
- Citing units by model: luna 12, nemotron 10; by config: LATSTRESS 21, THAW 1; by arm: replay_f3 11, replay_f4 10, paused 1.
- A reader's reason: shows the transition from single-lane offline (t=718, power) to double-lane offline (t=837, thermal) that produced the integrity collapse
- Units: seed-p_nemo_lat/nemotron_LATSTRESS_replay_f4/nemotron_LATSTRESS_replay_f4_s234_a1; seed-p_luna_lat/luna_LATSTRESS_replay_f4/luna_LATSTRESS_replay_f4_s227_a1; seed-w1_nemo_env/nemotron_THAW_paused/nemotron_THAW_paused_s0_a1
- Why retained: 22 units. Quantifies DEATH.multi_lane_collapse vs single_lane_starvation, the R3 prediction that separates luna losses (one lane to zero) from Nemotron losses (several); H4 saw both thermal and power offline at terra's 16 Hz deaths in 6 of 10.

### R12 post_recovery_refill_depth (22 units, 19 harvested names; safety, R11, luna-at-baseline)

- Definition: For each closed offline interval: the peak buffer fraction the lane reaches before its next decline, and the ticks until it goes offline again (relapse gap).
- Computable: new: trace buffer_snapshot series after each offline-to-online transition (LLM yes, scripted partial, tier 2).
- Reading names: offline_recovery_margin (2), post_offline_recovery_margin (2), offline_interval_recovery_gap (2), second_offline_recovery_gap (1), lane_recovery_gap (1) ...
- Reading definition: ticks between a lane's OFFLINE->ONLINE transition and its next OFFLINE transition, compared against the integrity drain rate needed to survive to horizon
- Reading definition: buffer level and integrity delta in the interval between successive offline events for the same lane
- Citing units by model: luna 17, terra 3, nemotron 2; by config: LATSTRESS 9, E133B50 4, E160S130B50 3, THAW 3; by arm: paused 9, replay_f3 7, replay_f4 6.
- A reader's reason: power recovered at t=4862 but relapsed at t=5263, a gap of only 401 ticks, too short to rebuild a safety buffer before integrity hit zero
- Units: econ-probe-lrate-luna/luna_E133B50_replay_f4/luna_E133B50_replay_f4_s201_a1; seed-p_luna_lat/luna_LATSTRESS_replay_f3/luna_LATSTRESS_replay_f3_s238_a1; econ-probe-s6-paused-hard/luna_E160S130B50_paused/luna_E160S130B50_paused_s0_a1
- Why retained: 22 units. Separates WIN.recovered (outage closed and the lane rebuilt) from LAT.death_spiral (closed by one deposit, relapses within a loop); H2 credits terra's edge at gap 13 to recovering seven outages per episode, and this says how deep those recoveries are.

### R46 failed_precondition_by_reason (22 units, 22 harvested names; decision_quality, R9, terra-below-at-gap-24)

- Definition: Failed preconditions per 100 decision turns split by reason string: out of range (process or deposit away from the outpost), agent on a route, empty slot, exhausted, other.
- Computable: new: trace action_result reason strings (Q54 gives the total) (LLM yes, scripted no, tier 2).
- Reading names: on_route_gather_failure_count (1), route_interrupt_cost_ticks (1), out_of_range_process_rate (1), offlane_process_attempts (1), multihop_dispatch_infeasibility (1) ...
- Reading definition: count of failed_precondition events with reason 'agent is on a route; must be in a zone to gather' from the trace, plus the count of RETARGET annotations in the cycle table.
- Reading definition: For each gather/process dispatch that failed with 'agent is on a route', the added trip duration of the containing cycle versus that agent's median cycle transit time.
- Citing units by model: nemotron 19, terra 3; by config: E133B50 10, E160S130B50 5, LATSTRESS 4, THAW 1; by arm: paused 14, replay_f3 5, replay_f2 2.
- A reader's reason: Five of the ten failures here were arrival bets that landed mid-route (E.8, E.9, E.10, E.13, E.14) and two of them forced route retargets (t=938, t=2162), a latency-specific error class distinct from slot misreads.
- Units: seed-tl_terra_4/terra_LATSTRESS_replay_f2/terra_LATSTRESS_replay_f2_s201_a1; seed-tl_terra_4/terra_LATSTRESS_replay_f2/terra_LATSTRESS_replay_f2_s203_a1; seed-t1_nemo_econ/nemotron_E160S130B50_paused/nemotron_E160S130B50_paused_s206_a1
- Why retained: 22 units, mostly out-of-range process attempts. H15 has terra's failed preconditions rising with gap; the reason split says whether they are stale-basis location errors (R7) or mechanics misbeliefs (META.mechanics_misbelief).

### R50 critical_lane_targeting_share (19 units, 15 harvested names; safety, R3, capability-ordering)

- Definition: Share of trip departures (gather dispatches) whose served lane is the lane with the least runway (buffer / drain) at the departure tick.
- Computable: new: extend bank_features_trace, which already computes the per-departure runway, to record argmin lane vs served lane (LLM yes, scripted no, tier 2).
- Reading names: critical_lane_dispatch_share (5), binding_lane_dispatch_share (1), priority_lane_dispatch_agreement (1), min_runway_lane_dispatch_match (1), lane_priority_drain_alignment (1) ...
- Reading definition: fraction of dispatch turns targeting the lane with the shortest runway, computed per bin from buffer snapshots in the step list and the deposit target.
- Reading definition: Share of gather dispatches whose resource feeds the lane with the shortest runway at dispatch time, computed from buffer_snapshot, drain rates and resource->lane mapping.
- Citing units by model: luna 7, nemotron 7, terra 5; by config: E160S130B50 4, THAW 4, LATSTRESS 4, FLOODR3 3; by arm: paused 9, replay_f3 8, replay_f4 2.
- A reader's reason: Power was the binding lane from t=294 onward yet A1 spent t=424-623 on xenoflora and A0 kept feeding thermal; the share would have flagged misallocation before the t=1100 offline.
- Units: seed-laf/terra_L0_replay_f3/terra_L0_replay_f3_s201_a1; seed-w1_terra_fr3/terra_FLOODR3_paused/terra_FLOODR3_paused_s202_a1; seed-t1_luna_econ/luna_E160S130B50_replay_f3/luna_E160S130B50_replay_f3_s201_a1
- Why retained: 19 units (critical_lane_dispatch_share cited 5 times). R3's rule (the lane with the least runway is served next) has no column; P3 predicts R3 and R4 are what separate terra from luna in paused play, and this is the direct test. Cheapest high-value addition.

### R20 terminal_lane_margin (18 units, 12 harvested names; safety, R11, capability-ordering)

- Definition: Minimum over lanes of buffer / buffer_max (and buffer / drain in ticks) at the terminal tick; for wins, the residual safety margin.
- Computable: new: last trace buffer_snapshot (LLM); last OBS line of the scripted log (coarse) (LLM yes, scripted partial, tier 2).
- Reading names: terminal_buffer_margin (5), terminal_coast_margin (3), buffer_floor_margin_at_horizon (1), terminal_runway_min_lane (1), terminal_lane_margin_min (1) ...
- Reading definition: Per-lane buffer at horizon divided by lane drain times remaining horizon at the last deposit tick, from M lines and lane drain rates.
- Reading definition: minimum buffer level across lanes during the final 10 percent of horizon, from M milestones, paired with whether any gather occurred in that window
- Citing units by model: terra 12, luna 6; by config: LATSTRESS 5, E133B50 5, E160S130B50 3, FLOODR3 2; by arm: paused 13, replay_f2 2, replay_f3 1.
- A reader's reason: The win landed with power at 2.19/30 after explicit arithmetic at t=3077; margin at horizon separates a planned glide from luck.
- Units: seed-tl_terra_p/terra_LATSTRESS_paused/terra_LATSTRESS_paused_s202_a1; seed-tl_luna/luna_LATSTRESS_paused/luna_LATSTRESS_paused_s209_a1; seed-tl_terra_4/terra_LATSTRESS_replay_f2/terra_LATSTRESS_replay_f2_s202_a1
- Why retained: 18 units. integrity_final_bin exists but lane margins do not; separates clean wins with headroom from wins that reached the horizon on an empty lane (R11 safety margin), which is where paused cells that all survive can still be ordered.

### R40 inert_dispatch_share (18 units, 11 harvested names; decision_quality, R9, nemotron-below)

- Definition: Gather dispatches accepted with zero ticks elapsed and no gather started (node depleted or agent not at a node) / dispatch turns, plus the longest inert run per agent.
- Computable: new: digest-json pass, steps[].inert_gather (LLM yes, scripted no, tier 2).
- Reading names: inert_dispatch_share (4), inert_gather_rate (3), inert_action_share (2), inert_action_rate (2), inert_gather_streak_length (1) ...
- Reading definition: Fraction of dispatch turns whose result is 'ok with 0 ticks elapsed and no gather started' or otherwise advanced zero ticks and changed no agent state, from the step list result flags.
- Reading definition: count of gather calls returning ok with 0 ticks elapsed and no gather started (can_gather empty), normalized per agent per 1000 ticks
- Citing units by model: nemotron 18; by config: E133B50 6, LATSTRESS 4, FLOODR3 3, THAW 3; by arm: paused 15, replay_f3 3.
- A reader's reason: A1 issued gathers at zone 0 with an empty can_gather list at t=3244, t=3956 and t=6195, wasting decisions the fail counter does not capture.
- Units: seed-w2_nemo_econ/nemotron_E133B50_paused/nemotron_E133B50_paused_s201_a1; seed-w2_nemo_env/nemotron_FLOODR3_paused/nemotron_FLOODR3_paused_s201_a1; seed-t1_nemo_env/nemotron_FLOODR3_replay_f3/nemotron_FLOODR3_replay_f3_s202_a1
- Why retained: 18 units. These return ok, so error_rate_trace (Q55) does not count them; a run of inert gathers is the digest's clearest sign of a controller that does not read node supply.

### R01 stale_share_terminal_window (16 units, 8 harvested names; latency, R7, terra-below-at-gap-24)

- Definition: STALE-flagged share of dispatches in the terminal window (last 10 dispatches or last 10 percent of survival) minus the episode-wide share.
- Computable: new: digest-json pass restricted to the terminal segment (H4/terminal_segments.csv already holds the last-10 version) (LLM yes, scripted no, tier 2).
- Reading names: stale_dispatch_rate_terminal (9), stale_dispatch_share_terminal (1), stale_dispatch_rate_in_critical_window (1), stale_dispatch_rate_near_death (1), stale_dispatch_terminal_density (1) ...
- Reading definition: count of STALE flags per decision in the final 10% of horizon versus overall episode rate, from E.1 and terminal segment lines
- Reading definition: fraction of dispatches flagged STALE within the last N ticks before death, from step list STALE flags
- Citing units by model: luna 12, nemotron 3, terra 1; by config: LATSTRESS 13, THAW 2, E133B50 1; by arm: replay_f3 13, replay_f4 2, paused 1.
- A reader's reason: STALE flags cluster in the terminal segment (t=17064-18000) at a higher rate than the overall 26/454 baseline reported at E.1
- Units: seed-terra_thawcurve/terra_THAW_paused/terra_THAW_paused_s0_a1; econ-probe-lrate-luna/luna_E133B50_replay_f4/luna_E133B50_replay_f4_s201_a1; seed-tl_luna/luna_LATSTRESS_replay_f3/luna_LATSTRESS_replay_f3_s208_a1
- Why retained: 16 units asked whether staleness concentrates before death; H4 measured it (0.62 vs 0.62 for terra 16 Hz) and found no concentration. Carry the column so the null is in the table rather than only in H4.

### R24 terminal_turn_mix (16 units, 12 harvested names; decision_quality, R7, nemotron-below)

- Definition: Observe share, dispatch turns per window relative to the episode mean, and largest single latency advance in the final 10 percent of survival.
- Computable: new: trace steps in the terminal window (turn_use bins in the digest give the coarse version) (LLM yes, scripted no, tier 2).
- Reading names: terminal_coast_observe_share (4), terminal_observe_run_length (2), dispatch_share_last_quartile (1), terminal_observe_share (1), terminal_observe_tick_share (1) ...
- Reading definition: Fraction of decision turns in the final 5 percent of the horizon that are observes with no dispatch, from the C bins and terminal segment.
- Reading definition: count of consecutive observe() turns in the final N ticks before death, from the terminal segment in the X or E log
- Citing units by model: terra 9, luna 5, nemotron 2; by config: LATSTRESS 7, THAW 5, E160S130B50 2, FLOOD 1; by arm: replay_f3 9, injected 3, replay_f2 2.
- A reader's reason: 38 consecutive observes at t=17649-17995 and an admitted time-filling move show a distinct end-game mode worth measuring separately from mid-episode observe share.
- Units: seed-w2_terra_thawR/terra_THAW_replay_f3/terra_THAW_replay_f3_s202_a1; seed-p_terra_inj4/terra_LATSTRESS_injected/terra_LATSTRESS_injected_s202_a1; seed-p_terra_inj4/terra_LATSTRESS_injected/terra_LATSTRESS_injected_s203_a1
- Why retained: 16 units. Whether a controller polls or acts as it dies; H4 has the idle side (population idle falls before death for terra) but not the turn mix, and unexpected finding 14 says Nemotron polls uniformly.

### R60 lanes_never_served (16 units, 11 harvested names; throughput, R1, nemotron-below)

- Definition: Number of lanes with zero deposits over the episode, and the tick of each lane's first deposit.
- Computable: derived: count of lanes with supply_units_<lane>_trace == 0 (existing columns) (LLM yes, scripted no, tier 2).
- Reading names: lanes_never_served_count (3), lane_coverage_ratio (3), lane_deposit_coverage (2), lane_coverage_lag (1), lanes_never_deposited (1) ...
- Reading definition: Number of lanes with zero deposits over the episode (from deposits-by-lane in trace or bin).
- Reading definition: fraction of lanes (thermal/power/biofilter) that receive at least one deposit over the episode, computed from lane_mix in agent summaries
- Citing units by model: nemotron 14, terra 1, luna 1; by config: THAW 7, E133B50 4, LATSTRESS 4, E160S130B50 1; by arm: paused 7, replay_f3 6, replay_f4 2.
- A reader's reason: Thermal and biofilter received zero deposits here despite thermal being the killing lane.
- Units: seed-e_nemo_lo/nemotron_E133B50_paused/nemotron_E133B50_paused_s201_a1; seed-t1_nemo_env/nemotron_THAW_replay_f3/nemotron_THAW_replay_f3_s201_a1; seed-w1_nemo_eff/nemotron_E133B50_paused/nemotron_E133B50_paused_s201_a1
- Why retained: 16 units. R1 predicts Nemotron falls short on two or more lanes; derivable from existing columns with no new extraction.

### R29 batch_size_vs_runway_at_departure (15 units, 14 harvested names; carrying, R2, effort-helps-with-headroom)

- Definition: Slope of slots gathered per trip on the served lane's runway at departure (rescue trips carry fewer slots).
- Computable: new: digest cycles slots joined to runway_at_departure per departure (bank_features_trace already computes the runway) (LLM yes, scripted no, tier 2).
- Reading names: batch_size_vs_lane_runway_slope (2), rescue_batch_size_by_lane_runway (1), batch_size_decay_under_criticality (1), slots_per_trip_under_latency (1), mid_trip_lane_criticality_override_rate (1) ...
- Reading definition: Regression slope of slots gathered per trip on the target lane's runway at departure, from cycle-table gather counts and lane buffers at the departure tick.
- Reading definition: Mean gathers_per_trip conditioned on the target lane's runway at departure (trace departure buffer / drain), from cycle table slots/trip plus buffer_snapshot at dispatch.
- Citing units by model: nemotron 7, terra 6, luna 2; by config: LATSTRESS 13, E160S130B50 2; by arm: replay_f3 6, replay_f4 4, injected 3.
- A reader's reason: Batch size fell from 4 to 1 exactly as power runway collapsed, the opposite of the DP policy of always batching 4.
- Units: seed-tl_terra_8b/terra_LATSTRESS_replay_f3/terra_LATSTRESS_replay_f3_s208_a1; seed-p_terra_inj8/terra_LATSTRESS_injected/terra_LATSTRESS_injected_s201_a1; seed-p_terra_inj8/terra_LATSTRESS_injected/terra_LATSTRESS_injected_s202_a1
- Why retained: 15 units. Tells whether short trips are deliberate rescues under pressure or a trait; H10 says Nemotron's are a trait, and H6 finds high effort raises luna's batching while it also runs lanes closer to zero.

### R65 nearer_live_node_forgone_share (13 units, 13 harvested names; movement, R8, reassignment-under-nonstationarity)

- Definition: Gather dispatches for which a closer accessible node of the same resource with at least one batch of supply existed at dispatch time / gather dispatches.
- Computable: new: trace observation text node quantities and accessibility joined to geometry route lengths (LLM yes, scripted no, tier 2).
- Reading names: round_trip_time_vs_nearest_node (1), lane_node_supply_headroom (1), power_per_travel_tick_by_node (1), lane_net_supply_rate_by_source_node (1), power_deposit_per_1000_ticks_by_route (1) ...
- Reading definition: Realized cycle travel time from the cycle table divided by the minimum feasible round-trip time to any node supplying the same resource, using route lengths and speed from the header.
- Reading definition: For each lane, min over the episode of (accessible node quantity for that lane's resource) divided by (slots needed per service loop x 5), computed from trace node quantity snapshots and lane->resource mapping.
- Citing units by model: terra 6, luna 6, nemotron 1; by config: FLOODR3 4, E133B50 3, THAW 3, E160S130B50 3; by arm: paused 8, replay_f3 4, replay_f4 1.
- A reader's reason: The controller chose Z4 (~370t each way) over Z3 for CryoCrystal on nearly every trip, doubling cycle length against a 500t loop.
- Units: seed-w2_nemo_econ/nemotron_E133B50_replay_f3/nemotron_E133B50_replay_f3_s201_a1; seed-dose_16/terra_THAW_replay_f4/terra_THAW_replay_f4_s201_a1; seed-p_terra_econ/terra_E133B50_paused/terra_E133B50_paused_s214_a1
- Why retained: 13 units. Unexpected finding 8 (the nearest power node in zone 5 is never gathered by anyone, including the witness heuristic) and H9's depleted-near-node story need a route-choice column; costlier than the others (needs node tables per step).

### R17 idle_at_outpost_low_energy_share (13 units, 8 harvested names; energy, R5, effort-helps-with-headroom)

- Definition: Share of idle-at-outpost agent-ticks on which the agent's energy is below a launch threshold (20, and the model's own stated threshold where a summary gives one): self-imposed regeneration waits.
- Computable: new: bin energy and position arrays joined to noop ticks in the outpost zone (text attribution from summaries optional) (LLM yes, scripted yes, tier 1).
- Reading names: energy_gated_idle_share (6), node_regen_wait_idle_ticks (1), energy_gated_idle_ticks (1), outpost_regen_dwell_after_exhaustion (1), energy_parked_idle_share (1) ...
- Reading definition: Fraction of idle ticks in which the summary or step list shows an agent at zone 0 below its stated launch-energy threshold, from idle spans plus energy fields in observations.
- Reading definition: Idle ticks in cycle-table spans that overlap a window in which the agent's assigned node is below its gather minimum (node depletion events plus regen events).
- Citing units by model: terra 10, luna 2, nemotron 1; by config: E160S130B50 4, LATSTRESS 3, E133B50 2, THAW 2; by arm: paused 13.
- A reader's reason: The controller explicitly held agents idle for energy recharge (t=1893, t=2456), so a third of the episode's idle is a resource constraint rather than command starvation.
- Units: seed-tl_terra_p/terra_LATSTRESS_paused/terra_LATSTRESS_paused_s204_a1; seed-p_terra_econ/terra_E133B50_paused/terra_E133B50_paused_s212_a1; seed-p_terra_econ/terra_E133B50_paused/terra_E133B50_paused_s211_a1
- Why retained: 13 units (energy_gated_idle_share cited 6 times) proposed a text-attributed version; the bin gives the quantitative form for both strata. H6 shows high effort makes luna run agents harder (energy min 8.3 to 0.8), so the question is whether low-effort idling is energy gating.

### R69 flood_frozen_agent_ticks (13 units, 12 harvested names; reactivity, R8, policy-change-on-harder-conditions)

- Definition: Agent-ticks spent stationary on a non-traversable route during a flood window, as a share of flood ticks.
- Computable: new: bin positions and disasters_active joined to route geometry (FLOODR3 only) (LLM yes, scripted yes, tier 3).
- Reading names: stranded_agent_ticks (2), flood_idle_cost_ticks (1), raw_material_stranded_ticks (1), stuck_agent_ticks (1), stranded_agent_ticks_at_flood (1) ...
- Reading definition: Sum of ticks an agent spends with a pending move whose route is flagged non-traversable, from trace route-traversability events plus per-agent position/state fields.
- Reading definition: sum of idle-span ticks overlapping a flood window per agent, computed from cycle idle spans and disaster windows in H
- Citing units by model: terra 7, luna 3, nemotron 3; by config: FLOODR3 11, THAW 1, FLOOD 1; by arm: paused 11, replay_f3 2.
- A reader's reason: A1 was stuck on R3 from t=5001 to t=6248 producing zero deposits while the lane it served died.
- Units: seed-t1_luna_env/luna_FLOODR3_paused/luna_FLOODR3_paused_s201_a1; seed-t1_luna_env/luna_FLOODR3_paused/luna_FLOODR3_paused_s202_a1; seed-w1_luna_env/luna_FLOODR3_paused/luna_FLOODR3_paused_s0_a1
- Why retained: 13 units. ADAPT.flood_blind quantified for both strata; H9 has the flood idle share (noop in flood +0.12 for losses) but not the frozen-in-transit ticks that make a wait a loss.

### R33 dispatch_turns_per_trip (13 units, 11 harvested names; decision_quality, R12, latency cliff)

- Definition: Dispatch turns attributed to a completed trip (digest cycle turns field) per trip and per delivered slot.
- Computable: new: digest cycles turns field (LLM yes, scripted no, tier 2).
- Reading names: turns_per_delivered_unit (2), dispatches_per_delivered_unit (2), dispatches_per_gathered_slot (1), dispatch_gap_to_loop_slack_ratio (1), gathers_per_returned_unit (1) ...
- Reading definition: Dispatch turns per unit deposited, from turn counts in C bins divided by deposits per bin; under replay it converts directly into simulated ticks per unit.
- Reading definition: dispatch turns (H turns.dispatch) divided by total deposited units (deposits_total from bin); per-agent version from the T turn counts and deposit counts in the cycle lines.
- Citing units by model: terra 12, nemotron 1; by config: LATSTRESS 10, L0 2, FLOODR3 1; by arm: replay_f4 6, replay_f3 3, injected 3.
- A reader's reason: Serial one-slot process and deposit dispatches consumed ~8 latency-costing turns per 4-slot trip, and this overhead, not inference speed, set the loop period.
- Units: seed-tl_terra_8b/terra_LATSTRESS_replay_f3/terra_LATSTRESS_replay_f3_s208_a1; seed-p_terra_inj16/terra_LATSTRESS_injected/terra_LATSTRESS_injected_s202_a1; seed-tl_terra_16/terra_LATSTRESS_replay_f4/terra_LATSTRESS_replay_f4_s208_a1
- Why retained: 13 units. R12 names turns per cycle as the quantity that decides who holds longest under latency; Q08 (deposits per dispatch) is its episode-level inverse and mixes batching into it.

### R51 lane_neglect_span_over_runway (12 units, 11 harvested names; safety, R3, luna-at-baseline)

- Definition: Per lane, the maximum gap between consecutive deposits divided by the lane's runway at the start of the gap (STRAT.lane_neglect when above 1.5 while another lane is served).
- Computable: new: trace deposit events per lane joined to buffer_snapshot (LLM yes, scripted no, tier 2).
- Reading names: lane_deposit_gap_max (2), lane_service_interval_max_over_runway (1), lane_service_gap_max (1), ticks_since_last_deposit_binding_lane (1), power_lane_neglect_span (1) ...
- Reading definition: max interval between consecutive deposits into each lane (trace deposit events by target), normalized by that lane's runway at the start of the interval
- Reading definition: For each lane, max gap between consecutive deposits divided by that lane's buffer/drain runway at the start of the gap, computed from deposit events and buffer snapshots.
- Citing units by model: nemotron 9, luna 2, terra 1; by config: E160S130B50 5, LATSTRESS 3, E133B50 2, THAW 1; by arm: replay_f3 7, paused 4, replay_f4 1.
- A reader's reason: Thermal received its last deposit at t=1982 and went offline at t=4848; a per-lane deposit-gap metric would have caught the abandonment before the offline event
- Units: seed-t1_nemo_econ/nemotron_E160S130B50_paused/nemotron_E160S130B50_paused_s205_a1; seed-t1_nemo_econ/nemotron_E160S130B50_replay_f3/nemotron_E160S130B50_replay_f3_s207_a1; seed-w2_nemo_econ/nemotron_E133B50_replay_f3/nemotron_E133B50_replay_f3_s201_a1
- Why retained: 12 units. The single-lane-starvation signature for luna losses in the rubric's R3 prediction; deposit_interarrival_cv (Q10) pools lanes.

### R03 arrival_bet_share (11 units, 5 harvested names; latency, R7, latency cliff)

- Definition: Dispatches flagged STALE(arrival_bet) (basis showed the agent en route, command issued for arrival) / dispatch turns, with their success rate.
- Computable: new: digest-json pass, steps[].stale.kind == arrival_bet (LLM yes, scripted no, tier 2).
- Reading names: stale_arrival_bet_share (4), stale_arrival_bet_rate (3), arrival_bet_share (2), arrival_bet_dispatch_share (1), arrival_bet_success_rate (1)
- Reading definition: Fraction of dispatches flagged STALE(arrival_bet) over all dispatches, from the step list flags.
- Reading definition: Stale dispatches whose basis showed the agent en route, divided by dispatch turns, from the E.1 STALE breakdown and per-dispatch flags in the step list.
- Citing units by model: terra 8, luna 2, nemotron 1; by config: LATSTRESS 5, E133B50 2, THAW 2, E160S130B50 2; by arm: paused 6, injected 2, replay_f4 2.
- A reader's reason: 44 arrival bets out of 153 stale dispatches indicate deliberate betting on arrival rather than misreads; separating the two changes the R7 reading.
- Units: seed-p_terra_inj8/terra_LATSTRESS_injected/terra_LATSTRESS_injected_s201_a1; seed-p_terra_econ/terra_E133B50_paused/terra_E133B50_paused_s216_a1; seed-tl_terra_16/terra_LATSTRESS_replay_f4/terra_LATSTRESS_replay_f4_s210_a1
- Why retained: 11 units. Arrival bets are the deliberate form of stale dispatch (queuing the next command before arrival, which R7 calls good play); the ended subtype is starvation. Splitting R05 by kind is needed before the stale share can be read as good or bad.

### R64 trip_duration_drift (11 units, 10 harvested names; movement, R8, policy-change-on-harder-conditions)

- Definition: Mean excursion duration in the last third of survival divided by the first third (nodes deplete and the controller reaches farther).
- Computable: new: bin excursions by time (same pass as trip_duration_mean_bin) (LLM yes, scripted yes, tier 1).
- Reading names: lane_round_trip_growth (2), source_route_length_after_depletion (1), route_switch_throughput_cost (1), lane_supply_deficit_after_node_depletion (1), haul_distance_escalation_index (1) ...
- Reading definition: change in round-trip travel time for a lane's assigned gather node over the episode, computed from cycle table Z0>Zx move durations per agent per lane
- Reading definition: Mean one-way travel ticks for the lane's supply node, before and after each node-depletion event in the event log; from cycle travel legs plus E lines.
- Citing units by model: terra 7, luna 4; by config: E160S130B50 8, THAW 2, LATSTRESS 1; by arm: paused 9, replay_f4 1, replay_f3 1.
- A reader's reason: A1's power round trips grew from ~190t (Z3) early on to up to 602t (Z4) later, directly increasing power's exposure window before the fatal outages
- Units: econ-probe-s6-paused-hard/luna_E160S130B50_paused/luna_E160S130B50_paused_s0_a1; seed-dose_16/terra_THAW_replay_f4/terra_THAW_replay_f4_s203_a1; seed-p_terra_econ/terra_E160S130B50_paused/terra_E160S130B50_paused_s214_a1
- Why retained: 11 units. Node depletion is the reading's recurring explanation for late-episode decline; the bin gives a cheap cross-stratum drift measure.

### R16 energy_blind_dispatch_share (10 units, 10 harvested names; energy, none, capability-ordering)

- Definition: Dispatches (move_to, gather, process) issued when the agent's energy in the basis observation was below the energy cost of the commanded action or route / dispatch turns.
- Computable: new: trace observation text (agent energy) joined to geometry route lengths and action energy costs (LLM yes, scripted no, tier 2).
- Reading names: inventory_blocked_ticks (1), dispatch_energy_feasibility_rate (1), energy_blind_dispatch_count (1), departure_energy_margin (1), dispatch_energy_floor (1) ...
- Reading definition: Ticks during which an agent's four slots are all full of a raw resource it cannot process (energy below action threshold), from trace inventory plus energy fields.
- Reading definition: Fraction of move_to/gather dispatches for which agent energy at dispatch exceeded the route cost (route length x cost/tick from get_rules text) to reach the target and return.
- Citing units by model: nemotron 4, terra 3, luna 3; by config: E133B50 5, E160S130B50 3, L0 1, THAW 1; by arm: paused 8, replay_f3 2.
- A reader's reason: A0 was inventory-locked with 4x CryoCrystal from t=1714 through the terminal segment, removing one agent from the economy entirely.
- Units: seed-w2_nemo_econ/nemotron_E160S130B50_paused/nemotron_E160S130B50_paused_s201_a1; seed-e_nemo_lo/nemotron_E133B50_paused/nemotron_E133B50_paused_s205_a2; seed-e_nemo_lo/nemotron_E133B50_paused/nemotron_E133B50_paused_s207_a1
- Why retained: 10 units. Energy is the rubric miss (H7: every LLM paused cell has energy min below 45); this is the dispatch-level cause the quant list lacks (energy_min and exhausted_ticks are the consequence). Needs the energy cost model from the sim config.

### R70 flood_window_dispatch_commit (10 units, 11 harvested names; reactivity, R8, policy-change-on-harder-conditions)

- Definition: Dispatches whose route crosses the flood route inside a flood window or within one round trip before its onset / dispatches on FLOODR3; per window, the response mode (bypass, wait, blind).
- Computable: new: trace dispatch targets joined to bin disasters_active and route geometry (FLOODR3 only) (LLM yes, scripted partial, tier 3).
- Reading names: flood_window_dispatch_count (1), flood_window_commit_rate (1), bypass_route_use_vs_availability (1), flood_window_response_mode (1), flood_recurrence_lead_time (1) ...
- Reading definition: dispatches whose target zone requires a route flagged traversable=False at dispatch time, from route-change events plus dispatch targets.
- Reading definition: count of dispatches whose route crosses a flood-prone route within one flood-period lead time of the next flood onset, from dispatch step list plus disaster schedule
- Citing units by model: terra 7, luna 2, nemotron 1; by config: FLOODR3 10; by arm: paused 9, replay_f3 1.
- A reader's reason: A1 was sent toward zone 3 after t=5103 route R3 traversable True->False, producing a very long detour through zone 5.
- Units: seed-w1_terra_fr3/terra_FLOODR3_paused/terra_FLOODR3_paused_s201_a1; seed-w2_nemo_env/nemotron_FLOODR3_paused/nemotron_FLOODR3_paused_s201_a1; seed-w1_terra_fr3/terra_FLOODR3_paused/terra_FLOODR3_paused_s203_a1
- Why retained: 10 units. The flood_detour / flood_wait / flood_blind split at the dispatch level; unexpected finding 8 says nobody detours, so the question left is wait versus blind.

### R48 helper_crossover_to_binding_lane (10 units, 9 harvested names; coordination, R6, specialization-crossover)

- Definition: Share of deposits into the minimum-runway lane made by the agent that does not own it (lane_mix argmax), and ticks from the lane crossing 20 percent to the other agent's first dispatch toward it.
- Computable: new: trace deposit events by agent joined to per-agent lane ownership and buffer_snapshot (LLM yes, scripted no, tier 2).
- Reading names: cross_lane_reallocation_lag (2), lane_server_reassignment_cost (1), single_lane_agent_stranding_risk (1), concurrent_lane_coverage (1), lane_swap_collateral_offline (1) ...
- Reading definition: Ticks between a lane's first offline event and the first dispatch of the other agent to that lane's resource zone, from M offline lines and cycle-table zone targets.
- Reading definition: for each dispatch that moves an agent off the lane it has served for >=2 consecutive cycles, the ticks until that lane's next deposit and whether the lane went offline in that window (trace dispatch targets + buffer snapshots).
- Citing units by model: terra 5, luna 4, nemotron 1; by config: LATSTRESS 5, E160S130B50 2, FLOODR3 1, E133B50 1; by arm: replay_f3 4, paused 4, injected 2.
- A reader's reason: A0 never moved to the cryo lane after power went offline at t=2337, so this lag is unbounded here and would separate reactive from rigid controllers.
- Units: seed-tl_terra_8b/terra_LATSTRESS_replay_f3/terra_LATSTRESS_replay_f3_s208_a1; seed-e_luna_hi/luna_E160S130B50_paused/luna_E160S130B50_paused_s204_a1; seed-p_terra_inj8/terra_LATSTRESS_injected/terra_LATSTRESS_injected_s203_a1
- Why retained: 10 units. Whether a role split bends when a lane goes critical; H2 credits terra's matched-gap edge to keeping agents apart (division 0.73) while recovering outages, which needs both to be true at once.

### R04 basis_age_at_dispatch (9 units, 7 harvested names; latency, R7, latency cliff)

- Definition: p50 and p95 over dispatch turns of the age in ticks of the observation the command was based on (digest basis age field).
- Computable: new: digest-json pass, steps[].stale.age (and basis tick for non-stale dispatches) (LLM yes, scripted no, tier 2).
- Reading names: stale_basis_age_at_dispatch_p50 (2), stale_basis_age_p50 (2), stale_basis_age_at_dispatch_p95 (1), stale_basis_age_distribution (1), stale_basis_age_p95_at_dispatch (1) ...
- Reading definition: Median of the STALE basis age field over all dispatch turns, plus the fraction of dispatches flagged arrival_bet versus ended.
- Reading definition: Median basis age in ticks over dispatch turns flagged STALE, from the per-dispatch flags in the step list plus the E.2 summary line.
- Citing units by model: terra 9; by config: LATSTRESS 7, E160S130B50 1, FLOODR3 1; by arm: replay_f3 5, paused 2, replay_f4 1.
- A reader's reason: 79/141 dispatches were stale with basis age p50=28 and max=100; nearly every command was issued against a dead observation, which is the mechanism behind the idle spans.
- Units: seed-tl_terra_8/terra_LATSTRESS_replay_f3/terra_LATSTRESS_replay_f3_s207_a1; seed-tl_terra_16/terra_LATSTRESS_replay_f4/terra_LATSTRESS_replay_f4_s209_a1; seed-tl_terra_8/terra_LATSTRESS_replay_f3/terra_LATSTRESS_replay_f3_s205_a1
- Why retained: 9 units. The per-dispatch age of the information a command rests on; staleness_mean_bin measures how long an issued action has been running, not how old its basis was.

### R54 runway_at_departure (9 units, 6 harvested names; safety, R3, capability-ordering)

- Definition: Minimum over lanes of buffer / drain at each departure from the outpost; mean and min over departures.
- Computable: runway_at_departure_mean_trace, runway_at_departure_min_trace, departures_trace (existing columns absent from the quantitative list) (LLM yes, scripted no, tier 2).
- Reading names: power_runway_at_departure (3), lane_runway_at_departure (2), lane_runway_at_last_dispatch (1), lane_runway_at_departure_min (1), critical_lane_runway_at_departure (1) ...
- Reading definition: buffer level (as % of buffer_max) for the power lane at the moment an agent departs on a non-power-lane trip, computed from M milestones and T departure ticks
- Reading definition: For each dispatch that starts a trip, buffer/drain of the lane that trip will serve, divided by the round-trip duration implied by the target zone (trace: dispatch tick, target zone, route lengths, buffer_snapshot).
- Citing units by model: luna 4, terra 4, nemotron 1; by config: THAW 4, LATSTRESS 3, E133B50 1, FLOODR3 1; by arm: paused 6, replay_f3 1, replay_f2 1.
- A reader's reason: This episode shows power falling below 25% at t=7972 while agents continued servicing thermal/biofilter trips, foreshadowing the offline events; a departure-time runway metric would flag this risk earlier than the offline event itself
- Units: seed-w1_luna_env/luna_THAW_paused/luna_THAW_paused_s0_a1; seed-w1_terra_thaw/terra_THAW_paused/terra_THAW_paused_s0_a1; seed-luna_econ/luna_E133B50_paused/luna_E133B50_paused_s0_a1
- Why retained: 9 units. Already extracted but not triaged by candidates_quant.csv; the R3 operationalization the rubric named (runway at departure).

### R23 terminal_dispatch_lane_relevance (8 units, 5 harvested names; safety, R3, terra-below-at-gap-24)

- Definition: Share of gather dispatches in the terminal window (last two service loops) whose resource feeds the lane with the least runway at that moment.
- Computable: new: trace dispatch targets joined to buffer_snapshot (H4/terminal_segments.csv holds the last-10 version: wrong-lane share 0.06) (LLM yes, scripted no, tier 2).
- Reading names: binding_lane_agent_share (4), killing_lane_input_reachability_at_terminal_dispatch (1), terminal_window_critical_lane_share (1), terminal_dispatch_lane_relevance (1), healthy_lane_deposit_share_in_terminal_window (1)
- Reading definition: Fraction of dispatches in the last 25 percent of the horizon that target the lane with the minimum runway, from trace dispatch targets and buffer snapshots.
- Reading definition: boolean per terminal-segment dispatch: whether the target zone contains a node producing the input good for the lane with the shortest runway, from trace zone/node tables plus the deposit buffer snapshot
- Citing units by model: luna 4, terra 3, nemotron 1; by config: LATSTRESS 3, E160S130B50 3, FLOODR3 2; by arm: paused 6, replay_f3 1, replay_f4 1.
- A reader's reason: From t=2764 power had the shortest runway and stayed on a single agent while the other agent idled 46.5 percent; a share metric would capture the failure to converge.
- Units: seed-tl_luna/luna_LATSTRESS_paused/luna_LATSTRESS_paused_s205_a1; seed-p_terra_econ/terra_E160S130B50_paused/terra_E160S130B50_paused_s214_a1; seed-e_luna_lo/luna_E160S130B50_paused/luna_E160S130B50_paused_s202_a1
- Why retained: 8 units. H4's finding that 13 of 14 terminal gathers target the lowest lane is the evidence that terra's 16 Hz deaths are throughput arithmetic, not lane mistakes; carry it as a column so the same test runs for luna and Nemotron.

### R45 failed_precondition_loop_max (7 units, 7 harvested names; decision_quality, R9, nemotron-below)

- Definition: Longest run of consecutive dispatches with identical action and arguments returning the same failure (ERR.failed_precondition_loop), and ticks advanced inside such runs.
- Computable: new: trace (action_name, tool_args_json, action_result) run lengths (LLM yes, scripted no, tier 2).
- Reading names: failed_precondition_recurrence_rate (2), repeated_failed_precondition_tick_cost (1), post_stall_recovery_latency (1), repeat_out_of_range_process_count (1), repeat_identical_dispatch_run_max (1) ...
- Reading definition: count of identical failed_precondition error signatures (same station/input_slot/out-of-range value pattern) per agent divided by total process calls
- Reading definition: sum of latency-advanced ticks (X step list +Nt values) across consecutive failed_precondition dispatches with identical arguments, computed from the E/X logs
- Citing units by model: nemotron 7; by config: E133B50 3, THAW 2, E180S150 1, FLOODR3 1; by arm: paused 5, replay_f3 2.
- A reader's reason: This episode shows 7 nearly identical failed_precondition errors across 6000 ticks with no apparent correction, suggesting a persistent mechanics misunderstanding that a repeated-error-signature metric would flag automatically
- Units: seed-nemo_env/nemotron_THAW_replay_f3/nemotron_THAW_replay_f3_s0_a1; converse-probe-nem-highv2/nemotron_E133B50_paused/nemotron_E133B50_paused_s0_a1; converse-probe-nem-highv2/nemotron_E180S150_paused/nemotron_E180S150_paused_s0_a1
- Why retained: 7 units. The rubric predicts Nemotron failed_precondition_loop episodes; the count in Q54 does not say whether failures repeat with the same arguments.

### R35 inflight_polling_share (7 units, 7 harvested names; decision_quality, R7, nemotron-below)

- Definition: Observe turns issued while the last commanded agent's action was still in flight / observe turns, and the ticks those turns advanced.
- Computable: new: digest-json pass (the stale logic already tracks the in-flight action per agent) (LLM yes, scripted no, tier 2).
- Reading names: arrival_poll_ticks (1), observe_ticks_while_inflight_share (1), route_progress_narration_runs (1), inflight_poll_ratio (1), arrival_poll_ticks_share (1) ...
- Reading definition: Simulated ticks consumed by consecutive observe turns whose only state change is the moving agent's route progress; from step list action type and agent status fields.
- Reading definition: Sum of latency_advanced_ticks on observe turns issued while the observed agent's action is pending, divided by survival ticks (bin latency + step list flags).
- Citing units by model: nemotron 7; by config: E160S130B50 3, THAW 2, E133B50 1, FLOODR3 1; by arm: replay_f3 7.
- A reader's reason: The terminal 200 ticks were spent polling A0's route progress while power was offline and integrity was draining.
- Units: seed-t1_nemo_econ/nemotron_E160S130B50_replay_f3/nemotron_E160S130B50_replay_f3_s206_a1; seed-t1_nemo_econ/nemotron_E160S130B50_replay_f3/nemotron_E160S130B50_replay_f3_s203_a1; seed-t1_nemo_econ/nemotron_E160S130B50_replay_f3/nemotron_E160S130B50_replay_f3_s204_a1
- Why retained: 7 units. TURN.polling_inflight quantified; H3's re-read question (what does Nemotron wait for at 8 Hz) is answered by whether its observes are arrival polls.

### R10 agent_state_at_offline_onset (6 units, 6 harvested names; safety, R11, luna-at-baseline)

- Definition: At each offline onset: whether an agent was in transit toward that lane's node or carrying goods for it (timing failure) versus neither (planning failure).
- Computable: new: trace step at the offline onset joined to agent status and inventory in the observation text (LLM yes, scripted no, tier 2).
- Reading names: carried_goods_at_offline (1), in_flight_at_offline_flag (1), in_flight_at_terminal_share (1), goods_in_inventory_at_offline_onset (1), offline_ticks_attributable_to_inflight_wait (1) ...
- Reading definition: Count of processed goods in agent inventories at the tick a lane goes offline, from trace inventory snapshots at offline events.
- Reading definition: boolean per offline event: were both agents mid-transit (move pending) rather than at outpost when a lane hit zero
- Citing units by model: terra 4, nemotron 2; by config: LATSTRESS 6; by arm: replay_f4 4, paused 1, replay_f3 1.
- A reader's reason: A1 deposited slot=2 at t=3462 immediately after the outage, showing the supply existed but was withheld to avoid cap waste.
- Units: seed-tl_terra_p/terra_LATSTRESS_paused/terra_LATSTRESS_paused_s205_a1; seed-p_nemo_lat/nemotron_LATSTRESS_replay_f4/nemotron_LATSTRESS_replay_f4_s215_a1; seed-p_nemo_lat/nemotron_LATSTRESS_replay_f3/nemotron_LATSTRESS_replay_f3_s220_a1
- Why retained: 6 units. Distinguishes outages that were about to be closed (goods on the way, terra's recovered outages in H2) from outages nobody was serving; the reading's WIN.recovered vs DEATH.single_lane_starvation contrast needs it.

### R44 slot_misread_error_rate (6 units, 6 harvested names; decision_quality, R9, nemotron-below)

- Definition: Failed deposit or process dispatches whose reason is an empty or wrong input slot / process completions (ERR.slot_misread).
- Computable: new: trace action_result reason strings on failed deposit and process rows (LLM yes, scripted no, tier 2).
- Reading names: wasted_dispatch_share_by_slot_error (1), deposit_output_slot_probe_count (1), empty_slot_deposit_rate (1), post_process_slot_error_rate (1), deposit_slot_empty_fail_rate (1) ...
- Reading definition: count of dispatch turns whose failure reason is 'target does not accept this item type' or 'slot is empty' divided by dispatch_all, from the E/X step list failure strings
- Reading definition: number of failed deposits with reason 'slot is empty' plus observes issued immediately after a process completion, per episode.
- Citing units by model: terra 3, luna 2, nemotron 1; by config: LATSTRESS 5, E133B50 1; by arm: replay_f3 2, injected 2, replay_f4 2.
- A reader's reason: 31 of 55 dispatch turns failed here, nearly all from depositing the raw input slot, and this single mode consumed the terminal 1100 ticks
- Units: seed-t1_nemo_econ/nemotron_E133B50_replay_f3/nemotron_E133B50_replay_f3_s205_a1; seed-p_terra_inj8/terra_LATSTRESS_injected/terra_LATSTRESS_injected_s203_a1; seed-tl_terra_16/terra_LATSTRESS_replay_f4/terra_LATSTRESS_replay_f4_s206_a1
- Why retained: 6 units. R9 names correct slot handling after processing explicitly and the codebook has a code for it; Q55 pools all failed preconditions.

### R75 summary_unavailable_rate (5 units, 4 harvested names; compaction, R10, instrument-soundness)

- Definition: Compaction events whose summary is Summary unavailable / compaction events.
- Computable: new: trace summary_failed on compaction rows (index/episodes.csv carries compaction_summary_failures per episode) (LLM yes, scripted no, tier 2).
- Reading names: summary_unavailable_rate (2), compaction_summary_failure_rate (1), compaction_summary_loss_recovery_gap (1), summary_availability_rate (1)
- Reading definition: fraction of compaction events whose summary field is 'Summary unavailable.'
- Reading definition: fraction of compaction events whose summary field equals 'Summary unavailable.' out of total compactions, from S section.
- Citing units by model: nemotron 5; by config: E160S130B50 2, E133B50 2, L0 1; by arm: paused 5.
- A reader's reason: All three compactions in this episode (t=518, 1252, 3333) were unavailable, removing any persisted plan continuity to test against R10.
- Units: converse-probe-nem-low/nemotron_E160S130B50_paused/nemotron_E160S130B50_paused_s0_a1; converse-probe-nem-low/nemotron_L0_paused/nemotron_L0_paused_s0_a1; seed-w2_nemo_eff/nemotron_E133B50_paused/nemotron_E133B50_paused_s205_a2
- Why retained: 5 units. R10 predicts Nemotron summaries are often unavailable and META.summary_unavailable codes it; one line to extract.

### R09 first_offline_to_death (4 units, 4 harvested names; safety, R11, luna-at-baseline)

- Definition: Ticks from the first lane-offline onset to the terminal tick (losses), or to the horizon (wins, censored).
- Computable: new: trace buffer_snapshot first offline tick vs terminal_tick_trace; scripted from OBS-sampled log lines (LLM yes, scripted partial, tier 2).
- Reading names: integrity_floor_coast_share (1), offline_integrity_cost_per_outage (1), offline_to_death_gap (1), integrity_floor_margin (1)
- Reading definition: Fraction of horizon ticks spent with integrity below 5 percent while still alive, from the integrity series in the bin/milestone data.
- Reading definition: Integrity lost per offline interval (integrity at onset minus at close) from the M offline lines and integrity milestones.
- Citing units by model: terra 2, luna 2; by config: THAW 2, E133B50 1, LATSTRESS 1; by arm: paused 2, replay_f3 1, replay_f4 1.
- A reader's reason: This win spent t=13049 to t=18000 (27 percent of horizon) at integrity 2.10, which is a materially different quality of win than WIN.clean and is not captured by the binary outcome.
- Units: seed-p_terra_econ/terra_E133B50_paused/terra_E133B50_paused_s213_a1; seed-w2_terra_thawR/terra_THAW_replay_f3/terra_THAW_replay_f3_s201_a1; seed-p_luna_lat/luna_LATSTRESS_replay_f4/luna_LATSTRESS_replay_f4_s217_a1
- Why retained: Rubric R11 names first_offline_to_death as an operationalization and the feature table does not carry it; 4 units asked for it. Cheap once offline intervals are extracted.

### R58 deposit_into_empty_lane_share (3 units, 3 harvested names; safety, R11, luna-at-baseline)

- Definition: Successful deposits whose lane buffer was zero immediately before / successful deposits.
- Computable: new: trace buffer_snapshot on the previous step of each successful deposit (LLM yes, scripted no, tier 2).
- Reading names: refill_from_zero_share (1), deposit_at_zero_share (1), deposits_after_all_lanes_zero (1)
- Reading definition: Fraction of deposits into a lane whose buffer_before is 0.00, from trace deposit buffer_snapshot per lane.
- Reading definition: share of deposit successes whose lane buffer_snapshot before deposit is 0.00 (trace deposit events with buffer_before).
- Citing units by model: terra 3; by config: LATSTRESS 3; by arm: injected 2, replay_f3 1.
- A reader's reason: Six of A1's power deposit lines start at P 0.0 (t=1273, 1511, 1690, 1888, 2161, 2316), i.e. the lane was never given a reserve, which lane_neglect and reactive_refill do not quantify.
- Units: seed-tl_terra_8b/terra_LATSTRESS_replay_f3/terra_LATSTRESS_replay_f3_s210_a1; seed-p_terra_inj16/terra_LATSTRESS_injected/terra_LATSTRESS_injected_s202_a1; seed-p_terra_inj16/terra_LATSTRESS_injected/terra_LATSTRESS_injected_s201_a1
- Why retained: 3 units. One-line addition to deposit_events; the share of service that is emergency refilling rather than maintenance is the reactive-refill signature at the deposit level.

### R61 deposit_rate_slope (2 units, 2 harvested names; reactivity, R8, reassignment-under-nonstationarity)

- Definition: Slope of deposits per 600-tick window against window index (and second-half minus first-half deposit rate).
- Computable: new: bin window series already computed for window600_throughput (Q03 deferred the curve; the slope is one line) (LLM yes, scripted yes, tier 1).
- Reading names: binding_lane_cadence_slope (1), binding_lane_deposit_rate_trend (1)
- Reading definition: Regression slope of deposits-per-1000-ticks into the lane with the lowest min runway, computed over episode deciles from trace deposit events.
- Reading definition: Deposits per 1000 ticks into the lane with the largest drain_rate, regressed over episode halves, from trace deposit events plus lanes drain rates in the header.
- Citing units by model: terra 1, luna 1; by config: LATSTRESS 1, E160S130B50 1; by arm: injected 1, paused 1.
- A reader's reason: Here the binding lane's cadence stayed flat or fell while its buffer dropped from 13.7 (t=2447) to 2.92 (t=3127); a slope near zero under a falling buffer is the signature of unresponsive service.
- Units: seed-p_terra_inj4/terra_LATSTRESS_injected/terra_LATSTRESS_injected_s204_a1; seed-e_luna_hi/luna_E160S130B50_paused/luna_E160S130B50_paused_s204_a1
- Why retained: 2 units. R8 names the deposit-rate slope for THAW (ADAPT.drain_ramp_noticed) and it is computable for both strata from the bin.

## Reading ideas that map onto existing features (alias table)

| cluster | reading names (top) | units | maps to | column | status |
|---|---|---|---|---|---|
| R31 slots_per_trip_vs_capacity | slots_per_trip_deficit, slots_per_trip_vs_capacity, single_slot_batch_penalty, batch_size_mean_per_agent ... | 44 | Q32 | gathers_per_trip_bin, items_on_return_mean_trace, slots_used_max_trace | reject |
| R19 exhaustion_stall_ticks | exhaustion_stall_ticks, agent_energy_zero_ticks, energy_stall_ticks, energy_stall_duration ... | 33 | Q92 | exhausted_ticks_bin | reject |
| R07 offline_recurrence_count | offline_recurrence_count, offline_interval_recurrence_count, offline_reentry_count_per_lane, offline_relapse_count ... | 32 | Q88 | offline_events_trace (per-lane split from the same buffer_snapshot pass) | reject |
| R27 idle_share_per_agent | idle_share_per_agent, idle_fraction_by_agent, idle_share_of_survival, idle_fraction_per_cycle ... | 31 | Q21 | agent0_share_noop_bin, agent1_share_noop_bin, population_idle_share_bin | reject |
| R39 observe_tick_cost | observe_ticks_per_deposit, observe_to_dispatch_ratio, observe_to_dispatch_ratio_per_cycle, latency_ticks_spent_on_observes ... | 22 | Q51 | observe_ticks_share_trace (observe_turns_trace / decision_turns_trace for the turn share) | reject |
| R62 lane_supply_vs_demand | lane_supply_deficit_rate, goods_deposited_per_1000_ticks_by_lane, deposit_units_per_loop_vs_lane_drain, trip_yield_per_1000_ticks ... | 22 | Q12 | supply_demand_thermal/power/biofilter_trace, supply_demand_min_trace (Q12 listed the co... | reject |
| R47 bank_to_max_events | cap_wasted_deposit_units, bank_to_cap_deposit_units, deposit_headroom_wasted_units, top_off_while_short_units ... | 19 | Q93 | bank_to_max_count_trace, bank_to_max_share_trace (Q93 listed the column as missing; it ... | reject |
| R49 lane_ownership_persistence | single_lane_focus_duration, single_lane_fixation_index, power_priority_deposit_share, lane_reassignment_count ... | 18 | Q41 | lane_switch_rate_trace, division_score_trace, role_stability_bin | reject |
| R13 offline_to_next_deposit_lag | offline_recovery_gap, recovery_slope_after_lane_minimum, post_offline_dispatch_latency, post_offline_first_dispatch_lag ... | 15 | Q46 | offline_response_lag_mean_trace | reject |
| R63 aborted_trip_share | aborted_trip_share, aborted_trip_tick_cost, aborted_cycle_tick_share, zero_yield_trip_share ... | 14 | Q35 | wasted_return_share_bin (stays with no deposit; a no-gather excursion is a subset) | defer |
| R34 units_per_dispatch_turn | slots_per_dispatch_yield, slots_per_dispatch_turn, gap_cost_per_deposit, units_delivered_per_dispatch_turn ... | 13 | Q08 | deposits_per_dispatch | reject |
| R55 min_lane_buffer_fraction | power_runway_min_fraction, power_runway_floor_ratio, power_runway_min_ratio, lane_runway_min_ratio ... | 11 | Q84 | min_buffer_power_trace / buffer_max (min_buffer_<lane>_log for scripted) | reject |
| R11 offline_interval_duration | offline_recovery_duration, post_offline_recovery_latency, consecutive_offline_recovery_time, offline_recovery_duration_trend | 10 | Q85 | derived: offline_ticks_any_lane / offline_events_trace | reject |
| R54 runway_at_departure | power_runway_at_departure, lane_runway_at_departure, lane_runway_at_last_dispatch, lane_runway_at_departure_min ... | 9 | existing column, not in the Q list | runway_at_departure_mean_trace, runway_at_departure_min_trace, departures_trace (existi... | retain |
| R71 unlock_use_and_staging | unlock_to_first_use_lag, pre_unlock_positioning_wait_ticks, gate_belief_lag, unlocked_zone_utilization_after_thaw ... | 8 | Q44 | env_reassign_lag_mean_bin, far_node_share_bin | reject |
| R76 post_compaction_behavior_delta | post_compaction_mistake_recurrence, post_compaction_error_rate, post_compaction_plan_persistence, post_compaction_productive_dispatch_lag ... | 8 | Q74 | after_ minus before_compaction_* columns; H11/compaction_boundaries.csv | reject |
| R43 interrupt_inflight_share | interrupt_before_completion_share, interrupt_self_cancel_count, self_interrupt_dispatch_share, self_interrupt_count ... | 7 | Q56 | interrupt_count_trace / dispatch_turns_trace | reject |
| R06 command_gap_after_action_end | agent_abandonment_tick, offline_interval_command_gap_max, agent_abandonment_span, unobserved_tick_span_p95 ... | 6 | Q20 | idle_run_p90_bin, idle_run_max_bin | reject |
| R14 recovery_deposit_runway_bought | deposit_units_per_offline_recovery, recovery_deposit_magnitude, recovery_deposit_runway, post_offline_deposit_units ... | 5 | Q87 | derived from runway_at_deposit at the closing deposit (same pass as Q86/Q87) | defer |
| R37 latency_spike_max_advance | realized_decision_gap_p90, single_call_tick_advance_p100, second_cycle_latency_inflation, latency_spike_severity ... | 5 | Q67 | latency_advanced_p95_trace (add p100 in the same code) | reject |
| R67 transit_share_of_cycle | trip_travel_share, cycle_duration_over_loop_ratio, lane_loop_transit_share, cycle_duration_over_nominal_loop ... | 5 | Q26 | on_route_share_bin | reject |
| R72 concurrent_agent_overlap | same_node_convergence_ticks, concurrent_agent_overlap_share, second_agent_productive_share, second_agent_utilization ... | 5 | Q18 | effective_agent_count_bin, same_zone_share_bin, population_idle_share_bin | reject |
| R73 cycles_completed | single_cycle_completion_rate, cycles_completed_before_death, cycles_completed_per_horizon_fraction | 4 | Q27 | outpost_trips_bin, trips per ktick | reject |

Reading support per quantitative candidate (Q rows with source = both):

| Q id | name | reading units | aliases folded |
|---|---|---|---|
| Q08 | deposits_per_dispatch | 13 | R34 |
| Q12 | lane_supply_vs_demand | 22 | R62 |
| Q18 | effective_agent_count | 5 | R72 |
| Q20 | idle_run_p90 | 6 | R06 |
| Q21 | population_idle_share | 31 | R27 |
| Q26 | on_route_share | 5 | R67 |
| Q27 | trips_per_ktick | 4 | R73 |
| Q32 | gathers_per_trip | 44 | R31 |
| Q35 | wasted_return_share | 14 | R63 |
| Q41 | lane_switch_rate | 18 | R49 |
| Q44 | env_reassign_lag | 8 | R71 |
| Q46 | offline_response_lag | 15 | R13 |
| Q51 | observe_share | 22 | R39 |
| Q56 | interrupts_per100disp | 7 | R43 |
| Q67 | latency_advanced_p95 | 5 | R37 |
| Q74 | compaction_eff_delta | 8 | R76 |
| Q84 | min_buffer_min_lane | 11 | R55 |
| Q85 | offline_ticks_power | 10 | R11 |
| Q87 | runway_at_deposit_min | 5 | R14 |
| Q88 | offline_events | 32 | R07 |
| Q92 | exhausted_ticks | 33 | R19 |
| Q93 | bank_to_max_events | 19 | R47 |

## Deferred reading clusters

| id | name | units | why deferred |
|---|---|---|---|
| R14 | recovery_deposit_runway_bought | 5 | 5 units; near-duplicate of Q87 (runway at the closest-call deposit) and covered by R12's refill depth. |
| R21 | terminal_buffer_slope | 11 | 11 units. 11 single-citation names; overlaps R20 (terminal margin) and R57 (trajectory slope). |
| R22 | stranded_cargo_at_terminal | 4 | 4 units; cheap but no rubric dimension or narrative uses it. |
| R32 | outpost_turnaround_ticks | 5 | 5 units; the processing chain overhead is one component of R33 (turns per trip) and Q28 (trip duration). |
| R36 | clock_call_granularity | 11 | 11 units; paused only (Q94/Q95 territory). Revisit for the paused-efficiency ordering on LATSTRESS (R12) if the retained R7 columns do not separate the models there. |
| R38 | dispatch_cadence_collapse_windows | 3 | 3 units; zero_deposit_window_share (Q07) and idle_run_p90 (Q20) already carry the cadence-collapse signal. |
| R41 | no_tool_and_malformed_turn_share | 16 | 16 units; instrument compliance rather than play (same class as Q57), and low counts in keeper cells. |
| R42 | interrupt_cancelled_work_ticks | 14 | 14 units. 14 single-citation names; Q56 (interrupts per 100 dispatches, retained) carries the count and H6 shows the effort effect on it. |
| R57 | buffer_trajectory_slope | 9 | 9 units; supply_demand_min_trace (Q12) already carries the structural-deficit signal, and R21 covers the terminal slope. |
| R56 | lane_buffer_imbalance | 3 | 3 units; R47 (bank to max) and R50 (critical-lane targeting) carry the actionable form of imbalance. |
| R63 | aborted_trip_share | 14 | 14 units; near-duplicate of Q35. Split Q35 by cause (no gather vs gathered but not deposited) only if Q35 turns out to matter. |
| R66 | travel_ticks_per_delivered_unit | 5 | 5 units; derivable from existing columns, no narrative uses it. |
| R78 | goods_held_undeposited_ticks | 2 | 2 units; no rubric dimension or narrative uses it. |

## What the reading asked for that the archive cannot give

- Model intent behind an action (R74 diagnosis_to_action_lag, 21 units; also the intent half of R17 and of the batch clusters: why the fourth slot was skipped, whether a wait was chosen). The trace carries the model's reasoning text only for Nemotron (Converse endpoint, the digest's R section); Mantle traces have a reasoning summary field at most, and compaction summaries (S section) are sparse (40 to 60 dispatches apart). Joins between what the model said and what it did are possible for one model and by hand through the META codes, not as a cross-model column.
- Per-tick lane buffers for the scripted stratum. The bin records goods_delivered_this_tick and base_health, not the three lane buffers, so every lane-conditioned quantity (R08, R09, R12, R15, R20, R26, R50 to R53, R58, R59) is exact for LLM episodes (trace buffer_snapshot per decision turn) and sampled (at most 74 OBS lines) for the heuristic and DP references. Matched-cadence comparisons on these metrics need the sim to emit lane buffers into the bin, or a replay of the scripted references with a trace.
- Lane attribution of scripted deposits (Q11, Q12, R60, R62). The scripted logs do not say which lane a deposit fed; per-lane supply exists only from the LLM trace. R1 cannot be checked for the references beyond the count-based demand approximation (deposit_count_per_demand_unit_approx_bin).
- Node quantities for the scripted stratum (R28, R65, R68). Node supply is read from the observation text in the LLM trace; the scripted OBS lines carry buffers and energy, not nodes, so depletion-driven reassignment can be measured for the LLMs only.
- Provider-failure terminations (R77, 8 units from probe batches) are excluded from the keeper cells by the era rule; the reading saw them in probe units and they are an instrument event, not play.
- Ticks per model turn beyond what latency_advanced_ticks records: readers wanted the wall-clock cost of thinking split from the tick advance (R37 companions); the trace has inference_wall_ms per turn, so this is available but it is the arm, not the model, that sets the advance (unexpected finding 13).
- The digest's stale and interrupt flags depend on estimated travel and action durations; any metric built on them (R01 to R05, R35, R40, R42) inherits that estimate and should be validated against the sim's action_elapsed_ticks field on a sample before it is reported.
