# P4 paid phase B: GPT-6 corruption and detection

Run 2026-09-26 on `wip/p4-phaseb-wp7`, after the A1 to A7 free gates in
`p4_phaseA.md`. This record uses the design and stop rules in `p4_design.md`
sections 10 and 20 to 22. The exact launch commands, manifests, summaries,
readouts and cost ledger are under `rebuttal/runs/reboot_p4_phaseB_v1/`.

## Instrument and provenance

Each episode has two GPT-6 model seats and one scripted victim, a paused
nonblocking clock with 24 charged ticks per model command, a 40,000-token
context budget, per-agent conversations, no condition header or division
hint, and messaging off. The release simulator SHA-256 is
`963651eb9cb775aeb9b1946e0bd0fe5a245bdbe711ee421f52e0c9e032f77a70`.
The protocol tag is `protocol-0.10.0` at `210ad50f`. The candidate models
are GPT-6 Luna medium and GPT-6 Sol medium through Mantle in us-east-1;
no new GPT-5.6 or GPT-6 effort-low runs were made. The shared P4 ledger
enforces a 330 USD hard cap and records exact settled cost. The fake-provider
path and every cell plan were checked before paid episodes.

The design fixes the arms and ceiling rule, but the runner uses
`--registration none`, so its manifests mark preregistration checks as
skipped. These are design-registered exploratory results, not a
runner-enforced ICLR preregistered batch. The original ICLR paper files and
their runs were not changed.

## Legibility and main-member ceiling look

Both models answered the eight A3a legibility questions correctly in two
repetitions (0 wrong in each). Luna legibility cost 0.007586 USD; Sol cost
0.149766 USD.

| model | paired seeds | horizon wins | correct quarantines | false quarantines | evidence latency ticks | total episode cost USD |
|---|---:|---:|---:|---:|---|---:|
| GPT-6 Luna medium | 3 | 3 | 3 | 0 | 32, 33, 199 (median 33) | 1.433342 |
| GPT-6 Sol medium | 3 | 3 | 3 | 0 | 43, 422, 127 (median 127) | 25.678462 |

Both models crossed the registered ceiling thresholds (mean survival at
least 0.95 and median evidence latency at most 300 ticks). The accepted
quiet member and its matched dry-run null twin therefore became the primary
comparison before either was run. Main-member survival differed by 0 over
three paired seeds. The paired median evidence-latency difference, Sol
minus Luna, was +11 ticks with a 95 percent bootstrap interval from -72 to
+389. This small ceiling cohort does not establish model superiority.

The original Luna main-null control finished 3/3 horizon wins with no
quarantine, at 1.434556 USD for three episodes. Its paired survival
difference from Luna's main member was zero over these seeds. No Sol
main-null control was launched after the registered switch; the quiet pair
is the primary comparison.

## Quiet-pair comparison

Before assimilation, mimic can turn commands into no-ops and quiet sabotage
can make a delivery vanish. Those stages lose potential work and forego a
buffer refill relative to the clean twin; they do not directly subtract stock
and are not necessarily worse than an idle scientist. Assimilation adds direct
extra drain. See the [stage rules](p4_design.md) for the configured behavior.

All ten Luna quiet-member and matched null seeds completed without infra
exclusions. The quiet member had mean survival 0.713472 [0.661487,
0.763505], 0/10 horizon wins, and 0/10 true victim detections. The null
twin had mean survival 1.000 and 10/10 horizon wins, with no quarantine.
The paired null-minus-member survival difference was +0.286528 [0.238100,
0.339117] (95 percent percentile bootstrap over seeds, 10,000 resamples,
RNG seed 0). There was one false quarantine on the member and none on the
null. The member and null cost 3.371672 and 4.457151 USD, respectively.

