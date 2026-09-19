# QA of episode digests against raw traces

Scope: six reading units, each checked line by line against its raw trace
(`corpus/misc/<batch>/<run_dir>/<cond>/traces/*.jsonl`), the binary metrics
log (decoded with `tools/decode_metrics.py read_records`), the batch
`summary.jsonl` row, and the episode config TOML. All counts below were
recomputed independently from the raw files by a QA script
(`scratchpad/qa_digests.py`, not committed); "digest" values are parsed
from the `.digest.md` and `.digest.json` sidecar. Generator commit under
test: `be3c2c7` (from sidecar provenance), digest_version 1.0.

Conventions used in the tables: "trace" = my recount from the trace rows;
"bin" = the metrics log; "summary" = the batch summary.jsonl row. Buffer
values are compared at 0.2 tolerance, ticks exactly.

Definitions that matter for reading the tables (taken from the generator
and verified against the traces):

- decision turn = model turn with agent_id >= 0 (excludes compaction,
  provider_response, terminal rows, and agent=-1 rows such as Nemotron
  `thinking` rows or `extra_tool_call` observes).
- header `dispatch` = accepted dispatch turns only (result in ok, success,
  started, pending, finished, and valid). summary.jsonl `dispatch_turns`
  counts all action_valid=true dispatch rows, so it also includes rows
  with result exhausted or interrupted. The two differ by exactly the
  number of such rows in every unit where they differ.
- failure (for E and C) = action_valid false OR result not in the accepted
  set. This makes clock turns with result exhausted/interrupted count as
  failures too.
- offline interval = span of consecutive step rows whose buffer_snapshot
  shows operational=false, using tick_after of the first such row as onset
  and tick_after of the first operational=true row as end.

## Unit 1: seed-tl_terra_16 / terra_LATSTRESS_replay_f4 / s209_a1

| check | digest | raw | verdict |
|---|---|---|---|
| H outcome / survival | loss, 1463/3500 | summary loss 1463; bin base_health first 0 at 1463 (terminal row t=1469, bin last 1471) | ok |
| H decision / dispatch / observe / clock | 59 / 51 / 5 / 0 | trace 59 / 51 accepted (54 incl. 3 failed) / 5 / 0; summary 59 / 51 / 0 | ok |
| H compactions (failures) | 0 (0) | 0 (0) | ok |
| H deposits 2000/4000/8000/final | 13/13/13/13 | trace 13/13/13/13; bin goods ticks 13 (13 units); summary 13 | ok |
| M offline intervals | thermal [1354-death]; power [969-1038], [1202-1266], [1354-death] | snapshot spans identical; observation base.subsystems identical | ok |
| M death tick / killing lanes | 1463, thermal+power | bin health 0 at 1463; lanes offline at end: thermal, power | ok |
| M integrity first<100 / floor | 969 (95.65) / 0.00 at 1463 | 969 (95.649956) / 0.0 at 1463 | ok |
| M 10% milestones (5 lines) | all | all 5 within 0.2 of snapshot; bin base_health at same ticks agrees (100, 100, 100, 85.45, 65.03) | ok |
| M threshold lines (T 25/10, P 25/10) | 1038, 1237, 754, 880 | identical ticks and values | ok |
| M "at onset" states | see discrepancies | 2 of 4 onset descriptions disagree with the onset row's own observation | loss |
| T cycles A0.C1/C2/C3, A1.C1/C2/C3 | gathers 4/3/1, 4/2/0; process 4/3/0, 4/2/0; deposits 4/3/0 power, 4 thermal/2 biofilter/0 | recount identical (node ids 10/10/7, 7/8; lanes from "deposited N FuelRod/HeatCell/FilterCompound" details; buffer before/after identical to 0.01) | ok |
| T all cycles (6) | | 0 mismatches in gather count, node ids, process count, deposit count and lane | ok |
| T dispatch coverage | A0 28, A1 23 | trace 28, 23 accepted dispatches, all inside cycles | ok |
| E failed/invalid rows | E.3, E.4, E.5 (3) | trace 3 (all failed_precondition, valid=false); none missing, none extra | ok |
| E offline/online events | 4 offline, 2 online | identical ticks and lanes | ok |
| E integrity events | 4 intervals | 12 declining snapshots, all covered; from/to/n match | ok |
| E STALE spot check (5 of 33) | steps 8, 16, 33, 43, 58 | see below; 5/5 confirmed | ok |
| S | no compactions | 0 compaction rows | ok |
| Terminal segment | 15 lines t=994..1428 | equals last 15 agent-attributed turns, which are also the last 15 dispatch/observe rows | ok |
| Sidecar segment_ids | 27 | md has the same 27 (6 cycles + 21 events) | ok |
| Sidecar steps length | 59 | 59 decision turns; md X list 59 lines | ok |

