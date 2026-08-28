# Phase 3 R4: scale as a measurement axis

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

## 4. LLM confirmation (pending)

scale4_6x_fast (4 agents) versus the 2-agent L0-fast reference x {terra, luna}
x paused x 10 seeds, reading agent_balance and idle-unit ticks. Gate: does the
stronger model keep four scientists busy (high balance) where the weaker one
lets its effective parallelism collapse to two-agent throughput. Blocked, with
the R1/R2/R3 confirmations, on an AWS SSO token refresh.
