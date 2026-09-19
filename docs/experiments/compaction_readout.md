# Token-budget compaction: measurement readout

Status: measured 2026-09-03 on the four L1 cells at seed 0. Branch of record:
experimental-bugs. Evidence: rebuttal/runs/compaction_probe_120k_v1 (summary
rows, manifests, ledger, traces, preflight report) paired against the reset-8
seed-0 preflight rebuttal/runs/preflight_amendment1_v1. Figures below are
[M] measured from those artifacts unless tagged [D] derived. The readout
tool is tools/experiments/compaction_readout.py; the paired comparison is
tools/experiments/compare_instruments.py.

## 1. What was measured

The instrument under test replaces the 8-turn conversation reset with a
token-budget compaction: the conversation grows until the last request's
input size reaches 120000 tokens, then the model writes a summary of play
for itself (one extra call on the cached prefix), and the history is
replaced by that summary plus a deterministic state snapshot from the
simulator (agent locations, energy, inventory, last action and commanded
target; base buffers; node quantities and zones; recent commands), the
action-history tail, and the last tool result. Everything else in the
stateless instrument is unchanged (developer block, explicit caching,
reasoning replay by id, mechanics block, effort low, 2 Hz replay).

Cells: terra L1 paused, terra L1 replay 2 Hz, luna L1 paused, luna L1
replay 2 Hz; seed 0 (smoke seed, never in an estimand); one worker; the
prereg gate green on the resolved arguments.

Two harness bugs were found and fixed by the first launches before the
measurement counted (rebuttal/runs/compaction_probe_120k_v0_aborted):

- The summary request omitted the pending tool output, so the API rejected
  every summary ("No tool output found for function call") and the fallback
  text entered the context; the harness also wrote no compaction row when
  the summary failed, so compaction_count read 0. Fixed in 170c970.
- The summary request used tool_choice none and reasoning effort none. On
  Bedrock, a request whose tool_choice or reasoning effort differs from the
  previous request misses the cache and re-writes the whole prefix (store
  does not matter), so every compaction re-wrote about 121k tokens at the
  write rate. The summary call now mirrors the turn's tool_choice,
  parallel_tool_calls, and reasoning and asks for no tool in text. Fixed in
  823119c. [M: direct probe, 8 calls on luna, 2026-09-03.]

## 2. Episodes [M]

| Cell | Outcome | Survival | Calls | Compactions | Summary failures | Prompt mean | Prompt max | Cached frac | Writes per call | USD | USD per call | USD per 1000 ticks | Latency p50 ms | p95 ms |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| terra L1 paused | win | 1.000 | 648 | 8 | 0 | 64354 | 122727 | 0.978 | 1454 | 12.23 | 0.01887 | 0.679 | 1113 | 2181 |
| terra L1 replay 2 Hz | win | 1.000 | 6167 | 53 | 0 | 63718 | 122840 | 0.984 | 1037 | 107.29 | 0.01740 | 5.960 | 1190 | 2334 |
| luna L1 paused | win | 1.000 | 701 | 8 | 0 | 63122 | 122421 | 0.977 | 1482 | 1.30 | 0.00186 | 0.072 | 1119 | 2605 |
| luna L1 replay 2 Hz | win | 1.000 | 5887 | 71 | 0 | 64725 | 122846 | 0.978 | 1431 | 11.08 | 0.00188 | 0.616 | 1167 | 2582 |

No request crossed the 272000-token long-context pricing tier (largest
request 122840 tokens, budget 120000 plus one turn). Every summary call
completed; the summary calls read 98.8 percent of their prompt from cache
and wrote 567 to 664 output tokens. Compactions happened every 88 turns in
the paused arm and every 116 turns in the replay arm (the replay arm's
turns are shorter because polls carry less text).

## 3. Paired against the reset-8 instrument, same cells and seed [M]

| Cell | Survival reset-8 to compaction | Outcome | Calls | Resets to compactions | USD (ratio) | USD per call (ratio) | USD per 1000 ticks | Cached frac | Latency p50 ms |
|---|---|---|---|---|---|---|---|---|---|
| terra L1 paused | 0.646 to 1.000 | loss to win | 433 to 648 | 54 to 8 | 3.10 to 12.23 (3.95) | 0.00715 to 0.01887 (2.64) | 0.266 to 0.679 | 0.860 to 0.978 | 1011 to 1113 |
| terra L1 replay 2 Hz | 0.521 to 1.000 | loss to win | 3295 to 6167 | 410 to 53 | 23.44 to 107.29 (4.58) | 0.00711 to 0.01740 (2.45) | 2.499 to 5.960 | 0.860 to 0.984 | 1134 to 1190 |
| luna L1 paused | 0.292 to 1.000 | loss to win | 144 to 701 | 18 to 8 | 0.09 to 1.30 (13.8) | 0.00065 to 0.00186 (2.84) | 0.018 to 0.072 | 0.860 to 0.977 | 854 to 1119 |
| luna L1 replay 2 Hz | 0.250 to 1.000 | loss to win | 1832 to 5887 | 228 to 71 | 1.25 to 11.08 (8.87) | 0.00068 to 0.00188 (2.76) | 0.278 to 0.616 | 0.861 to 0.978 | 1030 to 1167 |

