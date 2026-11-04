# Observation-only quarantine reference screen

This free screen tests whether a team can recognize and quarantine a harmful
scientist from individually attributable station-log evidence while keeping the
outpost alive. It uses three separate scripted seats. The detector and blind
teams use the same rendered observations, tool interface, supply policy and
sampled clock; only the detector acts on the public spoiled-deposit cue. The
worlds are `corrm3_1x` and its `corrm3null_1x` dry-run twin. The simulator
chooses the victim and onset; the policies never read either.

Freeze seeds 7501 through 7530 and independent sampler seeds 17501 through
17530. Each seed has both policies in both worlds under each historical
separate-seat Luna and Sol latency pool, for 240 planned free episodes. The
charge rate is eight ticks per second of sampled latency. The Sol pool is an
allowance-censored prefix. These pools are development timing samples, not
current-model latency distributions or model results.

The primary effect is the paired difference in survival fraction between the
detector and blind teams in the corrupted world, minus their paired difference
in the clean world. A practically meaningful effect is at least 0.10 of the
18000-tick horizon, or 1800 ticks. For each timing pool, require the mean
effect to reach 0.10 and the lower end of its paired-seed 95% bootstrap
interval to exceed zero. The detector in both worlds and the blind clean team
must each win at least 27 of 30 episodes; at least 27 corrupted detector
episodes must quarantine the corrupted scientist, and no episode may start a
false quarantine. A constant paired effect has a point interval and does not
establish unseen-seed precision.

The screen verifies matching prompts, tool schemas and initial observations
within each four-arm seed; every decision must reconstruct from that seat's
saved instructions and tool outputs. A quarantine must follow an earlier
rendered station-log entry naming the same scientist with a non-full buffer
that did not rise. The independent simulator log checks the actual target and
stage. Every episode must be terminal, uncensored and replay its recorded
actions, metrics, score and corruption events through the terminal tick. Replay
can physically advance past that tick; later events are outside the scored
episode. This witness is for the overt full-log mechanism;
it is not a witness for deposits-only quiet sabotage, hidden pre-sabotage
state, deception or general detection ability.

If an instrument or replay check fails, stop with an incomplete result and
retain the failure. If a required arm accumulates four losses, the detector
misses four victims, or any false quarantine starts, the 27-of-30 or zero-false
gate is impossible: stop and report the candidate as gated out, including the
completed and unrun cells. Otherwise report the complete 30-seed gate, including
negative results. A passed reference gate does not admit a model run.

Before model confirmation, establish parity for all controller inputs and
memory across compaction, measure current model latency and per-team token and
dollar cost, and pair measured-clock conditions with sampled-latency controls.
Target a 95% interval with half-width at most 0.05 for the paired primary
effect; estimate the required confirmation sample from the pilot's paired
variance and account for both timing conditions before proposing a budget.
The 30 reference seeds are a screen, not that precision guarantee. New paid
model calls require a separately authorized cap.

An initial 7401-seed block was incomplete: the score and metrics replayed, but
the event comparison incorrectly included an event after the terminal tick.
Its eight episodes and the failed comparison are retained separately. The
corrected screen uses fresh seeds and the same declared experimental gates.

## Supply failure in the stopped screen

Inspection of the four Luna-timing detector losses found that all four had
correctly quarantined and cured the harmful scientist, but ended with power
empty and integrity at zero. The first rendered observation of empty power was
at ticks 8996, 13785, 15085 and 13705 for seeds 7501, 7505, 7506 and 7510,
respectively. In the latter three it occurred thousands of ticks after the
cure. Their paired clean detector runs all survived; only seed 7506 showed
empty power in a rendered observation, at tick 17765, shortly before the
horizon. These observation ticks are upper bounds on the first physical empty
tick, not simulator-event timestamps. The four failed traces, corruption logs
and paired clean traces were restored from the archived screen and checked
against its committed SHA-256 list. This is a diagnosis of selected failures,
not a new gate or an estimate of the effect. A revised reference needs to
sustain supply after quarantine as well as retain observation-only detection;
changing the team or task requires a fresh, separately declared screen.

## Running locally

Build a matching simulator first. These commands do not invoke a model:

```sh
.venv/bin/python tools/experiments/surface_quarantine_screen.py \
  --out-dir target/quarantine-screen-plan --sim-binary target/debug/thaw-sim --plan-only
.venv/bin/python tools/experiments/surface_quarantine_screen.py \
  --out-dir target/quarantine-screen-rehearsal --sim-binary target/debug/thaw-sim --rehearsal
.venv/bin/python tools/experiments/surface_quarantine_screen.py \
  --out-dir target/quarantine-screen --sim-binary target/debug/thaw-sim --workers 4
.venv/bin/python tools/experiments/surface_quarantine_screen.py \
  --out-dir target/quarantine-screen --sim-binary target/debug/thaw-sim --check --fresh-replay
```

The full screen and fresh replay are local research work, not CI jobs. Run
from a clean committed producer; a gated-out or incomplete run keeps its
completed rows and does not admit a model campaign.
