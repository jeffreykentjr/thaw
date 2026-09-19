# The controller is told two different tick rates, and asked to budget in seconds

Date: 2026-09-13. Found while checking what the reproduction appendix should say
about the simulator's tick rate. It affects every model cell run under a running
clock, which is the paper's main result, so it is written up rather than left in
an appendix footnote.

## What the controller is told

Read from the `system_prompt` recorded in the trace header of retained episodes,
and from the `sim_time` field of every observation payload in the same episodes.

| setting | the prompt states | every payload implies | disagreement |
|---|---|---|---|
| own-latency clock, charge rate 8 | 8 ticks per second, 0.125 s per tick | 2 ticks per second, 0.5 s per tick | 4x |
| own-latency clock, charge rate 16 | 16 ticks per second, 0.062 s per tick | 2 ticks per second, 0.5 s per tick | 8x |
| assigned-latency clock, rate 8 | 8 ticks per second, 0.125 s per tick | 2 ticks per second, 0.5 s per tick | 4x |
| assigned-latency clock, rate 2 | 2 ticks per second, 0.5 s per tick | 2 ticks per second, 0.5 s per tick | none |
| stopped clock | no rate stated | 2 ticks per second | not applicable |

`sim_time` is `tick / 2` in every payload measured, whatever the charge rate, and
the 2 is `llm_agent.py`'s default `--tick-rate`, which `run_level_matrix.py`
never overrides. The prompt's figure is the charge rate, which is a different
quantity: the ticks of world time charged per second of thinking.

The initial observation embedded in the system message carries the same
`Sim Time 0.5s` header under all three clock settings, so even with the clock
stopped, where no rate is named anywhere, the controller is handed a seconds
figure with nothing to interpret it by.

## Why it matters

Under both running clocks the prompt ends its latency paragraph with "Balance
deliberation against the simulated time it consumes." It asks the controller to
reason in simulated seconds and hands it two incompatible conversions to do it
with. The rulebook that `get_rules` serves does not invite it: that document is
entirely in ticks and contains no seconds, no Hz and no `sim_time`.

The assigned-latency run group at charge rate 2 is the one clocked setting where
the two figures agree, by coincidence rather than design.

## What it does and does not affect

It does not touch the measurements. Every quantity the paper reports is in ticks:
survival is ticks survived over the horizon, the command gap is ticks between
commands, the tolerance is in command-gap ticks. The world's own accounting never
passes through `sim_time`.

What it touches is the controller's information, under exactly the setting the
paper's main result measures, and the direction is against the model. Worked
through at charge rate 8: the prompt prices a second of thinking at eight ticks,
which is the true charge, and the seconds field prices a tick at half a second,
so a controller reading a runway of 75 ticks off the field calls it 37.5 seconds
and, at a turn of about 1.5 seconds, believes it has some twenty-five turns
left. It has six. A controller budgeting from the field over-deliberates and
burns world time it thought it had, so any effect is to understate a clocked
model's survival rather than to flatter it.

## Does any model actually convert?

Searched over every controller trace on disk, retained and excluded.

**The field teaches a rate, and this is observed.** Eight turns across two
excluded Nemotron batches convert ticks into seconds, and every one of them
converts at two ticks per second. All eight are under the stopped clock, where
the prompt states no rate anywhere, so `sim_time` is the only place the number
two could have come from. Two examples, both from
`nemotron_E160S130B50_paused`: "Power buffer is extremely low at 0.737/50. With
power drain rate of 0.00984/tick, it will empty in about 75 ticks (~37.5 sim
seconds)", and "it will empty in about 32 ticks (~16 seconds sim time)". The
field is not an inert label: it is read, and it teaches the runner's rate rather
than the charge rate.

**The eight conversions are evidence that the field is read, and not evidence
that anyone was harmed.** Every one of them is under the stopped clock, which is
the setting where thinking costs nothing, so a controller converting wrongly
there pays no penalty for it. In the setting where the error can cost something,
a running clock, there is not one tick-to-second conversion anywhere on disk,
retained or excluded. Do not let these two facts be read as one: the harm is
available and unobserved, and the place it was observed is the place it is free.

**The negative result is weaker than a turn count makes it sound, and is not
usable for the models the limitation is mostly about.** Of the 889 visible-text
rows across retained batches, 855, which is 96 percent, come from a single batch
of the open model. The remaining 34 are scattered one to seven rows each across
sixteen GPT-5.6 and Luna batches, and under the stopped clock GPT-5.6
contributes three rows in total. Seven retained batches have no traces on this
machine and all seven are the re-run batches of the open model, which is the
family that produced every conversion found. The honest reading is not that the
OpenAI models did not convert; it is that for them we cannot see. The paper
therefore states the defect and its direction and claims no negative result.

**Over the retained runs the count is exact and the bound is weak.** Of 45
retained batches, 38 have traces on this machine: 307 traces, 117,666 rows, 889
of them carrying any model text. Over those 889 rows there are no tick-to-second
conversions, no rate words at all, and no use of "second" as a unit of time; the
17 rows containing the word all mean the ordinal. One row mentions `sim_time`,
in `nemofill_lat` at charge rate 16, where the model reads back "tick has
advanced to 68 and sim_time to 34.0s", which is half a second per tick against
the 0.062 its own prompt states. It restates the figure and does not act on it.

The caveat that limits all of this: 889 rows is under one percent of all rows,
and which turns leave visible text is not random. It depends on whether the
provider returned a reasoning summary at the effort setting used. The count is
exact over what is visible and a weak bound on what the models did.

One further confusion, scoped separately because it is not this defect: in the
assigned-latency batches at charge rate 2, the one clocked setting where the two
figures agree, a model spends two turns failing to compose the stated rate with
the compressed time scale and moves on without resolving it. Those batches are
excluded for a different reason.

## What was done

Disclosed rather than fixed. Re-running every clocked cell with a consistent
rate is not possible before the deadline, and the defect cannot be corrected
after the fact because it is in what the model read. The paper states it in the
limitations beside the resource-quality finding, which is the same shape: the
controller is handed a number whose meaning is wrong or unexplained. The
reproduction appendix prints no rate at all and describes the time base in
ticks, for the same reason.
