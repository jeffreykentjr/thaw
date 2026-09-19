# luna block, partial (stopped by operator 2026-09-03)

Eight runner processes (luna equivalence block: L0 and L1, paused and replay 2 Hz, seeds 1 to 12; luna L1 paused effort curve at none, medium, high, seeds 1 to 10) were launched 2026-09-03 and stopped by the operator to redirect effort to the context-compaction question. Every settled episode here is a complete, valid measurement on the Amendment 1 instrument (schema 7 rows, gzipped traces, metrics files). The seven in-flight episodes at the stop were settled in the ledger from their partial traces and are marked partial; they have no summary row and are not measurements.

Resume: relaunch each remaining seed set under a NEW batch id (the runner refuses a reused ledger key); the analyzer combines run directories. Remaining per condition:

| Batch | Condition | Effort | Settled seeds | Remaining seeds |
|---|---|---|---|---|
| luna_eq_paused | luna_L0_paused | low | [1, 2, 3, 4, 5] | [6, 7, 8, 9, 10, 11, 12] |
| luna_eq_paused | luna_L1_paused | low | [1, 2, 3, 4] | [5, 6, 7, 8, 9, 10, 11, 12] |
| luna_eq_replayL0_a | luna_L0_replay_f1 | low | [] | [1, 2, 3, 4, 5, 6] |
| luna_eq_replayL0_b | luna_L0_replay_f1 | low | [] | [7, 8, 9, 10, 11, 12] |
| luna_eq_replayL1_a | luna_L1_replay_f1 | low | [] | [1, 2, 3, 4, 5, 6] |
| luna_eq_replayL1_b | luna_L1_replay_f1 | low | [] | [7, 8, 9, 10, 11, 12] |
| luna_effort_none | luna_L1_paused | none | [1, 2, 3, 4, 5, 6, 7, 8, 9, 10] | [] |
| luna_effort_medium | luna_L1_paused | medium | [1, 2, 3, 4, 5, 6, 7, 8] | [9, 10] |
| luna_effort_high | luna_L1_paused | high | [1, 2, 3, 4] | [5, 6, 7, 8, 9, 10] |

Ledger: 38 settled rows, 8.52 USD, of which 7 partial rows 4.97 USD.

