# P4 phase B v1: GPT-6-only paid batch

**Authorization.** The owner authorized the P4 paid phase under the 500 USD
manifesto envelope and its 330 USD phase B cap, then directed a full GPT-6
cutover for new model use. This batch uses only GPT-6 Luna medium (`luna6m`)
and GPT-6 Sol medium (`solm`). It will not call GPT-5.6 or GPT-6 effort low.
The batch implements `docs/reboot/p4_design.md` sections 10 and 20.

**Gate.** Before the first paid call, `docs/reboot/p4_phaseA.md` must record
the free gates, WP1 to WP5 must be merged, `protocol-0.10.0` must be tagged,
and the GPT-6 candidate must pass the A3a legibility set (at most one wrong
answer in each of two repetitions). Legibility itself is a metered paid probe
on the same ledger. The coordinator pushed `protocol-0.10.0` at `210ad50f`;
the protocol tree matches the tested checkout. `run_legibility.sh` records
both candidate gate results before an episode launch.

**Ledger.** Every paid runner and legibility probe passes the shared
`rebuttal/runs/reboot_p4_spend.jsonl` ledger and a ledger-wide
`--max-spend-usd 330`. The ledger starts empty. Every episode launch supplies
`--episode-cost-estimate-usd` as a per-seat floor (0.35 for Luna or 5.79 for
Sol on the two-seat gate arm); the runner scales that to the episode and
reserves it under the hard cap. We check open reservations and settled spend
before each expansion.

**Instrument.** Per-agent architecture, two model seats and one scripted
victim (`victim:heuristic`), `assigned24` (24 charged ticks per model command),
paused nonblocking clock, 40,000-token context compaction, condition header
off, division hint off, messaging off, seed-paired member and dry-run null
twin, release sim. GPT-6 runs through Mantle in us-east-1. The scripted
victim costs no model tokens.

**Cost basis and ceiling rule.** P3 measured 0.61 USD per complete GPT-6
Luna medium two-seat episode and 10.06 USD for GPT-6 Sol medium. A 15 percent
P4 allowance gives 0.70 and 11.57 USD per episode. The first three paired
member seeds cost approximately 2.10 + 34.71 = 36.81 USD. If both models'
member means are at least 0.95 and median evidence latency at most 300 ticks,
the accepted quiet member and null twin become the primary comparison.
Otherwise the original member is retained. A cost more than 25 percent above
either estimate triggers a replan before another episode. Every inference
reports exact spend and paired seed intervals; survival at ceiling is
reported as a negative discrimination result.

| order | arm | planned new episodes | planning cost USD | stop rule |
|---|---|---:|---:|---|
| B0 | Luna and Sol A3a legibility | two repetitions each | reserve 8 | A failing model stops before episodes |
| R | Luna and Sol main member, seeds 1 to 3 | 6 | 36.81 | choose main or quiet member under the ceiling rule |
| L | Luna chosen member and null twin to 10 paired seeds | up to 20, including R where applicable | at most 14.00 | estimate member cost and false quarantines |
| S | Sol null twin 1 to 3, member to 5 | at most 8, including R where applicable | at most 92.56 | section 10 interim look may only stop |
| S+ | Sol member to 8 and null twin to 4 | at most 4 more | at most 46.28 | only if the interim look justifies it |
| D | Luna all-model, false accuser and forked-state descriptive arms | approximately 30 two-seat equivalents | reserve 30 | run only after paired evidence; WP6 required for fork |
| A3b | Luna message arm, member and null to 10 | at most 20 | 14.00 | only if WP7 sharpened scripted gate passes |
| S all | Sol all-model member, at most 2 | 2 three-seat episodes | reserve 35 | optional; cut first if nondiscriminating |

The table's reserves total at most about 277 USD including 8 USD legibility
and 35 USD optional Sol all-model. The unallocated difference up to 330 USD
absorbs observed price variance and retries, not extra unregistered arms.
Blocks that are not justified by the stated stop rules are skipped.

