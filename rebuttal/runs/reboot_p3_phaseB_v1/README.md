# P3 phase B v1 (paid)

Phase B of `docs/reboot/p3_design.md` section 10, run under its Amendments 1
to 3 (sections 18 to 20) and the amendments this batch adds there. Results:
`docs/reboot/p3_phaseB.md`.

**Authorization.** The owner has authorized AWS runs when they are the logical
next step, on AWS credits, and set a 300 USD envelope for P3 (manifesto
section 9). The coordinator relayed on 2026-09-25 the request to run P3 phase
B: the roster check of Amendment 3 first, then B0, B1, B3 and B2 with the
chosen pair. The owner's instruction on models: "don't go wild with Terra";
GPT-6 Sol and Luna are expected to be the better models. GPT-6 runs on Mantle
us-east-1 (`solm`, `luna6m`) and never at effort low.

**Ledger and cap.** New ledger `rebuttal/runs/reboot_p3_spend.jsonl`, empty
before this batch. Every runner and probe here passes `--max-spend-usd 270`
(one ledger-wide cap, `p3_design.md` Amendment 2), so the batch can spend at
most 270 USD. If the plan would exceed the cap, cells are cut in reverse
priority (B2, then B3's last arms, then B1's twin reruns); the cap is never
raised.

**Purpose.** Pick the P3 weak and strong models from GPT-6 Sol, GPT-6 Luna
at effort medium and GPT-5.6 Luna on `levm3_1x` (Amendment 3), then measure
the pair on the B3b joint-action card (`levm3_1x` against its twin
`scalem3_1x`) and on the A1 channel card (`foglev_1x`, messaging against
silent), with the attribution arms of B3 and the strong model where section
10's rules send it.

**Instrument** (every cell): per agent, `assigned16` (per-scientist K = 16,
the declared cadence of B3b and A1), paused clock, stateless conversation,
explicit cache, 40,000-token compaction budget, division hint off,
`--llm-condition-header off` (cell suffix `nocond`), wake on threat on (the
fauna default), messaging off except on A1's messaging arm and the B3
messaging arm. GPT-5.6 Luna at effort low (its P1 and P2 setting); GPT-6 at
effort medium. Release sim binary.

## Blocks

Each block is its own out-dir (`<block>/`) and batch id
`reboot_p3_phaseB_v1_<block>`. `launch_block.sh` writes out the common
flags. Every command was checked with `--plan-only` and the fake provider
first.

| block | stage | purpose | conditions | seeds |
|---|---|---|---|---|
| `b0_legibility` | roster check / B0 | P3 legibility sets, 2 repetitions: the joint set for all three models, then the channel and threat sets for the chosen pair | `legibility_probe.py --set ...` | n/a |
| `r_solm_a`, `_b`, `_c`, `r_luna6m`, `r_luna` | roster check (`launch_roster.sh`) | Sol, GPT-6 Luna medium, GPT-5.6 Luna on the B3b member | `{solm,luna6m,luna}_LEV_assigned16_peragentnohintnocond` | 1-3 |
| `b0_ctl_{luna,luna6m}_s{1,2,3}` | B0 (`launch_b0.sh`) | the `scalem3_1x` control, header off, both models | `{luna,luna6m}_S3_assigned16_peragentnohintnocond` | 1-3 |
| `b1_lev`, `b1_s3` | B1 (`launch_b1.sh`) | weak model, member and twin | `luna_{LEV,S3}_assigned16_peragentnohintnocond` | 4-10 |
| `b1_flmsg_a`, `_b`, `b1_flsil_a`, `_b` | B1 | weak model, A1 messaging and silent | `luna_FOGLEV_assigned16_peragent{msg,}nohintnocond` | 1-5, 6-10 |
| `b2_lev_s45`, `b2_lev_s68`, `b2_lev_s910` | B2 (`launch_b2_lev5.sh`, `launch_b2_s2.sh`) | strong model on the member; interim look at 5 | `luna6m_LEV_assigned16_peragentnohintnocond` | 4-10 |
| `b2_fl{msg,sil}_s15`, `_s68`, `_s910` | B2 (`launch_b2_s2.sh`, `launch_b2_s3.sh`) | strong model, A1 both arms; interim look at 5 | `luna6m_FOGLEV_assigned16_peragent{msg,}nohintnocond` | 1-10 |
| `b3_msg`, `b3_nowake`, `b3_seat`, `b3_seatmis` | B3 (`launch_b3.sh`) | weak model: messaging on, wake on threat off, two rally seats competent and with seat 2 mistaken at 0.03 | `luna_LEV_...` with `msg`, `nothreatwake`, `_seat1heuristicrally_seat2heuristicrally[mis03tick]` | 1-6 |
| `sol_flsil_s1` to `_s5` | Amendment 4 item 4 (`launch_sol.sh`) | Sol where GPT-6 Luna is below 0.95 | `solm_FOGLEV_assigned16_peragentnohintnocond` | 1-5 |

Nothing was dropped. Spend: 137.20 USD settled, no open reservation.

Scripts: `analyze.py` (survival, cost, paired and unpaired comparisons;
`analysis.json`), `agg_readouts.py` (P3 readouts pooled by arm;
`readouts_by_arm.json`), `prune.py` (P3 readouts per block, then metrics to
seed 1 and traces gzipped), `records.py` (the files committed),
`replay_check.sh` (the replay check; results in `replay/`).

## Traces

Traces and metrics logs stay on the machine that ran them. Only summaries,
manifests, launch records and derived analysis are committed. Metrics logs
other than seed 1 are pruned after each block, and traces are gzipped.
