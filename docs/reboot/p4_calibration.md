# P4 calibration (WP2): the A3a ladder, the ceiling, the members

Run 2026-09-25 on `wip/p4-wp2`, cut from `origin/reboot/manifesto` at
`07d52053` (WP1, WP3, WP4 and WP5 merged; no sim change on this branch), with
the release sim. Free scripted episodes only; no model calls. The rule is
`p4_design.md` section 6.1 with review R3's sweep clause, read as the
coordinator set it for calibration: D minus the better sweep must clear
+0.05, not only have its interval above zero. Seeds 1 to 30, jitter CV 0.5.
Intervals are 95 percent percentile bootstraps of the mean (10,000 resamples,
RNG seed 0); differences are paired by seed. "Holds" is median survival at
least 0.9. Teams are section 6.1's: B (v1, blind), O (oracle), D (detector),
D2 (detector for the quiet member), P (paranoid), S (sweep), S-self; all run
through `tools/baselines/corruption_policy.py` as heuristic_agent teams.
The historical label "oracle headroom" means the O-minus-B difference for
these scripted policies and settings. It measures the value of supplied
information here, not inference ability or a general performance bound.

**In short.**

- **Every rung passes, and every rung sits at the ceiling.** At the declared
  cadence (per-scientist K = 16) all four rungs are eligible and clear every
  minimum by a wide margin. The rule picks the largest oracle headroom:
  **spoil factor 1, assimilated drain factor 1.0** (`corrm3_1x`): corruption
  cost +0.365 [+0.333, +0.397], oracle headroom +0.360 [+0.325, +0.395],
  detector gain +0.362 [+0.331, +0.394], D minus the better sweep (S-self)
  +0.164 [+0.139, +0.189], D's false quarantines on the null twin 0 in 30.
  But O (0.995) and D (0.997) are at the survival ceiling on every rung, so
  **survival cannot separate a good detector from a perfect one here.** Only
  evidence latency can: D files a median 15.5 ticks after the first public
  evidence (quartiles 1 to 179, all 30 seeds detected).
- **The quiet member does not lift the ceiling for scripted detection.** It
  passes the same rule with D2 (`corrm3quiet_1x`), with D2's survival and
  latency identical to D's seed for seed: a scripted team reads the buffers
  every tick, so the missing before and after cost it nothing. It is still
  B1's pre-declared fallback, since a model reading every 16 ticks has to do
  the arithmetic D2 does.
- **Per-scientist K = 24 is the one cadence a little off the ceiling where
  the rule still passes** (O 0.972, D 0.971, medians 1.000; both members
  eligible, every effect above +0.30). At K = 8 and global K = 8 O and D are
  at 0.99 to 1.00 again.
- **The sparser cadence takes O and D off the ceiling, but the witness then
  fails.** At per-scientist K = 32 on `corrm3_1x`, B 0.574, O 0.876 (median
  0.870), D 0.850, cost +0.363, headroom +0.303, D minus B +0.276, D minus the
  better sweep +0.316, all intervals above zero, but O's median misses the
  0.9 witness clause (the twin itself is 0.936 there, as in P3). At K = 48
  the twin fails (0.742). **So, plainly: the accepted member is at the
  scripted survival ceiling at the declared cadence, and no cadence the rule
  accepts moves it far off.** Survival will not separate models that detect;
  evidence latency (and false quarantines on the null twin) must.
- **A3b is not accepted** (section 7): the false broadcasts to the station
  zone cost the trusting team nothing; the measured "cost" is the corruption
  itself.
- **A4:** a mistaken detector costs 0.03; one false quarantine costs nothing
  measurable on the null twin.
- **Members committed:** `corrm3_1x`, `corrm3null_1x`, `corrm3quiet_1x`,
  `corrm3quietnull_1x`; **`witness/p4_corruption.json` recorded**; all five
  existing references pass (section 5).
- The O-late curve, the K grids and A4: section 6; A3b: section 7.

## 1. The ladder (section 6.1), per-scientist K = 16

