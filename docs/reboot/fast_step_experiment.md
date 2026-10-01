# Fast stepping on request, 2026-09-28

The question was why the Python training interface stepped the simulator at only about 250 world ticks per second per simulator copy, and how much of that was cheap to recover. The experiment found two causes and a third smaller one. All three fixes are now the default behavior; this page records the design and the measurements.

## What changed

### 1. Stepping on request runs the requested ticks at once

Before, a simulator started with `--manual-step` let the engine's fixed-timestep timer release one tick per millisecond, so a request for 16 ticks took at least 16 ms however cheap the ticks were.

Now the simulator serves each `advance_ticks` request by running exactly the requested ticks, back to back, in the same pass of its loop that received the request:

- The engine's fixed-timestep loop is taken out of the main schedule in this mode (`use_manual_step_clock` in `thaw-sim/src/main.rs`), so the engine timer never runs a tick on its own.
- An Update system, `run_requested_ticks`, runs the whole tick pipeline once per pending tick, right after the control handler and the snapshot and restore handler. The per-tick systems are unchanged and run once per tick, in the same order.
- It runs at most 64 ticks per pass. A longer request continues in the next pass, so control requests are still answered while it runs.
- Between requests the loop sleeps on the control socket (`manual_step_runner`) instead of a fixed 1 ms timer. A request wakes it at once, and an idle simulator uses no CPU. The sleep is bounded at 1 ms, so the housekeeping that runs every pass (re-sending the final score after the episode ends, the spectator header) keeps its old timing.
- Snapshot and restore are unchanged: they run between ticks and are refused while requested ticks are pending. A request that runs past the end of the episode runs all its ticks, as before.
- The observation and global-state sockets now queue up to 100,000 messages per subscriber (the library default was 1,000), because a long request publishes its ticks in one burst instead of one per millisecond.

The in-game length of a tick is unchanged, so this changes only how fast requests are served, not the game. Continuous and real-time modes are unchanged.

A first attempt kept the engine timer with a one-microsecond timestep. That was about 100 times slower, because the timer's catch-up loop runs thousands of empty passes per frame.

### 2. Several ticks per step in the Python interfaces

`ThawMultiSeat(ticks_per_step=k)` advances `k` ticks per `step()` and returns the observations of the last tick; the default is 1, so existing code behaves as before. The Gymnasium and PettingZoo adapters and the batches take the same constructor argument and pass it through. `openreward/PYTHON_API.md` documents it, including that anything a scientist sees on one tick only (a delivered message, a receipt, an event) is not in the returned view when it happened on an earlier tick of the step.

### 3. Observations only for the ticks a controller reads

`advance_ticks` takes an optional `observe` field. With `"last"`, the simulator still builds every tick's observations, so the world, the perception noise stream, the per-tick queues, the global state, the spectator stream and the logs are exactly as before, but it publishes only the last requested tick's observations, plus every tick from the one the episode ends on. Without the field, or with `"every"`, every tick publishes, as before. The Python binding asks for `"last"` when `ticks_per_step` is above 1. Other clients, including the model-driven harness and the determinism witness, do not send the field and are unaffected. `docs/api.md` documents the field.

## Where the time goes

Profiled with the macOS `sample` tool on one simulator copy at 64 ticks per step (release build, base supply scenario):

- **Building and publishing observations.** With every tick published, the observation system took about 35 percent of the simulator's tick time; with only the last tick published, about 11 percent. Skipping the publishing saves roughly 9 of about 36 microseconds per tick inside the simulator. Building the observations cannot be skipped cheaply, because it draws from the perception noise stream and drains per-tick queues.
- **The larger saving is on the Python side.** The bridge parses every observation's JSON in a background thread, which competes with the controller for the Python interpreter. End to end, publishing only the last tick raised one copy from about 8,500 to 13,400 ticks per second at 16 ticks per step, and from about 13,500 to 24,600 at 64 ticks per step (short runs, same machine and load as below).
- **The largest remaining simulator cost is reading the action socket.** Each tick polls the action socket for new commands, and on this platform every poll is a system call inside the messaging library. That is about 15 microseconds per tick, 40 to 45 percent of the simulator's tick time.
- **At 16 copies and one tick per step the limit is the Python process.** One Python process drives every copy from threads, and all of them share one interpreter, so 16 copies are no faster than 4 at one tick per step.

