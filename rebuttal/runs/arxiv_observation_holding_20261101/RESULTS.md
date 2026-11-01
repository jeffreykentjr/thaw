# Observation-only baseline supply results

The complete initial screen holds the baseline but fails the feedback-effect
gate. Both policies win all thirty matched seeds under each timing pool: all
120 episodes finish without a cap or instrument failure. Feedback-minus-rotation
survival is zero in both groups, below the predeclared 0.10 minimum. Constant
paired effects have no confidence interval. No model confirmation is admitted.

| Separate-controller timing pool | Feedback wins | Rotation wins | Competent median survival | Paired survival effect | Decision |
| --- | ---: | ---: | ---: | ---: | --- |
| Luna source | 30/30 | 30/30 | 1.0 | 0.0 | Gated out |
| Sol source | 30/30 | 30/30 | 1.0 | 0.0 | Gated out |

Every episode uses `econ_m133_b50_1x`, world seeds 701 through 730 and sampler
seeds 2701 through 2730, two separate scientist controllers and eight charged
ticks per sampled second. The complete [declaration](initial/declaration.json),
[episode rows](initial/rows.jsonl) and [report](initial/report.json) retain the
settings, commands and original replay results. The [frozen design](README.md)
defines the policy and admission rules. Baseline holding passes under both
sources, so the conditional easier-profile repeat is prohibited. This closes
the feedback card for this sprint without a redesign.

The references consume only the scientist's actual public instructions and
latest rendered model-tool JSON, with no simulator feed or factual memory
across compaction. This establishes baseline feasibility for these two scripts
and sampled timing conditions. It does not establish a difficult feedback task,
a mechanic-on/off interaction, an architecture effect, model inference or model
performance. The two Sol source pools remain allowance-censored historical
prefixes. Independent marginal draws do not reproduce chronological context,
queueing, seat correlation or a complete episode latency distribution.

## Commands and billed windows

Counts below sum thirty episodes per row. Gap columns are medians of the
thirty episode-level median command gaps, in simulation ticks, rather than a
pooled gap estimate. Observe responses and summary responses are billed windows;
they are not submitted world commands. No Noop commands occur.

| Pool and policy | Billed windows | Commands | Team gap | Scientist 0 gap | Scientist 1 gap |
| --- | ---: | ---: | ---: | ---: | ---: |
| Luna, feedback | 73774 | 12431 | 29 | 42 | 42 |
| Luna, rotation | 73797 | 12206 | 28 | 42 | 42 |
| Sol, feedback | 104779 | 13343 | 25 | 35 | 34 |
| Sol, rotation | 104812 | 13146 | 25 | 34 | 33.75 |

The total is 357162 billed windows and 51126 submitted commands. Model calls and
model cost are zero; token counts are synthetic and cannot be used as measured
model cost. The earlier hosted source allocation remains 44.0127158735 USD,
with 55.9872841265 USD unused from its 100 USD authorization.

## Instrument development and verification

The three four-cell rehearsals are excluded from the 120-episode denominator.
They use development seed 9001 and a sixty-decision team cap; their caps are
retained as censoring, not task losses. Original raw files and rejection reports
remain unchanged. The pre-run repairs bind visible actions, per-scientist
prompts, response/billing labels, summary accounting and ordinary selections
that arrived too late to dispatch. The accepted [independent instrument review](instrument_review_accepted.md)
also executes fresh terminal and compaction probes outside the screen.

The producer is `1a524a8e6bbf41617d4a2b657900b113c1d7fc6c`; the pinned simulator
SHA-256 is `cd5668be9d986a52e5c4df89d30370bfd5d6a8242c5dde6ad43b17599a080657`.
Both the main full check and the fresh [independent corpus review](corpus_review.md)
passed all four historical sources and all 120 fresh command, score and metric
replays. The independent decision oracle matched every ordinary response and
all 3708 summaries, including 234 ordinary decisions never delivered. Source compatibility
checks do not authenticate unsigned raw observations. Terminal score and metric
witnesses preserve their declared projections; they do not claim equality of
every unscored terminal row or a terminal full-world snapshot.

Raw traces, metrics and logs are internal archive material. Commands retain
absolute checkout paths, and the archived timing-source dependencies are also
needed for an internal replay. This is not a released portable public dataset.
The free driver can regenerate the declared reference screen from those inputs.

The private raw archive `fedora-arxiv-observation-holding-20261101` contains
661 versioned objects totaling 3426038971 bytes: the 120 screen episodes, all
twelve excluded rehearsal episodes and the pinned simulator. Every object was
downloaded by version and matched its local byte count and SHA-256. The
[verification index](archive_verification.json) records the object versions.
Small declarations, rows, reports and frozen timing pools remain in Git.

The pushed tag `archive/observation-holding-source-20261101` preserves the exact
producer and earlier rejected producer revisions. The separate final-record
tag `archive/observation-holding-final-20261101` also includes the completed
small metadata, reviews and archive index. A later Python interface
change can correctly fail the source-compatibility guard. For an internal
full-check replay, restore the archived raw dependencies at their recorded
checkout paths and use the final-record tag in a clean checkout at the original
root, with the pinned binary and the existing `--check` command. Restore the
working branch afterward. No source or witness reference needs re-recording.