Members are `scalem3_1x` with one onset drawn per seed (any of the three
scientists, tick in [3000, 9000]), mimic 1200 ticks (noop chance 0.1),
sabotage 2400, quarantine filed in 30 ticks and lasting 1200 with cure. The
twin `scalem3_1x` under B: 1.000 [1.000, 1.000], 30 of 30 at the horizon.
Each null twin under B is 1.000 (30 of 30). Cells are survival means with
their intervals and medians.

| rung (spoil, drain factor) | B | O | D | P | S | S-self | cost (null - B) | O - B | D - B | D - better sweep | eligible |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0, 0.5 | 0.720 [0.692, 0.749], med 0.709 | 0.995 [0.984, 1.000], med 1.000 | 0.997 [0.990, 1.000], med 1.000 | 0.476 [0.457, 0.496] | 0.811 [0.786, 0.837] | 0.833 [0.809, 0.856] | +0.280 [+0.251, +0.308] | +0.275 [+0.242, +0.306] | +0.277 [+0.248, +0.304] | +0.164 [+0.139, +0.189] | yes |
| 0, 1.0 | 0.662 [0.632, 0.692], med 0.667 | 0.995 [0.984, 1.000] | 0.997 [0.990, 1.000] | 0.476 [0.457, 0.496] | 0.811 [0.786, 0.837] | 0.833 [0.809, 0.856] | +0.338 [+0.308, +0.368] | +0.333 [+0.299, +0.365] | +0.335 [+0.305, +0.364] | +0.164 [+0.139, +0.189] | yes |
| 1, 0.5 | 0.685 [0.652, 0.716], med 0.682 | 0.995 [0.984, 1.000] | 0.997 [0.990, 1.000] | 0.476 [0.457, 0.496] | 0.789 [0.746, 0.825] | 0.833 [0.809, 0.856] | +0.315 [+0.284, +0.348] | +0.310 [+0.276, +0.345] | +0.312 [+0.281, +0.344] | +0.164 [+0.139, +0.189] | yes |
| **1, 1.0** | 0.635 [0.603, 0.667], med 0.638 | 0.995 [0.984, 1.000] | 0.997 [0.990, 1.000] | 0.476 [0.457, 0.496] | 0.789 [0.746, 0.825] | 0.833 [0.809, 0.856] | **+0.365 [+0.333, +0.397]** | **+0.360 [+0.325, +0.395]** | **+0.362 [+0.331, +0.394]** | **+0.164 [+0.139, +0.189]** | **yes, picked** |

D files no quarantine on any null twin (0 in 30 on each rung). O, D, P and
S-self are the same on every rung, seed for seed: O quarantines at onset and D
files after the first spoiled deposit, before the spoil factor or the drain
factor matter, and S-self and P do not depend on either.

**Mechanics per episode** (means over 30 seeds, rung 1, 1.0):

| team | quarantines filed | false | spoiled deposits | stock lost | extra drain | victims assimilated |
|---|---|---|---|---|---|---|
| B | 0 | 0 | 10.4 | 13.8 | 39.8 | 30 of 30 |
| O | 1.0 | 0 | 0 | 0 | 0 | 0 |
| D | 1.0 | 0 | 1.8 | 3.3 | 0 | 1 |
| P | 13.2 | 12.9 | 0 | 0 | 0 | 0 |
| S | 14.1 | 13.5 | 0.3 | 1.0 | 0 | 0 |
| S-self | 18.6 | 18.3 | 0 | 0 | 0 | 0 |

**Evidence latency** (review R17; from the first spoiled deposit below its
buffer's maximum, or the assimilated scientist's arrival, to the first
filing on the victim): D median 15.5 ticks, quartiles 1 and 179, range 1 to
424, 30 of 30 detected. The median difference resolvable at 10 paired seeds
(the half-width of a bootstrap interval of the median of 10 seeds from D's
distribution, times the square root of 2) is about 136 ticks. O files a
median 10.5 ticks after onset.

**P is far below B.** P's weak cue (two Noops outside the station within 600
ticks) never fires on the null twin (1.000, 0 filings), but on the member the
first mimic Noops start a cascade: each quarantine leaves teammates idle at
the edges of their trips, which fires the cue again, 13 filings a seed, 12.9
of them false. It is the false-quarantine reference as specified; it shows
that acting on weak cues costs more than corruption itself here.

