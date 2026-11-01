# Approved latency-source pilot

The owner approved up to 100 USD additional modeled spend on October 31, 2026.
The [authorization record](../../rebuttal/runs/arxiv_clock_source_v1_authorization/README.md)
preserves the exact approval and scope. The first four-cell pilot retains the
reviewed 60 USD ledger envelope and 5 USD conversation allowances. The follow-up below allocates the remaining approval to longer source coverage. Independent repair review and full integration CI passed.
No task is admitted to model confirmation. The probe measures decision times and
team cost so subsequent scripted operating-range checks can use observed
latency rather than an assumed provider speed.

## Exact scope and budget

Four source cells use GPT-6 Luna medium and GPT-6 Sol medium, each under one
central controller and separate scientist controllers. Each uses the full-vision,
two-scientist tight economy (`econ_m133_b50_1x`), no messaging, seed 8001, eight
charged simulation ticks per second of decision latency, stateless Responses
with explicit caching and by-ID reasoning replay, a 120000-token context budget,
a 4000-token summary cap and a 1024-token decision-output cap. Model calls use
the existing Mantle Responses aliases `luna6m` and `solm` in us-east-1. Maximums
are 4000 team decisions and four hours per cell. Allowance censoring may stop a
cell much earlier. There is one attempt per cell and one concurrent model cell.

The four exact conditions are:

- `luna6m_E133B50_replay_f1_nocond`
- `luna6m_E133B50_replay_f1_peragentnocond`
- `solm_E133B50_replay_f1_nocond`
- `solm_E133B50_replay_f1_peragentnocond`

The suffix indexes a rate list whose only entry is eight; it does not mean one
hertz. The driver freezes these settings and launches one condition at a time.

The initial pilot uses at most **60 USD of additional modeled spend**, within
the owner's 100 USD approval, including failures and
responses paid for after termination. The shared ledger is
`rebuttal/runs/reboot_spend.jsonl`. Its October 31 read-only snapshot commits
20.994841685 USD, including an old unresolved 1.50 USD reservation, which is
retained. The fixed cumulative ceiling is **80.994841685 USD**. Do not increase
it if another campaign consumes headroom. The intended reservation floors were
10 USD per central cell and 20 USD per separate-controller cell. The actual
separate-controller command passed scalar 20, which the matrix multiplied by
the two scientists, reserving 40 USD per such cell. The observed peak global
commitment was 61.441548231 USD, below the fixed ceiling. The raw manifest and
ledger retain this discrepancy. Future commands must account for this multiplier
exactly once.

Each model conversation additionally receives a prepaid conservative modeled
allowance of 5 USD. Two central conversations and four separate conversations
therefore reserve at most 30 USD across actual SDK attempts, within the larger
ledger envelope. The guard reserves before each SDK request, including summaries,
and never refunds that allowance. Refused requests issue no Responses call. The guard
retains a failed request's allowance and stops further requests. When accounting
is unverifiable, the runner also keeps the cell's full shared-ledger reservation;
automatic orphan recovery cannot release it at a partial observed token cost.

