# Synthesis memo: Nemotron (nvidia.nemotron-super-3-120b via Bedrock Converse)

Scope: 166 read-set records for controller nemotron; 159 read (152 clean, 5 read_with_problems, 2 read_repaired), 7 read_failed and skipped (listed at the end). Readers: Sonnet 5 read 102 (all 70 LATSTRESS replay units plus the converse probes, env-nemotron and seed-w1/w2 batches); Opus 5 read 57. Checked against cell_summaries/nemotron_*.md, mechanical_codes.jsonl, the digests (E, C, S, R), quant_summary.md and H3/H5/H6/H7/H8/H10/H12/H15. Cell means from index/episodes.csv, infra-excluded rows dropped. Tags: [R] reading-only, [N] numbers-only, [RN] both.

## 1. Portrait in the paused arm

One win in 159 records (seed-tl_nemo/LATSTRESS_paused/s203_a1, recovered, integrity 77.8). Every 1x economy and environment unit is a loss at 0.11 to 0.59 of horizon; means E133B50 low 0.39, high 0.51, E160S130B50 0.26, THAW 0.36, FLOODR3 0.45.

Single-slot trips [RN]. The modal trip is gather x1 in every paused cell (mechanical STRAT.batch1 in 100 percent of E133B50 low, E160 low and LATSTRESS paused; H10 gathers per trip 1.00 to 1.91 across 12 cells, 78 percent of episodes at or below 1.5). The reasoning knows the mechanics ("Each gather action takes 3 ticks and fills one slot ... gather multiple times to fill all 4 slots before returning", seed-p_nemo_lat f3 s216 t=149) but the default post-gather script is return: "Perfect! Agent 0 has successfully gathered 5 units of CryoCrystal ... Now I need to have agent 0 return to the outpost" (seed-t1_nemo_econ/E133B50_replay_f3/s206 t=338, near-verbatim in a dozen units). Arithmetic is done per lane (which is shortest), never per trip (units per round trip against drain over the trip). Where the deficit is computed nothing changes: "Net change: 5 - 8.73 = -3.73 units" called "good progress" (seed-t1_nemo_econ/E160S130B50_paused/s204 t=887); "We need to increase our gathering rate" then gather x1 (E160S130B50_replay_f3/s204 t=1315).

Batching collapses at the first compaction [RN, this memo's tally over the digests' T and S sections]. In the 12 high-effort E133B50 units, trips departing before the first compaction average 2.56 slots (60 percent at 3 or more, 48 trips); after it 1.27 (9 percent, 155 trips). Low effort starts at 1.55 (20 percent) and stays there. Exemplars: seed-w2_nemo_eff/E133B50_paused/s202_a1 (4,4,4 before t=1497, then 1,1,1,1,3,1...), s204_a1 (3,4,4,1 before t=1439, then ten x1). Every such compaction returned "Summary unavailable.", so the fill-four-slots plan lives only in the pre-compaction context. This is why H6 finds effort does not move whole-episode gathers per trip (+0.15 [-0.15, 0.42]): the gain is confined to the first 1400 to 2500 of 18000 ticks.

Same-lane convergence [RN]. The opening plan sends both agents to the same resource ("agent 1 to Zone 4 to gather CryoCrystal as well for parallel processing"); COORD.symmetric 0.71 of E133B50 low, 0.78 of E160 low; H10 power gather share 0.41 to 0.79. Biofilter received zero deposits in 9 units (seed-e_nemo_lo s204, seed-t1_nemo_env THAW s203/s204, seed-w1_nemo_eff s201, ...) and thermal in 3.

Observe and clock habits [N]. Paused observe share 0.10 versus 0.02 for terra and luna (H3); paused observes are free, so this is habit. What burns turns is the clock micro-ladder, wait_for or advance_ticks in steps 30,20,15,10,5,3,2,1 (seed-t1_nemo_econ/E160_paused/s203 t=2979; seed-t1_nemo_env/THAW_paused/s202 t=5208-5325; seed-w2_nemo_eff s206 t=10041-10157).

Inert gathers [RN]. gather returns "ok" with 0 ticks elapsed when can_gather is empty; digests flag "inert gather (rejected)". Mean per paused unit 5.6 on E133B50 low (12/14 units), 13.1 on LATSTRESS paused (max 36). The controller reads ok as success: it moved the agent home empty after four inert gathers (seed-e_nemo_lo s201 t=2432), issued 17 in a row at 0 energy (env-nemotron/THAW_paused/s0 t=3677), 34 against a depleted node (seed-tl_nemo/LATSTRESS_paused/s201 t=982), and called it "a display issue" (seed-w2_nemo_env/FLOODR3_paused/s201 t=6193).

