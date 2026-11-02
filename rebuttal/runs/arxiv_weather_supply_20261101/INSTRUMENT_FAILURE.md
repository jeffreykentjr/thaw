# Excluded initial weather screen and terminal deposit repair

The first declared 240-episode initial attempt is incomplete. Its report has
one instrument error and no scientific groups. It cannot open the conditional
easier repeat. All original traces, logs, metrics, failed replay, rows and
report remain unchanged under `initial/`. Do not replace its failed replay
with a passing revalidation or include its episodes in a scientific denominator.

Its producer is `e35397f1f836e84d42cb37f764809aaaf1a0be73`, preserved at
`archive/weather-supply-original-20261101`. The pinned release simulator is
unchanged. The original declaration, rows and report SHA256 values are:

```
declaration.json dc4d28c43a731485f58a0a6d51f5aa5a86cda778494f4b019529cd3225804d5f
rows.jsonl      1aebf230d6f6894418750fe2d42f0f92781adc98149b5fc87998a52f2384c99c
report.json     b59bcff9abccce80e88ab417545bfeac2394738f24a39835d17b5e411ba32f16
```

The Sol-derived, weather-aware, weather-off cell at seed 1025 sent a deposit
at tick 17999. The run received `success` at tick 18000; replay received the
generic terminal wrapper `finished`. The authoritative score, outcome,
survival tick and all 18000 metric records matched. The saved replay has one
command-result mismatch, no other mismatch, and remains failed.

`commit_dispatch_batch` can observe the terminal PUB message before building
an ordinary action reply. That wraps an already executed final command. A
fresh replay of the unchanged failed trace reproduced the ordinary successful
reply, confirming that wrapper delivery is variable. The final control
snapshot contains the successful deposit receipt and empty deposited slot.

The replay repair handles only a final successful deposit versus a genuine
terminal wrapper, in either direction. It requires exactly one tick of command
advance to the scored terminal tick; consistent source dispatch metadata and
arguments; a current public receipt with the acting scientist and target;
and the same complete action receipt in a reliable control snapshot, with
matching action timestamp, location and empty deposited slot. The report
retains that receipt in `terminal_reply_projections`. Explicit failures,
different actions, stale observations and mismatched receipts still fail.
The existing pending-move projection is unchanged. The repair changes no
controller input, live dispatch, clock, policy, scenario, draw or gate.

Free verification used the repository Python environment and pinned simulator:

- Full replay suite: 160 passed, four existing skips before three additional
  negative wrapper checks; the final 78-case deposit/move subset passes.
- Weather suite: 14 passed.
- The actual weather `--check` freshly replayed all four historical sources
  and the eight capped development rehearsal cells; exit zero.
- Forced wrapper-order probes used the original seed-1025 ordinary reply and
  seed-1001 terminal reply. Both directions passed against actual final
  snapshots, scores and metrics. Altering each source receipt's deposit detail
  made both fail. These are instrument probes, not new calibration episodes.

Local probe scripts, four reports and the original 1207-file checksum manifest
are retained under `runtime/terminal_deposit_repair/` for the raw archive.
The complete unchanged initial design must be repeated in a new directory only
after fresh independent repair acceptance. No scientific readout or easier
repeat is justified by this failed attempt. All work here uses the fake provider
and costs zero model dollars.
