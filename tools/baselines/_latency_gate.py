"""Global K-tick latency gate shared by heuristic_agent.py and dp_replay_agent.py.

The gate rate-limits the agent dispatch loop to one `send_action` per K
ticks across the whole agent population (silent gap, not Noop fillers --
sending Noop in the gap would overwrite an in-flight Gather/Move/Process
in the agent's ActionBuffer and cancel it). When `jitter_cv > 0` the
per-slot gap is drawn from `N(K, (cv*K)^2)`, rounded to int, clamped to
>= 1.

This file is internal to `tools/baselines/`; the leading underscore signals
that callers outside the baselines should not depend on its API.

Truncation-bias caveat (A2, issue #184)
---------------------------------------
`draw_gap` clamps the Gaussian draw to `>= 1` via `max(1, ...)`. That
truncates the left tail, so the realized cadence diverges from the nominal
`(K, cv)` as cv grows. Measured against committed sweep data:

    nominal cv=1.00 -> realized cv ~0.79 at mean gap ~1.09*K (~16% clamped)
    nominal cv=0.75 -> realized cv ~0.67
    nominal cv<=0.50 -> faithful (clamp effectively never fires)

We deliberately KEEP the clamp rather than switching to a naturally
positive distribution (lognormal/gamma): existing seeded sweep runs and
`tools/baselines/test_latency_gate.py` depend on the exact clamped-Gaussian
sequence, and changing it would silently invalidate committed comparisons.
Instead the bias is made *visible*: the gate records the realized
inter-dispatch tick deltas seen at `on_dispatch` and reports
`realized_mean_gap` / `realized_cv` alongside the nominal `K` / `cv` (see
`result_metadata`). Downstream consumers should compare against the
realized values, not the nominal ones, whenever cv > 0.5.

K=0 / K=1 identity (A2, issue #184)
-----------------------------------
`interval_K in {None, 0, 1}` all disable the gate. This is correct BY
DESIGN, not a bug: a real K=1 gate draws a 1-tick gap, i.e. one dispatch
per tick, which is exactly the ungated baseline. So K=0 and K=1 are
genuinely indistinguishable in effect. This is surfaced in the run
metadata via `k0_k1_identical_by_design=True` so downstream readers do not
mistake the two columns for a measurable difference.
"""

from __future__ import annotations

import random
import statistics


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
        # Retain the caller's raw request so metadata can distinguish an
        # explicit K in {0, 1} (gate off by design) from K=None (no flag).
        self.requested_interval_K = interval_K
        if interval_K is not None and int(interval_K) > 1:
            self.interval_K: int | None = int(interval_K)
        else:
            self.interval_K = None
        self.jitter_cv = max(0.0, float(jitter_cv or 0.0))
        # Jitter RNG is seeded from --seed; default 0 if --seed unset
        # (deterministic by default, no os.urandom path -- reruns are
        # reproducible by construction). Surface the resolved seed in
        # metadata so silently-identical cv>0 reruns are diagnosable.
        self.jitter_seed = seed if seed is not None else 0
        self.rng = random.Random(self.jitter_seed)
        # cur_tick must be >= this to dispatch. Initialized to 0 so the
        # very first dispatch at tick >= 0 is allowed.
        self.next_dispatch_tick: int = 0
        # Diagnostics: how many outer iterations were gated by the K-gate.
        self.rate_limit_skips: int = 0
        # Realized-cadence instrumentation (A2, issue #184). We record the
        # actual tick delta between consecutive dispatches so the summary
        # can report the realized mean gap / cv, which diverge from nominal
        # (K, cv) both from the draw_gap left-tail clamp AND from real
        # busy-agent stalls (a boundary that passes with every agent
        # in-flight pushes the next dispatch later than K).
        self._last_dispatch_tick: int | None = None
        self._realized_gaps: list[int] = []
        self.dispatch_count: int = 0
        # How many times on_missed_boundary actually redrew a fresh gap
        # (boundary reached with nothing dispatchable). Previously invisible
        # in summaries; each redraw stretches the realized interval by K.
        self.missed_boundary_redraws: int = 0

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
        """After a successful dispatch at `cur_tick`, set the next slot.

        Also records the realized inter-dispatch gap (delta since the
        previous dispatch) for the realized-cadence diagnostics.
        """
        if self.interval_K is None:
            return
        if self._last_dispatch_tick is not None:
            self._realized_gaps.append(cur_tick - self._last_dispatch_tick)
        self._last_dispatch_tick = cur_tick
        self.dispatch_count += 1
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
        self.missed_boundary_redraws += 1
        self.next_dispatch_tick = cur_tick + self.draw_gap()

    def note_skip(self) -> None:
        """Increment the gated-iteration counter for diagnostics."""
        self.rate_limit_skips += 1

    # -- Realized-cadence diagnostics (A2, issue #184) --------------------

    def realized_mean_gap(self) -> float | None:
        """Mean realized inter-dispatch tick delta, or None if <1 gap seen."""
        if not self._realized_gaps:
            return None
        return statistics.fmean(self._realized_gaps)

    def realized_cv(self) -> float | None:
        """Realized coefficient of variation (stdev/mean) of the gaps.

        Returns None if fewer than 2 gaps were recorded (undefined stdev),
        0.0 when every recorded gap is identical (e.g. cv=0 -> gap==K).
        """
        if len(self._realized_gaps) < 2:
            return None
        mean = statistics.fmean(self._realized_gaps)
        if mean == 0:
            return None
        return statistics.pstdev(self._realized_gaps) / mean

    def result_metadata(self) -> dict:
        """Per-run cadence metadata for the summary RESULT_JSON.

        Reports nominal (requested) K/cv side-by-side with the realized
        mean gap / cv so downstream analysis can detect and correct for the
        draw_gap truncation bias and missed-boundary stretching. Safe to
        call whether or not the gate is active.
        """
        return {
            "scope": "global",
            "gate_active": self.is_active(),
            "requested_interval_k": self.requested_interval_K,
            "nominal_interval_k": self.interval_K,
            "nominal_jitter_cv": self.jitter_cv,
            "jitter_seed": self.jitter_seed,
            "realized_mean_gap": self.realized_mean_gap(),
            "realized_cv": self.realized_cv(),
            "realized_dispatch_count": self.dispatch_count,
            "missed_boundary_redraws": self.missed_boundary_redraws,
            "rate_limit_skips": self.rate_limit_skips,
            # K in {None, 0, 1} all mean "one dispatch per tick" and are
            # indistinguishable by design (see module docstring).
            "k0_k1_identical_by_design": True,
        }


