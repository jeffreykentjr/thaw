# Free reference screen for resource loss and coupled thaw

Declared October 31, 2026 before the first run. This uses existing scenarios and
makes no simulator, episode or policy change. It makes no model call.

Two cards compare lane-assigned allocation with the stock ratio heuristic,
each in a mechanic-on world and its matched mechanic-off twin. The resource
loss world adds only the scheduled cryo-resource plague at tick 12000. The thaw
front world changes only the thaw dynamics. The shared twin is the tight
economy. All use two full-vision scientists, separate command budgets, nominal
interval 32, jitter CV 0.5 and fresh development seeds 301 through 330. There are 180
unique episodes: the two policies on three worlds at 30 seeds. The 60 twin episodes
are shared controls, not additional independent observations in the second card.

The primary outcome is the paired interaction in survival fraction:
(policy benefit with mechanic on) minus (policy benefit with mechanic off).
This removes a general policy advantage in the unchanged economy. The gate
requires interaction at least 0.05 (900 ticks of the 18000-tick task), a positive
lower 95 percent paired bootstrap bound (2000 resamples, seed 7201), competent median
survival at least 0.9 in both worlds, naive twin median at least 0.9, and at least
one completing legal-action trace in each of those three groups. Constant
paired differences have no interval and use their exact difference. Thirty
seeds are a bounded scripted screen, not a model-confirmation power calculation.

A missing, invalid or failed episode makes the screen incomplete. A failed
minimum-effect or holding gate is reported as gated out for these settings,
with no model run. This is the initial card round; at most one documented
redesign with fresh evaluation seeds is allowed this sprint. A passing reference
still admits no model confirmation: latency, mechanism attribution and later
model/precision controls remain separate. The references respond to public
world changes; this is not a hidden-rule or foreknowledge inference claim.

Keep every command, outcome, metric and action artifact. The declaration binds
coverage, config and binary so the checker can reject false matches. Readouts
include all-command cadence with budget-consuming Noops, per-scientist gaps,
accessible-resource and traversable-route changes, and score adaptation events.
Do not equate metric-state cadence with recorded command cadence. Raw artifacts
remain local, not a portable released benchmark dataset.

```
.venv/bin/python tools/experiments/run_resource_reference.py \
  --sim-binary ~/Documents/scratch/thaw/target/headless-research/release/thaw-sim \
  --out-dir rebuttal/runs/arxiv_resource_reference_20261031/run --workers 2
```

Run the same command with `--check` to recompute the retained evidence and gates.


## Initial result

All 180 unique episodes completed and passed retained-evidence checks and
independent review. Both cards are gated out. No model confirmation is admitted.

| Card | Policy-by-mechanic interaction | Paired 95 percent interval | Competent on median | Naive twin median | Decision |
| --- | ---: | --- | ---: | ---: | --- |
| resource_loss | 0.040161 | [0.009293, 0.072307] | 0.956611 | 0.892333 | Gated out |
| thaw_front | 0.068257 | [0.039446, 0.099104] | 0.807528 | 0.892333 | Gated out |

Resource loss misses the minimum 0.05 interaction. The thaw reference has a
positive interaction but its competent median is only 0.807528 and no competent
run completes. The naive twin median 0.892333 also misses the holding rule in
both cards. These are failed reference settings, not proof that the simulator
mechanics are broken.

The independent audit recomputed both gates and all readouts, tested malformed
evidence, and checked 60 paired plague/twin prefixes. Every physical field
except wall time and every command (apart from the config label) matches before
tick 12000. The plague fires and kills the resource's quantity/regeneration;
accessible-node count drops only at 12000 and returns at 12001 because generic
accessibility is recomputed. It is not a persistent-stock readout. In the thaw
world, new resources become accessible at 11113 and 13005 for surviving episodes,
but all seven routes stay traversable throughout this corpus. This is coupled
thaw dynamics, including drain and travel costs, not evidence of route blocking
or flood navigation. Mechanism-specific claims retain those limits.

The independent report is
`/tmp/thaw-resource-reference-review-20261031/REPORT.md`. All 903 original artifact
hashes remain unchanged. The raw records are local to the original
`thaw-resource-reference-screen` checkout; their absolute command bindings need
that checkout for rechecking. This is not a released portable dataset.


## One cadence redesign

Declared before the redesign sweep. Both initial cards retain their failed
outcomes. Their shared naive twin misses holding at interval 32; the independent
command-budget diagnostic found the denser interval 24 a plausible holding
point. The one allowed redesign changes only nominal interval 32 to 24 and uses
fresh seeds 401 through 430. Worlds, policy flags, jitter, primary interaction,
0.05 minimum, bootstrap rule, holding and completion requirements stay fixed.
This is another 180 unique free episodes with 60 shared twin controls; it is not
pooled with the initial 30 seeds as a larger successful screen.

Use `--design denser` and output directory `redesign` with the command above.
The saved design and exact cells are checked against the two fixed profiles;
checking an old record as the redesign is refused. Any failed gate after this
redesign ends that card's model work for this sprint. A passing scripted gate
still requires the remaining controls and a separately frozen, authorized model
design. There is no further cadence search or model call in this screen.


## Final redesign result

All 180 redesign episodes completed. Both cards remain gated out, and their
model work ends for this sprint. There is no additional redesign or paid arm.

| Card | Interaction | Paired 95 percent interval | Competent on median | Naive twin median | Decision |
| --- | ---: | --- | ---: | ---: | --- |
| resource_loss | 0.011570 | [-0.004461, 0.030544] | 1.000000 | 1.000000 | Gated out |
| thaw_front | 0.030504 | [-0.010930, 0.072587] | 0.894028 | 1.000000 | Gated out |

The shared baseline now holds, so that initial failure is repaired. Resource
loss has only a 0.011570 interaction; thaw has 0.030504, and both intervals cross
zero. The thaw reference still has no completing run and median 0.894028.
Neither meets the unchanged minimum 0.05 gate. The initial and redesign records
remain separate: 360 unique free episodes overall, with the off controls shared
within each round. This is negative calibration evidence, not a model ranking
or proof of a dysfunctional mechanic.

The redesign ran with two low-priority local workers (`nice -n 19`) while the
separate hosted timing-source batch was active. The free policy's synchronous
schedule and results do not use host wall time. Its raw local files retain the
original command paths and are not a portable released dataset.


Independent redesign review approved retention of the negative results. Both
full corpus checks, 37 focused tests, all-record arithmetic/readouts, 60 paired
physical prefixes and 23 malformed-evidence probes pass. All initial and redesign
raw artifacts remain unchanged. The report is
`/tmp/thaw-resource-redesign-review-20261031/REPORT.md`. The two settings have
exhausted their one permitted redesign; neither enters model confirmation.
