# Q9: How are deposits split across lanes, and do the agents work the same lane at the same time?

## Question
Readers asked for exact per-lane deposit counts (the digest gives lane mixes and totals), whether a lane was ever attempted, and whether the model ever split the two agents across lanes rather than sending both to the same lane.

## Units it came from
Records raising it: 75 questions_for_raw_data entries and 4 instrument_concerns entries across 74 distinct units (keyword cluster; a record can fall in more than one cluster).

Example entries:
- [Q] seed-dose_8b/terra_THAW_replay_f3/s203_a1: Exact per-lane deposit counts (thermal/power/biofilter) to test R1 against the DP's 114/176/72 target; only lane_mix percentages and a total of 123 are in the digest.
- [Q] nemotron_E133B50_paused_s202_a1: What was the full content of the two unavailable compaction summaries, and did the model's plan (lane assignments) actually persist across them despite the missing text?
- [Q] seed-w1_nemo_eff/nemotron_E133B50_paused/s201_a1: Did any dispatch ever target XenofloraSample or a biofilter deposit, or was biofilter genuinely never attempted across all 99 dispatches?
- [Q] seed-t1_luna_env/luna_THAW_paused/s201_a1: Exact per-lane deposit counts (digest reports deposits by 2000/4000/8000/final=3/19/42/102) split by lane to test R1 supply sufficiency against the DP's 114/176/72.

## Method
Population: the 453 read-set LLM units that have a reading record (records/**/*.record.json matched to index/episodes.csv by batch/condition/seed/attempt). Traces are the step rows of corpus/misc/<batch>/<run>/<condition>/traces/*.jsonl; observations are the parsed tool_result_content JSON of each row. Scripts: scratchpad analyze.py (first pass), followup.py (second pass), report.py and report2.py (aggregation); all counts are over every relevant unit, not a sample. Arm groups: paused; replay (latency_replay f1-f4); injected.

Deposited units and deposit counts per lane were read from the detail string "deposited N <good>" of every successful deposit's last_action_outcome. A gather is "same-lane concurrent" when, in the observation returned by the gather, the other agent's team entry shows action == gather in a zone whose resource list contains the same resource type.

## Numbers
| model | arm | units | deposited units T/P/B | share | deposit count T/P/B | units never depositing thermal | never power | never biofilter | gathers | gathers while the other agent gathered the same lane | share |
|---|---|---|---|---|---|---|---|---|---|---|---|
| luna | injected | 11 | 174/205/44 | 41.1%/48.5%/10.4% | 58/75/22 | 0 | 0 | 5 | 191 | 13 | 6.8% |
| luna | paused | 54 | 4416/6547/2453 | 32.9%/48.8%/18.3% | 1610/2588/1246 | 0 | 0 | 0 | 5508 | 150 | 2.7% |
| luna | replay | 111 | 3515/4893/1755 | 34.6%/48.1%/17.3% | 1245/1846/874 | 6 | 2 | 16 | 4230 | 205 | 4.8% |
| nemotron | paused | 66 | 1591/2474/274 | 36.7%/57.0%/6.3% | 591/918/137 | 4 | 1 | 35 | 1754 | 276 | 15.7% |
| nemotron | replay | 97 | 304/761/4 | 28.4%/71.2%/0.4% | 117/289/2 | 45 | 9 | 95 | 602 | 182 | 30.2% |
| terra | injected | 13 | 754/1137/372 | 33.3%/50.2%/16.4% | 259/440/186 | 0 | 0 | 2 | 900 | 13 | 1.4% |
| terra | paused | 57 | 4900/7104/2934 | 32.8%/47.6%/19.6% | 1721/2832/1442 | 4 | 4 | 4 | 6073 | 89 | 1.5% |
| terra | replay | 44 | 2357/3437/1187 | 33.8%/49.2%/17.0% | 808/1290/597 | 0 | 0 | 0 | 2793 | 64 | 2.3% |

## Answer
luna and terra deposit in a stable 33/48/18 (thermal/power/biofilter) split of units across arms, with every lane served in almost every unit (luna replay is the exception: 16 of 111 units never deposit biofilter, 6 never thermal), while Nemotron neglects biofilter (6% of units in paused arms, 0.4% in replay; 35 of 66 paused and 95 of 97 replay units never deposit it) and over-weights power (57-71%). Agents rarely gather the same lane at the same time in luna/terra (1.4-4.8% of gathers) but do so in 16% (paused) and 30% (replay) of Nemotron gathers, so Nemotron's lane assignment is both narrower and less divided between the two agents.
