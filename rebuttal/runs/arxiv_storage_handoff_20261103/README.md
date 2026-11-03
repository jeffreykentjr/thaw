# Timed shared-cache handoff candidate

This candidate tests a concrete storage decision for two separate scientist
controllers. One scientist gathers geothermal ore and puts it in the shared
outpost cache; the other withdraws it, processes it into HeatCells and delivers
one. The paired worlds differ only in whether cached raw stock loses one unit
on every thirtieth global tick. Carried material does not use that cache rule.
The scenario runs for 1,000 ticks and scores delivery at the end.

The local geothermal site has one nonrenewing five-unit harvest, so repeated
local trips cannot replace stock lost in the cache. The public-input reference
uses that site for its handoff. Its partner watches the
observed cache, withdraws when it sees a loss or after a short observation
window, and finishes the delivery. The matched delayed reference uses the same
collector but waits until tick 300 before trying to withdraw. Both use the same
model-facing tools and instructions. The delayed policy is an intentionally
simple scheduling control, not a claim about how people or models behave.
The watch policy is not a general-purpose controller.

A local four-cell development probe with a fixed 1,500 ms charge per decision
at eight ticks per second completed and replayed: both teams delivered with no
spoilage, the watching team delivered with spoilage, and the delayed team did
not. The watching team saw a stock decrease before withdrawing in that case.
These four cases select a candidate; they do not establish calibration.
The [full local proof](../../../tools/experiments/test_storage_handoff_winnability.py)
runs the unchanged episodes with legal public-tool actions and exact replay.
It is marked local-only and is excluded from CI.

Before any model run, freeze a fresh-seed screen with both separate-controller
historical timing pools, both policies and both worlds on the same seeds. The
primary outcome is delivery success; the paired interaction is (watch on minus
delay on) minus (watch off minus delay off). Require complete uncensored
outcomes and exact replays, at least 90% delivery for watch-on, watch-off and
delay-off, a mean interaction of at least 0.20, and a positive lower bound of a
95% paired-seed bootstrap interval. Identical paired effects produce a
degenerate empirical interval; that interval alone does not quantify uncertainty
about unseen seeds. A failure gates the condition out, and an invalid or
missing episode leaves the screen incomplete. Freeze seeds 4001
through 4030 for each timing pool; these are reference seeds, not model
confirmation. Require every spoilage-on reference episode to
show a public stock decrease before withdrawal or the terminal outcome. The
Sol pool comes from an allowance-censored prefix and does not establish its
full-episode latency distribution.

A 20 percentage point success difference is a consequential fraction of the
missions. A conservative distribution-free 95% interval with half-width 0.20
for the interaction bounded between -2 and 2 would require 738 independent
paired seeds by Hoeffding's inequality. That is a worst-case prospective
precision bound, not a paid-run authorization. Any model pilot needs its own
frozen sample and precision method, measured and matched sampled clocks, and
team token and dollar accounting.

The loss observation identifies spoilage in the development on-world before
the taking decision. A finite observation with no observed loss does not by
itself prove that spoilage is absent. A model inference claim additionally
needs a public statement of its candidate rules and an observation-only witness
under the selected timing conditions. No model or task admission follows from
this record.
