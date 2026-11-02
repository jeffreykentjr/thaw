# Public-input commander reference

`surface-commander` is a two-scientist scripted commander for supply tasks. It
uses only the system instructions and observations in the controller's own
tool history. It observes a scientist whose view is missing and otherwise
services the oldest view, breaking equal-tick ties by observation order. It
uses the same feedback supply logic as the separate-scientist reference.
`surface-commander-rotation` supplies the matched fixed-rotation control.
Neither controller receives the environment object or hidden state. The fake
provider supplies the effective model-visible conversation in both stateless
and chained modes, while retaining the original wire request for inspection.

These are development references, not model results or a calibrated
architecture comparison. The previous feedback mechanic remains gated out.
A short real-tool test reconstructs every command from the recorded inputs;
full-horizon development episodes are run locally, outside CI.

On the current release simulator, seed 9001 with the easier Level 0 setting,
both the commander and separate feedback teams survived 18,000 ticks under
both historical timing pools. On the tighter economy at seed 9002, the
commander lost at tick 15,147 under the Luna pool and won under the Sol pool;
the separate feedback teams won under both. The commander rotation controls
lost at tick 9,794 under both pools, while both separate rotation teams won.
Every run replayed its commands, score and metrics exactly. All commander
decisions were also reconstructed from their recorded public inputs. These
single-seed probes establish neither an architecture ranking nor the minimum
effect needed for model admission.

An initial fixed-delay control at seed 9003 charged every decision, including
Observe, 48 ticks centrally and 96 ticks per separate scientist. All teams
lost at tick 6,976. At seed 9004, the faster 12/24-tick setting let all four
feedback teams survive; each made 366 team commands. Their median team command
gaps were 37 ticks centrally and 48 ticks separately, despite matched counts.
These are synthetic delays, not measured model latency or monetary costs.

The local development invocations were `PYTHONPATH=. .venv/bin/python
~/Documents/scratch/thaw/target/commander-full-development.py`, and
the corresponding `commander-tight-development.py`,
`commander-naive-development.py`, `commander-controlled-development.py`, and
`commander-controlled-fast-development.py` in the same directory. They use
`run_observed_latency_reference.run_cell` with the release simulator, the
stated configurations and seeds, fake-provider calls and exact replay. Raw
development artifacts remain in `target/commander-*-development/`; they are
not a released dataset. The simulator SHA-256 is
`ff753b5b81391640af38643b115dfd9d917ce9e340d4d31ffcd6266acc75f808`.

A real comparison still needs a frozen task and successful reference gates,
practical measured-clock arms paired with sampled-latency controls, a
controlled-opportunity comparison, realized per-team and per-scientist
cadence, total team tokens and dollars in both comparisons, a precision plan,
and an authorized model budget. The historical timing pools alone do not
establish the latency of the current prompts.