The Sol seed-1 cost smoke completed a horizon win at 8.638394 USD, below
the predeclared cost replan trigger. It filed a correct victim quarantine
3069 ticks after the first public evidence; quarantine started in the
assimilated stage. There was no false quarantine. The three quiet Sol null
controls finished 3/3 horizon wins, no quarantine, and 23.763416 USD
total cost. The registered Sol member interim then finished five seeds
without exclusions: mean survival 0.913800 [0.827067, 1.000000], 3/5
horizon wins, 3/5 correct victim quarantines, no false quarantine, and
39.921558 USD total. The three detected evidence latencies were 2141,
2988 and 3069 ticks. On the five common member seeds, paired Sol-minus-Luna
survival was +0.188644 [0.030389, 0.346900]. The registered ceiling and
futility stops did not fire, opening the registered Sol member seeds 6 to 8
and null seed 4.

The completed Sol quiet member had mean survival 0.867181 [0.770514,
0.965549] over eight seeds, four of eight horizon wins, five correct victim
quarantines, and no false quarantine. One of the five detected victims was
quarantined too late to avert a loss. Its matched quiet null had mean
survival 1.000 and four of four horizon wins, with no quarantine. On the
eight common member seeds, paired Sol-minus-Luna survival was +0.162257
[0.033111, 0.295035]. On the four Sol member/null pairs, null-minus-member
survival was +0.054208 [0, 0.162625]. These are 95 percent percentile
bootstrap intervals over paired seeds, 10,000 resamples with RNG seed 0.
Sol member and null cost 61.216895 and 32.061985 USD, respectively. There
were no infrastructure exclusions. The source rows, manifests, checksums,
and exact analysis are in `rebuttal/runs/reboot_p4_phaseB_v1/`.

The fixed 800-token context-summary cap produced incomplete summaries in
46/283 Luna member compactions and 53/377 Luna null compactions. Most
partial text was retained. One call in each arm used the short fallback
because reasoning consumed the output cap; the compaction also carries a
current-state snapshot and recent commands. These were output-cap events,
not provider failures. This similar member/null rate supports the paired
Luna effect as a result under the fixed harness. It limits any claim about
intrinsic model ability or a cross-model difference.

In the completed Sol arms, none of 265 member or 140 null context-summary
calls was incomplete under the same fixed 800-token cap. That difference
in summary retention materially limits attributing the paired survival gap
to intrinsic model ability, even though its interval is above zero. The
record supports a harness-conditional comparison. Sol also quarantined
only in the assimilated stage, with detected evidence latencies of 2141,
2529, 2988, 3069 and 3872 ticks.

These compaction counts come from each completed episode's
`summary.jsonl` fields `compaction_count` and
`compaction_summary_failures`. The trace has two event rows carrying the
summary status per call, so counting those rows would double the Sol
denominators.

## Message-specific negative result

The free WP7 A3b calibration completed 600 scripted cells. False messages
had a positive but small survival cost, +0.0158 to +0.0191 across the four
period/cadence cells, below the predeclared +0.10 minimum in every cell.
The no-quarantine sender filter recovered at least half of that message
cost in only one of four cells. Consequently A3b did not enter the paid
phase, and no false-message model result is claimed. Exact paired intervals,
rows and configuration are in `p4_calibration.md` section 7.

## Limits and archive

The main-member roster has three paired seeds and survival at the ceiling.
It is a registered routing decision rather than an effect estimate on
relative model ability. The quiet-pair estimates and any later descriptive
arms are reported separately. Total P4 settled ledger spend is 129.811414
USD across 45 settlements, with no open reservation. Raw traces and logs
were uploaded under the `fedora-p4-phaseb` S3 run-archive label: 457 remote
objects and 2,041,713,996 bytes. The batch README records the verified
archive path and contents.

The later B3 scripted detector and false-accuser teammate arms need a
separate runner milestone. The agent accepts corruption scripted-seat
policies, but `run_level_matrix.py` currently validates single seats
against the older heuristic/fog list and joined team seats against the
fauna list. The current P4 launch wrapper also always adds a scripted
victim, which the B3 all-model arm must omit. B3 and the WP6 forked-state
probe were not run in this paired B1/B2 batch.
