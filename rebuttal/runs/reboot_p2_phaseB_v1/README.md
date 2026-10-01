# P2 phase B v1 (paid)

Phase B of `docs/reboot/p2_design.md` section 7, run under its Amendment 1
(GPT-5.6 Luna and Terra on Mantle, the 40,000-token context budget, one
ledger-wide cap). Results: `docs/reboot/p2_phaseB.md`.

**Authorization.** The owner has authorized AWS runs when they are the logical
next step, on AWS credits; the coordinator relayed that on 2026-09-24 and asked
for P2 phase B with a ledger-wide cap of 300 USD, the P2 envelope.

**Ledger and cap.** `rebuttal/runs/reboot_p2_spend.jsonl`. It held 30.06 USD
settled by the roster work before this batch. Every runner and probe here passes
`--max-spend-usd 300`, so this batch can spend at most 269.94 USD.

**Purpose.** Measure GPT-5.6 Luna on every P2 card at the gate arm (per agent,
messaging off, full vision, `assigned16`, no division hint), the B2a
attribution interventions, Terra on the capstone B1b, and the bridge from the
40k budget back to P1.

## Blocks

Each block is its own out-dir (`<block>/`) and batch id
`reboot_p2_phaseB_v1_<block>`. Commands: `launch_block.sh` (one block, the
common flags written out) and the `launch_*.sh` wrappers (which blocks ran
together). Every command was checked with `--plan-only` and the fake provider
first.

| block | stage | purpose | conditions | seeds |
|---|---|---|---|---|
| `b0_legibility` | B0 | the four P2 legibility sets, Luna and Terra, hint off and on, 2 repetitions | `legibility_probe.py --set ...` | n/a |
| `b0_ctl` | B0 | arm selection on the shared control, both hint settings | `luna_E133B50_assigned16_peragentnohint`, `..._peragent` | 1-3 |
| `b0_spec` | B0 | arm check on `level0_1x`; B2a ceiling check on `spec_1x` | `luna_L0_assigned16_peragentnohint`, `luna_SPEC_assigned16_peragentnohint` | 1-3 |
| `b0_thaw` | B0 | smoke on the capstone | `luna_THAW_assigned16_peragentnohint` | 1 |
| `b0_bridge40`, `b0_bridge120` | B0 | the budget bridge, extended (P1 gate arm, `fog_r60_1x`, messaging on, hint on) | `luna_FOGR60_assigned16_peragentmsg` at 40k and 120k | 11-20 |

| `b0_legibility_v2` | B0 (Amendment 2) | depletion and scale sets on the fixed rules text, Luna both settings, Terra scale hint off | `legibility_probe.py` | n/a |
| `b1_ctl` | B1 | shared control, 7 more seeds | `luna_E133B50_assigned16_peragentnohint` | 4-10 |
| `b1_thaw` | B1 | B1b member | `luna_THAW_assigned16_peragentnohint` | 2-10 |
| `b1_spec` | B1 | B2a member | `luna_SPEC_assigned16_peragentnohint` | 4-10 |
| `b1_dep_a`, `b1_dep_b` | B1 (Amendment 2) | B1a member | `luna_DEP_assigned16_peragentnohint` | 1-10 |
| `b1_twinrg_a`, `b1_twinrg_b` | B1 (Amendment 2) | B1a twin with the regrowth line | `luna_E133B50_assigned16_peragentnohintregrow` | 1-10 |
| `b3_spec16` | B3 | division hint on, `spec_1x` | `luna_SPEC_assigned16_peragent` | 1-8 |
| `b3_spec16seat`, `b3_spec16mis` | B3 | Luna seat 0 with a scripted v2 power seat, competent and mistaken at 0.03 (tick schedule) | `luna_SPEC_assigned16_peragentnohint_seat1heuristicmem[mis03tick]` | 1-6 |
| `hdr_*` | Amendment 3 | header bridge, header off: fog pair (P1 instrument) and thaw-front pair (gate arm) | `luna_{FOGR60,FOGOPEN}_assigned16_peragentmsgnocond`, `luna_{THAW,E133B50}_assigned16_peragentnohintnocond` | 1-10 |
| `ff_a`, `ff_b` | ceiling run (B1b harder member) | `frontfog_1x` on the P1 fog instrument | `luna_FRONTFOG_assigned16_peragentmsg` | 1-10 |
| `b1_spec64`, `b1_spec64b` | ceiling run (B2a sparser arm) | `spec_1x` at `assigned64`, hint off | `luna_SPEC_assigned64_peragentnohint` | 1-3, 4-10 |
| `b3_spec64`, `b3_spec64seat`, `b3_spec64mis` | ceiling run (B2a) | hint on; v2 power seat, competent and mistaken, at `assigned64` | as at `assigned16` with `assigned64` | 1-8, 1-6, 1-6 |

Dropped: Luna on B2b (`scalem3_1x`, `scalem4_1x`) and B3's centralized
`scalem4_1x` arm (legibility, Amendment 2); B2 (Terra), since Luna was at the
ceiling on B1b and B2a (section 7).

Scripts: `analyze.py` (survival, costs, comparisons; writes `analysis.json`),
`agg_readouts.py` (P2 readouts pooled by arm; `readouts_by_arm.json`),
`prune_metrics.py` (metrics to seed 1, traces gzipped), `records.py` (the
files committed).

## Traces

Traces and metrics logs stay on the machine that ran them. Only summaries,
manifests, launch records and derived analysis are committed. Metrics logs
other than seed 1 are pruned after each block, once `behavioral_readouts.py`
has run on it.