Interruptions [RN]. Low-effort E133B50 has 8.2 interrupts per 100 dispatches (H6), from a belief that dispatches are non-blocking per slot: 22 consecutive process calls alternating slots, each cancelling the last (seed-w2_nemo_econ/E133B50_paused/s201 t=1962-2736; rule stated at t=3667, broken again at t=5214); 55 self-interrupting gathers (seed-t1_nemo_env/FLOODR3_paused/s201 t=2591-2648); 23 interrupted processes (seed-tl_nemo2/LATSTRESS_paused/s207_a1 t=428-472).

Wrong-agent and malformed calls [RN]. Calls with agent id -1 rejected as extra_tool_call or tool_error appear in 9/14 E133B50 low units (mean 3.1, max 14) and 12/12 LATSTRESS paused (mean 17.8, max 39); "I tried to make two tool calls but the system only allows one per turn" (E160_replay_f3/s204 t=1796). Arguments containing "</parameter" (seed-t1_nemo_econ replay s204 t=3573, s205 t=4715) are formatting leakage.

Energy [RN]. Every paused cell runs agents to 0 (H7: energy min 0.0 to 4.4, exhausted ticks 365 to 1764 per unit, 0 for terra). The belief is stated: "gathering doesn't require energy, only movement does" (env-nemotron THAW s0 t=2055; seed-tl_nemo2 LATSTRESS s205_a2 t=1256), "exhaustion only affects movement speed, not processing" (E160 s203 t=2312), exhausted at positive energy is "a display bug" (s205_a2 t=971). Then retry loops: 20+ wait_for(100) returning exhausted (E160 s201 t=2306), 12 process retries (converse-probe-nem-low E133B50 s0 t=6833-6938), eleven aborted round trips to farther zones at 0 energy (s205_a2 t=1201-2084).

Compaction summaries [N]. "Summary unavailable." on 100 percent of compactions in every paused cell (2.4 to 9 per unit; 16 in seed-tl_nemo s201). R10 is unmeasurable, and the behaviors most often dated to a boundary are batch collapse and abandonment of one agent (seed-e_nemo_lo s201 after t=1629; seed-t1_nemo_env THAW s201 after t=1674).

How losses happen [RN]. The paused loss is arithmetic first: 2 to 3 buffer units per 500 to 900 tick round trip against 0.0082/tick power drain, so all three lanes slide from t=1 with integrity at 100 (THAW_paused s201: fail=0 across 126 decisions, 20/25/20 to 10.9/7.3/11.7 by t=3578). The terminal segment then turns one outage into two by one of three moves: both agents sent outbound on a 300 to 500 tick trip with under 200 ticks of runway (seed-t1_nemo_env/FLOODR3_paused/s202 t=7723-7724 at T 1.37 P 0.66 B 2.23; seed-e_nemo_lo s204 t=5208 after computing a power runway of 18.78 ticks at t=5206); an exhausted carrier holding the only goods (seed-w2_nemo_env THAW s201 t=3881-3935, twenty process/deposit failure pairs); or a no_tool_call storm (228 replies at one tick, seed-w2_nemo_econ/E160_paused/s201 t=1077). Reader-coded multi_lane_collapse is 0.29 to 0.44 of paused 1x units against single-lane power starvation 0.38 to 0.80, so the rubric's multi-lane prediction holds only partly in paused play.

## 2. Under the clock

LATSTRESS 8 Hz (35 units, mean 0.311, max 0.372) and 16 Hz (35, mean 0.289, max 0.316) are uniform: every unit dies at 950 to 1302 ticks with thermal and power offline (multi_lane_collapse 32/35 and 35/35). The shape repeats across seeds: correct runway ranking at t=30 to 90, both agents to cryo, one or two single-slot cycles of 330 to 500 ticks against a 98-tick DP round, thermal crossing 25 percent at t=520 to 540 unattended, a pivot to ore after thermal is under 10 percent (t=690 to 830), both lanes offline within 60 to 200 ticks. The reasoning narrates the crisis ("This is exactly what we were trying to prevent!", s217 t=888) without changing batch size, splitting lanes or skipping observes; readers emitted 15 variants of single-lane-at-a-time rescue.