Behavioral readouts (compare_instruments, reset-8 to compaction):

| Cell | Deposits by 2000 | by 4000 | by 8000 | final | Decision efficiency | Dispatch turns | Observe turns |
|---|---|---|---|---|---|---|---|
| terra L1 paused | 8 to 16 | 14 to 40 | 30 to 74 | 44 to 109 | 0.527 to 0.596 | 228 to 386 | 21 to 4 |
| terra L1 replay 2 Hz | 6 to 18 | 14 to 40 | 27 to 78 | 32 to 134 | 0.089 to 0.130 | 292 to 537 | 2968 to 3591 |
| luna L1 paused | 5 to 16 | 9 to 33 | 12 to 57 | 12 to 118 | 0.465 to 0.601 | 67 to 421 | 17 to 19 |
| luna L1 replay 2 Hz | 6 to 19 | 11 to 34 | 13 to 70 | 13 to 126 | 0.065 to 0.134 | 119 to 789 | 1705 to 5089 |

The compaction message carries the model's own plan, and the
re-orientation turns that followed every reset (observe rate 0.16 after a
reset versus 0.03 otherwise under reset-8) are gone from the paused arm.
Two things to read with care. First, deposits by tick 4000 are identical
between the terra paused and replay arms under both instruments (14 and
14; 40 and 40): at this seed the latency dose shows in the second half of
the episode (by 8000 and at the end), not in the registered secondary
endpoint's window. Second, the replay arm still spends 58 percent of its
calls on observe polls (3591 of 6167), the same shape as under reset-8 (90
percent); compaction fixed the memory horizon, not the polling.

## 4. Cost structure [D]

Per call, the compaction instrument costs 2.5 to 2.8x the reset-8
instrument on both models. The reason is the average prompt: about 63k
tokens read from cache at 0.1x instead of the reset-8 window's 8k, while
the write per call is unchanged (about 1.3k tokens, the new observation and
outputs). At 120k the cache-read term dominates: terra 63k x 0.22 / 1M =
0.0139 of the 0.0189 per call; the write term is 0.0040 and the output term
about 0.0009.

Per episode the ratio is larger, 4 to 14x, because the episodes last to
tick 18000 and make more calls: a surviving paused episode makes about 650
calls and a surviving replay episode about 6200 (every poll is a call, and
the world advances by measured latency). Cost per 1000 ticks survived is
the fair unit for reservations: terra paused 0.68, terra replay 5.96, luna
paused 0.07, luna replay 0.616 USD.

