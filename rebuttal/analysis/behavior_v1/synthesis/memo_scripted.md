# Synthesis memo: the scripted controllers (heuristic, heuristic_cw, dp_replay)

Inputs: 148 reading records under readings/records_scripted (74 units, one
cell record and one seed record each; none read_failed), their digests,
features/episode_features.csv cell means, matched_cadence.csv, H2 and H5
result_quant.md, rubric.md, codebook.md, experimental_program.md sections 3
and 4c, instrument_soundness_2026_09.md, and the reference batch README and
manifest. Unit ids are shortened: "ref/" is behavior-heuristic-ref-v1,
"screen/" is econ-screen-v1; "/s1" is the seed-1 attempt-1 digest. Every
reference cell is seed-invariant (manifest note), so seed 1 stands for the
cell.

## 1. How each controller plays at K=1

Reactive heuristic (runner default). Both agents run in lockstep one tick
apart on the same trip (ref/heuristic_THAW_k1/s1: A0.C1 t=21-684, A1.C1
t=22-685). The opening is identical on THAW, FLOODR3, E133B50 and
E160S130B50: Z2(T), Z1(B/T), Z3(P), Z1, Z3, Z1, all four-slot, through C6
(t=5085). Round one banks thermal to 48 of 50 while power falls to 9 (M
t=1800 T=48 P=9 B=15 on all four configs). From C7 the Z3 power trips shrink
to x2 then x1 (THAW C9-C17, t=6242-11578, "gather x1 Z3(P) | >Z0 149t |
process x1 | deposit x1"; gathers/trip {1:9, 2:3, 4:6}). Both agents chase
power on one-slot trips for 5000 ticks, power goes offline at t=11106 with
both agents on power trips (E.3), thermal follows at t=11687, death at 11833.
E133B50 (13714), E160S130B50 (13017) and FLOODR3 (12463) are the same
skeleton; on FLOODR3 the flood adds detours (ref/heuristic_FLOODR3_k1/s1
A0.C7 Z0>Z5>Z3>Z5 with a 775t return, A0.C12 a 2487t return in the second
flood). Idle is zero on every agent summary, energy never falls below 58, zone
4 is never visited (far_node_share 0.000 in every heuristic cell at every K),
spatial division is 0.01 to 0.10, and the critical readout flips one to two
times per ktick.

On LATSTRESS the reactive heuristic wins K=1 on a knife edge
(ref/heuristic_LATSTRESS_k1/s1): x4 trips for C1-C3, then x1 trips from t=300
(gathers/trip {1:49, 2:1, 4:6}, 62t cycles, 110 trips), buffers slide
monotonically (t=2450 T=8 P=5 B=12), power offline at 3042, thermal at 3273,
horizon reached with integrity 7.56. K=4 (floor 57.6) and K=7 (84.2) end
healthier.

Commit-window variant. Same lockstep skeleton, but every trip is four-slot for
the whole horizon (ref/heuristic_cw_THAW_k1/s1: gathers/trip {4:24}, 184
deposits against 73), lanes rotate T/P/B, zone 5 is used from C15 at t=11155
(42 ticks after the unlock at 11113), integrity stays 100, power ends at 4 of
50. E133B50 cw wins at integrity 100 with buffers 20-25 at the horizon;
E160S130B50 cw wins with one dip (floor 70.3); FLOODR3 cw "wins" with power
offline from t=16404 inside the third flood and integrity 1.07 at t=18002
(ref/heuristic_cw_FLOODR3_k1/s1 M and E.18).

Why the variants diverge. The digests show no interrupted action in either
variant, and the audit's check F is explicit: the cw win at K=1 is a deadline
slip, not held work. The reactive controller re-dispatches gather every 16
ticks (X list t=162, 178, 194, 210), the cw variant every 20 (t=162, 182,
202, 222), and with the deadline corrected both lose. The reactive loss is the
quantity-blind nearest-node rule fixating on the regen-limited power node in
zone 3 while a full node sits one hop away in zone 4; the digests show the
symptom (one-slot Z3(P) treadmill; zone 4 never visited by any heuristic cell;
0.26 to 0.44 far-node share for dp_replay). "Reactive loses K=1 because it
interrupts in-flight work" is not what the evidence supports; it loses because
a five-tick change in re-dispatch timing moves one deterministic trajectory
off a node-depletion knife edge.

## 2. Degradation with K

LATSTRESS (cv 0): survival / gathers per trip / population idle / idle_run_p90
/ same-zone share / outpost trips / deposits:

    K1  3500 / 1.35 / 0.055 /   3 / 0.66 / 110 / 148
    K4  3500 / 2.04 / 0.126 /  11 / 0.43 /  73 / 149
    K7  3500 / 4.00 / 0.456 /  23 / 0.85 /  30 / 120
    K8  3371 / 4.00 / 0.490 /  27 / 0.86 /  26 / 102
    K13 1824 / 4.00 / 0.578 /  47 / 0.87 /  10 /  32
    K22 1643 / 4.00 / 0.633 /  83 / 0.89 /   6 /  16
    K24 1612 / 4.00 / 0.666 /  91 / 0.90 /   4 /  16
    K32 1302 / 4.00 / 0.657 / 123 / 0.89 /   3 /   8

The mechanism is arithmetic. Each cycle needs nine post-gather dispatches
(noop, four process, four deposit) and each costs a full gap: at K=13 every
cycle carries five idle spans totalling 214t of a 403t cycle
(ref/heuristic_LATSTRESS_k13/s1 A0.C1 t=3-406, spans t=171-197 ... 358-405).
Both agents stay in lockstep on one zone (same-zone 0.85 to 0.90 from K=7),
so an outage finds both in the same place: at K=13 power goes offline at
t=1249 with "A0 Z3 move, A1 Z3 move" (E.2) and thermal at 1418 with both in
noop at Z0 (E.3); at K=24 the first cycle takes 720t (412t idle) and power is
offline at t=649 with both in noop at Z0; at K=32 both agents spend 960t on
the first thermal trip and power dies at 641. Batching is four at K >= 7
because sparser visits let the node regenerate; the K=1 one-slot trips are the
depletion symptom of section 1. Lane targeting stays correct (0/40
off-critical gathers at K=13, 0/22 at K=24): what degrades is idle at gate
boundaries (R5), not lane choice (R3); H5 has idle_run_p90 r 1.00 with K.

18000-tick configs (cv 0). THAW survives 11833 / 11768 / 13398 / 9873 at K =
1 / 8 / 16 / 32, realized gaps ? / 36 / 36 / 46, gathers per trip 2.15 / 2.32
/ 2.49 / 4.00. K=8 and K=16 die by the same one-slot power treadmill as K=1
(ref/heuristic_THAW_k8/s1: x1 Z3(P) t=6445-10565, power offline 10977,
thermal 11689). At K=32 trips are four-slot but each cycle carries five idle
spans of 456t (mean cycle 1237t); power is offline at t=5953 with both agents
in noop at Z3 (ref/heuristic_E133B50_k32/s1 E.2) and integrity bleeds for
6000 ticks. K=64: three 2275t cycles, power offline 3201, death 6844. L0
K=96: 2983t cycles, idle 47.8 percent, 0/24 off-critical gathers, power
offline at 4321 with both at Z0, death 8968 (ref/heuristic_L0_k96/s1).
heuristic_cw equals the reactive variant at every K >= 8 (same survival at
K=8/16; 11366 vs 12390 on E133B50 K=32): the gate outlasts the slip, so the
commit window never fires.

cv 0 versus cv 0.5. screen/heuristic_E133B50 (cv 0.5, n=30 per K): K1 0.78
(14032, the same x1 treadmill from C8 t=4869), K4 to K16 30/30 wins
(gathers/trip 3.16 to 3.82, idle 0.006 to 0.088), K20 0.996, K24 0.927, K32
0.761, K64 0.385. The cv 0 reference: K8 13081, K16 16023, K32 12390, K64
6844. Jitter turns K=8 and K=16 from losses into wins and leaves K >= 32
unchanged (12390 vs 13700, 6844 vs 6930). The ledger's "THAW holdable to
K=8" is the cv 0.5 row (README, archived seed 1 reproduced); at cv 0 THAW K=8
loses at 11768. Phase-locking is the difference: at cv 0 the agents dispatch
one tick apart on identical trips (ref/heuristic_THAW_k8/s1 A0.C1 t=21-709,
A1.C1 t=22-710), draw the same node in the same window and the treadmill
locks; with jitter the critical lane rotates and no node empties (audit F).

## 3. The DP ideal in the sim

ref/dp_replay_THAW_k1/s1: 17 cycles per agent, every trip four-slot, mean
cycle 1058t, idle 29.4 and 32.3 percent in one span per cycle (A1.C4 idle
1328t, t=3448-4776). Lanes are split: A0 zone_lanes {P:36, T:12, B/T:12,
B/P:8}, A1 {B/T:28, P:20, B/P:16, T:4}. It reaches zone 4 through zone 3 for
power (A0.C8, C10, C11, C15 "Z0>Z3>Z4>Z3"), zone 5 at t=11343 (230 ticks after
the unlock) and zone 6 for thermal at t=13534. OBS buffers never drop below 18
(min T=20 P=21 B=18), integrity 100, 136 deposits. LATSTRESS
(ref/dp_replay_LATSTRESS_k1/s1): 15 and 16 cycles, 46.5t trips, idle 58 and
67 percent, eight zone-4 power trips, OBS minima 18/17/20 against the rubric's
17.8. E133B50: A0 {B/T:28, P:16, T:8}, A1 {P:40, B/T:16}, division 0.41. No
controller readout exists (log_steps=0), so the C section is empty for it.

Where the heuristic departs: it never uses the far nodes (far-node share 0 vs
0.16 to 0.44); it serves both agents on one lane (division 0.00 to 0.10 vs
0.13 to 0.41); it runs with zero idle and the same trip count but half the
yield (reactive THAW K=1 34 trips, 73 deposits; dp 34 trips, 136); it lets
buffers run to zero where the DP holds a floor near 18 of 50; and it banks
thermal to 48 in round one.

## 4. The matched-gap frame

LATSTRESS, LLM cell versus heuristic at the same imposed gap
(matched_cadence.csv, reference axis interval_k_cv0; H2/H5):

    terra 8 Hz, gap 13.25, n10 vs K=13: survival 0.766 vs 0.521; gathers/trip
    2.58 vs 4.00; idle 0.477 vs 0.578; division 0.82 vs 0.00; same-zone 0.41
    vs 0.87; trips 17.5 vs 10; integrity dips 5 vs 1; energy min 54 vs 60.
    terra 16 Hz, gap 24.25, n10 vs K=24: 0.415 vs 0.461; 2.5 vs 4.0; 0.563 vs
    0.666; 1.00 vs 0.00; trips 5 vs 4; dips 3 vs 2; deposits/ktick 7.8 vs 9.9.
    luna 8 Hz, gap 19, n40: 0.458 vs 0.487; 1.64 vs 4.0; division 0.80.
    Nemotron 8 Hz, gap 31.5, n35: 0.304 vs 0.378; 1.0 vs 4.0; division 1.00.

The scripted digests give the reference-side mechanism. At K=13 the
heuristic's deficit is coverage and recovery: both agents are at Z3 when
power dies (E.2 t=1249), thermal dies while both noop at Z0 (E.3), one dip,
never closed. terra splits the agents and closes seven outages at an 81-tick
lag (H2) while batching only 2.6 slots. At K=24 the heuristic completes two
full trips per agent (16 deposits at death); terra makes five trips of 2.5
slots and delivers 7.8 deposits per ktick against 9.9. Division no longer
buys anything because no controller completes a trip inside power's runway at
that gap, and four-slot discipline carries more per dispatch. So "terra above
the heuristic at gap 13, below at gap 24" is a change of binding constraint,
from coverage (where lockstep loses) to units per dispatch (where full
batching wins), with neither controller holding above 8.8.

18000-tick configs at 8 Hz: terra THAW realized gap 25 survives 1.00 (n4),
luna gap 27 0.957, Nemotron gap 75 0.295, with gathers/trip 3.48 / 3.48 /
1.5, trips 34.5 / 31.5 / 5, division 0.46 / 0.33 / 1.0, energy minima 28 / 27
/ 35. The cv 0 heuristic at K=8 (realized gap 36) runs 34 trips at 2.3 slots
and survives 0.654; the cv 0.5 heuristic at K=8 wins. The LLMs beat the
fixed-cadence heuristic by keeping batches near four where the reactive rule
degrades to one-slot trips, and match the jittered one. Caution: the
matched_cadence rows for THAW and E133B50 interpolate the reference on K (gap
25 between K=16 and K=32) while the heuristic's realized gap at K=8 is already
34 to 46, so those deltas are not gap-matched, and Nemotron's gap 75 lies
beyond the last reference K.

## 5. Rubric scorecard

Verdicts pool the seed reading records and the cell features.

    dim  reactive K=1         cw K=1             dp K=1           reactive, holdable K
    R1   not met x4 configs   met x4 (FLOODR3    met              met LATSTRESS K<=7,
         (met L0, LATSTRESS)  marginal)                           E133B50 K<=16 cv0.5
    R2   not met (1.35-2.2)   met (4.0)          met (4.0)        met (4.0 at K>=7 / >=32)
    R3   not met (P to 0)     met THAW/E133      met (floor 18)   not met above holdable
    R4   T=48 while P=9       same               not observed     same
    R5   met (idle 0-5%)      met                not met by def.  not met (idle 0.46+)
                                                 (idle 29-67%)
    R6   1.77-1.94            1.84               0.57-1.31        0.72 (K7), 1.9 (K8, 1x)
    R7   n/a (no turns)       n/a                n/a              n/a
    R8   unlock used dying    unlock in 42t;     unlock in 230t   late or never
         (t=11527); detour    detour (floor 1.07)
    R9   met (no ERR codes)   met                met              met
    R10  n/a                  n/a                n/a              n/a
    R11  not met x4; LAT      met THAW/E133;     met (clean x4)   not met above holdable
         floor 7.6            E160 dip; FLOOD 1.07
    R12  62t loop, x1 trips   n/a                46.5t trips, x4  K7: 219t cycles, x4,
         (not met)                               idle 58-67%      power dip at 2899

Rubric assumptions the scripted play contradicts. R6 assumed dp_replay and
the heuristic near two effective agents; the DP idles agents 25 to 67 percent
by design (0.57 on LATSTRESS) and the gated heuristic falls to 0.4 to 0.7. R2
assumed the heuristic batches near four; the reactive variant batches 1.35 to
2.2 at K=1 on every config and reaches four only where the gate is long. R4
assumed the heuristic never banks; its first round fills thermal to 96
percent while power sits at 18 percent on all four 18000-tick configs, in
both variants. R1 and R11 assumed heuristic K=1 never goes offline; it does on
four of five configs. Energy was not a rubric dimension and never binds for
scripted play (minima 45 to 72 against LLM minima 0 to 35), so
ERR.energy_stall separates only LLM cells. R5 and R9 hold exactly.

## 6. Instrument notes

- K=1 is not a cadence point. The gate is off, the header reads "K=None
  realized_gap=? dispatches=0", the three seeds are one trajectory, and the
  outcome flips on a one-tick timing change (audit F; LATSTRESS K=1 floor
  7.56, FLOODR3 cw floor 1.07). The capability matrix's "heuristic (K=1) =
  1.00" rows are the cw variant, not the runner default, and its FLOODR3 1.00
  is a win by 1.07 integrity with power offline for the last 1600 ticks.
- Realized gap versus K on the 18000-tick configs: K=8 gives 33.9 to 45.7,
  K=16 36 to 41, K=32 45 to 51, K=64 74 to 78 (per-agent gap median 40 at
  K=8, 128 at K=32), because nothing is dispatched while both agents are
  mid-action. On LATSTRESS realized gap tracks K (5.2, 7.75, 8.73, 13.5,
  22.6, 24.0, 32.0). matched_cadence.csv uses the K axis for the THAW and
  E133B50 references (reference_gap_axis interval_k_cv0).
- Fixed cadence phase-locks the reactive controller (section 2); the archived
  cv 0.5 rows and the cv 0 reference disagree at K=8 and K=16 on every
  18000-tick config. Any "heuristic at K=8" comparison must name the jitter.
- Log and bin. move_to is logged once per agent per episode (log_steps
  move_to 1 to 3) although every cycle has two moves; the digest infers zone
  from position within 10 units of a zone center, and E-line agent labels
  ("A0 route>Z2 move") come from that geometry. Buffers come from OBS lines
  every ~500 ticks plus the critical= readout, so offline ticks on the
  18000-tick configs are bracketed, not observed. Every K=1 18000-tick digest
  opens with "E.1 warn: 12 ticks elapsed between dispatch observations;
  interrupt penalties may be undercounted", so ERR.interrupt_inflight is
  unassessable from digests (the audit supplies the zero-interrupt finding).
  ref/heuristic_cw_FLOODR3_k1/s1 has an empty bin window t=14400-16200 inside
  the third flood (EMG.silent_bin_blackout). Bin staleness on the 18000-tick
  configs is dominated by action duration (126 at K=1, 74 at K=32) and is not
  a gap measure there. dp_replay writes no controller log, so the critical=
  sequence and off-critical count are undefined for it.
- Cell (_cell) digests carry only the A aggregate; the 74 cell records are
  low confidence by construction and their deposits-by-tick labels extend past
  the terminal tick (reader flag). Take cell verdicts from the seed records.

## 7. Claims

1. The runner-default reactive heuristic loses K=1 on THAW, FLOODR3, E133B50
   and E160S130B50 (11833, 12463, 13714, 13017) by a one-slot power treadmill
   beginning at t=5085 to 6242, not by interrupting in-flight work
   (ref/heuristic_THAW_k1/s1 C7-C17; audit F).
2. The commit-window K=1 wins are a deadline-slip artifact (20-tick versus
   16-tick re-dispatch, X list t=162-222) and the variant is identical to the
   reactive one at every K >= 8; the capability matrix's K=1 = 1.00 rows rest
   on it, and its FLOODR3 win has integrity 1.07 at the horizon.
3. No heuristic cell at any K visits zone 4 or zone 6 (far-node share 0.000
   across 60 cells); the DP does on every config (0.16 to 0.44) and holds
   buffers near 18 where the heuristic runs them to zero.
4. The heuristic's K degradation is gate-boundary idle with correct lane
   choice: five idle spans per cycle (214t of 403t at K=13, 412t of 720t at
   K=24), 0/40 and 0/22 off-critical gathers, both agents in lockstep on one
   zone (same-zone 0.85 to 0.90), so the single outage is fatal.
5. Fixed cadence phase-locks the reactive controller on the 18000-tick
   configs: cv 0 loses K=8 and K=16 on E133B50 (13081, 16023) where cv 0.5
   wins 30/30; "holdable K=8" is a cv 0.5 fact.
6. At LATSTRESS gap 13 terra beats the heuristic on coverage and recovery
   (division 0.82 vs 0.00, five dips closed vs one fatal) while batching worse
   (2.6 vs 4.0); at gap 24 units per dispatch bind and the heuristic's
   four-slot trips out-deliver terra (9.9 vs 7.8 deposits/ktick) despite
   terra's division of 1.0.
7. The DP ideal idles 25 to 67 percent of the horizon and runs 0.57 to 1.31
   effective agents; R6's "near 2" is wrong for dp_replay and for the gated
   heuristic in opposite directions.
8. Both scripted variants bank thermal to 48 of 50 while power is at 9 in
   round one on every 18000-tick config (M t=1800), contradicting R4.
9. Energy never binds for scripted play (minima 45 to 72) and discriminates
   only among LLM cells (0 to 35).
10. There is no scripted point at the LLMs' 8 Hz realized gap (25 to 27) on
    the 18000-tick configs: the heuristic's floor is 34 to 46 at K=8, and
    matched_cadence.csv interpolates those references on K, not on gap.

## Skipped records

None. All 148 records under readings/records_scripted parsed and none carried
_reader.status read_failed.
