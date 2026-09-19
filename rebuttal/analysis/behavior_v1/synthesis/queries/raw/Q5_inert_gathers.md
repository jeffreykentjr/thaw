# Q5: What are Nemotron's "inert gather ok" rows at the API level?

## Question
Digests flag hundreds of Nemotron gather rows that return "ok" with 0 ticks elapsed and no gather started. Readers asked what the harness actually returned, whether the model could tell it from a started gather, and whether the node was genuinely unavailable.

## Units it came from
Records raising it: 20 questions_for_raw_data entries and 29 instrument_concerns entries across 34 distinct units (keyword cluster; a record can fall in more than one cluster).

Example entries:
- [Q] seed-p_luna_lat/luna_LATSTRESS_replay_f4/s217_a1: Did the controller ever attempt to redirect A0 or A1 toward the power or thermal lanes after t=948, or was the tail segment purely inertial?
- [Q] env-nemotron/nemotron_THAW_paused/s0_a1: Did the raw trace confirm whether the CryoCrystal node at Zone 3 was genuinely depleted or misclassified as unavailable during the t=3677 inert-gather storm?
- [Q] seed-tl_nemo/nemotron_LATSTRESS_paused/s201_a1: What exactly does the harness return for an 'inert gather' (ok, 0 ticks) and does the tool response distinguish it from a started gather? The model at t=1041 wrote 'the gather actions didn't seem to execute - the inventories are still empty', suggesting the su
- [Q] seed-tl_nemo/nemotron_LATSTRESS_paused/s203_a1: What exactly made the A0 gather(resource_type=GeothermalOre) attempts at t=1361-1508 inert (thaw level, node accessibility, or energy), given the t=2803 reasoning reports node 7 and node 8 accessible?

## Method
Population: the 453 read-set LLM units that have a reading record (records/**/*.record.json matched to index/episodes.csv by batch/condition/seed/attempt). Traces are the step rows of corpus/misc/<batch>/<run>/<condition>/traces/*.jsonl; observations are the parsed tool_result_content JSON of each row. Scripts: scratchpad analyze.py (first pass), followup.py (second pass), report.py and report2.py (aggregation); all counts are over every relevant unit, not a sample. Arm groups: paused; replay (latency_replay f1-f4); injected.

Every row satisfying the digest's is_inert_gather was examined: tool_args_json form (resource_node vs resource_type), reward, the basis observation (agent location, can_gather list, inventory), the returned tool_result_content (is it an observation; does it contain the server's rejection text; the observation's action field), and latency_advanced_ticks. Server code: openreward/server.py gather handler (resource_type resolution against the latest observation's can_gather; no match returns a text block "No <type> node available to agent ... Move into a zone with that resource type first" with reward -0.01 and no sim command). Harness code: tools/baselines/llm_agent.py replaces the tool result of every observation tool (gather included) with a fresh structured observation.

## Numbers
| model | arm | units | inert gathers | arg form | basis: agent at Z0 | basis: on route | basis: can_gather empty | basis: type not in can_gather | basis: inventory full | reward | tool result is an observation | rejection text present | obs.action field | ticks billed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| nemotron | paused | 42 | 605 | {'type': 605} | 252 | 9 | 604 | 0 | 30 | {-0.01: 605} | 605 | 0 | [('None', 605)] | 0 |
| nemotron | replay | 7 | 24 | {'type': 24} | 22 | 2 | 24 | 0 | 0 | {-0.01: 24} | 24 | 0 | [('None', 24)] | 768 |

## Answer
All 629 inert gathers (49 Nemotron units; luna and terra have none) are gather(resource_type=...) calls issued while the agent's latest observation had an empty can_gather list (604/629; 274 with the agent still at the outpost, 11 on a route, 30 with a full inventory), so the server's resolver found no matching node and returned its rejection text with reward -0.01 without touching the sim. The harness then discarded that text and sent the model a fresh observation whose action field is null and whose last_action_outcome still describes the previous action, and logged action_result "ok": the model never saw the rejection (0 of 629 tool results contain it), which is why it often reasons that the gather "just started"; in replay arms each such turn still cost the clock (768 ticks over 24 rows).