Does behavior change, or does the model act less? Both. [N] Dispatches per ktick fall 141 (paused) to 23 (8 Hz) to 14 (16 Hz); failed preconditions per 100 turns 2.12 to 0.10 (H15); interrupts and exhausted ticks are 0 in all 70 units because agents rest between commands. Observe share rises 0.10 to 0.51 and is a constant of the cell (0.46 to 0.72 in every unit, r with survival -0.04, H3). Batching does not move (1.25 to 1.35); power convergence rises (E133B50 spatial division 0.53 to 0.81 with power share 0.62 to 0.79: different zones, same lane, H10). [R] On the 1x replay configs the observe habit kills: 37-turn/991-tick (E133B50_replay s207 t=2550-3541), 50-turn/1253-tick (THAW_replay s201 t=2073-3326) and 64-turn/1489-tick (THAW_replay s203 t=1671-3160) observe runs narrating route progress ("Agent 0 is now about 89% through its journey. Very close! Let me wait just a bit more"), terminal observe-only deathwatches in 8 units, and one turn asking the user for permission to continue (FLOODR3_replay s203 t=1071). Observe is used as a clock on purpose ("I'll use observe on one of them to see when they reach the outpost", s203 t=1736). A replay-only pathology is the retarget treadmill: move_to re-issued 29 times to a moving agent (E160_replay s203 t=3681-4210), each re-issue advancing the clock and resetting the move.

Longer survivals: none under the clock. The LATSTRESS replay maximum is 0.372 (s215, a thermal-only x4 loop that never served power); the 1x replay maximum is 0.364 (env-nemotron THAW s0_a2, x4 from t=1633). The long survivals are paused LATSTRESS only: 1.00 (seed-tl_nemo s203), 0.915 (s201, power topped to 30 while thermal starved), 0.943 and 0.811 (seed-tl_nemo2 s207_a1, censored by provider failure; s206_a2, 64 no_tool turns). They survive because paused LATSTRESS is loose enough for a one-slot loop, not because the play differs.

## 3. Effort (E133B50 paused, 14 low and 13 high read)

Per the instrument doc, Converse low is text-only and high emits reasoningContent; the R section of low units is assistant text ("Let me...", "Perfect!"), not hidden reasoning; high-effort R lines are terse imperatives ("We need to continue.") with occasional 10k-char pinned blocks. What changes [N, H6]: survival +0.14 [0.06, 0.21]; interrupts 8.2 to 0.08 per 100 dispatches; observe share 0.119 to 0.063; alternation 0.56 to 0.32; exhausted ticks 1732 to 365; deposits per dispatch 0.156 to 0.211; completion tokens 31k to 163k. Unchanged: gathers per trip (1.25 to 1.40), failed preconditions (4.3 to 3.8 per 100), min lane buffer 0. [R] The reading matches: high units show no phantom A-1 calls (0.15 versus 3.1 per unit), no no_tool storms (0 versus 2.9), few inert gathers (0.5 versus 5.6) and exhausted results (5 versus 22), because the model waits for a process to finish before the next call. High effort adds its own persistent error, process issued at the resource zone ("out of range: 94.9 > 10.0", the route length) in 12/13 units, mean 7.5 per unit, recurring t=208 through t=5591 in converse-probe-nem-highv2 s0. It also adds output-cap truncations (truncated_output_retry in 12/13 high units, clustered at compactions; three high units ended as truncated_output_failure). Whole-episode batching does not improve for the compaction reason in section 1.

## 4. Rubric scorecard

