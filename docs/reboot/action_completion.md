# Build and repair action completion

Build and Repair now consume their submitted command when the in-flight action
completes. A new command is required for another build or another 25% repair;
repair still consumes one material at the start and charges energy at
completion. A completed Build or Repair retains its success result instead of
silently starting again and overwriting the result on a later failure.

Previously, a single Repair command could start another repair after completion,
consume more material and keep repairing without another controller decision.
Build similarly retried after completion and could replace its success with a
spacing failure. The regression submits one command, advances beyond multiple
completion windows, verifies the single result and material use, and then
checks a second explicit repair. The existing behavior of Repel is different:
its order intentionally repeats contributions until interrupted or the creature
leaves, and a separate regression keeps that behavior.

This corrects the simulator's action semantics. Historical traces and snapshots
that contain Build or Repair must use their recorded simulator; they should not
be silently replayed with this revision. The committed determinism witnesses
remain required and must not be re-recorded as part of this change.
