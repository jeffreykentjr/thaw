# I6 first headless batch slice

Status: first implementation slice, 2026-09-27. `ThawBatch` runs separate
manual-tick simulator processes behind the I5 Python binding. Every batch
step validates all seat commands before dispatch, then steps the independent
instances concurrently and returns their transitions in slot order. It uses
no viewer and no model. A free test compares two batched seeds against two
separate runs, including their complete filtered observations at ticks 1 and
2. The test also checks that one invalid seat prevents every dispatch.

The follow-up `step_active()` lets surviving slots continue after another
slot terminates. The original `step()` still requires every slot active.
Terminal slots keep their last filtered transition and authoritative result
until `reset_slot()` gives them a new seed and starts a fresh process. A
nonempty terminal-slot command is rejected before other slots advance. A
free mixed-horizon test compares each full batch transition with an
independent single-instance run through termination, survivor steps, and
one slot reset.

`tools/bench_headless.py` measures cold startup, aggregate sim ticks per
wall second, and sampled controller-plus-sim RSS. Its JSON report includes
the sim binary and source/effective config SHA-256 values, seeds, Python API
version, measurement script hash, host CPU and platform, actual completed
steps and terminal status. RSS is sampled at reset and after each batch step;
shorter peaks may be missed. The free local sample is
`i6_headless_sample_2026_09_27.json`: a 300-step, no-command workload on
`level0_1x` with debug sim SHA-256
`83f2936d39b1716685931207e97c0f12bd5cb60cf09acf2b9557f98944baeb43`.

| Instances | Aggregate sim ticks/s | Cold startup | Sampled peak RSS |
|---:|---:|---:|---:|
| 1 | 314.896 | 0.264 s | 70.934 MiB |
| 2 | 619.117 | 0.267 s | 110.664 MiB |
| 4 | 975.894 | 0.269 s | 191.918 MiB |

These are sequential measurements on one 32-logical-CPU workstation while
other local work was running. They describe this workload and host only. The
sample is too short for a stable regression budget or a comparison with other
simulators. Each instance has its own bridge and simulator process, so its
memory use grows with the batch. Distributed execution, automatic resets,
and broader scenario/team-size curves remain later I6 work. No paid
controller or benchmark admission is involved.
