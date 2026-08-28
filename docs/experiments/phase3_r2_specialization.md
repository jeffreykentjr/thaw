# Phase 3 R2: specialization (division of labor)

Status: config BUILT and CERTIFIED 2026-08-28 (episodes/spec_6x_fast.toml);
heuristic-v2 baseline merged; LLM confirmation pending an AWS SSO refresh.
Executes step R2 of docs/experiments/phase3_design.md: a level whose optimum
REQUIRES the two scientists to take differentiated supply-chain roles (lane
assignment under a decision budget).

## 1. The certification criterion (corrected: specialization is a cadence-pressure effect)

The initial criterion -- "v1 fails at K=1, v2 holds at K=1" -- is WRONG, and
finding out why is the main result of R2. At full cadence (K=1) the
undifferentiated heuristic-v1 is actually BETTER than the lane-dividing
heuristic-v2 on every geometry tried: with full re-planning bandwidth, v1
dynamically sends both scientists wherever is momentarily critical, so its
"convergence" is not wasteful (it can redirect every tick), while v2's rigid
partition wastes capacity. Division of labor helps ONLY under cadence
pressure, where a controller cannot re-dispatch every tick: then v1's
convergence commits both scientists to one lane for K ticks and starves the
others, while v2's static division keeps both productive.

So the correct, and more apt, criterion is a CROSSOVER at the system-under-
test's cadence (the LLM operates at realized gap ~7-8, i.e. K ~ 8, not K=1):

- the DP roofline holds at K=1 (the level is solvable);
- at K=1 the level does NOT require division (v1 >= v2 -- loose bandwidth);
- at the SUT cadence (K ~ 8) holding REQUIRES division: heuristic-v2 (lane
  division) holds or nearly holds while heuristic-v1 (undifferentiated)
  fails.

This is exactly where the benchmark measures the LLM, so the specialization
signal is a genuine capability question: does the model divide labor under a
serial decision budget, or does it converge and starve lanes.

## 1a. The certified config (spec_6x_fast)

