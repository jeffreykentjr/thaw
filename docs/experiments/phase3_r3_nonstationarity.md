# Phase 3 R3: non-stationarity (mid-episode world change)

> Historical-evidence notice (2026-08-29): this document describes the legacy
> compressed/fast campaign. Its paused LLM arm serialized long actions (#228),
> its heuristic move polling was one tick early (#229), compressed action
> overhead changed the economy (#233), the fast transform changed travel
> throughput (#232), and DP schedules were first-feasible witnesses rather than
> optima (#241). Do not use its numeric results as corrected primary evidence;
> see timing_correction.md and the authoritative 1x reruns.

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

## 5. LLM confirmation (full run, CONFIRMED)

Full run complete (batch phase3_r3_v1, 2026-08-29): nonstat_6x_fast x {terra,
luna} x {paused (10 seeds), rt_f1 rate 2.0 (5 seeds)}, 30 episodes, 0
infrastructure failures, $221 Bedrock. Data rebuttal/runs/phase3_r3_v1/
(summaries + traces + analysis/report.md + behavioral_readouts.md), S3-synced.

Survival (median S, realized-cadence labeled):

| cell (realized gap) | n | median S | 95% CI |
|---|---:|---:|---|
| terra/NONSTAT/paused (7.7) | 10 | 0.961 | [0.927, 0.986] |
| terra/NONSTAT/rt_f1 (7.9) | 5 | 0.860 | [0.843, 0.893] |
| luna/NONSTAT/paused (7.8) | 10 | 0.572 | [0.508, 0.699] |
| luna/NONSTAT/rt_f1 (9.1) | 5 | 0.547 | [0.496, 0.648] |

The R3 gate is MET and this is the cleanest axis so far: at the SUT's paused
cadence Terra nearly holds the non-stationary level (median S 0.961, surviving to
tick 2882 through the mid-episode near-node depletion) while Luna collapses to
0.572 (dies at 1716). The separation is large and its interval is well clear.

Reassignment evidence (inferred, not read directly off the trace). The trace
records a gather's resource_type, not the resolved physical node, so "near vs far"
is not directly observable for most gathers; the argument is an inference from
depletion arithmetic plus the map. The near node (zone 3) has regen 0 and 100
units, and GATHER_AMOUNT is 5.0 (thaw-sim/src/systems/simulation.rs:1203), so it
takes exactly 20 successful CryoCrystal gathers to exhaust it. The tick of a
seed's 20th cryo gather is a lower bound on when the near node runs dry; after
that, since the only other live cryo node is the far node (zone 4 -- zone 5's
cryo is thaw-inert in the fast family, gated at requires_thaw_level 0.5 with
thaw_rate 0, so it never supplies), any further successful cryo gather must come
from the far node. Measured per seed:

| cell | seeds that fully deplete the near node | median depletion tick | post-depletion (far-node) cryo rate/ktick | terminal tick |
|---|---:|---:|---:|---:|
| terra/NONSTAT/paused | 10/10 | 1848 | 10.10 | 2882 |
| luna/NONSTAT/paused | 0/10 | (never) | n/a | 1716 |

This is the honest, and sharper, R3 finding. Terra exhausts the near node in
every seed (median tick 1848) and then SUSTAINS cryo gathers at 10.10 per ktick
from the far node all the way to terminal 2882 -- it reassigns to the far node
and keeps the power lane fed, which is the adaptation the axis tests, and is why
it nearly holds (0.961).

Luna, by contrast, never even depletes the near node (0/10 seeds reach the 20th
gather) and dies at tick 1716. Its failure is upstream of the reassignment test:
it under-gathers power so severely at the CLOSE node (early cryo rate ~half
Terra's; decision_eff 0.627 vs 0.681; aggregate power_gather_rate 6.83 vs 12.84)
that it starves before the far-node switch is ever forced. So R3 cleanly
demonstrates the reassignment adaptation in the STRONG model, but for the WEAK
model the non-stationarity is not the operative cause of death -- chronic power
under-supply is, and the depletion challenge never bites. This is a real scope
limit of what R3 measures on a model this weak, not a reassignment-deficit
finding. A direct reassignment-LAG readout (which needs the trace to record the
resolved node id per gather -- it currently does not) would let R3 measure
adaptation latency on models that survive long enough to face the switch.

Latency: the paused-vs-rt SURVIVAL contrasts (Holm) are terra_NONSTAT 0.088
(p_raw 0.062, p_Holm 0.125, borderline) and luna_NONSTAT 0.005 (n.s.). Terra's
survival dips modestly under rt (0.961 -> 0.860) -- adapting to the change costs
some slack that latency eats into -- while Luna is already failing at both
cadences. Directionally consistent with the cadence-pressure framing, borderline
at n=5.
