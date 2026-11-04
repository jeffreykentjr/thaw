# P0 fairness gate: per-agent against centralized control

Run 2026-09-23, batch `reboot-p0-fairness-v1`. The records are in
`rebuttal/runs/reboot_p0_fairness_v1/` (`summary.jsonl`, `manifest.json`), and
spend is in `rebuttal/runs/reboot_spend.jsonl`.

## Question

Does the per-agent architecture, with one model instance per scientist on the
deterministic scheduler, reproduce the centralized result on a certified condition
when both run on the stopped clock with messaging off and full vision? The
manifesto makes this the P0 gate. Nothing downstream that uses the per-agent
runner should proceed if it fails.

## Setup

- Condition: Tight economy, `econ_m133_b50_1x` (ECON-1), 18000 ticks.
- Model: GPT-5.6 Luna on Bedrock (Mantle), with the same instrument settings the
  paper used for this condition: stateless conversation, explicit cache, reasoning
  effort low, token compaction at 120000, and 1024 maximum output tokens.
- Clock: stopped.
- Seeds 1 to 8, paired across architectures.
- Arms: `luna_E133B50_paused` (centralized, one controller for both scientists)
  and `luna_E133B50_paused_peragent` (one controller per scientist).
- Binary: the release build of `reboot/manifesto` at launch. It predates the #292
  race fix and the collision-free endpoints, and it has the named RNG streams and
  Bevy 0.19.1.

## Result

| arm | episodes | reached the horizon | mean survival | mean command gap | cost |
|---|---|---|---|---|---|
| centralized | 8 | 6 | 0.946 | 48.2 ticks | 9.06 USD |
| per-agent | 8 | 8 | 1.000 | 42.3 ticks | 10.43 USD |

Per-agent minus centralized, paired by seed, is +0.054. Its 95 percent percentile
bootstrap interval over seeds is [0.000, 0.129]. The two centralized losses were
seed 6, which survived to 0.835, and seed 8, which survived to 0.733.

The centralized arm is consistent with the paper's Luna cell on this condition
(0.887 over 4 episodes, stopped clock, low effort).

## Reading

The historical gate passed its stated criterion: the per-agent arm did not fall
below the centralized arm on any of these eight seeds. This small sample does
not establish that the architectures are equivalent.

The per-agent arm commanded slightly more often (a mean gap of 42 ticks against
48). On the stopped clock both scientists decide in the same round, while the
centralized controller commands one scientist per call. The small survival
advantage therefore cannot be attributed to the architecture alone. It is also
within an interval that touches zero, and no claim is made about it.

Cost per episode rose by about 15 percent for per-agent control, not the doubling
that twice the number of conversations might suggest. Each per-agent conversation
is shorter and caches well.

## Consequence

The per-agent runner was cleared for P1, where fog and messaging need one
controller per scientist. P1 assigned different per-command delays to target
the same nominal team rate, but the realized command gaps and counts differed.
Its descriptive comparison therefore does not isolate an architecture-only
effect. A future controlled comparison needs matched realized opportunities
and total team cost alongside the practical measured-clock comparison; see
the [current research program](headless_validation.md).
