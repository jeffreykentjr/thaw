# P2 Amendment 4: Terra v1 (paid)

GPT-5.6 Terra on the two arms where Luna is off the ceiling after P2 phase B
(`docs/reboot/p2_design.md` Amendment 4). Results: `docs/reboot/p2_phaseB.md`,
section "Amendment 4". Analysis: `rebuttal/runs/reboot_p2_phaseB_v1/analyze.py`
(arms `terra_SPEC64`, `terra_FRONTFOG`), `agg_readouts.py`, `lane_shares.py`.

**Authorization.** The owner has authorized AWS runs when they are the logical
next step, on AWS credits; the coordinator decided this follow-up on
2026-09-25. After stage 2 was launched the owner asked for no further Terra
testing; the runs in flight finished and nothing else runs.

**Ledger and cap.** `rebuttal/runs/reboot_p2_spend.jsonl`, ledger-wide
`--max-spend-usd 300` on every runner. 141.96 USD settled before this batch,
209.33 after: this batch spent 67.37 USD.

| block | stage | condition | seeds | settings |
|---|---|---|---|---|
| `spec64_s1` to `spec64_s6` | 1 (seeds 1-2), 2 (3-6) | `terra_SPEC_assigned64_peragentnohint` | one per block | `spec_1x`, per agent, `assigned64`, hint off, messaging off, 40k, header on |
| `ff_s1` to `ff_s6` | 1 (seeds 1-2), 2 (3-6) | `terra_FRONTFOG_assigned16_peragentmsg` | one per block | `frontfog_1x`, per agent, `assigned16`, messaging on with wake, hint on, 40k, header on |

Commands: `launch_block.sh` (common flags), `launch_stage1.sh`,
`launch_stage2.sh`. Checked with `--plan-only` and the fake provider first.
Stage 1 measured 7.9 USD per `frontfog_1x` episode and 2.4 per `spec_1x`
episode; the 8 stage 2 episodes projected to about 41 USD (52 with a 25
percent margin), inside the cap, so no seeds were cut.

Traces and metrics logs stay on the machine that ran them; only summaries,
manifests, launch records and readouts are committed.
