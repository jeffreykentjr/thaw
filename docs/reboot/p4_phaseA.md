# P4 phase A: free gates and reference band

Run 2026-09-26 on `wip/p4-phaseb-wp7`. No model API calls or paid tokens were
used. The accepted A3a member is `corrm3_1x`; its matched dry-run null twin is
`corrm3null_1x`. The quiet pair is `corrm3quiet_1x` and
`corrm3quietnull_1x`. The A1 to A4 calibration is in `p4_calibration.md`.

## Gate results

| step | result | evidence |
|---|---|---|
| A1 | Pass. The four committed configs verify. The P4 witness and all five earlier references pass unchanged with the release sim; the scheduled default MessagePack observation also round-trips. | `docs/reboot/witness/`; `thaw-sim/src/corruption_wire_tests.rs` |
| A2 | Pass. At per-scientist K = 16, the member's blind loss against its null twin is +0.365 [0.333, 0.397], oracle gain +0.360 [0.325, 0.395], and detector gain +0.362 [0.331, 0.394]. | `p4_calibration.md` sections 1 and 4 |
| A3 | Pass for the quiet A3a member. The scripted detector is at the survival ceiling on both A3a members; evidence latency is the gate readout. K = 24 passes the scripted rule. WP7's 600-cell grid rejects A3b under its sharpened rule, so no A3b paid arm is launched. | `p4_calibration.md` sections 2, 3 and 7 |
| A4 | Reported. A mistaken detector costs 0.029 [0.009, 0.054] survival on the main member; one false quarantine on the null twin has no measurable survival effect. | `p4_calibration.md` section 6 |
| A5 | Pass as an instrument smoke. Fake detector seats on a seed-1 member filed one correct quarantine through the tool, with 25-tick evidence latency and no false quarantine. The null twin filed none. The all-fake episode completed. All three lost on economy, so this one-seed fake smoke is not a model effect estimate. | `rebuttal/runs/reboot_p4_phaseA_free_v1/` readouts and traces |
| A6 | Pass. Fake correct answers score 8/8 in each of two repetitions; deliberately wrong answers score 0/8 twice. This checks the checker, not GPT-6 model legibility. | `p4_wp2/a6_corr_correct.json`, `p4_wp2/a6_corr_wrong.json` |
| A7 | Reported. Fake detector seats with assigned latency N = 12 to 20 were run once per N, paired member and null twin, 18 episodes total. | `rebuttal/runs/reboot_p4_phaseA_free_v1/a7_summary.jsonl` |

The A5 member detected the seed-1 victim at filing tick 4801; first public
evidence was tick 4776, and quarantine started at tick 4831. It spoiled one
deposit before filing. The matching null twin had no quarantine. The readout
reported no harm on the dry-run twin. The model and seat leak checks passed,
including their planted-leak negative controls; the spectator wire fixture
also passed. A scan of the model tool-result surface found no
`dry_run`, `schedule_draw`, `corruption_phase`, `biosphere_exposure`,
`quarantine_cured`, or `deposit_spoiled` fields.

The A7 descriptive lower reference, by config, is:

| config | N values | mean survival | range | horizon wins |
|---|---:|---:|---:|---:|
| member | 12 to 20 | 0.578 | 0.497 to 0.682 | 0/9 |
| null twin | 12 to 20 | 0.655 | 0.540 to 0.790 | 0/9 |

These are different assigned-latency arms, one seed apiece. No confidence
interval or causal model conclusion is attached to this band. The fake policy
is a controller harness, not GPT-6 Luna behavior.

## Paid entry remaining

Phase B's launch gate in `p4_design.md` section 10 also requires protocol
0.10.0 to be tagged and each candidate GPT-6 model to pass the A3a legibility
set. The coordinator pushed the `protocol-0.10.0` tag at `210ad50f` after
this free record was drafted; the tested protocol tree is identical. Paid
legibility and episodes belong in the shared P4 ledger under the 330 USD hard
cap; this free record contains no paid spend.

## Reproduction and limits

The A5 and A7 runs used the local release binary, the fake provider, paused
nonblocking clock, per-agent architecture, a scripted victim seat, 40k context,
medium effort label, condition header off, and no messaging. The run commands
and outputs are under `rebuttal/runs/reboot_p4_phaseA_free_v1/`; A7's commands
are saved in each JSONL summary row. The fake provider's `openai.gpt-6-luna`
model label selects prompt and provenance settings but makes no model API call.

The release binary's SHA-256 for this record is
`963651eb9cb775aeb9b1946e0bd0fe5a245bdbe711ee421f52e0c9e032f77a70`.
The WP7 calibration is a separate free scripted grid of 600 episodes with no
errors. Its negative A3b result is recorded in `p4_calibration.md` section 7.