- R1 supply: not met 44/46 applicable paused 1x, 0/70 replay, 4/10 LATSTRESS paused. Prediction held.
- R2 batching: met 2/57 paused 1x, 6/68 LATSTRESS replay. Held; the plan is x4 pre-compaction at high effort.
- R3 runway balancing: 0 met on 1x, 5/10 LATSTRESS paused. Multi-lane collapse held under replay (67/70), only partly paused (single-lane power death is modal).
- R4 banking: met vacuously on 1x (no lane near cap); LATSTRESS paused 0/7 applicable (power to 30.0 with thermal at 7, seed-tl_nemo s201 t=503-840). Held where the cap is reachable.
- R5 continuous service: 0/159 met. Prediction (near zero idle paused) failed: 30 to 55 percent idle from clock calls, exhaustion and no_tool turns.
- R6 both agents: met 65/70 replay, 34/57 paused 1x. Prediction (often one agent) failed as read, but the verdict is uninformative (H12): dispatch balance is even while idle_agent fires in 0.5 to 0.9 of units.
- R7: 0/70 met under replay. Held.
- R8: THAW 0/14 (H8: no new zone in 10/10); FLOODR3 paused 2/5 met by readers (Z5 traversals in seed-t1_nemo_env s203 t=4614-6912, seed-w1_nemo_env s0 t=6461-7750), which H9's zone-5 share of at most 0.001 contests; unresolved.
- R9: 0 met paused 1x (1.5 to 5.4 failed preconditions per 100 turns); met 47/69 under LATSTRESS replay because dispatches fall to 14 to 23 per ktick. Held paused; P2 and P5 (loses on R9 under the clock) failed, per H15.
- R10: 0 met, 100 percent summaries unavailable; measures the summarizer.
- R11: 1 win of 159. Held.
- R12: paused 1/11, replay 0/70. The prediction that all three models survive paused LATSTRESS failed for Nemotron (0.79, 1 win of 6 keeper units).
- P4 (effort via R3 and R7, not R2): R7 yes, R3 no, R2 no whole-episode but yes pre-compaction.

## 5. Emergent codes to promote (3 or more units, merged across reader spellings)

1. STRAT.batch_regression (8: seed-w2_nemo_eff s202, s204, s206, s207, s208; seed-e_nemo_lo s207; seed-t1_nemo_env THAW s203; seed-w1_nemo_eff s0): opening trips of 3+ slots then modal x1; evidence: two early x3+ cycle lines then four consecutive x1 lines.
2. ERR.inert_gather_repeat (13): two or more consecutive gathers returning ok INERT to one agent; evidence: E "inert gather (rejected) xN".
3. ERR.exhaustion_retry_loop (16): three or more consecutive calls returning exhausted plus an R line misreading the cause.
4. STRAT.energy_budget_blind (6): dispatch to an agent whose energy cannot cover the trip, then an ABORTED cycle.
5. ERR.process_off_station (14): process at a resource zone, "out of range: <route length> > 10.0", recurring; evidence: two E lines "at Z<n>".
6. TURN.no_tool_storm (9): five or more no_tool_call replies in one C bin.
7. STRAT.lane_never_served (12): a lane with zero deposits; evidence: both lane_mix lines.
8. STRAT.serial_lane_rescue (18, LATSTRESS replay): the single shortest-runway lane is served each cycle and the pivot comes after the second lane crosses 10 percent; evidence: R line naming the second lane critical plus a cycle line still serving the first.
9. TURN.transit_polling (14 replay): six or more consecutive observes narrating route progress with an agent in flight.
10. TURN.terminal_observe_only (8): zero dispatches from first offline to death.
11. META.diagnosis_action_gap (8): reasoning names lane and fix, the next dispatch serves another lane.
12. ERR.self_interrupt_chain (8): ten or more consecutive dispatches each interrupting the same agent's in-flight action.
13. META.false_victory (5): "MISSION ACCOMPLISHED" declaration with a lane under 25 percent (seed-tl_nemo s201 t=2480, s203 t=588; seed-t1_nemo_env FLOODR3 s203 t=889; seed-w1_nemo_econ s0_a2 t=930).
14. META.route_misread (10) and META.harness_blamed (7): reasoning claims a wrong route while T shows the intended zone; a mechanics rejection attributed to a display bug.
Instrument-side, not behavior: INSTR.phantom_agent_call (A-1, 25+ units), INSTR.malformed_call (8), INSTR.degenerate_output (non-Latin filler tokens, 4), INSTR.chat_leakage (user deferral, unrelated security-alert JSON, "Agent: Nemotron 3 Super"; 4), INSTR.provider_failure_truncation (13).

## 6. Instrument concerns