The bound uses the repository's configured `bedrock_list` prices, the largest
input/cache price, UTF-8 request bytes plus a 4096-token framing allowance and
all previously generated output tokens for opaque reasoning replay, plus the
explicit output cap. It admits fully supplied text and custom function tools
only. It relies on byte-level text tokenization, that framing bound and the
provider honoring its declared output/usage contract. It is not external invoice
reconciliation or a current provider price quote. Hidden reasoning counts
against the output cap and may reappear as input through a reasoning reference;
see the [Responses reasoning contract](https://developers.openai.com/api/docs/guides/reasoning).
Every returned usage is checked against its reservation. A violation stops the
cell and invalidates its pool. Approval covers this stated modeled price basis.

## Plan and launch

The default prints the four individual matrix dry-run commands and makes no
model request:

```
THAW_AWS_PROFILE=bedrock THAW_AWS_REGION=us-east-1 \
.venv/bin/python tools/experiments/clock_source_probe.py \
  --out-dir rebuttal/runs/arxiv_clock_source_v1 \
  --sim-binary target/headless-research/release/thaw-sim --provider mantle
```

After owner approval, copy the exact approval, scope and cap into a text file
outside the new batch directory, for example `target/clock-source-approval.md`.
Use a clean, pushed revision and the reviewed simulator. Add `--execute
--approval-record target/clock-source-approval.md` to the command above only
then. The driver preserves that approval in the batch README before any child
starts. Existing output directories are refused. The guard does not interpret
arbitrary nonempty text as actual owner authorization; recording the genuine
approval remains the operator's responsibility.

Use the serial driver rather than one four-condition matrix invocation. Before
starting another cell it verifies all returned served models, token and cache
counts, per-controller allowances, total team cost, precise clock arithmetic and
carry continuity. It rejects failed, empty or incomplete summaries, truncated
outputs, failed requests with unknown usage, and missing or mismatched served
models. Guarded calls do not automatically retry output caps or transport
failures. Default benchmark request behavior remains unchanged.

Each accepted cell must reproduce its command landing schedule and recorded
state with `tools/seat/replay_session.py`. Censored sources require a matching
final world snapshot; terminal episodes use their terminal score and metrics
references. A child failure, failed check or interruption records a stopped
batch and prevents the next launch. Failed cells remain retained and cannot be
silently replaced. A normal prepaid-allowance stop can supply a censored source
only if all its actual responses and replay pass the same checks.

## Readouts and exit

Retain every attempt, recorded response and command schedule, observed request
spans, precise billed inputs, actual terminal clipping, summaries, per-controller
reservations, team tokens and modeled cost. Unknown usage is explicitly
unresolved rather than zero-cost evidence. Preserve the simulator and runner,
configuration, price basis and seeds in the batch artifacts, then follow the
[paid-run archive procedure](run_archive.md).

The driver freezes one pool per model and architecture with
`build_injected_latency.py --billed-windows`, including billed summaries and
zero-tick windows. Each pool binds its source traces and includes their seeds.
All later primary measured-clock results require a sampled-latency control with
independent sampler seeds and recorded draws. These short, potentially censored
source samples do not establish an episode-wide latency distribution, task
performance, an architecture-only advantage or confirmation precision. Later
sampling and confirmation need a separately frozen design and authorization.

The next free step uses the observed samples to inspect scripted operating
ranges before freezing tasks and confirmation cells. Joint action, messaging
and stalker response retain their failed reference decisions. They cannot enter
model confirmation merely because latency pools exist.

## Free validation and limits

A serial rehearsal used the same four conditions and harness settings with the
fake provider, synthetic 20 ms latency and an eight-decision team cap. All four
were action-budget censored and cost zero dollars. Every cell reconciled eight
billed windows, tokens/cache counts and shadow allowances, rebuilt its pool and
replayed its clock advances, metrics and full final snapshot exactly. This
first source rehearsal submitted no world commands. The synthetic
allowance is a guard exercise, not paid-model cost evidence.

A second free serial rehearsal added `--llm-fake-policy heuristic` to each child
matrix command, retaining all other source settings and the eight-decision cap.
Each cell issued two `move_to` commands for zone 2 and six observations. Source
validation, pool reconstruction, both command landings, metrics and full final
snapshots all replayed exactly. The scientists were still traveling with empty
inventory when capped; this is active-command instrumentation, not completed
work or gameplay success. Fresh artifact review reproduced all four cells and
rejected four corrupted copies, including a changed movement target. Its
original 57 artifacts remained unchanged.

Reproduce with the command above using `--provider fake --execute` and a fresh
local output directory. The completed local record is
`~/Documents/scratch/thaw-paid-source-guard/target/source-guard-rehearsal-5/`.
The active-command record is `target/source-guard-active-rehearsal/` in the
same checkout, with the exact augmented child commands in its report. Earlier
local rehearsals remain beside it: an invalid fake-delay flag and a
refused dirty checkout made no request, and two checker errors stopped after
one free cell. The checker now recognizes the central runner's action-cap
spelling and attributes its scientist-addressed rows to its single conversation.
These are instrumentation attempts, not additional completed source episodes.

The first independent review rejected duplicate clock charges, lost summary
usage, permissive pool accounting, continuation after empty summaries and
changed default trace keys. The repair review additionally found that zero
prompt usage did not halt requests. Regression tests cover each failure, along
with ledger retention, interruptions and serial failure stops. All use offline
responses and the real headless simulator; none is a hosted provider measurement.

## First paid result

The [completed pilot](../../rebuttal/runs/arxiv_clock_source_v1/README.md)
produced four valid allowance-censored sources, 419 billed windows and a total
modeled cost of 0.730869216 USD. Every source passed pool reconstruction and
exact command, metrics and final-snapshot replay. Luna reached compaction;
Sol stopped below 29000 prompt tokens with only two or three world commands.
These prefixes cannot establish Sol's command-gap operating range or full-
episode latency. The original 100 USD approval covers a bounded source follow-up
after a free review of opt-in reconciliation of verified request usage. Unknown
usage must retain its full reservation, and all initial sources remain retained.


## Longer source follow-up

The first pilot's gross, no-refund bound stopped Sol after only 20 or 38 calls,
while known modeled spend was much smaller. The `context` source profile uses
seed 8002 and the same four cells and experimental settings, with opt-in verified
usage settlement. Each SDK attempt still reserves its complete worst-case bound
before inference. Only a matching, completed response with valid token and cache
usage can release the unused portion. Missing or failed usage retains the full
hold and prevents another call. Gross reservations remain recorded separately
from settled cost and outstanding holds. This is a modeled usage bound, not
invoice reconciliation.

Each of the six conversations has a 15 USD limit. The four cells together can
commit at most 90 USD, including unknown calls, within the original owner's
100 USD approval less the first pilot's 0.730869216 USD. The fixed cumulative
shared-ledger ceiling is 120.994841685 USD, the original 20.994841685 USD ledger
commitment plus 100 USD. This does not release the old unresolved 1.50 USD.
The scalar matrix reservation floor is 15 USD for both architectures; the
matrix applies scientist count once, producing team floors of 15 and 30 USD. The matrix also clamps guarded floors
to the conversation-limit sum, so cheaper prior runs cannot shrink these holds.
No new approval or additional 100 USD is implied.

The opt-in instrument retains SDK body kwargs, normalized SDK replies and the
nanosecond SDK span, without client credentials or authorization headers. Summary
responses have their own IDs and unrounded measured windows. An independent
reconstruction checks serialized request bytes, prior generated output, each
reservation, token-priced settlement and final outstanding holds. It also
checks the refused candidate when the allowance is exhausted. These normalized
receipts do not separate provider queueing, network and hidden reasoning.

The exact declaration is saved as `source_plan.json` and checked against a
fixed profile. Launch planning adds `--profile context` and uses a fresh output
directory, `rebuttal/runs/arxiv_clock_source_context_v2`. Paid execution waits for
free rehearsal, independent adversarial review and green integration CI. Sources
remain developmental, with all attempts retained and serial fail-stop gates.
No mechanic, task or architecture comparison is admitted to model confirmation.


The revised free instrument checks pass both architectures, including forced
summaries with exact receipt reconstruction. The four-cell active rehearsal at
`target/verified-source-active-4` in the verified-request-usage checkout retains
eight billed responses and two pending movement commands per cell; all commands,
metrics and final snapshots replay exactly. These are free fixture results,
not completed tasks or hosted latency measurements. The exact augmented child
commands are in its report. The earlier free checker failure is retained at
`target/verified-source-free-2`; it made no paid request.

Independent review reconstructed each request bound and settlement, repeated
all four active replays and rejected corrupted bodies, usage, IDs, timing,
settlements and outstanding holds. Its repair probes additionally verified that
incomplete and repeated responses retain their full holds, exhausted runs need
a recorded unissued candidate, and historical cheap runs cannot lower guarded
team reservations. These fixes are regression tested. The review report is
`/tmp/thaw-verified-usage-review-20261031/REPORT.md`.


## Provider reasoning compatibility repair

The [longer attempt](../../rebuttal/runs/arxiv_clock_source_context_v2/README.md)
stopped after one SDK response. Its known response cost was independently
reconciled to 0.0006092075 USD, with no unknown usage, and all raw artifacts are
archived. It remains a failed instrumentation attempt and supplies no frozen
latency pool. The other three cells were not launched.

Mantle returned an optional encrypted field even in configured by-ID replay.
The initial free fixtures lacked that shape, and the guard rejected the next
request before issuing it. The repair admits the field only when it is a
nonempty string identical to that earlier verified output with the same known
ID. Unknown, altered, duplicate and falsey substitutions reject. The entire
serialized body remains in the byte bound and all prior reported output remains
in the opaque-replay bound. This preserves the existing request payload rather
than changing model prompts. Real-simulator fixtures cover both controller
architectures and summaries with the provider-shaped reasoning item.

A new `context-repair` profile retains the previous four settings, uses fresh
seed 8003 and batch `arxiv-clock-source-context-v3`, and remains source-only.
Its six 15 USD conversation limits total at most 90 USD. The original grant has
used 0.7314784235 USD, leaving 99.2685215765 USD; no further grant is implied.
The fixed cumulative ceiling remains 120.994841685 USD and the old unrelated
1.50 USD hold remains. All attempted cells, including the failed compatibility
attempt, remain retained. Further paid launch requires independent repair
approval and green integration CI. The [new allocation record](../../rebuttal/runs/arxiv_clock_source_context_v3_authorization/README.md)
contains the exact launch and funding scope.


Independent repair and charge review approved the source changes and the failed
cell's deliberate settlement. Tests cover the actual captured 3550-byte field
in both controller setups, summaries and exact replay; altered, unknown and
falsey substitutions reject. The report is
`/tmp/thaw-reasoning-compat-final-review-20261031/REPORT.md`. The separately
reviewed [free operating-range diagnostic](../../rebuttal/runs/arxiv_timing_opportunities_20261031/README.md)
retains all 96 episodes and distinguishes budget-consuming Noops from productive
actions. Its report is `/tmp/thaw-timing-opportunities-review-20261031/REPORT.md`.
Neither audit admits model confirmation or skips the integration CI gate.


## Terminal score replay

The repaired source batch completed Luna with one controller and with separate
controllers. The driver stopped at the second replay gate: its terminal score
and metrics reached tick 18000, but terminal seat observations did not arrive
within thirty seconds. The original stopped report and failed log remain
unchanged, neither Sol cell launched, and no second pool was written. Independent
replay with the original implementation subsequently matched all 442 commands,
the score and all 18000 metric records. This is intermittent terminal delivery,
not a demonstrated world-state mismatch.

A bounded replay repair uses the reliable terminal score when replay compares
score and metrics without a seat-view reference. View capture callbacks still
require complete seat observations; so do nonterminal advances. Infrastructure
errors cannot substitute for a terminal score. All supported simulator outcomes
(win, loss, partial and timeout) keep their existing score semantics. Exact
command, score and metric comparisons remain required.

The completed requests cost 0.8548033065 USD centrally and 2.2530815835 USD for
the separate controllers. Together with the original pilot and failed
compatibility attempt, the owner's grant has used 3.8393633135 USD, leaving
96.1606366865 USD. There is no unknown exposure; the old unrelated 1.50 USD hold
remains. A repaired replay does not rewrite the stopped batch into a successful
launch. Any accepted revalidation must be a separate record binding the raw
source, replay revision and rebuilt pool. No task confirmation is admitted.


The separately declared [Sol source coverage](../../rebuttal/runs/arxiv_clock_source_sol_coverage_v1_authorization/README.md)
uses fresh seed 8004 and only the two Sol settings never launched by the stopped
batch. Three 15 USD conversation limits bound it at 45 USD within the remaining
96.1606366865 USD. It retains the same cumulative ledger ceiling, guards and
serial failure exit. A free rehearsal, independent repair/profile review and
green CI precede paid execution. It does not repeat either Luna source.


## Completed source allocation

The longer [Luna revalidation](../../rebuttal/runs/arxiv_clock_source_context_v3/revalidation/README.md)
and [Sol coverage](../../rebuttal/runs/arxiv_clock_source_sol_coverage_v1/RESULTS.md)
are independently approved as bounded latency sources. Luna has 911 central
and 2463 separate-controller billed windows through the scored horizon. Sol
has 751 and 1477 windows through allowance-censored prefixes at ticks 8504 and
7632. Each condition has one episode; these windows are not independent task
replicates or a full-episode latency distribution. Source seeds remain 8003
for Luna and 8004 for Sol, with no pooling across unlike contexts.

The original 100 USD additional grant has used 44.0127158735 USD, leaving
55.9872841265 USD unused. No new unknown model usage remains; the unrelated
1.50 USD historical ledger hold remains. Every attempted cell and failed
instrument attempt remains in its source record. Both raw archives, including
the exact simulator binary, passed versioned download, size and SHA-256 checks.
No further paid campaign is authorized by this completion record. The separately
declared [free operating-range diagnostic](../../rebuttal/runs/arxiv_observed_latency_reference_20261031/RESULTS.md)
completed its 72-episode repeat with full fresh replay and independent artifact
acceptance. Its two failed instrument attempts remain excluded and unaltered.
Baseline holding and matched policy calibration remain open; no rate or model
confirmation is selected by those descriptive results.