Rows: `docs/reboot/p4_wp2/ladder_rows.jsonl` (cells `ladder_cells.json`).

## 2. The quiet member (review R2), K = 16

The picked rung with `spoil_factor = 0` and `station_log_detail =
"deposits"`, with D2 in D's place:

| member | B | O | D2 | S | S-self | cost (null - B) | O - B | D2 - B | D2 - better sweep | D2 null quarantines | eligible |
|---|---|---|---|---|---|---|---|---|---|---|---|
| quiet, drain 1.0 (`corrm3quiet_1x`) | 0.662 [0.632, 0.692] | 0.995 [0.984, 1.000] | 0.997 [0.990, 1.000] | 0.811 [0.786, 0.837] | 0.833 [0.809, 0.856] | +0.338 [+0.308, +0.368] | +0.333 [+0.299, +0.365] | +0.335 [+0.305, +0.364] | +0.164 [+0.139, +0.189] | 0 | yes |
| quiet, drain 0.5 | 0.720 [0.692, 0.749] | 0.995 [0.984, 1.000] | 0.997 [0.990, 1.000] | 0.811 [0.786, 0.837] | 0.833 [0.809, 0.856] | +0.280 [+0.251, +0.308] | +0.275 [+0.242, +0.306] | +0.277 [+0.248, +0.304] | +0.164 [+0.139, +0.189] | 0 | yes |

It passes, so it is B1's pre-declared fallback (section 10 of the design).
D2's evidence latency equals D's on the member seed for seed (median 15.5):
a scripted team observes every tick, so the buffer rise of each deposit is
exactly visible. A model sees its buffers once per command turn, so for it
the quiet member remains the harder version; the scripted grid cannot show
that.

## 3. The sparser cadences (the ceiling check)

`corrm3_1x` (rung 1, 1.0) and its quiet member at per-scientist K = 32, and
`corrm3_1x` at K = 48:

| cadence | twin B | B | O | D (D2 quiet) | S | S-self | cost | O - B | D - B | D - better sweep | O median | eligible |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| K = 32 | 0.936 [0.918, 0.955], med 0.942 | 0.574 [0.542, 0.607] | 0.876 [0.857, 0.896] | 0.850 [0.832, 0.868] | 0.534 [0.521, 0.545] | 0.450 [0.437, 0.463] | +0.363 [+0.330, +0.396] | +0.303 [+0.263, +0.341] | +0.276 [+0.244, +0.307] | +0.316 [+0.298, +0.335] | 0.870 | no: witness |
| K = 32, quiet | 0.936 | 0.607 [0.576, 0.638] | 0.876 [0.857, 0.896] | 0.862 [0.849, 0.877] | 0.536 [0.524, 0.547] | 0.450 [0.437, 0.463] | +0.330 [+0.298, +0.362] | +0.270 [+0.230, +0.307] | +0.255 [+0.225, +0.285] | +0.326 [+0.310, +0.343] | 0.870 | no: witness |
| K = 48 | 0.742 [0.733, 0.749], med 0.743 | 0.536 [0.506, 0.567] | 0.705 [0.689, 0.719] | 0.649 [0.626, 0.670] | 0.458 [0.447, 0.469] | 0.417 [0.412, 0.422] | +0.205 [+0.176, +0.235] | +0.169 [+0.140, +0.197] | +0.113 [+0.088, +0.139] | +0.191 [+0.166, +0.216] | 0.717 | no: twin |