class PerAgentLatencyGate:
    """Independent K-tick dispatch budget for each controlled agent.

    It composes the frozen global gate implementation rather than changing it,
    so historical global schedules and RNG sequences remain untouched. Each
    scientist receives a deterministic independent RNG stream derived from the
    run seed.
    """

    def __init__(self, interval_K, jitter_cv, seed, agent_count):
        self.requested_interval_K = interval_K
        self.interval_K = int(interval_K) if interval_K is not None and int(interval_K) > 1 else None
        self.jitter_cv = max(0.0, float(jitter_cv or 0.0))
        self.jitter_seed = seed if seed is not None else 0
        self.gates = {
            aid: LatencyGate(
                interval_K,
                jitter_cv,
                self.jitter_seed + (aid + 1) * 1_000_003,
            )
            for aid in range(int(agent_count))
        }

    def is_active(self):
        return self.interval_K is not None

    def is_gated(self, cur_tick, agent_id):
        return self.gates[int(agent_id)].is_gated(cur_tick)

    def all_gated(self, cur_tick, agent_ids):
        ids = list(agent_ids)
        return bool(ids) and all(self.is_gated(cur_tick, aid) for aid in ids)

    def advance_n_for_skip(self, cur_tick, agent_ids):
        ids = list(agent_ids)
        if not ids or not self.is_active():
            return 1
        return max(
            1,
            min(self.gates[int(aid)].next_dispatch_tick for aid in ids) - cur_tick,
        )

    def on_dispatch(self, cur_tick, agent_id):
        self.gates[int(agent_id)].on_dispatch(cur_tick)

    def on_missed_boundaries(self, cur_tick, agent_ids):
        for aid in agent_ids:
            self.gates[int(aid)].on_missed_boundary(cur_tick)

    def note_skip(self, agent_id):
        self.gates[int(agent_id)].note_skip()

    def realized_mean_gap(self):
        gaps = [
            gap for gate in self.gates.values() for gap in gate._realized_gaps
        ]
        return statistics.fmean(gaps) if gaps else None

    def realized_cv(self):
        gaps = [
            gap for gate in self.gates.values() for gap in gate._realized_gaps
        ]
        if len(gaps) < 2:
            return None
        mean = statistics.fmean(gaps)
        return statistics.pstdev(gaps) / mean if mean else None

    @property
    def dispatch_count(self):
        return sum(gate.dispatch_count for gate in self.gates.values())

    def result_metadata(self):
        per_agent = {}
        for aid, gate in sorted(self.gates.items()):
            per_agent[str(aid)] = {
                "realized_mean_gap": gate.realized_mean_gap(),
                "realized_cv": gate.realized_cv(),
                "dispatch_count": gate.dispatch_count,
                "missed_boundary_redraws": gate.missed_boundary_redraws,
                "rate_limit_skips": gate.rate_limit_skips,
                "jitter_seed": gate.jitter_seed,
            }
        return {
            "scope": "per_agent",
            "gate_active": self.is_active(),
            "requested_interval_k": self.requested_interval_K,
            "nominal_interval_k": self.interval_K,
            "nominal_jitter_cv": self.jitter_cv,
            "jitter_seed": self.jitter_seed,
            "realized_mean_gap": self.realized_mean_gap(),
            "realized_cv": self.realized_cv(),
            "realized_dispatch_count": self.dispatch_count,
            "missed_boundary_redraws": sum(
                gate.missed_boundary_redraws for gate in self.gates.values()
            ),
            "rate_limit_skips": sum(
                gate.rate_limit_skips for gate in self.gates.values()
            ),
            "k0_k1_identical_by_design": True,
            "per_agent": per_agent,
        }
