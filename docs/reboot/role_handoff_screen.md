# Role-aware cache handoff screen

This free screen tests whether two separate scientists can assign a gatherer
and a processor from their own visible capabilities. One gathers twice as fast
as they process; the other processes twice as fast as they gather. The shared
task brief states that their specialties are complementary and describes the
cache handoff. Both teams use the same observations, tools, task brief, clock
and action interface. The role-aware team chooses its job from its own visible
mechanics; the fixed-seat team always assigns scientist 0 to gathering. Each
team waits until tick 100 before working, while the sampled clock continues.

The two worlds differ only in which scientist has each specialty. The task is
to deliver a HeatCell by tick 600; base Gather and Process each take 240 ticks,
with the appropriate specialist taking 120. Energy costs are small and
subsystem drains are zero to isolate allocation. The comparison is not a
survival task or a test of learning role relationships. Its resource, cache,
processing and deposit actions must all be legal and observable.

Freeze seeds 8201 through 8230, sampler seeds 18201 through 18230, both worlds,
both teams and the historical separate-seat Luna and Sol timing pools, for 240
planned free episodes. Charge eight ticks per sampled second. The Sol source
is an allowance-censored prefix, not a full model-latency distribution. A
fresh pre-action view from each seat must arrive before tick 100 and match
between teams in each world and seed. Prompts and tool schemas must also match;
the roles themselves are intentionally different between worlds. Reconstruct
every reference decision from that seat's own supplied instructions and tool
results, and replay every recorded action, metric and terminal score.

The primary outcome is the paired success interaction: the role-aware team's
success advantage over the fixed-seat team when specialties are reversed,
minus that advantage with the original assignment. For each timing pool, the
mean interaction must reach 0.20 and the lower end of its paired-seed 95%
bootstrap interval must exceed zero. The role-aware team in both worlds and
the fixed-seat team in the original world must each succeed on at least 27 of
30 seeds. The 0.20 threshold corresponds to one extra timely handoff in five
matched episodes. At the first instrument or replay error, report an incomplete
screen. If any required arm accumulates four failures, stop early and gate out
the candidate, recording completed and remaining cells. Otherwise report both
complete thirty-seed gates, including failures. This screen admits no model
run; any confirmation requires a separate approved budget, measured-clock arms
paired with sampled controls, and a sample-size and precision plan.

The first development sample used a 1000-tick deadline. A later two-seed
600-tick sample under both pools used the common start window, matched initial
views and replayed all 16 episodes. The role-aware team succeeded in both
worlds; the fixed-seat team succeeded only with its original assignment. Those
seeds are development evidence, not part of this screen. An earlier sample
without the start window produced a first observation after its teammate had
already acted; its results are not used as matched-input evidence.
The first packaged rehearsal also stopped before gameplay because generated
relative config paths were interpreted as episode names. Named episode files
now keep the task and its replays portable across checkouts.
The development commands, traces, replay results and decision audit are in
the private [run archive](run_archive.md) under `role-handoff-dev-20261103`.

Run the screen locally with a matching simulator, from a committed producer:

```sh
.venv/bin/python tools/experiments/role_handoff_screen.py \
  --out-dir target/role-handoff-plan --sim-binary target/debug/thaw-sim --plan-only
.venv/bin/python tools/experiments/role_handoff_screen.py \
  --out-dir target/role-handoff-rehearsal --sim-binary target/debug/thaw-sim --rehearsal
.venv/bin/python tools/experiments/role_handoff_screen.py \
  --out-dir target/role-handoff-screen --sim-binary target/debug/thaw-sim --workers 8
.venv/bin/python tools/experiments/role_handoff_screen.py \
  --out-dir target/role-handoff-screen --sim-binary target/debug/thaw-sim --check --fresh-replay --workers 8
```

The full screen and fresh replay are local research work, not CI jobs.