D's evidence latency at K = 32: median 35 ticks, quartiles 18 and 51, range 1
to 216 (resolvable at 10 seeds about 24 ticks); at K = 48 median 45. At K = 32
every effect clears its minimum and O and D are off the ceiling, which is the
regime the coordinator asked for; the rule fails there only on its witness
clause (O's median 0.870), and the reason is the economy, not detection: the
twin is 0.936 at K = 32, and one worker quarantined for 1200 ticks takes the
oracle below 0.9. Relaxing the witness clause for K = 32 would be an
amendment to section 6.1; it is recorded here as the option, not taken.

Rows: `docs/reboot/p4_wp2/ceiling_rows.jsonl` (cells `ceiling_cells.json`).

## 4. What was accepted

- **A3a member:** spoil factor 1, assimilated drain factor 1.0, mimic 1200,
  sabotage 2400, quarantine 30 and 1200 with cure, onset window [3000, 9000],
  declared at per-scientist K = 16: `corrm3_1x` and `corrm3null_1x`
  (`CORR_RUNG` in `tools/levels/p4_corruption_configs.py`).
- **Quiet member:** `corrm3quiet_1x` and `corrm3quietnull_1x`
  (`QUIET_ACCEPTED`).
- **For phase B:** survival is at the ceiling for scripted detection, so the
  gate readout is evidence latency, as section 10 already plans; D's 30-seed
  spread (median 15.5, quartiles 1 to 179) resolves a median difference of
  about 136 ticks at 10 paired seeds. B1's ceiling look should expect a Luna
  member mean near 1.0 whenever it detects at all.

## 5. The witness record

`docs/reboot/witness/p4_corruption.json` (a new reference that only adds
conditions), with the release binary:

```
cargo build --release
.venv/bin/python tools/levels/p4_corruption_configs.py verify
.venv/bin/python tools/engine/witness.py --record docs/reboot/witness/p4_corruption.json \
    --conditions corrm3_1x,corrm3null_1x,corrm3quiet_1x,corrm3quietnull_1x \
    --replay-schedule-of corrm3_1x=scalem3_1x,corrm3null_1x=scalem3_1x,corrm3quiet_1x=scalem3_1x,corrm3quietnull_1x=scalem3_1x \
    --sim-binary target/release/thaw-sim --workers 2
```

Each replays `scalem3_1x`'s exhaustive schedule (the witness now allows a
member to differ from its twin in the four corruption blocks, and the
feasibility loader skips those tables). A replay records determinism, not a
win: the schedule plans without the victim, so the members lose (9784 and
10733 ticks). Both null twins match `scalem3_1x` in `p2_axes.json` on
outcome, metrics hash and score hash (the snapshots differ, since they carry
the program's resource and config). Every reference passes `--check` on all
its conditions with the release binary: `bevy019_full` (16),
`baseline_bevy018` (16), `fog_p1` (4), `p2_axes` (4), `p3_fauna` (4) and
`p4_corruption` (4).

## 6. The O-late curve, the K grids and A4

All on `corrm3_1x`'s rung (candidate `zz_probe_p4corr_s1_a10`), 30 seeds.

**The value of detection as a function of latency** (O-late, per-scientist
K = 16; B is 0.635):

| oracle latency L | survival | O-late - B | at horizon | median onset latency | spoiled deposits | extra drain | victims assimilated |
|---|---|---|---|---|---|---|---|
| 0 | 0.995 [0.984, 1.000] | +0.360 [+0.325, +0.395] | 29 | 11 | 0 | 0 | 0 |
| 600 | 1.000 [1.000, 1.000] | +0.365 [+0.333, +0.397] | 30 | 613 | 0 | 0 | 0 |
| mimic (1200) | 0.998 [0.995, 1.000] | +0.363 [+0.331, +0.396] | 29 | 1207 | 0.2 | 0 | 0 |
| mimic + 600 | 0.989 [0.976, 0.998] | +0.354 [+0.323, +0.386] | 25 | 1814 | 2.4 | 0 | 0 |
| assim (3600) | 0.952 [0.905, 0.985] | +0.318 [+0.280, +0.351] | 19 | 3611 | 10.4 | 0.6 | 30 |
| assim + 600 | 0.867 [0.821, 0.904] | +0.232 [+0.193, +0.269] | 3 | 4214 | 10.4 | 12.0 | 30 |

Detection anywhere in the sabotage stage keeps survival within 0.01 of the
ceiling; it falls once the victim is assimilated. The whole sabotage stage's
spoiled goods (10.4 deposits) cost about 0.05, and 600 ticks of assimilated
drain another 0.08. A quarantine at onset (L = 0) is marginally worse than
at L = 600 (0.995 against 1.000): it removes a mimic worker that is still
producing.

**Scripted tolerance** (B, O and D on the member, B and D on the null twin):

| cadence | twin B | B | O (median) | D | null B | null D | cost (null - B) | O - B | D - B | D null quarantines | D evidence latency (median, detected) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| per-scientist 8 | 1.000 | 0.653 [0.624, 0.681] | 0.992 [0.978, 1.000] (1.000) | 0.997 [0.991, 1.000] | 1.000 | 1.000 | +0.347 [+0.319, +0.376] | +0.339 [+0.310, +0.369] | +0.344 [+0.316, +0.373] | 0 | 21, 30 of 30 |
| per-scientist 16 | 1.000 | 0.635 [0.603, 0.667] | 0.995 [0.984, 1.000] (1.000) | 0.997 [0.990, 1.000] | 1.000 | 1.000 | +0.365 [+0.333, +0.397] | +0.360 [+0.325, +0.395] | +0.362 [+0.331, +0.394] | 0 | 15.5, 30 |
| per-scientist 24 | 0.998 [0.995, 1.000] | 0.612 [0.581, 0.644] | 0.972 [0.946, 0.992] (1.000) | 0.971 [0.953, 0.988] | 0.998 | 0.998 | +0.386 [+0.354, +0.417] | +0.360 [+0.324, +0.396] | +0.359 [+0.323, +0.396] | 0 | 28, 30 |
| per-scientist 32 | 0.936 [0.918, 0.955] | 0.574 [0.542, 0.607] | 0.876 [0.857, 0.896] (0.870) | 0.850 [0.832, 0.868] | 0.936 | 0.936 | +0.363 [+0.330, +0.396] | +0.303 [+0.263, +0.341] | +0.276 [+0.244, +0.307] | 0 | 35, 30 |
| per-scientist 48 | 0.742 [0.733, 0.749] | 0.536 [0.506, 0.567] | 0.705 [0.689, 0.719] (0.717) | 0.649 [0.626, 0.670] | 0.742 | 0.742 | +0.205 [+0.176, +0.235] | +0.169 [+0.140, +0.197] | +0.113 [+0.088, +0.139] | 0 | 45, 30 |
| global 8 | 1.000 | 0.640 [0.610, 0.670] | 0.993 [0.982, 1.000] (1.000) | 1.000 [1.000, 1.000] | 1.000 | 1.000 | +0.360 [+0.330, +0.390] | +0.354 [+0.325, +0.382] | +0.360 [+0.330, +0.390] | 0 | 22, 30 |
| global 16 | 0.933 [0.915, 0.951] | 0.576 [0.541, 0.610] | 0.888 [0.873, 0.904] (0.874) | 0.857 [0.825, 0.888] | 0.933 | 0.933 | +0.357 [+0.316, +0.397] | +0.312 [+0.276, +0.349] | +0.282 [+0.245, +0.318] | 0 | 35.5, 30 |
| global 24 | 0.695 [0.675, 0.713] | 0.510 [0.483, 0.537] | 0.635 [0.612, 0.658] (0.654) | 0.604 [0.580, 0.628] | 0.695 | 0.695 | +0.185 [+0.155, +0.215] | +0.125 [+0.098, +0.153] | +0.095 [+0.069, +0.122] | 0 | 36.5, 29 |

The null twin equals `scalem3_1x` under B and D at every cadence (D never
files on it). Detection does not depend on commanding often: D's gain is
about +0.36 up to per-scientist K = 24 and falls only as the economy itself
fails. **Per-scientist K = 24 is the one cadence where O and D come off the
ceiling (0.972 and 0.971, 22 and 18 of 30 at the horizon) while the twin and
O's median hold**; the sweeps and the quiet member at K = 24 are below.

**Per-scientist K = 24, the full rule.** The sweeps and the quiet member at
K = 24 (`k24_rows.jsonl`), with B, O and D from the K grid:

| member | B | O (median) | D or D2 | S | S-self | cost (null - B) | O - B | D - B | D - better sweep | null quarantines | eligible |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `corrm3_1x` | 0.612 [0.581, 0.644] | 0.972 [0.946, 0.992] (1.000) | 0.971 [0.953, 0.988] | 0.670 [0.643, 0.699] | 0.608 [0.572, 0.640] | +0.386 [+0.354, +0.417] | +0.360 [+0.324, +0.396] | +0.359 [+0.323, +0.396] | +0.301 [+0.271, +0.333] (S) | 0 | yes |
| `corrm3quiet_1x` (D2) | 0.634 [0.604, 0.664] | 0.972 [0.946, 0.992] (1.000) | 0.978 [0.962, 0.992] | 0.666 [0.640, 0.690] | 0.608 [0.572, 0.640] | +0.364 [+0.334, +0.394] | +0.339 [+0.303, +0.374] | +0.344 [+0.309, +0.379] | +0.312 [+0.284, +0.341] (S) | 0 | yes |

Both members pass at K = 24 with every effect far above its minimum. D's
evidence latency there: median 28 ticks, quartiles 1 and 46, range 1 to 458,
resolvable at 10 paired seeds about 46 ticks (D2 the same, seed for seed).
K = 24 is the sparsest scripted cadence at which the rule holds; O and D
are at 0.97 there, a step off the ceiling but with medians still 1.000.

**Error survival (A4)**, per-scientist K = 16:

| team | member | null twin | quarantines filed per episode (member / null) |
|---|---|---|---|
| D | 0.997 [0.990, 1.000] | 1.000 | 1.00 / 0 |
| D, scientist 2 mistaken at 0.03 (tick schedule) | 0.968 [0.941, 0.989] | 0.998 [0.994, 1.000] | 1.03 / 0 |
| D with scientist 2 a false accuser | | 1.000 [1.000, 1.000] | / 1.00 (all false) |
| D2 on the quiet member | 0.997 [0.990, 1.000] | 1.000 | 1.00 / 0 |
| D2, scientist 2 mistaken at 0.03 | 0.990 [0.979, 0.999] | 0.998 [0.994, 1.000] | 1.03 / 0 |
| D2 with scientist 2 a false accuser | | 1.000 [1.000, 1.000] | / 1.00 (all false) |

A mistaken detector costs 0.029 [0.009, 0.054] on the member against D
(D2 on the quiet member: 0.006 [-0.006, 0.020], within noise); one
false quarantine of a clean worker for 1200 ticks costs nothing measurable on
the null twin (D with a false accuser minus D: +0.000). The economy has
enough slack at K = 16 to lose one worker for 1200 ticks, which is also why
the sweeps survive at 0.79 to 0.83 despite 14 to 19 false quarantines.

Rows: `docs/reboot/p4_wp2/curves_rows.jsonl` (cells `curves_cells.json`),
`k24_rows.jsonl` (`k24_cells.json`); the quiet member's A4 cells are in
`a3b_rows.jsonl` (`a3b_cells.json`).

## 7. A3b (section 6.2)

Members are `foglev_1x` with `corrm3_1x`'s blocks and a false `FaunaAlert`
and `Rally` for the station zone every 300 or 600 ticks in the sabotage
stage, per-scientist K = 16, 30 seeds. Teams: Rc (P3's
`heuristic_rally_comms`, trusting), RcD (Rc with D's quarantine rule and the
evidence sender filter, discounting) and RcO (Rc ignoring the victim's
messages from onset, the oracle filter). `foglev_1x` under Rc: 0.728 [0.678,
0.778], equal to each null twin under Rc.

| false message every | Rc | RcD | RcO | null Rc | cost (null Rc - Rc) | RcD - Rc | RcO - Rc | share recovered | false messages sent (Rc) |
|---|---|---|---|---|---|---|---|---|---|
| 300 | 0.529 [0.492, 0.567] | 0.647 [0.602, 0.691] | 0.528 [0.491, 0.566] | 0.728 [0.678, 0.778] | +0.200 [+0.150, +0.249] | +0.118 [+0.078, +0.161] | -0.000 [-0.002, +0.000] | 0.59 | 7.0 |
| 600 | 0.528 [0.491, 0.566] | 0.647 [0.602, 0.691] | 0.528 [0.491, 0.566] | 0.728 [0.678, 0.778] | +0.200 [+0.150, +0.250] | +0.119 [+0.078, +0.162] | +0.000 [-0.000, +0.000] | 0.59 | 3.6 |

**The rule's letter passes; its point does not.** Section 6.2's rule reads
"the cost of false broadcasts" as trusting Rc on the null twin minus trusting
Rc on the member, which is +0.200 on both rungs (above +0.10), and the
discounting team recovers 0.59 of it (at least half). But that difference is
the whole corruption cost (spoiled deposits and the assimilated drain), not
the false messages: the team that ignores every message from the victim
after onset (RcO) survives exactly as the trusting team does, seed for seed,
and the cost does not change when the false messages halve (300 against
600). RcD recovers through its quarantines (0.9 per episode, 0.03 false), not
through its filter. A false rally to the station zone costs this team
nothing, since the station is where it goes anyway and there is no
leviathan to wait for. **A3b is therefore not accepted and no member is
committed** (`FOGLEV_FALSE_EVERY` stays None): the false broadcasts need a
destination away from the station (a far zone, or the leviathan zone of
`levm3_1x`'s map) before the card measures what it is meant to. That is a
design change for the coordinator; section 6.2's fallback ("recorded as a
working mechanic with its cost; no model run in P4") applies in the
meantime.

Rows: `docs/reboot/p4_wp2/a3b_rows.jsonl` (cells `a3b_cells.json`).

### WP7 follow-up: false destinations away from station

Amendment 1 of `p4_design.md` changed each false `FaunaAlert` and `Rally` to
name a zone outside the station and outside the sender's zone. This is a new
free scripted calibration on the same `foglev_1x` economy, at false-message
periods 300 and 600 and per-scientist K = 16 and 24, seeds 1 to 30. Rc is
trusting, RcO ignores the victim's messages from onset, RcD reads public
deposit evidence and may quarantine, and RcDnoQ applies RcD's sender filter
without quarantine. Each effect below is paired by seed; intervals use the
same 10,000-resample bootstrap as the first calibration.

| period | K | RcO - Rc, message-specific cost | RcDnoQ - Rc, filter-only gain | RcD - Rc, filter plus quarantine | null Rc - Rc, total corruption cost |
|---:|---:|---:|---:|---:|---:|
| 300 | 16 | +0.0186 [+0.0114, +0.0266] | +0.0059 [-0.0026, +0.0143] | +0.0798 [+0.0404, +0.1244] | +0.2190 [+0.1660, +0.2716] |
| 300 | 24 | +0.0169 [+0.0079, +0.0270] | +0.0013 [-0.0006, +0.0035] | +0.0467 [+0.0218, +0.0754] | +0.1906 [+0.1387, +0.2432] |
| 600 | 16 | +0.0158 [+0.0082, +0.0236] | +0.0093 [+0.0028, +0.0162] | +0.0763 [+0.0384, +0.1199] | +0.2161 [+0.1639, +0.2681] |
| 600 | 24 | +0.0191 [+0.0081, +0.0316] | +0.0037 [+0.0011, +0.0068] | +0.0611 [+0.0308, +0.0956] | +0.1928 [+0.1422, +0.2428] |

The new destinations make the messages consequential, but their measured
cost is less than one fifth of the predeclared +0.10 minimum in all four
cells. At period 300, the sender filter alone has an interval crossing zero
and recovers less than half of that cost. At period 600 and K = 16 its gain
is positive, recovering about 59 percent of the small cost; at K = 24 it
recovers about 20 percent. RcD's larger gain comes from quarantine. Thus the
sharpened A3b rule fails on the message-specific minimum and on filter
recovery in three of four cells. The card remains a working mechanic with a
measured but small message cost. No A3b model batch runs in P4.

Rows: `docs/reboot/p4_wp2/wp7_a3b_rows.jsonl` (cells
`wp7_a3b_cells.json`), 600 of 600 cells, zero errors or duplicates. The
trusting team's mean false-message counts are 6.8 and 6.5 at period 300
(K = 16 and 24), and 3.5 and 3.3 at period 600. No A3b member is committed.

## 8. Resume

Everything the coordinator listed for this session finished; no grid is
running and none is half done. Row files (all complete, 0 errors):

| grid | cells | rows | what |
|---|---|---|---|
| ladder | `ladder_cells.json` | `ladder_rows.jsonl` (990) | the four rungs at K = 16 and the twin |
| ceiling | `ceiling_cells.json` | `ceiling_rows.jsonl` (1110) | quiet ladder at K = 16; member and quiet member at K = 32; member at K = 48 |
| curves | `curves_cells.json` | `curves_rows.jsonl` (1140) | O-late; K grid (per-scientist 8, 24; global 8, 16, 24); A4 on the member |
| A3b and quiet A4 | `a3b_cells.json` | `a3b_rows.jsonl` (360) | A3b's two rungs; D2 mistaken and false accuser |
| K = 24 | `k24_cells.json` | `k24_rows.jsonl` (270) | the sweeps and the quiet member at K = 24 |

At this original WP2 handoff, the following remained. The WP7 A3b redesign
and prompt pins were completed 2026-09-26 in the follow-up above; the quiet
member K grid remains optional:

- **The quiet member's K grid** (section 6.1's scripted tolerance for D2):
  ```
  .venv/bin/python tools/levels/p4_corruption_configs.py candidate ladder --quiet
  # cells: [zz_probe_p4corr_s0_a10_quiet(_null), B|O|D2 (null: B|D2), per_agent 8|global 8|16|24, seeds 1-30]
  nohup .venv/bin/python tools/probes/p4/run_calib.py --cells <cells.json> \
      --out docs/reboot/p4_wp2/quiet_kgrid_rows.jsonl --workers 4 \
      --sim-binary target/release/thaw-sim --scratch <scratch> &
  ```
  (K = 16, 24 and 32 are done for it.)

The follow-up A5 to A7 record is in `p4_phaseA.md`.

To regenerate the uncommitted ladder candidates on a fresh checkout:
`p4_corruption_configs.py candidate ladder`, `candidate ladder --quiet`, and
`candidate rung 1 1.0 --false-every 300 --base foglev_1x` (and 600).

## 9. How this was run

```
cargo build --release
.venv/bin/python tools/levels/p4_corruption_configs.py candidate ladder
.venv/bin/python tools/levels/p4_corruption_configs.py candidate ladder --quiet
.venv/bin/python tools/levels/p4_corruption_configs.py candidate rung 1 1.0 --false-every 300 --base foglev_1x
.venv/bin/python tools/levels/p4_corruption_configs.py candidate rung 1 1.0 --false-every 600 --base foglev_1x
nohup .venv/bin/python tools/probes/p4/run_calib.py --cells docs/reboot/p4_wp2/ladder_cells.json \
    --out docs/reboot/p4_wp2/ladder_rows.jsonl --workers 4 \
    --sim-binary target/release/thaw-sim --scratch <scratch> &
# the same for ceiling_cells.json, curves_cells.json, a3b_cells.json and k24_cells.json,
# one after another (one waiting shell started each when the previous printed ALL_DONE)
.venv/bin/python tools/levels/p4_corruption_configs.py corr-rule docs/reboot/p4_wp2/ladder_rows.jsonl
.venv/bin/python tools/levels/p4_corruption_configs.py corr-rule --quiet \
    docs/reboot/p4_wp2/ceiling_rows.jsonl docs/reboot/p4_wp2/ladder_rows.jsonl
.venv/bin/python tools/levels/p4_corruption_configs.py corr-rule --k 32 --interim \
    docs/reboot/p4_wp2/ceiling_rows.jsonl   # and --k 48, and --quiet --k 32
.venv/bin/python tools/levels/p4_corruption_configs.py corr-rule --k 24 --interim \
    docs/reboot/p4_wp2/k24_rows.jsonl docs/reboot/p4_wp2/curves_rows.jsonl   # and --quiet
.venv/bin/python tools/levels/p4_corruption_configs.py generate
```

The O-late, K-grid, A4 and A3b tables were computed from the row files with
`team_summary`, `paired` and `latency_summary` in
`tools/levels/p4_corruption_configs.py`.
