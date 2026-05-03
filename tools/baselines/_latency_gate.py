"""Global K-tick latency gate shared by heuristic_agent.py and dp_replay_agent.py.

The gate rate-limits the agent dispatch loop to one `send_action` per K
ticks across the whole agent population (silent gap, not Noop fillers --
sending Noop in the gap would overwrite an in-flight Gather/Move/Process
in the agent's ActionBuffer and cancel it). When `jitter_cv > 0` the
per-slot gap is drawn from `N(K, (cv*K)^2)`, rounded to int, clamped to
>= 1.

This file is internal to `tools/baselines/`; the leading underscore signals
that callers outside the baselines should not depend on its API.
"""

from __future__ import annotations

import random


class LatencyGate:
    """One-instance-per-run global K-gate.

    Usage in an agent loop::

        gate = LatencyGate(action_interval_ticks, action_interval_jitter_cv, seed)
        ...
        if gate.is_gated(cur_tick):
            advance_n = gate.advance_n_for_skip(cur_tick)
            # ... advance ticks, no dispatch ...
        else:
            # try to dispatch one agent's action
            if dispatched:
                gate.on_dispatch(cur_tick)

        # End of every iteration, even when nothing dispatched, so a missed
        # boundary doesn't make the loop spin on the same `next_dispatch_tick`:
        if dispatched_aid is None:
            gate.on_missed_boundary(cur_tick)

    `interval_K <= 1` disables the gate entirely (`is_gated` always False,
    `on_dispatch` and `on_missed_boundary` are no-ops). This mirrors the
    pre-existing semantics where `--action-interval-ticks 0` and
    `--action-interval-ticks 1` both meant "no rate limiting".
    """

    def __init__(
        self,
        interval_K: int | None,
        jitter_cv: float,
        seed: int | None,
    ) -> None:
        if interval_K is not None and int(interval_K) > 1:
            self.interval_K: int | None = int(interval_K)
        else:
            self.interval_K = None
        self.jitter_cv = max(0.0, float(jitter_cv or 0.0))
        # Jitter RNG is seeded from --seed; default 0 if --seed unset
        # (deterministic by default, no os.urandom path -- reruns are
        # reproducible by construction).
        self.rng = random.Random(seed if seed is not None else 0)
        # cur_tick must be >= this to dispatch. Initialized to 0 so the
        # very first dispatch at tick >= 0 is allowed.
        self.next_dispatch_tick: int = 0
        # Diagnostics: how many outer iterations were gated by the K-gate.
        self.rate_limit_skips: int = 0

    def is_active(self) -> bool:
        return self.interval_K is not None

    def is_gated(self, cur_tick: int) -> bool:
        """True iff a dispatch attempt at `cur_tick` should be skipped."""
        if self.interval_K is None:
            return False
        return cur_tick < self.next_dispatch_tick

    def advance_n_for_skip(self, cur_tick: int) -> int:
        """When gated, how many ticks to advance to reach the next slot."""
        if self.interval_K is None:
            return 1
        return max(1, self.next_dispatch_tick - cur_tick)

    def draw_gap(self) -> int:
        """Sample one slot's gap. Honors interval_K and jitter_cv."""
        if self.interval_K is None:
            return 1
        if self.jitter_cv <= 0.0:
            return self.interval_K
        std = self.jitter_cv * self.interval_K
        return max(1, int(round(self.rng.gauss(self.interval_K, std))))

    def on_dispatch(self, cur_tick: int) -> None:
        """After a successful dispatch at `cur_tick`, set the next slot."""
        if self.interval_K is None:
            return
        self.next_dispatch_tick = cur_tick + self.draw_gap()

    def on_missed_boundary(self, cur_tick: int) -> None:
        """When the K-boundary passed without a dispatch (no idle agent
        could act this slot), draw the next gap so we don't spin on the
        same boundary forever.

        Caller should invoke this when its outer iteration finished
        without dispatching anything but `cur_tick` is at-or-past the
        boundary. The `is_active()` and tick-bound checks are inside
        this method so callers can call it unconditionally.
        """
        if self.interval_K is None:
            return
        if cur_tick < self.next_dispatch_tick:
            return
        self.next_dispatch_tick = cur_tick + self.draw_gap()

    def note_skip(self) -> None:
        """Increment the gated-iteration counter for diagnostics."""
        self.rate_limit_skips += 1
