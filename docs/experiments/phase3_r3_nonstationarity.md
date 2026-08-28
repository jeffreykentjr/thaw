# Phase 3 R3: non-stationarity (mid-episode world change)

Status: config BUILT and CERTIFIED 2026-08-28 (episodes/nonstat_6x_fast.toml);
reassignment-lag readout and LLM confirmation pending. Executes step R3 of
docs/experiments/phase3_design.md: a level whose resource map changes
mid-episode, so holding requires replanning -- and, for the LLM, noticing that
the world changed through observation alone.

## 1. The mechanism (depletion, the clean non-stationarity)

The NEAR power node (zone 3, dist 95, the controller's preferred cryo source
because it is closest) has regen_rate 0 and finite quantity 100, so it runs
dry around mid-episode after being relied on. Power then must come from the
FAR node (zone 4, dist 182), a longer trip. This is the phase3_design.md
Section 4 preference for depletion over thaw-gating: it is fully decoupled
(no thaw, no economy coupling) and deterministic, so the DP certifies the
holdable path across it, while the controller learns of the change only
through observation (the node's visible quantity drops to 0). That asymmetry
-- deterministic in the sim, discovered by observation -- is what makes it a
genuine ADAPTATION test rather than a planning problem (phase3_design.md
Section 2, the non-stationarity information asymmetry).

## 2. Certification (scripted, free)

| check | result |
|---|---|
| analyzer | FEASIBLE (binding none, max_agents 0.54) |
| passive do-nothing death | power offline @635, loss @801 = 0.267 x horizon |
| DP replay roofline (K=1) | win, S=1.0 (the DP plans the near->far switch) |
| heuristic (K=1) | win, S=1.0 (it reassigns: nearest-first + availability filter) |

The DP holds because it plans the switch; the reactive heuristic holds because
it redirects to the far node once the near one is unavailable. So the level is
solvable and adaptation-capable controllers hold it.

## 3. Why R3's differentiating signal is LLM-centric (honest scope)

R2 had a clean scripted crossover (undifferentiated v1 fails, dividing v2
holds under cadence pressure) because "divide labor" is a strategy a baseline
can either have or lack. R3 does not have an equally clean scripted contrast:
the heuristic ADAPTS by construction (it never targets an unavailable node),
so there is no natural "non-adapting" scripted baseline that fails the
depletion while an adapting one holds. The scripted certification is therefore
"DP holds, adaptive heuristic holds, level discriminating" -- necessary
(solvable, non-trivial) but not a crossover.

The differentiating capability question is the LLM's: when the near node runs
dry, does the model NOTICE (the observation shows it empty) and reassign to
the far node, or does it keep dispatching gathers at the dead node and starve
power. That is measured by the reassignment-lag readout below and confirmed
with the LLM run.

## 4. The reassignment-lag readout (to build)

Extend tools/experiments/behavioral_readouts.py: the depletion tick is
computable (finite quantity / gather draw) or detectable from the observed
node quantity hitting 0; reassignment lag = ticks between the near node
becoming unavailable and the controller's first successful gather at the far
node (or its last dispatched gather targeting the dead near node). The DP's
switch tick is the zero reference. On the LLM traces this reads directly off
the per-step gather targets (node ids); on the heuristic it validates near
zero lag. This is the R3 instrument; it lands with the LLM confirmation.

## 5. LLM confirmation (pending)

nonstat_6x_fast x {terra, luna} x paused x 10 seeds, with the reassignment-lag
readout. Gate: does the stronger model adapt to the mid-episode change (low
lag, holds) where the weaker one does not (high lag, starves power). Blocked,
like the R1 full run and the R2 specialization run, on an AWS SSO token
refresh.
