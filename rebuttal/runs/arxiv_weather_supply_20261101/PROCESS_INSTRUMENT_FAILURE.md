# Excluded easier weather attempt and terminal processing repair

The sole easier preset completed 240 episodes but has one instrument error.
Its report is incomplete, has no scientific groups and admits no model work.
All originals remain unchanged under `easier/`. These episodes are excluded;
do not replace the failed replay or report with a passing revalidation.
This is the declared preset's first instrument attempt, not a valid failed
reference gate or permission for further tuning.

The producer is `5e859586cabe9c9d57702e8b77a86d124ca6b0d4`, preserved at
`archive/weather-supply-easier-original-20261101`. The pinned release simulator,
policies, scenarios, timing pools, draws, seeds, observations and gates are
unchanged from the accepted initial design and declared easier preset.
Original SHA256 values are:

```
declaration.json 05008966a4bc5bfc2228db801143a2f035ef0d39b5a755b373ed6c65b5f4498e
rows.jsonl      96482e76f53fc5e1cfbcf35484e9ac864f235b31397d5fe2f180d3cffbd0333e
report.json     ad5ad241c3d610b8d0f58cf4c687842229147dd7ebc50dfbdfe135d160a69e98
```

A checksum manifest binds all 1207 original files and has SHA256
`321b2c3b48dd971c29b4d35e57b26bbf3aa79e6c4629a6cab3ba63a749764a58`.
It and the diagnostic evidence are retained under
`runtime/terminal_process_repair/` for the raw archive.

The weather-aware, weather-on Sol-derived cell at world seed 1117 sends
scientist 1's `process(input_slot=0, station=0)` at tick 17999. The run receives
`finished` at tick 18000; replay receives `started`. All 378 commands land at
the same 375 ticks. Score, outcome, survival and all 18000 metric records match;
the one reply mismatch leaves the original replay failed. No scientific
readout is reported from this incomplete attempt.

The source's current public receipt and the replay's reliable control snapshot
both show processing starting at tick 18000 with 30 ticks remaining. The saved
ongoing action and command buffer contain the exact input slot, station and
material flag. Terminal PUB delivery can wrap that final started action before
or after an ordinary reply is built, as in the earlier deposit failure.

The repair admits only `started` versus `finished` for this final processing
case, in either direction. It shares the existing deposit receipt checks for
one-tick advance, genuine terminal score, source dispatch, actor, arguments,
current public receipt and matching complete snapshot receipt. Processing also
requires the command buffer and ongoing action to match every processing
argument, including material mode and optional recipe ID; the current start
timestamp; positive remaining duration matching the receipt; and the same
nonempty input item and quantity. Explicit failures and different actions,
arguments, actors, ticks, receipts or processing state still fail. Deposit and
pending-move behavior remain covered by their existing tests. No live harness,
controller, physics, clock, gate or scientific cell changes.

Free verification uses the repository Python environment and pinned release
simulator. The full replay suite passes 260 tests with four existing skips.
Forced ordinary/terminal wrapper probes of the actual retained seed-1117 trace
pass in both directions; changing its public receipt detail makes both fail.
Those probes retain independent score and metric comparisons and are instrument
checks, not additional calibration episodes. The weather suite passes all 14 tests. Full source and eight-cell rehearsal
verification also passes, with fresh command, score and metric replay. The
unmodified originals still match all 1207 checksums after these probes.

The complete unchanged easier 240-episode design must repeat in a new directory
only after fresh independent repair acceptance. Bind the same accepted
`initial_repaired/` report, pools and preset. No new hosted model calls, changed
preset, additional tuning or calibration admission is authorized here.

The [fresh independent repair review](terminal_process_review.md) accepts
revision `6c7f84a9ba6f3dccc2754d2cff5a64d1367cfee7` for that unchanged repeat.
It independently ran the replay/weather suites, five complete retained-cell
replays and 104 real-snapshot probes, inspected all original cell references,
and verified all 1207 originals unchanged.

The source CI run `41356758502` failed its separate development-winnability
fixture at the 300-second command boundary while running three full-horizon
simulations beside another test file on the small host. The follow-up schedules
those three development worlds sequentially and prints any concrete row error.
Every world, seed, horizon, assertion and command timeout is retained. The
unchanged three-world test passes in 212.64 seconds with two-core CPU affinity
on the pinned debug simulator. This changes test scheduling only, not scientific
policies, input, instrumentation, design or gate. The failed CI log and local
check remain under `runtime/terminal_process_repair/`.

The owner subsequently clarified that full-horizon proofs are local-only.
The sequential fixture still took 671 seconds on the hosted runner, so scheduling
it differently was insufficient. It has been removed from the automatic list
and marked `local_validation`. Both pytest's default selection and the CI file
runner exclude that category. Regression tests verify exclusion even when an
environment option requests local validation, and fail a list containing only
local proofs rather than passing it silently. The unchanged full playthrough
remains available by explicit local selection. This supersedes the earlier
proposal to keep the sequential full proof in automatic CI.