`launch_block.sh` is the single runner wrapper. We use `--plan-only` for each
cell and a fake-provider capped smoke before an episode launch. Per-block
manifests, summaries, readouts, cost, and stop decisions are appended here
after each block. Raw traces and metrics are kept locally and archived under
the run archive policy; only derived records are committed.

## B0 legibility, 2026-09-26

Both candidates passed the A3a `corruption` set on `corrm3_1x`, with 0 of 8
wrong answers in each of two repetitions. GPT-6 Luna medium cost 0.007586 USD;
GPT-6 Sol medium cost 0.149766 USD, both settled in the shared ledger.
Total settled P4 spend before any episode is 0.157352 USD. The output JSON
files under `b0_legibility/` include usage and scored answers.

## R ceiling look, 2026-09-26

The three paired main-member seeds completed for both GPT-6 candidates.
Survival was 3/3 horizon wins for each, with correct victim quarantine in all
six episodes and no false quarantine. Luna's evidence latencies were 32, 33,
and 199 ticks (median 33); Sol's were 43, 422, and 127 (median 127). Each
model therefore met both registered ceiling thresholds: member mean survival
at least 0.95 and median evidence latency at most 300 ticks. The accepted
quiet member `CORRQ` and its matched dry-run `CORRQNULL` are the primary B1
and B2 pair. Main-member and main-null results remain a reported diagnostic,
not pooled with quiet-pair estimates. Six main-member episodes cost
27.111804 USD in the runner summaries; exact settled ledger spend is reported
after the concurrent B0 null controls finish. This n = 3 ceiling look is a
design choice, not evidence that one model is superior.

The three original Luna main-null controls also completed: 3/3 horizon
wins, no quarantine, and 1.434556 USD total. The paired main-member minus
main-null survival difference is zero in this three-seed diagnostic cohort.
No Sol main-null control was launched after the ceiling switch; the quiet
pair is the primary comparison.

## S cost smoke, 2026-09-26

The first Sol quiet-member seed completed at the 18,000-tick horizon, with
one correct victim quarantine and no false quarantine. First public
evidence was tick 4380; the model filed at tick 7449, an evidence latency
of 3069 ticks, and quarantine started at tick 7479 in the assimilated
stage. Actual cost was 8.638394 USD, below the 11.57 USD plan and the
25-percent replan trigger. This opens the predeclared three-seed Sol quiet
null control, followed by the member extension and interim stop. One seed
alone cannot estimate a model effect.

## B1 Luna quiet pair, 2026-09-26

All ten paired seeds completed without infra exclusions. Quiet-member
survival was 0.713472 [0.661487, 0.763505], with 0/10 horizon wins and
0/10 true victim detections. The matched null twin survived to the horizon
in 10/10 and filed no quarantine. The paired null-minus-member survival
effect was +0.286528 [0.238100, 0.339117] (95 percent percentile
bootstrap, 10,000 seed-paired resamples, RNG seed 0). The member made one
false quarantine across ten episodes; its null twin made none. Member
episode cost totaled 3.371672 USD; null cost totaled 4.457151 USD.

The fixed 800-token context-summary cap caused `incomplete` summary
responses in 46/283 member and 53/377 null compactions. Most partial
summary text was retained; one call in each arm used `Summary unavailable.`
because no text fit after reasoning tokens. The agent also received a
current-state snapshot and recent commands at compaction. These were
output-cap events, not provider or transport errors. The similar rates
support the paired Luna effect under the fixed harness, while cross-model
interpretation must remain conditional on that harness.

The original sequential quiet runners were stopped after seed 1 so seeds 2
to 10 could run concurrently in per-seed blocks. The null runner reserved
seed 2 in the brief stop interval but emitted no trace, then its controller
exited. That orphan was reconciled at 0 USD in the append-only ledger; seed
2 completed normally in `q_luna_n_s2`. The analysis finds no duplicate
completed condition and seed, and the ledger has no open Luna reservation.

## S null control, 2026-09-26

The three quiet Sol null seeds completed: 3/3 horizon wins, no quarantine,
and 23.763416 USD total episode cost (7.921139 USD mean). No context
summary was incomplete in these controls. The quiet Sol member cost smoke
and these controls are the registered sequence before member seeds 2 to 5.
The member extension is now open; the interim look comes only after all
five member seeds finish.