## Correctness

- `thaw-sim/src/snapshot_tests.rs` checks that one request for 100 ticks leaves the world byte-identical to 100 one-tick requests, that the engine timer runs no tick on its own, that a pass runs at most 64 ticks, and that `observe: "last"` publishes only the last tick and every tick from the end of the episode while leaving the world unchanged.
- `openreward/test_python_api.py` checks through the Python binding that eight-tick steps and one-tick steps with the same commands give identical world snapshots and final observations, that a multi-tick step returns at the terminal tick, and that only the last tick of each step is published.
- The Gymnasium and PettingZoo adapters pass the official environment checkers with `ticks_per_step=4`.
- The determinism witness passes against all seven committed references, every condition, with the release build (`tools/engine/witness.py --check` on each file in `docs/reboot/witness/`), and the two-condition form CI runs passes with the debug build. The witness drives the simulator through the unchanged every-tick path, so it checks that running a request's ticks back to back leaves every replay identical.
- `cargo test --workspace`, the smoke test, the validation suite and both Python tiers CI runs pass locally (macOS, debug build).

## Measurements

`tools/bench_headless.py`, release build, `level0_1x`, seeds 7, 11, 13 and so on, 1,920 ticks per copy, two repetitions each, empty commands every step. The numbers are aggregate world ticks per second across all copies. "Before" is the build without these changes (the one-tick-per-millisecond pacing, with the ticks per step taken from the experiment's environment switch); "after" is this change.

Hardware: Apple M3 (4 performance and 4 efficiency cores), 24 GB memory, macOS 26.5. Paid model runs and other agents' builds and tests were running on the machine at the same time (load average between about 4 and 11), and the "after" runs at 4 and 16 ticks per step last under two seconds, so treat the numbers as indicative.

| Copies | Ticks per step | Before, per repetition | After, per repetition | Before, mean | After, mean | Speedup |
|---:|---:|---|---|---:|---:|---:|
| 1 | 1 | 275, 252 | 1,233, 1,216 | 263 | 1,224 | 4.6x |
| 1 | 4 | 614, 569 | 4,191, 4,266 | 591 | 4,229 | 7.2x |
| 1 | 16 | 862, 845 | 11,457, 12,075 | 854 | 11,766 | 13.8x |
| 4 | 1 | 852, 823 | 2,178, 2,163 | 838 | 2,170 | 2.6x |
| 4 | 4 | 1,978, 1,994 | 8,068, 7,972 | 1,986 | 8,020 | 4.0x |
| 4 | 16 | 3,205, 3,201 | 18,292, 21,402 | 3,203 | 19,847 | 6.2x |
| 16 | 1 | 1,557, 1,417 | 2,019, 2,012 | 1,487 | 2,015 | 1.4x |
| 16 | 4 | 3,804, 3,677 | 7,452, 7,527 | 3,741 | 7,489 | 2.0x |
| 16 | 16 | 6,718, 6,849 | 23,404, 22,824 | 6,783 | 23,114 | 3.4x |

Against the old default of one copy at one tick per step (263 ticks per second), one copy at 16 ticks per step is now about 45 times faster, and 16 copies at 16 ticks per step about 90 times faster.

## Next steps, in order of payoff

1. **Run many worlds in one process,** called directly from Python with no sockets, filling NumPy buffers. The 16-copy results show that one Python process driving many simulator processes over sockets is now the limit. This is the path to tens of thousands of steps per second per machine.
2. **Read the action socket once per request instead of once per tick.** It is the largest remaining cost inside the simulator. It changes on which tick an action that arrives in the middle of a request lands, so it needs its own determinism argument and a witness run.
3. **Use the compact binary format for observations** in the Python bridge instead of JSON.
4. **An accelerator version of the simple tier** for GPU-scale training (future work).
