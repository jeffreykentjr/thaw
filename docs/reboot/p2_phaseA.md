# P2 phase A: scripted results

Phase A of `p2_design.md` section 6, run 2026-09-24 on the release sim at
`reboot/manifesto` (the P2 WP1 and WP2 merges; the P3 WP1 sim changes came
later and leave fauna-off runs byte-identical). No model calls. 234 cells, 7020
scripted episodes, seeds 1 to 30, jitter CV 0.5.

- Full printout: `docs/reboot/p2_probes/phaseA/summary.txt`, from
  `summarize_phaseA.py` over the P2 run directories and the P1 phase A v2
  directories (the fog references of the composite).
- Records: `rebuttal/runs/reboot_p2_phaseA_v1/{integrate,wp2}/<batch>/`, each
  with `summary.jsonl.gz`, `manifest.json`, `run_status.json` and `batch_id`.
  The cells ran from two checkouts (`thaw-integrate` and the WP2 worktree);
  cells present in both agree seed for seed. To rerun the summary, gunzip each
  `summary.jsonl.gz` in place and pass the directories to the script.
- Runner: `docs/reboot/p2_probes/phaseA/run_phaseA.py` (`main`, `wp1`), and
  `run_level_matrix.py` directly for the two `DEP` batches.

"Holds" is median survival at least 0.9. The declared cadences are global K =
16 and per-scientist K = 32. Costs are seed-paired, with 95 percent bootstrap
intervals.

## Pass rules (A2)

| card | rule | result |
|---|---|---|
| B1a plague (`deplete_1x`) | v1 plague cost at per-scientist K = 32 above zero, twin holds under v1 | PASS: +0.069 [+0.038, +0.104]; twin median 0.919 |
| B1b thaw front (`thaw_econ133_1x`) | twin holds under v2 at both cadences; front cost reported | PASS: twin medians 1.000 and 0.982. Front cost (v1) +0.151 [+0.114, +0.187] at global K = 16 and +0.217 [+0.195, +0.238] at per-scientist K = 32 |
| B2a specialization (`spec_1x`) | the crossover test of section 4.3 (goes to phase B either way) | PASS on both halves: no difference at dense commands (both at the ceiling), and a division advantage for v2 at sparse commands (+0.070 at global K = 24, +0.333 at K = 32; per-scientist from K = 48) |
| B2b scale ladder (`scalem3_1x`, `scalem4_1x`) | every member holds under v1 at per-scientist K = 16 | PASS: 1.000 at N = 2, 3 and 4 |

## What the curves say

- **Scale costs coordination only when the team shares one command budget.**
  With a global budget, v1's tolerance (the K where median survival crosses
  0.9) falls from 21.6 at N = 2 to 17.4 at N = 3 and 12.7 at N = 4. With a
  per-scientist budget it stays near 34 to 36 at every N. The scale cost N = 2
  minus N = 4 is +0.163 [+0.145, +0.180] at global K = 16 and about zero at
  per-scientist K = 16 to 48. The LLM gate arm is per scientist, so B2b's model
  runs measure scale with the command budget taken out.
- **v2 is a two-scientist controller.** At N = 3 and 4 it never holds (medians
  0.47 to 0.84), so v1 is the scale reference, as WP2 decided.
- **The thaw front is the strongest single axis.** Its v1 cost peaks at
  +0.19 at global K = 20 and +0.22 at per-scientist K = 32, and v1's tolerance
  drops from 21.6 to 14.6 (global) and from 33.7 to 20.8 (per scientist).
  Fog on top of the front (`frontfog_1x`) costs a further +0.19 to +0.22 for
  both the memory and the messaging teams, against fog alone.
- **The plague is a narrow axis.** It costs v1 +0.069 at per-scientist K = 32
  and v2 only +0.011, because v2's power seat already spreads its trips.
- **The loose non-stationarity pair is inert,** as the design expected: L0
  minus NONSTAT is zero almost everywhere below K = 48. The plague member
  replaces it.
- **Specialization only pays when commands are sparse.** At both declared
  cadences v1 and v2 sit at the ceiling on `spec_1x`. The LLM gate arm
  (per-scientist `assigned16`) is denser than per-scientist K = 32, so B2a's
  model runs may sit at the ceiling too. That result is still informative
  (division is not needed at that cadence), but a B2a arm at a sparser cadence
  would be the one where the division hint can show an effect.

## Error survival (A3)

Scientist 1 mistaken at rate 0.03, tick schedule. The mistake costs every
member with slack: +0.08 to +0.24 at the declared cadences, largest for v2.
On the larger teams the mistake costs less than on the pair: the interaction
for `scalem4_1x` is -0.056 [-0.085, -0.027] (v1, global K = 16) and -0.095
[-0.134, -0.053] (v1, per-scientist K = 32), so a fourth scientist absorbs a
mistaken teammate. On the thaw front at per-scientist K = 32 the front costs
less with the mistake (-0.103), because the mistaken team already loses much
of what the front would take.

## Other steps

- **A1, certification:** recorded by P2 WP1 as the `p2_axes.json` witness
  reference (4 members) and `docs/reboot/p2_wp1/` (the plague-tick rule).
- **A4, fake-provider runs at the gate arm:** PASS. One per-agent episode
  each at `assigned16` with `--llm-fake-policy heuristic`, seed 1: `DEP` 0.640,
  `THAW` 0.572, `SPEC` 1.000, `SM3` 0.677, `SM4` 0.719. Every episode completes,
  every scientist dispatches (effective agents equal the team size), and
  `p2_readouts.py` computes on every trace. A first attempt without
  `--llm-fake-policy` used the default round-robin fake and lost every episode
  near tick 4000; it was discarded. Records:
  `rebuttal/runs/reboot_p2_phaseA_a4_*_v2` (summary and manifests).
- **A5, legibility:** the P2 question sets are data with tests
  (`tools/experiments/legibility_sets_p2.py`, `test_legibility_probe.py`);
  the fake correct answers pass and the wrong ones fail.
- **A6, fake reference band:** not run; it has no pass rule.