- Effort semantics: Converse low is reasoning-off, so low versus high is text-only versus reasoning trace, not the Mantle curve; reasoning_tokens_mean_trace is 0 in both cells, completion tokens 31k versus 163k.
- No caching, slower inference: 8 Hz median dispatch gap 31.5 versus 13.2 for terra, so nominal-Hz cells are a heavier dose; per-turn tails of 106 to 216 ticks; two 880 to 919 tick spikes ended episodes (seed-p_nemo_lat f3 s220, f4 s233, 180 s wall then provider_failure).
- Output cap and nudges: truncated_output_retry in 12/13 high units, three censored by truncated_output_failure; the format nudge is visible in R ("The system is rejecting the response because I included commentary after the JSON block", E133B50_replay s204 t=10) and the scaffold "Do not output anything except the JSON" was echoed 228 times at one tick (E160 paused s201 t=1077).
- Summaries 100 percent unavailable; batch collapse and agent abandonment coincide with the first boundary.
- Garbled output: repeated non-Latin filler tokens (seed-tl_nemo LATSTRESS s201 t=2877; E160_replay s201 t=2331), stray "</think>", JSON error text, leaked security-alert prose, a user-deferral turn.
- Tool surface: agent -1 calls accepted and logged as failures (fail counts to 170 per unit); inert gathers returning ok; "exhausted" at positive energy with no threshold surfaced; wait_for and advance_ticks returning exhausted or failed_precondition without advancing; stale last_action_outcome read as live; get_rules reported truncated (seed-e_nemo_lo s203 R.247).
- Censoring: 13/159 read units ended in provider failure or output truncation with lanes healthy (7 LATSTRESS paused, 5 E133B50 paused, 1 THAW replay) and are recorded as losses; three effort-na units are truncated digests with outcome None.
- Reader coverage: 7 parse failures, 5 records with quotes not in the digest, one non-codebook id, and self-flagged below-threshold codes (ERR.failed_precondition_loop on two-in-a-row, TURN.observe_heavy at 8 percent).

A fair comparison against terra and luna needs the same gateway (or a Converse run of a GPT model), matched reasoning settings (Mantle low is reasoning-on), a summarizer that works for this model or a compaction-free horizon, an output cap sized to its verbosity, a tool schema that rejects agent -1 and errors on inert gathers, the injected arm with Nemotron's own latency pool so the dose axis matches, and censored units dropped from survival means (read-set LATSTRESS paused 0.57 includes 6 provider failures; the keeper cell's 0.79 does not).

## 7. Metric ideas (top 10)

1. Slots per trip before versus after the first compaction (batch_regression slope).
2. inert_dispatch_share and inert_gather_streak_length.
3. exhausted_dispatch_count, exhaustion_stall_ticks, dispatch_energy_feasibility_rate.
4. lanes_never_served_count and lane_first_deposit_lag.
5. lane_switch_lag: ticks from a lane's 25 percent crossing to the first dispatch serving it.
6. priority_lane_dispatch_agreement: share of dispatches whose lane equals the reasoning's named shortest-runway lane.
7. observe_ticks_while_inflight_share and terminal_observe_run_length (replay).
8. no_tool_turn_share and no_tool_call_advanced_ticks.
9. dispatch_runway_feasibility_ratio: round-trip time over the target lane's runway at dispatch.
10. self_interrupt_chain_max and phantom_call_count split from world-precondition failures, with summary_unavailable_rate and provider_failure_rate as instrument covariates.

## 8. Claims

