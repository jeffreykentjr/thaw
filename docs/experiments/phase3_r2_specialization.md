# Phase 3 R2: specialization (division of labor)

Status: foundation built 2026-08-28 (heuristic-v2 landed); specialization
CONFIG calibration in progress -- see Section 3, which scopes the remaining
work precisely. Executes step R2 of docs/experiments/phase3_design.md: a level
whose optimum REQUIRES the two scientists to take differentiated supply-chain
roles (lane assignment under a decision budget), with lane-assignment error
against the DP as the readout.

## 1. The certification criterion

A specialization level is one where division of labor is REQUIRED, not merely
permitted. The operational test, at full cadence (K=1):

- the DP roofline holds (optimal, specialized allocation is feasible);
- heuristic-v2 (lane-dividing) holds;
- heuristic-v1 (undifferentiated: both scientists chase the single global
  critical lane and converge on the same node) FAILS.

If v1 also holds, the geometry does not require division and the level is not
a specialization test. This is the negative control every candidate must fail.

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

Scoped remaining work for the specialization config:

- Author a purpose-built base map: three lane-clusters in three directions,
  each with enough resource quantity/quality that 2-agent divided play is
  DP-feasible, separated enough that a single scientist's serial round-trips
  cannot keep all three lanes supplied.
- Tune to the band: DP holds, v2 holds, v1 FAILS at K=1 (the Section 1
  criterion); passive death in the discriminating range; then measure the
  holdable-cadence boundary and confirm the SUT's gap lands inside it (the
  R1 construction rule), calibrating movement as the separate cadence dial
  (NOT the cluster distances, per the movement-specialization coupling
  caution in phase3_design.md Section 2).
- Certify and commit as a generated config (extend the generator).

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
does not?), certified holdable by heuristic-v2 at the SUT cadence. Blocked,
like the R1 full run, on an AWS SSO token refresh.
