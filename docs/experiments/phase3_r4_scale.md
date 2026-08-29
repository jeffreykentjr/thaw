# Phase 3 R4: scale as a measurement axis

> Historical-evidence notice (2026-08-29): this document describes the legacy
> compressed/fast campaign. Its paused LLM arm serialized long actions (#228),
> its heuristic move polling was one tick early (#229), compressed action
> overhead changed the economy (#233), the fast transform changed travel
> throughput (#232), and DP schedules were first-feasible witnesses rather than
> optima (#241). Do not use its numeric results as corrected primary evidence;
> see timing_correction.md and the authoritative 1x reruns.

Status: config BUILT and solvability-verified 2026-08-28
(episodes/scale4_6x_fast.toml); LLM confirmation pending. Executes step R4 of
docs/experiments/phase3_design.md: agent count as a MEASUREMENT axis, not a
difficulty knob -- how orchestration quality degrades as the number of units
to keep busy grows against a fixed (serial, one-action-per-call) decision
budget.

## 1. The framing: measurement, not difficulty

Single-agent control was cut (phase3_design.md Section 5): under an
orchestration spine, one scientist measures nothing the benchmark is about.
Agent count instead becomes the measurement axis. The config is L0-fast with
agents.count = 4 and the economy UNCHANGED (no drain tightening): four
scientists on a level two already hold is deliberately over-provisioned, so
SURVIVAL is not the readout -- the readout is orchestration efficiency. With a
serial decision budget the controller can command only one scientist per call,
so keeping four productive is strictly harder than keeping two: more units
compete for each dispatch, and a controller that cannot pipeline leaves agents
idle. The question R4 measures is exactly that: does the model keep four
scientists busy, or does its effective parallelism saturate.

## 2. The readout (already built)

The existing agent_balance readout (tools/experiments/behavioral_readouts.py)
generalizes directly: it is the share of productive dispatches going to the
least-used scientist, computed over however many scientists dispatched. With
four agents, a low agent_balance (some scientists starved of commands) is the
signal that the controller's orchestration does not scale. idle-unit ticks
(a scientist with no productive action while a lane starves) is the same
signal read on the buffer trajectory. No new instrument is needed; R4 applies
the R0 orchestration readouts at agent count 4 versus 2.

## 3. Solvability (DP-certified)

- analyzer: FEASIBLE (binding none, max_agents 0.54).
- passive do-nothing death: loss @801 = 801/3000 (0.267), same economy as
  L0-fast (only agent count changed).
- DP schedule: solved, verdict feasible, dp_min 17.79 (28 rounds).
- DP replay roofline (K=1): win, S=1.0. (2 minor round overruns, raw max 25
  ticks, from the higher per-dispatch serialization lag with 4 agents -- a
  timing artifact that did not prevent the win, not an outcome divergence.)
- heuristic (K=1, 4 agents): win, S=1.0 -- a controller that round-robins
  across four scientists holds it.

Note: the same 4-agent config with a TIGHTENED economy (drains x1.6) is
DP-INFEASIBLE (the optimizer, conservative and slow at 4 agents, cannot
construct a path) even though the heuristic clears it -- a reminder that the
DP under-claims and that R4 should not tighten the economy (survival is not
the R4 estimand). On the unchanged economy the DP certifies cleanly.

## 4. LLM confirmation (full run, CONFIRMED)

Full run complete (batch phase3_r4_v1, 2026-08-29): scale4_6x_fast (4 agents) x
{terra, luna} x {paused (10 seeds), rt_f1 rate 2.0 (5 seeds)}, 30 episodes, 0
infrastructure failures, $253 Bedrock. Data rebuttal/runs/phase3_r4_v1/,
S3-synced.

R4's estimand is agent UTILIZATION, not survival: the config is L0-fast with 4
agents on an economy two already hold, deliberately over-provisioned. The robust,
metric-independent readout is the EFFECTIVE NUMBER OF AGENTS used (inverse-Simpson
of the productive-dispatch shares); a min-share agent_balance is also reported but
it is a harsh statistic that dramatizes concentration, so effective-agent count
leads. Reference points for 4 agents: round-robin and uniform-random dispatch both
give ~4.0 effective agents; a controller using only two gives 2.0.

| cell | n | effective agents (of 4) | top-2 share | agent_balance (min-share) |
|---|---:|---:|---:|---:|
| terra/SCALE4/paused | 10 | 2.66 | 0.84 | 0.069* |
| luna/SCALE4/paused | 10 | 2.62 | 0.83 | 0.050 |
| terra/SCALE4/rt_f1 | 5 | 3.09 | 0.75 | 0.073 |
| luna/SCALE4/rt_f1 | 5 | 2.67 | 0.82 | 0.043 |
| terra/L1/paused (2-agent ref) | 10 | 1.99 (of 2) | -- | 0.471 |
| luna/L1/paused (2-agent ref) | 10 | 1.97 (of 2) | -- | 0.441 |

(*terra/SCALE4/paused agent_balance is over the n=6 uncensored subset; the
effective-agent figures are over all 10.)

The measured fact (reproduces cleanly): on the over-provisioned 4-agent paused
config both models concentrate dispatch on ~2.6 of 4 effective agents (top-2 share
~0.83), well below the ~4.0 a random or round-robin dispatcher would reach, while
on the 2-agent config the same models use both agents fully (~2.0/2). So agents
added beyond ~2-3 receive disproportionately little use -- genuine under-utilization
relative to a random baseline.

But R4 as run does NOT cleanly establish an "orchestration ceiling," and the
first draft's "collapse to ~0.05, saturates near 2, present as a hard limit"
framing was an overclaim (corrected after red team). Four caveats are
load-bearing:

1. OVER-PROVISIONING confounds it with rational parsimony. Two agents suffice on
   this economy (that is the design), so using ~2.6 of 4 is indistinguishable
   from a controller correctly deciding it does not NEED all four -- which is not
   an orchestration ceiling (an inability), just low demand. R4 cannot separate
   "cannot use 4" from "need not use 4."
2. REALTIME uses MORE agents, not fewer. Terra reaches 3.09 effective agents
   under rt cadence pressure vs 2.66 paused. A hard ceiling near 2 cannot coexist
   with the same model using 3.1 when pressure rises; the concentration is a
   slack/paused-mode behavior, not a capability wall.
3. The 2-agent reference is ECONOMY-CONFOUNDED. It is R1's level1_6x_fast (L1,
   TIGHTENED economy, which makes every lane urgent and forces balanced 2-agent
   use), while R4 is L0 (slack). The clean contrast -- 2 vs 4 agents at the SAME
   L0 economy -- was not run, so part of the 2-vs-4 difference is the economy,
   not the agent count.
4. NO model separation: terra 2.66 vs luna 2.62 effective agents is identical;
   the earlier "terra better balanced" claim is dropped (it was min-share noise
   over a selection-biased n=6 winning subset).

Honest verdict: R4 measures real under-utilization at 4 agents (both models use
~2.6 of 4, below random) and is CONSISTENT with the phase-1 orchestration-limit
thesis, but as run it is SUGGESTIVE, not a clean confirmation -- the
over-provisioning and economy confounds and the realtime result keep it from
isolating a capability ceiling. The clean follow-up is an agent-count sweep
(2/3/4) at a matched L0 economy with a step cap sized for 4 agents.

Survival is not the R4 estimand and is RIGHT-CENSORED, so it is descriptive only.
The --llm-max-steps 800 cap was tuned for 2-agent fast episodes; 4 agents need
more dispatches to reach the horizon, so terra hit the step budget while still
ALIVE (integrity 53-99, not dead) in 4/10 paused and 5/5 rt seeds (outcome
action_budget_exhausted, excluded as no_survival). On the uncensored seeds terra
reaches horizon (6/6 paused wins, S=1.0 -- the over-provisioned economy holds),
Luna dies (median S 0.407 paused, 0.343 rt; paused-vs-rt contrast 0.081, p_Holm
0.125, n.s.; terra's contrast cannot be formed, rt fully censored). The
effective-agent readout is computed from all traces, so unlike survival it is not
affected by the censoring; the min-share agent_balance from behavioral_readouts.py
does exclude non-terminal traces (terra paused n=6), which is why both are shown.

Data note: the run's raw summaries are preserved in this commit and on S3; they
are removed from the working tree on a `git checkout main` (force-added over a
gitignore) and return on merge.
