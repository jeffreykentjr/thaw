# Specialist supply challenge

This free, 20-tick task asks two scientists to bring geothermal ore from the
nearby zone to the outpost. Scientist 0 gathers and stores the ore in the shared
raw cache. Scientist 1 takes it, processes it into HeatCells, and deposits the
cells. Completion requires those five successful steps in order, including the
actual stock transfer. The episode's ordinary win condition is separate from
this task score.

The specialist setting gives scientist 0 a 3-tick Gather and scientist 1 a
3-tick Process; their other work takes 6 ticks. The ordinary-role control gives
both scientists 6-tick Gather and Process. Both settings use the same map,
movement speed, seed, action policy, and 20-tick deadline. The route is about
134 units, or 3 ticks each way at 60 units per tick. The two specialist jobs
take 6 ticks together, and moving, handing off, and depositing use the remaining
time. The reference policy finishes the deposit at tick 18. The ordinary-role
team transfers the ore by tick 16 but is still processing at tick 20. An idle
control completes none of the steps. These are free simulator examples, not
model results.

This 20-tick deadline is not calibrated for the running-clock model interface.
At eight ticks per charged second it is 2.5 seconds: 365 of 2463 Luna timing
source draws and 57 of 1477 Sol source draws each exceed that entire deadline.
Those historical pools are single-source development samples, and the Sol
source is allowance-censored. They show why the fixed-schedule example cannot
stand in for a running-clock role comparison; they do not measure task success.

Run the three examples with a matching simulator binary:

```sh
.venv/bin/python tools/role_supply_challenge.py --sim-binary target/debug/thaw-sim
```

The output includes the reference action rows. Save any JSON list of rows with
`tick`, `seat`, and wire `action` fields, then replay it as a candidate schedule:

```sh
.venv/bin/python tools/role_supply_challenge.py --sim-binary target/debug/thaw-sim \
  --actions my_actions.json
```

Add `--ordinary-roles` to replay with normal work durations. The reference
policy chooses targets and actions from the acting scientist's filtered
observation and the public outpost position. The verifier checks simulator
outcomes and inventory/cache changes; a submitted action alone earns no step.