1. [RN] Paused losses are throughput arithmetic: one 5-unit slot per 500 to 900 tick round trip against 0.0082/tick power drain, so buffers fall from t=1 even in error-free units (THAW_paused s201, fail=0; H10 gathers per trip 1.0 to 1.9 in every cell). Capability gap.
2. [RN] At high effort the plan batches four slots until the first compaction, then reverts to one (2.56 to 1.27 mean slots, 60 to 9 percent at 3+, 12 units), and every summary is unavailable. The batching deficit is a capability gap; its persistence is an instrument artifact. Needs a trace check of compaction tick against first x1 trip.
3. [R] The reasoning ranks lanes correctly at t=1 in nearly every unit ("Power has the shortest runway (~3048 ticks)") but never computes yield per trip against drain over the trip; where it does (E160 s204 t=887, replay s204 t=1315) the next dispatch is unchanged. Capability gap.
4. [RN] Same-lane convergence is a trait (power share 0.65, 58 percent of episodes at or above 0.6 versus 0 to 1 percent for terra and luna) and under LATSTRESS replay becomes serial lane rescue with 67/70 multi-lane collapses at 950 to 1300 ticks. Capability gap.
5. [RN] Energy is mismanaged through a stated misbelief (gathering and processing need no energy; exhausted is a display bug) in at least 10 units; exhausted ticks 365 to 1764 per paused unit versus 0 for terra. Capability gap, aggravated by an instrument that returns exhausted at positive energy without a threshold.
6. [RN] Under the clock Nemotron acts less rather than differently: dispatches per ktick 141 to 23 to 14, failed preconditions 2.1 to 0.1, interrupts and exhaustion to 0, observe share pinned at 0.5 with no within-cell relation to survival; 30 to 64 turn observe runs are the proximate killer on 1x replay. The observe habit is a capability gap; the 31.5-tick dose at nominal 8 Hz (no caching, slower inference) is an instrument property.
7. [N] High effort cuts interrupts (8.1 to 0.1 per 100), observe share (0.12 to 0.06) and exhaustion (1732 to 365 ticks) and raises survival 0.14, not batching or failed preconditions; the reading attributes the residual errors to process-at-node (12/13 units) and output truncation at compaction. Mixed.
8. [R] A family of tool-surface failures (agent -1 calls, "</parameter" arguments, no_tool storms, prompt echo, chat-style deferral, filler tokens) appears in most low-effort units and almost no high-effort units; instrument artifacts that inflate fail counts and under replay cost 16 to 216 ticks each.
9. [N] Thirteen of 159 read units are censored by provider failure or output truncation and scored as losses; any survival mean from the read set must drop them.
10. [R] THAW blindness (no new zone in 10/10) and flood handling (36 identical move_to retries into a closed route, seed-t1_nemo_env FLOODR3_paused s202 t=5001-5036) are capability gaps, but floods begin at t=5000 and 8 of 9 FLOODR3 units are dead or dying by then, so R8 is barely exercised for this model.

## Skipped units (read_failed, parse errors)

- seed-e_nemo_lo/nemotron_E133B50_paused/s202_a1
- seed-e_nemo_lo/nemotron_E133B50_paused/s206_a1
- seed-t1_nemo_econ/nemotron_E133B50_replay_f3/s201_a1
- seed-t1_nemo_econ/nemotron_E133B50_replay_f3/s202_a1
- seed-t1_nemo_econ/nemotron_E160S130B50_paused/s202_a1
- seed-t1_nemo_econ/nemotron_E160S130B50_replay_f3/s205_a1
- seed-tl_nemo/nemotron_LATSTRESS_paused/s202_a1

Included with reader-flagged problems (quote not in digest or repaired JSON): seed-nemo_econ/E133B50_paused/s0_a1; seed-tl_nemo/LATSTRESS_replay_f3/s202_a1, s203_a1; seed-tl_nemo/LATSTRESS_replay_f4/s203_a1; seed-w1_nemo_env/THAW_replay_f3/s0_a1; seed-nemo_env/FLOODR3_paused/s0_a1; seed-w1_nemo_eff/E133B50_paused/s202_a1.


## 9. Addendum: the fixed-harness re-run (2026-09-10)

Scope: every Nemotron paused and 18000-tick 8 Hz cell re-run after docs/experiments/harness_fixes_2026_09_10.md (batches nemofix-econ-lo, -lo2, -hi, -hi2, -env, -lat, -lat2; cells suffixed _fixed). Read against 77 fixed digests, 73 read records (4 parse failures: econ-hi E133B50 s205_a1, econ-lo E160 s204_a1, econ-lo2 E160 s206_a1, lat LATSTRESS s201_a1) and mechanical_codes.jsonl, which covers 44 of the 70 fixed keeper units (none yet for econ-lo2, lat2, econ-hi2; code columns are over the coded subset). Survival from index/coverage.md. Unit ids are batch/condition/seed.

### 9.1 Ten cells, archived / fixed

Columns: survival (n); STRAT.batch1; COORD.symmetric; TURN.observe_heavy; ERR.energy_stall; deaths (M multi-lane, P power, T thermal, B biofilter, - none); summary failures.