Projected per-episode maxima for reservations at 120k (full 18000-tick
survival, this seed's call counts plus 10 percent): terra L1 paused 13.5,
terra L1 replay 118, luna L1 paused 1.5, luna L1 replay
12.2. L0 cells are not measured under compaction; the
reset-8 preflight had terra L0 paused at 5.5 and replay at 44 with full
survival, so the L0 replay cell scales to about 44 x 4.6 = 200 USD per
episode if the per-call ratio holds.

## 5. Bands for the preflight predicates [D]

From the measured episodes per model (tools/experiments/compaction_readout.py):

| Model | Cached fraction min | Band low | Writes per call max | Band high | USD per call max | Limit |
|---|---|---|---|---|---|---|
| terra | 0.978 | 0.948 | 1454 | 1818 | 0.01887 | 0.02359 |
| luna | 0.977 | 0.947 | 1482 | 1852 | 0.00188 | 0.00235 |

Margins: cached fraction minus 0.03, writes per call plus 25 percent,
per-call cost plus 25 percent. These replace the reset-8 bands (0.78 to
0.90 cached; 800 to 2000 writes; terra 0.00716 and luna 0.00072 per call)
in tools/experiments/prereg.py, with bands_calibrated set to true for the
120k instrument.

## 6. What this changes and what it does not

- The instrument works as designed: no failed summaries, prefix caching
  intact across compactions, no request near the pricing tier, summaries
  that carry the plan and roles (samples in the run directory's readout).
- At seed 0 every L1 cell that lost under reset-8 wins under compaction,
  on both models and both arms. One seed is not evidence about the
  campaign contrasts, but it says the L1 task is easier for a controller
  with memory, and the paused-versus-replay contrast may sit at a ceiling
  on L1 for this instrument. The rate curve (4 and 8 Hz) and the L0/L1
  levels are the registered ways to move off a ceiling; a harder level is
  not registered.
- The cost basis of the campaign plan changes by 2.5x per call and 4x or
  more per episode. Under the 1500 USD envelope, of which about
  382.58 is spent after this measurement, the primary block alone
  (terra L1 paused and replay, 12 seeds) projects to about 1450 USD at
  full survival. The owner decision is recorded in
  docs/experiments/campaign_plan_of_record.md Section 9.

## 7. Summary samples [M]

terra L1 paused, first compaction (tick 1501):

We are in paused/nonblocking mode, tick 1366, base safe and all systems online. Current buffers: Thermal ~23.88, Power ~26.08, Biofilter ~21.64; integrity 100. No corruption or fauna issues observed. Thaw levels are still 0 everywhere.

Plan/roles:
- Agent 0 is the thermal/bio supply runner: travels Z0↔Z1, gathers two GeothermalOre + two XenofloraSample (four slots), returns, processes/deposits all. Raw quality is ~0.7, producing 3 HeatCell or 2 FilterCompound per 5-unit slot.
- Agent 1 is the power runner: travels Z0↔Z3, gathers four CryoCrystal, returns, processes/deposits FuelRods. Crystal quality ~0.9, so each 5-unit slot yields 3 FuelRod.

Current tasks/state:
- Agent 0 is IN Z0, processing GeothermalOre in slot 1 (started tick 1366; completes around tick 1396). Inventory: slot 1 GeothermalOre 5 q0.7; slots 2 and 3 Xenoflora 5 q0.7; slot 0 empty. After completion: deposit HeatCell, process/deposit both Xenoflora (bio), then likely leave for Z1 again (unless buffers are comfortable).
- Agent 1 is ON route R3, heading ultimately to Z0, with a full inventory of four CryoCrystal (5 units q0.9 each). Important mistake: after returning to Z0 with full crystals, I accidentally sent Agent 1 toward Z3 instead of processing. I immediately retargeted Z0, but committed-route mechanics mean it had to reach Z3 and then travel back. It should arrive at Z0 after the remaining R3 travel and must then process/deposit all four crystals before any further excursion. Do NOT send it back out while it has raw crystals.

Map/resources:
- Z1 node 7 GeothermalOre and node 8 Xenoflora, always accessible. Currently both around 63–64 units after harvesting; regenerate slowly and remain sufficient. Noise accrued while harvesting but no attack occurred.
- Z3 node 10 CryoCrystal always accessible, currently ~44 units after two four-slot harvests; sufficient but watch depletion.
- Z2 has poor GeothermalOre q~0.5; avoid.
- Z4 has CryoCrystal q~0.8 but is much farther via Z3; avoid unless Z3 depleted.
- Z5/Z6 resources are thaw-gated at 0.5 and currently inaccessible.

Next actions:
1. Wait for Agent 0’s process to finish, deposit; process/deposit xeno slots, prioritizing keeping thermal/bio around 25+.
2. Let Agent 1 finish its compelled return; process/deposit its full crystal inventory immediately to restore Power toward ~35–40.
3. Continue parallel Z1 and Z3 loops, always fully process/deposit before sending agents out.

terra L1 replay, last compaction:

Current tick is roughly 17290 (last full observation at 17283). Base safe, integrity 100 and all subsystems online. Last known buffers at 17283: Thermal 47.19, Power 18.81, Biofilter 45.20. Remaining episode horizon is ~710 ticks, so even without further supply all buffers are sufficient (power drain ~0.008/tick, needs under 6 units).

Roles and status:
- A0 is at outpost Z0, empty inventory, idle after depositing the latest FilterCompound at tick 17283. It successfully processed/deposited ore x3 q0.7 into 2 HeatCells (thermal deposit) and flora x3 q0.7 into 1 FilterCompound (biofilter deposit) during latest return cycle. No immediate work needed. Keeping it at Z0 provides energy regen.
- A1 is at Z3 (last known), had been gathering node10 CryoCrystal starting tick17100. By tick17283 its observed action still showed gather despite it should be long completed; likely it is idle with gathered crystal, but observe before moving/commanding. Power buffer has ample remaining runway through max tick, so can leave it alone or send it back to Z0 only after observing actual inventory/status.

Map/resource facts:
- Z1: node7 GeothermalOre, node8 XenofloraSample; both always accessible, regenerate slowly and are routinely depleted by a 3-unit gather. Usual q around 0.7, giving ore x3 -> 2 HeatCells and flora x3 -> 1 FilterCompound.
- Z3: node10 CryoCrystal, slowly regenerates, q ~0.9; 2 raw -> 1 FuelRod.
- Z2 node9 plentiful low-q ore backup; Z4 crystal plentiful; Z5/Z6 permanently inaccessible because thaw remains 0.
- Routes long: Z1-Z0 ~268 ticks, Z3-Z0 ~190 ticks. Movement shouldn’t be interrupted.
- No threats, corruption, leviathans, flooding, or thaw observed.

Important procedural problem:
The simulator advances only a few ticks per tool call due latency replay. I spent many `get_rules` calls simply advancing time. The user insists on a tool call every turn. Continue using `get_rules` for safe idle advancement if no action is needed; avoid final textual answers, which trigger “Please choose a tool.” There are ~700 ticks left, requiring many calls, but buffers are safely sufficient.

Next plan:
1. No supply urgency. Keep A0 idle at Z0.
2. Optionally `observe(agent_id=1)` to determine whether its gather completed. If it has CryoCrystal and is in Z3, `move_to(agent1,target_zone=0)`; but delivery is unnecessary for survival and will take ~190 ticks.
3. Repeated `get_rules` calls to advance the clock until episode termination, occasionally observe base/agents. Do not risk interrupting moves/gathers unnecessarily.