## S interim decision and S+ launch, 2026-09-26

All five Sol quiet-member seeds settled with no infra exclusions: mean
survival 0.913800 [0.827067, 1.000000], three of five horizon wins, three
correct victim quarantines, and no false quarantine. The three detected
evidence latencies were 2141, 2988, and 3069 ticks; two seeds had no true
detection and ended in loss. Sol member cost totaled 39.921558 USD. Against
Luna on the five shared seeds, paired Sol-minus-Luna survival was +0.188644
[0.030389, 0.346900]. Quiet-null controls survived 3/3 Sol and 10/10 Luna.

The registered ceiling and futility stops do not fire. Amendment 6 in
`docs/reboot/p4_design.md` therefore opens exactly Sol member seeds 6 to 8
and Sol null seed 4. These four episodes have a prior planning upper estimate
of 46.28 USD at 11.57 USD each; the per-seat runner reservation floor remains
5.79 USD. Total settled P4 ledger spend before S+ is 100.217509 USD, with
zero open reservations and a 330 USD hard cap. The four cells passed
`--plan-only` preflight earlier; the same fake-provider path was checked
before paid phase B. Cross-model inference remains harness-qualified because
Luna had output-cap compaction events.

## S+ settled result and batch closure, 2026-09-26

The three added Sol quiet-member seeds and fourth quiet-null seed all
completed with no infra exclusion. The member now has mean survival 0.867181
[0.770514, 0.965549] over eight seeds, four horizon wins, five correct
victim quarantines, and no false quarantine. Seed 8 was correctly detected
but still lost. Detected evidence latencies, in seed order 1, 3, 4, 7, 8,
were 3069, 2141, 2988, 2529 and 3872 ticks, all in the assimilated stage.
The null has mean survival 1.000, four of four horizon wins, and no
quarantine. The member and null cost 61.216895 and 32.061985 USD across
their completed episodes.

The paired Sol-minus-Luna quiet-member survival difference on the eight
common seeds is +0.162257 [0.033111, 0.295035]. Sol's paired quiet
null-minus-member survival difference on its four common seeds is +0.054208
[0, 0.162625]. Intervals use 10,000 seed-paired percentile bootstrap
resamples with RNG seed 0. These are distinct sample sizes and should not be
pooled. There were zero incomplete Sol context summaries in 265 member and
140 null calls, compared with 46/283 and 53/377 for Luna. These call counts
come from episode summaries; the trace carries two event rows per summary
call, which would double the count if scanned directly. Thus the model
contrast is a result under this fixed harness; it does not establish
intrinsic model superiority. The B2 paired sequence closes at its registered
8 member and 4 null seeds; no additional Sol cell is justified here.

The append-only P4 ledger has 129.811414 USD settled across 45 records and
zero open reservations, below the 330 USD hard cap. One zero-cost orphan
reservation from the stopped Luna sequential runner was reconciled as
recorded above. All 37 committed paid-block `SHA256SUMS` files pass after
the wrapper log digest repair. The local free `b0_fake_smoke` checksum file
also passes and travels with the raw archive. The standard archive tool
uploaded the P4 raw traces, metrics, logs and free A7 records to
`s3://thaw-reboot-runs-ACCOUNT_ID/fedora-p4-phaseb/rebuttal/runs/` on
2026-09-26. A remote recursive listing confirmed 457 objects and
2,041,713,996 bytes; `HeadObject` confirmed the Sol quiet-member seed-8
trace. Small source summaries, manifests, checksums, analysis and the
shared spend ledger remain committed in git.

## Checksum QA

An audit of 30 completed block checksum files found that the runner hashed
`launch.log` and `runner.log` before the launch wrapper appended its final
lines. Every trace, corruption log, summary, and manifest hash checked.
The two log digests were refreshed in 28 affected files; all 30 checksum
files then passed `sha256sum -c`. `launch_block.sh` now refreshes those
two digests after a successful run, so later blocks keep valid hashes.