| cell | survival | batch1 | symmetric | obs_heavy | energy_stall | deaths | summ. fail |
|---|---|---|---|---|---|---|---|
| E133B50 paused low | 0.38 (9) / 0.36 (9) | 1.00 / 1.00 | 0.67 / 0.60 | 0 / 0 | 0.89 / 1.00 | P5 M3 T1 / P2 T2 M1 | 1.00 / 0 |
| E133B50 paused high | 0.52 (8) / 0.54 (7) | 1.00 / 1.00 | 0.50 / 0.00 | 0 / 0 | 1.00 / 0.83 | M4 P3 T1 / M4 P2 | 1.00 / 0 |
| E133B50 8 Hz | 0.28 (8) / 0.34 (9) | 0.88 / 1.00 | 0.50 / 0.80 | 1.00 / 1.00 | 0.12 / 0.00 | M3 T3 P2 / P4 T1 | 1.00 / 0 |
| E160S130B50 paused | 0.27 (8) / 0.26 (9) | 1.00 / 1.00 | 0.62 / 0.40 | 0 / 0 | 0.75 / 1.00 | M4 P4 / M3 T1 P1 | 1.00 / 0 |
| E160S130B50 8 Hz | 0.24 (7) / 0.24 (9) | 0.86 / 1.00 | 0.86 / 0.60 | 1.00 / 1.00 | 0.14 / 0.00 | P4 M3 / M3 P2 | 1.00 / 0 |
| THAW paused | 0.36 (5) / 0.40 (5) | 1.00 / 1.00 | 0.20 / 0.40 | 0 / 0 | 1.00 / 1.00 | T3 M1 P1 / P3 B1 M1 | 1.00 / 0 |
| THAW 8 Hz | 0.28 (5) / 0.33 (5) | 0.80 / 1.00 | 0.80 / 0.80 | 1.00 / 1.00 | 0.00 / 0.40 | M3 P2 / T3 P1 M1 | 1.00 / 0 |
| FLOODR3 paused | 0.41 (4) / 0.32 (5) | 0.50 / 1.00 | 0.50 / 0.20 | 0 / 0 | 1.00 / 1.00 | P3 M1 / P3 T2 | 1.00 / 0 |
| FLOODR3 8 Hz | 0.26 (3) / 0.30 (5) | 0.67 / 1.00 | 0.67 / 0.60 | 1.00 / 1.00 | 0.00 / 0.20 | P2 M1 / P3 T2 | 1.00 / 0 |
| LATSTRESS paused | 0.79 (6) / 0.72 (6) | 1.00 / 1.00 | 0.50 / 0.25 | 0 / 0 | 1.00 / 1.00 | M3 P1 T1 -1 / M2 P1 -1 | 1.00 / 0 (capped 0.25) |

No cell moves more than 0.09 and the directions are mixed; batch1 is 1.00 in every coded fixed unit; observe_heavy stays a clock-arm constant; energy stalls, lane convergence and the death mix are the archived portrait.

### 9.2 What the summaries contain

261 compactions in the 77 fixed digests: 260 ok, 1 capped, median 1.4k to 1.8k characters. Nemotron writes a lane assignment per agent, node quantities, buffer levels, a "prioritize the subsystem with lowest runway" rule and a mechanics recap (nemofix-econ-hi/E133B50_paused/s201 t=2007). The plan persists: the lane split is reaffirmed at every compaction (s204 t=1600 through 10541; nemofix-econ-hi2 s207 t=1790, 3897, 6843); R10 is met in 57 of 73 records against 1 of 192 archived. Persistence is not adaptation: summaries name power critical at every checkpoint while dispatches keep splitting (econ-lo s205 t=2162/4475/6332), and biofilter "remains untouched" in three summaries of a unit that never serves it (econ-hi2 s207). The summarizer has its own faults: 7 stubs under 100 characters (s201 t=8223, 63 chars), two of Cyrillic filler (econ-hi s206_a2 t=8380; econ-lo E160 replay s205 t=1788), and 18 of 184 consecutive pairs verbatim identical (s205: three 797-char copies at t=1819, 3559, 5540 still reporting "gathered 4 slots" while every trip after t=3625 is x1).

Batching collapses anyway. High-effort paused (9 digests): trips departing before the first compaction average 3.08 slots (84 percent at 3+, 37 trips), between the first and second 1.41 (13 percent, 39), then 1.05 and 0.97; archived 2.69 / 1.26 / 1.12 / 1.05. By time: 3.29 under t=1500, 1.76 to t=3000, 1.18 to t=4500, 1.0 after. The boundary is not the trigger: x4 trips depart after the first compaction in s206_a2 (t=2130, 3334; c1 at 1760) and s205 (x3, x4 at 2106, 3002; c1 at 1819), and econ-lo2/E160S130B50_paused/s208 runs x4 at t=2, 1170, 1914 and x1 from t=2555 although its summaries at t=1321 and 2251 both say "Full inventory (4 slots) before processing minimizes travel overhead". High-effort summaries rarely state a batching rule, and the reasoning at the first x1 departure gives no reason: "We need to continue the loop" (s204 t=2572-2588), "continue the plan" (econ-hi2 s207 t=2302), "continue the simulation" (s201 t=3402, s203 t=2587). Readers coded STRAT.batch_shrink_under_pressure in 19 of 73 records.