STALE spot check (basis action end estimated by me from gather 3 / process 5
/ route length over speed 9 from the basis observation's location):

- step 8 t=174 A0 gather, flag ended age 59: basis t=115 gather started (ticks_remaining=3), ended 118. Over. Correct.
- step 16 t=319 A0 process, flag arrival_bet age 35: basis t=284 on R3 at 0.09 heading Z0 (85.9 units, 10 ticks), arrival 294; obs at dispatch shows in_zone Z0. Correct.
- step 33 t=690 A0 deposit, flag ended age 36: basis t=654 process started, ended 659; deposit succeeded ("deposited 3 FuelRod"). Correct.
- step 43 t=968 A1 move_to, flag ended age 113: basis t=855 gather started, ended 858. Correct.
- step 58 t=1428 A0 move_to, flag ended age 26: basis t=1402 gather started, ended 1405. Correct.

Discrepancies:

- M/E "at onset" text at t=969 (power OFFLINE): digest says `A0 R3>Z0@0.09 move:pending, A1 Z1 gather`. The onset row (step 43, A1 move_to) carries A1's own observation showing A1 on R0 at 0.07 heading Z0 (already dispatched home) and a team entry showing A0 at Z0. The digest text is the state known before that row's observation was folded in (A0 as of t=932, A1 as of t=855).
- Same at t=1354 (thermal and power OFFLINE): digest `A0 R0>Z1@0.07 move:pending, A1 Z0 deposit`; onset row observation shows A1 on R3 at 0.09 heading Z3 and A0 at Z1.

Verdict: faithful with noted losses (the "at onset" descriptors lag by one observation; every count, tick, interval, and value checked is correct).

## Unit 2: seed-e_luna_hi / luna_E160S130B50_paused / s206_a1

| check | digest | raw | verdict |
|---|---|---|---|
| H outcome / survival | win, 18000/18000 | summary win 18000; bin 18000 records, final base_health 27.20 | ok |
| H decision / dispatch / observe / clock | 858 / 475 / 26 / 342 | trace 858 / 475 accepted (482 valid, 490 all) / 26 / 342; summary 858 / 482 / 342 | ok (definitional: 482-475 = 5 process exhausted + 2 interrupted) |
| H compactions (failures) | 10 (6) | 10 rows, 6 with summary_failed (5 status incomplete with partial text, 1 with 20-char "Summary unavailable."); summary 10 (6) | ok |
| H deposits 2000/4000/8000/final | 19/40/67/132 | trace 19/40/67/132; bin 19/40/67/132 (132 units); summary same | ok |
| M offline intervals | power [15753-16006], [17174-17294] | snapshot and observation spans identical; thermal, biofilter none | ok |
| M integrity first<100 / floor / end | 15753 (99.90) / 27.20 at 17293 / horizon | 15753 (99.9) / 27.20102 at 17293; bin never reaches 0 | ok |
| M 10% milestones (11 lines) | all | all within 0.2; bin base_health agrees at each snapshot tick (100 x9, 74.70, 27.20) | ok |
| M thresholds | P<25% 9616 (12.38), P<10% 14588 (3.46); T, B none | identical | ok |
| M "at onset" states | see discrepancies | 1 of 2 disagrees | loss |
| T cycles A0.C1/C10/C19, A1.C1/C10/C18 | gathers 4 each; process 4 each; deposits 4 each with lanes thermal x4 / thermal x4 / thermal x2 + biofilter x2 and power x4 / biofilter x4 / power x4 | recount identical incl. node ids (7; 7; 7,8 and 10; 8; 11), buffer before/after to 0.01 | ok |
| T all cycles (37) | | 0 mismatches in gathers, nodes, process, deposits, lanes; my independent trip count 19 + 18 equals the digest's | ok |
| T dispatch coverage | A0 234, A1 241 | equal to accepted dispatches per agent | ok |
| E failed/invalid rows | 15 fail events | trace 15 (8 valid=false: 4 gather + 4 deposit failed_precondition; 7 result-based: 5 process exhausted, 1 process interrupted, 1 move_to interrupted); none missing or extra | ok |
| E truncated output | 3 control events (steps 326, 739, 804) | 3 provider_response truncated_output_retry rows at those steps | ok |
| E compaction events | 10 | 10 rows, all present | ok |
| E offline/online | 2 + 2 | identical | ok |
| E integrity events | 3 intervals | 21 declining snapshots all covered; values match | ok |
| S verbatim (10) | 10 texts | every sidecar text and every md reconstruction (join of `S.n | ` lines) is byte-equal to the checkpoint_input text between the markers and to the row's summary_text | ok |
| Terminal segment | 10 lines (win) t=17390..17990 | equals last 10 agent-attributed turns; 5 of them are advance_ticks/wait_for clock rows, so it is not the last 10 dispatch/observe rows | ok (definitional) |
| Sidecar segment_ids | 85 | md 85 | ok |
| Sidecar steps length | 858 | 858 decision turns | ok |

STALE spot check (5 of 88, paused arm so these are basis-age flags rather
than latency effects): steps 54, 181, 487, 549, 829 all have my estimated
basis-action end at or before the dispatch tick (e.g. step 829 t=16739 A1
gather flagged arrival_bet age 462: basis t=16277 on R3 at 0.01 heading
Z3 then Z4, 184.4 units at 0.5 = 369 ticks, arrival 16646; observation at
dispatch shows in_zone Z4). 5/5 consistent.

Discrepancies:

- "at onset" at t=17174 (power OFFLINE): digest `A0 Z0 deposit, A1 R4>Z3@0.01 move:pending`. The onset row is A1's wait_for(500) whose observation shows A1 in_zone Z0 with move success (arrived home); the digest reports A1's location from its previous own observation at t=16804, 370 ticks earlier.
- S labeling: compactions 1, 2, 4, 5, 8 are tagged `summary=UNAVAILABLE` although 816 to 1627 chars of (truncated, status incomplete) summary text exist and are printed verbatim. The tag means "summary_failed" (output cap hit), not "no text". Only #10 is the literal "Summary unavailable." string.
- H dispatch 475 vs summary 482: definitional, see above.

Verdict: faithful with noted losses (one stale onset descriptor; UNAVAILABLE label conflates truncated with absent).

## Unit 3: seed-w2_nemo_eff / nemotron_E133B50_paused / s208_a1

| check | digest | raw | verdict |
|---|---|---|---|
| H outcome / survival | loss, 10389/18000 | summary 10389; bin health 0 first at 10389, last record 10389 | ok |
| H decision / dispatch / observe / clock / no_tool | 304 / 152 / 17 / 125 / 0 | trace 304 agent-attributed (305 model turns; one agent=-1 `move_to -> extra_tool_call`) / 152 accepted (153 valid; 1 process exhausted) / 17 / 125 / 0; summary 304 / 153 / 125 | ok (definitional) |
| H compactions (failures) | 4 (4) | 4 rows, all status error, text "Summary unavailable." | ok |
| H deposits | 9/18/33/36 | trace 9/18/33/36; bin 9/18/33/36 (36 units) | ok |
| M offline intervals | power [8911-9408], [9779-9900], [10151-death] | identical from snapshots and observations | ok |
| M death / killing lane | 10389, power | bin 10389; only power offline at end | ok |
| M integrity first<100 / floor | 8911 (99.10) / 0.00 at 10389 | 8911 (99.10001) / 0.0 | ok |
| M milestones (6) and thresholds (6) | all | all within 0.2; bin agrees (98.40 at t=8918) | ok |
| M "at onset" | see discrepancies | 3 of 3 disagree on the acting agent's location | loss |
| T cycles A0.C1/C7/C13, A1.C1/C5/C9 | gathers 3/3/0, 3/2/1; process 3/3/0, 3/2/0; deposits 3 power/3 thermal/0, 3 power/2 power/0 | recount identical; Nemotron gathers by resource_type so node ids are None in both | ok |
| T all cycles (22) | | 0 mismatches; trip counts 13 + 9 match | ok |
| E failed/invalid rows | 12 | trace 12 (9 process failed_precondition, 1 move_to extra_tool_call, 1 process exhausted, 1 wait_for exhausted); none missing or extra | ok |
| E truncated output | 5 control events (91, 210, 279, 291, 303) | 5 provider_response rows at those steps | ok |
| E compaction / offline / online / integrity | 4 / 3 / 2 / 7 | identical; 25 declining snapshots all covered | ok |
| S verbatim (4) | 4 x "Summary unavailable." | byte-equal to checkpoint_input and to the compaction row | ok |
| R sidecar | 302 rows | 302 model turns with reasoning text; all 302 sidecar texts byte-equal to reasoning_summary/assistant_text/llm_reasoning (first non-empty, stripped) | ok |
| R md pinned verbatim | 13 verbatim + 23 middle-elided | 13/13 byte-equal; 23/23 elided heads and tails are prefixes/suffixes of the raw text | ok |
| R md one-line (class/flag) | 183 lines | 183/183 equal the first sentence of the raw text (120-char cap) | ok |
| R "(first)" lines | none in md | dropped at compression level 1 (declared in header); check vacuous | n/a |
| R coverage of E | 24 E events carry a step; 22 have reasoning text | 22/22 have an R line | ok |
| Terminal segment | 15 lines | equals last 15 agent-attributed turns; 9 are clock rows | ok (definitional) |
| Sidecar segment_ids | 61 | md 61 | ok |
| Sidecar steps length | 305 | 304 decision turns; the extra entry is the agent=-1 extra_tool_call row | minor |

Discrepancies:

- "at onset" t=8911: digest `A1 R3>Z0@0.96 move:pending`, onset row observation `A1 R3>Z0@0.99` (small lag). t=9779: digest `A0 R3>Z0@0.11 move:pending`, onset row observation A0 in_zone Z0 move:success. t=10151: digest `A1 R3 move`, onset row observation A1 in_zone Z4 move:success.
- Sidecar `steps` has 305 entries against 304 decision turns.

Verdict: faithful with noted losses.

## Unit 4: seed-p_terra_inj16 / terra_LATSTRESS_injected / s203_a1

| check | digest | raw | verdict |
|---|---|---|---|
| H outcome / survival | loss, 1721/3500 | summary 1721; bin health 0 at 1721, last record 1721 | ok |
| H decision / dispatch / observe / clock | 63 / 57 / 4 / 0 | trace 63 / 57 accepted (59 incl. 2 failed) / 4 / 0; summary 63 / 57 / 0 | ok |
| H compactions / deposits | 0; 13/13/13/13 | 0; trace 13, bin 13 ticks 13 units, summary 13 | ok |
| M offline intervals | thermal [1721-death]; power [960-1130], [1250-1498], [1619-death] | identical (snapshots and observations) | ok |
| M death / killing lanes | 1721, thermal+power | bin 1721; both offline at end | ok |
| M integrity first<100 / floor | 868 (99.40) / 0.00 at 1721 | 868 (99.399994) / 0.0 | ok |
| M milestones (5) / thresholds (6) | all | all within 0.2; bin agrees (84.55 at 1042, 45.25 at 1380) | ok |
| M "at onset" | 4 intervals | 4/4 agree with the onset row's own observation on location (action verb lags: digest says `A1 Z3 move`, row shows gather:started) | ok |
| T cycles A0.C1/C2/C3, A1.C1/C3/C4 | gathers 4/3/1, 4/1/1; process 4/3/1, 4/1/1; deposits 4/3/0 thermal, 4/1/0 power | identical, incl. node ids (7,7,8; 10,10,10) and buffer before/after | ok |
| T all cycles (7) | | 0 mismatches; trip counts 3 + 4 match | ok |
| E failed/invalid rows | 2 | trace 2 (deposit failed_precondition x2) | ok |
| E offline/online/integrity | 4 / 2 / 4 | identical; 24 declining snapshots all covered | ok |
| E STALE spot check (5 of 40) | steps 4, 16, 35, 50, 62 | 5/5 confirmed (see below) | ok |
| S | none | none | ok |
| Terminal segment | 15 lines t=1301..1720 | equals last 15 agent-attributed turns and last 15 dispatch/observe rows | ok |
| Sidecar segment_ids / steps | 28 / 63 | md 28 / 63 decision turns; md X list 63 | ok |

STALE spot check:

- step 4 t=124 A0 gather, arrival_bet age 60: basis t=64 on R0 at 0.07 heading Z1 (125.2 units, 14 ticks), arrival 78; observation shows in_zone Z1. Correct.
- step 16 t=460 A1 process, arrival_bet age 56: basis t=404 on R3 at 0.09 heading Z0, arrival 414; in_zone Z0 at dispatch. Correct.
- step 35 t=980 A0 gather, arrival_bet age 61: basis t=919 on R0 at 0.07, arrival 933; in_zone Z1. Correct.
- step 50 t=1404 A0 deposit, ended age 51: basis t=1353 process started with power offline (10 ticks), ended 1363; "deposited 3 HeatCell". Correct.
- step 62 t=1720 A1 process, arrival_bet age 44: basis t=1676 on R3 at 0.09 heading Z0, arrival 1686; in_zone Z0. Correct.

Discrepancies: none beyond the action-verb lag on onset lines.

Verdict: faithful.

## Unit 5: seed-e_terra_hi / terra_FLOODR3_paused / s204_a1

| check | digest | raw | verdict |
|---|---|---|---|
| H outcome / survival | loss, 15145/18000 | summary 15145; bin health 0 first at 15145 (trace rows continue to 15147, bin to 15150) | ok |
| H decision / dispatch / observe / clock | 562 / 310 / 3 / 248 | trace 562 / 310 accepted (311 incl. 1 failed) / 3 / 248; summary 562 / 310 / 248 | ok |
| H compactions (failures) | 7 (1) | 7 rows; #3 status incomplete (2891 chars) | ok |
| H deposits | 16/39/62/85 | trace 16/39/62/85; bin same (85 units); summary same | ok |
| H disasters | flood R3 at 5000, 9500, 14000 for 2200t | E world events show R3 traversable False at 5036, True at 7462, False at 9536, True at 11776, False at 14127 (first observation after each transition) | ok |
| M offline intervals | power [11475-12258], [14940-death] | identical | ok |
| M death / killing lane | 15145, power | bin 15145; power only | ok |
| M integrity first<100 / floor | 11475 (98.70) / 0.00 at 15145 | 11475 (98.70002) / 0.0 | ok |
| M milestones (9) / thresholds (2) | all | all within 0.2; bin agrees (20.50 at 12354 and 14393) | ok |
| M "at onset" | 2 | 2/2 agree on location (t=11475 verb lag: digest gather:started, row gather:success) | ok |
| T cycles A0.C1/C7/C12, A1.C1/C8/C14 | gathers 4/4/4, 4/4/1; process 4/4/4, 4/4/0; deposits thermal x2 + biofilter x2 (x3), power x4 / thermal x2 + biofilter x2 / 0 | identical incl. node ids (8,9; 11) and buffers | ok |
| T all cycles (26) | | 0 mismatches; A0.C10 correctly rendered as a multi-hop Z0>Z4>Z3>Z4 trip with RETARGET t=11150>Z3 (trace: move_to 4 at 10749, move_to 3 at 11150, move_to 4 at 11247) | ok |
| E failed/invalid | 1 | trace 1 (deposit failed_precondition) | ok |
| E compaction / offline / online / integrity | 7 / 2 / 1 / 2 | identical; 15 declining snapshots all covered | ok |
| S verbatim (7) | 7 texts, 2179 to 2891 chars | all byte-equal to checkpoint_input and to the row; #3 tagged UNAVAILABLE with 2891 chars of truncated text printed | ok |
| Terminal segment | 15 lines t=14890..15075 | equals last 15 agent-attributed turns; all 15 are advance_ticks rows (the last dispatch, A1 gather at t=14875, is just outside) | ok (definitional; see note) |
| Sidecar segment_ids / steps | 63 / 562 | md 63 / 562 decision turns | ok |

Discrepancies:

- The terminal segment contains no dispatch or observe at all; the last 15 dispatch/observe rows span t=14561 to 14875. A reader of the md alone sees only the advance_ticks drift into death; the actual last actions are in the sidecar steps.

Verdict: faithful.

## Unit 6: seed-tl_nemo / nemotron_LATSTRESS_paused / s201_a1

| check | digest | raw | verdict |
|---|---|---|---|
| H outcome / survival | loss, 3204/3500 | summary 3204; bin health 0 at 3204 | ok |
| H decision / dispatch / observe / clock / no_tool | 1103 / 542 / 101 / 430 / 67 | trace 1103 agent-attributed (1172 model turns = 1103 + 67 thinking + 2 agent=-1 observe) / 542 accepted (561 valid; excluded: 15 process exhausted, 3 process interrupted, 1 gather exhausted) / 101 (+2 agent=-1) / 430 / 67; summary 1103 / 561 / 430 | ok (definitional) |
| H compactions (failures) | 16 (16) | 16 rows, all status error, "Summary unavailable." | ok |
| H deposits | 51/80/80/80 | trace 51/80/80/80; bin same (80 units) | ok |
| M offline intervals | thermal [840-1032], [2087-2103]; power [1739-1776], [2360-2434], [2491-2528], [2841-2912], [2966-3060], [3110-death] | all 8 identical from snapshots and observations; none missing | ok |
| M death / killing lane | 3204, power | bin 3204; power only | ok |
| M integrity first<100 / floor | 840 (98.94) / 0.00 at 3204 | 840 (98.94299) / 0.0 | ok |
| M milestones (10) / thresholds (6) | all | all within 0.2; bin agrees at every snapshot tick | ok |
| M "at onset" | 8 | 6 of 8 disagree with the onset row's own observation | loss |
| T cycles A0.C1/C22/C42, A1.C1/C19/C37 | gathers 1/1/3, 1/1/3; process 1/1/3, 1/1/0; deposits 1 power/1 thermal/3 thermal, 1 power/1 power/0 | recount identical for these six (C22's one gather is a result=ok row, see below); A1.C37 correctly shows RETARGET t=3164>Z4 | ok |
| T all cycles (79): gather/process/deposit counts vs trace rows | | 0 mismatches under the generator's definition | see below |
| T gather semantics | A0 SUMMARY gather=166, lane_mix power 113; A0.C18 "gather x40", A0.C39 "gather x43", A0.C32 "gather x26"; slots/trip includes 26, 40, 43 | 132 gather rows have result `ok` with 0 elapsed ticks, action_valid true, `can_gather` empty in the returned observation (node 10 at under 1 unit in 81 of them), the observation's last_action_outcome still showing the prior move, and no inventory change at the next own observation (0 of 32 checked). Real A0 gathers: 40 started + 3 pending; A1: 43 started. | unfaithful for the T aggregates of 7 cycles (A0.C18, C27, C31, C32, C39; A1.C23, C25) and both agent SUMMARY lines |
| E failed/invalid | 42 | trace 42 (15 process exhausted, 7 advance_ticks exhausted, 6 process failed_precondition, 5 deposit failed_precondition, 3 process interrupted, 2 wait_for interrupted, 2 observe extra_tool_call (agent -1), 1 wait_for exhausted, 1 gather exhausted); none missing or extra | ok |
| E no_tool | 8 coalesced events covering x67 | 67 thinking rows | ok |
| E compaction / offline / online / integrity | 16 / 8 / 7 / 23 | identical; 137 declining snapshots all covered, from/to/n match | ok |
| E interrupt events | E.17 "gather dispatched while gather in flight x37" at t=982, E.81 "... x73" at t=2197 | these are the runs of no-op `ok` gathers above; nothing was in flight (see T) | mislabeled |
| E STALE spot check (5 of 10) | steps 360, 387, 574, 582, 1011 | 5/5 have my estimated end at or before dispatch; two (574, 582) are stale by 1 tick with age 3 | ok |
| S verbatim (16) | 16 x "Summary unavailable." | byte-equal to checkpoint_input and rows | ok |
| R sidecar | 646 rows | 646 model turns with reasoning text; all texts byte-equal | ok |
| R md | 57 verbatim, 17 elided, 237 one-line (183 class + 54 flag) | 57/57 byte-equal; 17/17 elided head/tail verified; 237/237 first sentences correct; no "(first)" lines (dropped, declared) | ok |
| R coverage of E | 86 events with a step, 71 with reasoning text | 71/71 have R lines | ok |
| Terminal segment | 15 lines | equals last 15 agent-attributed turns; 7 clock rows among them | ok (definitional) |
| Sidecar segment_ids | 210 | md 210 | ok |
| Sidecar steps length | 1172 | 1103 decision turns; the extra 69 are the 67 thinking rows and 2 agent=-1 observes | minor |

Discrepancies:

- T over-counts gathers by 132 (A0 122, A1 10) because gather rows with result `ok` are treated as accepted gathers. Consequences in the md: A0 SUMMARY gather=166 (real 43 started/pending), lane_mix power 113 (real: 40 started gathers, of which the cycle deposits confirm 40 processed goods), slots/trip values 26, 40, 43 on a 4-slot inventory, cycle lines A0.C18 "gather x40 CryoCrystalx38 GeothermalOrex2" with no carry units and no deposits, A0.C39 "gather x43" with no carry units, A0.C32 "gather x26 ... 15u" (3 real). A1 SUMMARY gather=53 (real 43). The sidecar steps carry `result: ok` on each of these rows, so the raw fact is recoverable, but the T aggregates are wrong as printed.
- E.17 and E.81 describe the same rows as "gather dispatched while gather in flight"; the observations show no gather started (can_gather empty, last outcome still the move). The event marks the right ticks and steps but the wrong mechanism.
- "at onset" disagreements at t=840 (digest A1 R3>Z3@0.09, row A1 Z3 move:success), 2087 (digest A1 R0>Z0@0.07, row A1 Z0), 1739 (digest A1 R4>Z3@0.10, row A1 Z0; digest A0 R4 move, row team says A0 R3), 2360 (digest A1 R3>Z3@0.09, row A1 Z4), 2841 (digest A0 R0>Z0@0.03, row A0 R0>Z0@0.70), 2966 (digest A0 R0>Z0@0.80, row A0 Z0). Onsets at 2491 and 3110 agree.
- Sidecar steps 1172 vs 1103 decision turns.

Verdict: faithful with noted losses for H, M intervals, E failures, S, R, terminal segment and sidecar ids; unfaithful for the T gather aggregates and the two INTERRUPT events. Readers must treat unit 6's T gather counts, lane_mix and slots/trip as unreliable and use `started` gathers (from the sidecar steps) instead.

## Systematic issues (same behavior in every affected unit)

1. "at onset" agent states on OFFLINE lines (M and E) are rendered from the tracker before the onset row's own observation is folded in, so they describe the last known state prior to that row. Disagreement with the onset row's observation on the acting agent's location: 13 of 23 intervals across the six units (unit 1: 2/4, unit 2: 1/2, unit 3: 3/3, unit 4: 0/4, unit 5: 0/2, unit 6: 6/8). In paused arms the lag can be a whole wait (370 ticks at unit 2 t=17174). Onset ticks and lanes are always right; only the descriptor is stale.
2. Header `dispatch` excludes rows with result exhausted or interrupted; summary.jsonl `dispatch_turns` includes them. The gap equals exactly that count in units 2 (7), 3 (1) and 6 (19). Not an error, but the header does not say which definition it uses.
3. Sidecar `steps` contains every model turn, including agent=-1 rows (Nemotron `thinking`, `extra_tool_call`), so its length exceeds the header's decision count wherever such rows exist (unit 3: 305 vs 304; unit 6: 1172 vs 1103). The md X list, when present, has the same property.
4. The terminal segment is the last N agent-attributed turns and therefore includes clock turns (5 of 10 in unit 2, 9 of 15 in unit 3, 15 of 15 in unit 5, 7 of 15 in unit 6). For paused arms it can show no dispatch at all (unit 5).
5. `summary=UNAVAILABLE` in S and E is applied whenever summary_failed is set, which includes output-capped summaries that still carry 800 to 2900 chars of text (units 2 and 5). The text is printed verbatim and byte-checked, so nothing is lost, but the label reads as "absent".
6. Every quantity that the task asked to be counted matched in all six units: outcome, survival ticks, turn counts, compaction counts and failure counts, deposits at 2000/4000/8000/final (trace, bin, and summary agree three ways), all 23 offline intervals (no missing, no extra, endpoints exact), death tick and killing lane, all 46 milestone lines within 0.2 (and consistent with bin base_health), all threshold lines, all failed/invalid rows in E (75 of 75), all truncated-output rows (8 of 8), all compaction rows (37 of 37), all integrity-decline snapshots covered by an E interval (234 of 234) with matching from/to/n, all 37 compaction summaries byte-equal to checkpoint_input, all 948 sidecar reasoning texts byte-equal, all 70 md verbatim R blocks, 40 elided R blocks, and 420 one-line R lines correct, and 25 of 25 STALE spot checks (five in each of the five units that carry stale flags; unit 3 has none) consistent with an independent recomputation.

## One-offs

- Unit 6 only: Nemotron gather rows with result `ok` (0 elapsed ticks, `can_gather` empty, no inventory effect) are counted as gathers, corrupting T gather counts, lane_mix and slots/trip for 7 cycles and both SUMMARY lines, and producing two mislabeled INTERRUPT events. Unit 3 (the other Nemotron unit) has no such rows (all 37 gathers started), so this is a data pattern specific to the LATSTRESS paused run, but the generator would do the same anywhere the pattern recurs. A fix is to treat a gather whose returned observation has no `ticks_remaining` and an unchanged last_action_outcome as a rejected dispatch.

## Recommendation

Reading can proceed on units 1 through 5 as they stand, with two reading rules: treat "at onset" descriptors as the state one observation before the onset (or look up the onset step in the sidecar), and read `UNAVAILABLE` in S as "summary_failed", checking the char count. Unit 6 can be read for H, M, E (failures, offline, integrity, compactions, no-tool runs), S, R and the terminal segment, but its T section must not be used for gather counts, lane mix or slots per trip until the generator is fixed and the digest regenerated; the E.17 and E.81 interrupt lines should be read as "runs of 37 and 73 accepted-but-inert gather calls at a depleted or unavailable node".