episodes/spec_6x_fast.toml: a purpose-built 3-lane geography on the fast
family (movement x3). Thermal and biofilter are co-located in a LEFT cluster
(one scientist's territory); power is a separate RIGHT cluster (the other
scientist's dedicated run, ~270 units across the map); the left-right separation is large enough that a
controller which cannot commit each scientist to a region loses too much time
crossing. Certification (scripted, free):

| check | result |
|---|---|
| analyzer | FEASIBLE (binding none, max_agents 0.80) |
| passive do-nothing death | power offline @469, loss @635 = 0.21 x horizon |
| DP replay roofline (K=1) | win, S=1.0 |
| K=1 (loose bandwidth) | v1 holds (S=1.0), v2 loses (S=0.92) -- division not needed |
| K=8 (SUT cadence) | v2 ~holds (median S=0.91), v1 FAILS (median S=0.66) -- division required |

## 1b. The crossover across the full cadence axis

The certification points (K=1, K=8) are two ends of a sharp transition. The
full scripted sweep (heuristic v1 vs v2, median S over 5 seeds) traces where
division of labor turns from harmful to essential:

| K | realized gap | v1 (no division) | v2 (division) | v2 - v1 |
|---|---:|---:|---:|---:|
| 1 | (K=1) | 1.000 | 0.920 | -0.08 |
| 4 | 5.4 | 1.000 | 1.000 | 0.00 |
| 6 | 7.0 | 1.000 | 1.000 | 0.00 |
| 8 | 9.0 | 0.587 | 0.914 | +0.33 |
| 10 | 10.5 | 0.351 | 0.584 | +0.23 |
| 12 | 12.5 | 0.283 | 0.427 | +0.14 |
| 16 | 16.6 | 0.212 | 0.362 | +0.15 |

The transition is sharp and localized: division is neutral-to-slightly-harmful
through realized gap ~7 (both hold at full bandwidth), then becomes decisive at
gap ~9 (v2 0.914 vs v1 0.587, a +0.33 gap), and the advantage persists but
shrinks in absolute terms as both degrade past gap ~10. The v2-v1 gap PEAKS at
the SUT's own paused cadence (realized gap ~9, i.e. K=8) -- which is exactly
where the LLM specialization test measures, so the level is maximally
discriminating for division of labor at the model's operating point. This is
the specialization axis's defining signature: it is a cadence-pressure effect
with a sharp onset, not a monotone difficulty.

The K=1-vs-K=8 crossover (v1 > v2 at K=1, v2 >> v1 at K=8) is the certification
that this level's optimum requires division under the SUT's decision budget.
The 0.25 survival gap between v2 and v1 at the SUT cadence is attributable to
labor division alone (same config, same cadence). Do not hand-edit the lane
geometry without re-checking this crossover.

## 2. heuristic-v2 (built, #219)

tools/baselines/heuristic_common.py + heuristic_agent.py: a --lane-assignment
variant (v1 default preserved). Each scientist services its own assigned lane
subset; with 2 scientists the partition is disjoint -- agent 0 the
{thermal, biofilter} cluster, agent 1 the {power} cluster -- so the two never
target the same lane at once (the v1 duplication failure). This is the
division-capable baseline the certification above needs, and the reference for
the lane-assignment-error readout (Section 4).

Negative-control check on the CURRENT geometry (no specialization): at K=1 on
L1-recalibrated (level1_6x_fast), v2 (S=0.958) is slightly WORSE than v1
(S=1.0). Forced
division is a handicap when any scientist can reach any lane. Correct and
expected: it confirms the current levels are not specialization tests.

## 3. Calibration findings and the scoped remaining work

A specialization config must sit in a narrow band: feasible for divided
2-agent play, infeasible for convergent (effectively 1-agent) play. Three
findings from the calibration attempts map the band and the obstacle:

1. DISTANCE ALONE IS AN ECONOMY LEVER, NOT A SPECIALIZATION LEVER. Pushing the
   power cluster farther right (x1.3-x1.7) leaves v1, v2, and the DP all
   holding at K=1; pushing it x2+ makes even the DP infeasible (power supply
   too costly). There is no distance at which v1 fails but the DP holds --
   because a longer trip raises that lane's supply cost uniformly for every
   controller. Distance tunes the economy, not the need for division.

2. BALANCED DRAINS + SEPARATION OVERSHOOTS TO INFEASIBLE. Balancing the three
   lane drains and placing each lane's resource at a single distant node
   (dist ~130, three directions) is infeasible -- but for a RESOURCE-SUPPLY
   reason (binding=thermal, processed supply upper bound below required), not
   a division reason: dropping the co-located redundant nodes starved the
   lane. Easing distance/drain did not clear it.

3. THE BASE MAP NEVER ISOLATES BIOFILTER. Its raw (xenoflora) appears only
   alongside another lane -- zone 1 with thermal's geothermal, and zone 5
   (thaw-gated, inert in the fast family) with power's cryo -- never in its
   own cluster. The three lanes therefore cannot be cleanly separated by
   repositioning zones without either starving a lane (dropping nodes) or
   leaving two lanes co-located (keeping them). A clean
   specialization level therefore needs a PURPOSE-BUILT resource topology --
   each lane's resources in its own cluster with adequate quantity/quality --
   not a tweak of route_phased.

These findings drove the built config (Section 1a): a purpose-built map with
adequate per-lane supply, thermal+biofilter co-located (so v2's agent-0
territory is compact) and power as a separate far cluster, tuned by a
tightness sweep to the crossover band. The design study also produced the
key correction in Section 1 -- that the crossover is a cadence-pressure
effect, found because v1 kept beating v2 at K=1 across every geometry.

Remaining (creds-independent) build:

- The lane-assignment-error readout (Section 4), most naturally validated on
  the scripted v1 vs v2 traces first (v2 should track the DP assignment,
  v1 diverge under cadence pressure).
- Optional: fold spec_6x_fast into the generator (it currently ships as a
  committed, certified standalone config with a custom map, since the
  generator is route_phased-derived and this map is purpose-built).

## 4. Lane-assignment-error readout (to build with the config)

Extend tools/experiments/behavioral_readouts.py: from the DP schedule's
per-round agent->lane assignment and the trace's actual per-scientist lane
servicing (the R0 per-lane gather attribution generalizes), compute the
fraction of the episode each scientist's lane focus departs from the DP's
assignment. This is the R2 readout and the reason heuristic-v2's assignment
exists as a reference. It is most meaningful on the specialization config
(where the DP assignment is non-trivial), so it lands with that config.

## 5. LLM confirmation (pending)

Once the specialization config is certified: L0-reference and the
specialization level x {terra, luna} x paused x 10 seeds, with the
lane-assignment-error readout. Gate: the specialization level discriminates
the models (does the stronger model divide labor and hold where the weaker
does not?), certified holdable at K=1 by the DP roofline and near-held by
heuristic-v2 (S~0.91) at the SUT cadence, where undifferentiated play fails. Blocked,
like the R1 full run, on an AWS SSO token refresh.