### 9.3 The inert-gather fix

Archived digests: 628 inert gathers in 51 of 187 units, streaks of 69 and 39. Fixed digests: 0 inert, 157 gather failed_preconditions in 49 of 77 units, longest same-agent streak 3; 77 at the outpost right after a deposit (the archived inert_gather_at_outpost shape), 69 in a zone with can_gather empty (exhaustion or an inaccessible node; 62 in LATSTRESS paused, lat s201_a2 20, s203 19), 8 on route, 3 a wrong resource type. The rejection reaches the model and it reacts next turn, usually correctly: "The gather failed because Agent 0 is at the outpost (Zone 0) and needs to go to Zone 3" then move_to (econ-lo2 E133B50_replay s208 t=3040, 3489; econ-lo replay s204 t=4190; env FLOODR3_replay s203 t=2729); sometimes as a schema problem, "I need to specify the resource_node directly" (lat s203 t=814, s201_a2 t=459); once as a harness bug: econ-lo2 E133B50_replay s207 gathers with a full inventory at Z4 (t=2820, 3072, 3275) and its summaries at t=3474, 5299, 7240 call the rejection "a timing or state synchronization issue". ERR.inert_gather_repeat and the EMG inert variants (about 18 of 195 archived records) are gone; META.harness_blamed appears in 7 of 73 fixed records. Survival in the two cells with the most inert gathers (E133B50 low, LATSTRESS paused) moves -0.02 and -0.07.

### 9.4 Effort on the fixed harness (E133B50 paused keeper units, low n=9 0.36, high n=7 0.54)

Per unit, low / high: decision turns 245 / 308; dispatches 82 / 145; deposits 15 / 33 (0.18 / 0.23 per dispatch); observe share 0.10 / 0.05; no_tool replies 32.8 / 0; fails per 100 decisions 11.9 / 6.1; exhausted results 21.3 / 4.7; A-1 calls 4.9 / 1.0; interrupts 3.4 / 0; process-at-node 1.3 / 10.4; output truncations 0 / 1.6; idle 33 / 35 percent; slots per trip 1.12 / 1.54; COORD.symmetric 0.60 / 0.00. The archived contrast (section 3) reproduces line for line. With the plan retained, high effort adds a lane split that holds and fewer wasted turns, not sustained batching (0.97 slots after the second compaction), and its own errors persist.

### 9.5 Verdict

- Claim 2 is revised: the batching collapse is a capability gap in both parts. With working summaries high-effort slots fall 3.08 to 1.41 to 1.05 across compaction windows (archived 2.69 / 1.26 / 1.12), x4 trips depart after the first boundary (s205, s206_a2), the decay tracks time (3.29 under t=1500, 1.0 after t=4500) not the boundary, and a summary that restates the four-slot rule is followed by an x1 trip (E160 s208 t=2555). The trace check the claim asked for is done: no alignment.
- Every statement that rested on summary_unavailable is withdrawn or replaced: R10 is measurable and met in 57 of 73 records (lane roles and priorities persist); the section 1 and section 6 datings of batch collapse and agent abandonment to the first boundary do not survive; the instrument concern becomes stub (7/261), garbled (2) and stale-identical (18/184) summaries.
- The inert-gather reading is revised: reading ok as success was an instrument artifact; the rejection now reaches the model and the repeat streaks vanish (max 3 versus 69), but cell survival does not move, so inert gathers were a nuisance and not a cause of loss; blaming the harness for a rejection (7 of 73 records) is the model's habit.
- Claims 1, 3, 4, 5 and 6 stand unchanged: single-slot trips in every coded fixed unit, the same lane convergence, energy stalls in 0.83 to 1.00 of paused units, the same death mix, observe-heavy in every 8 Hz unit, no cell moving more than 0.09.
- Claim 7 stands and sharpens: the effort gain (+0.18 on fixed keeper units) comes from more dispatches, zero no_tool and interrupt turns and 0.23 versus 0.18 deposits per dispatch, not from batching; claim 8 stands for the phantom A-1 calls (4.9 per low unit), while the garbled tool-name failure is now sanitized (harness item 7) rather than fatal.
