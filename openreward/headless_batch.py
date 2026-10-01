"""Deterministic, render-free batches of independent local Thaw instances."""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor, wait

from openreward.python_api import ThawMultiSeat, Transition, check_ticks_per_step


class ThawBatch:
    """Step one paused simulator per slot, concurrently and in slot order.

    The original step advances every instance by ticks_per_step ticks
    (default 1), returning each instance's observations of the last. The
    step_active variant advances surviving instances while completed slots
    retain their last transition until reset_slot restarts them.
    Workers share no simulator state; each ThawMultiSeat owns its own process,
    bridge and ports.
    """

    def __init__(self, instances: int, *, ticks_per_step: int = 1):
        if type(instances) is not int or not 1 <= instances <= 64:
            raise ValueError("instances must be an integer from 1 to 64")
        self.ticks_per_step = check_ticks_per_step(ticks_per_step)
        self._envs = tuple(ThawMultiSeat(ticks_per_step=ticks_per_step)
                           for _ in range(instances))
        self._pool = ThreadPoolExecutor(max_workers=instances,
                                        thread_name_prefix="thaw-batch")
        self._ready = False
        self._closed = False
        self._last: tuple[Transition, ...] = ()

    @property
    def instances(self) -> int:
        return len(self._envs)

    @property
    def agent_ids(self) -> tuple[tuple[int, ...], ...]:
        return tuple(env.agent_ids for env in self._envs)

    @property
    def active_slots(self) -> tuple[int, ...]:
        """Slots with an episode that can advance on the next batch step."""
        if not self._ready or self._closed:
            return ()
        return tuple(slot for slot, turn in enumerate(self._last)
                     if not turn.terminated)

    def _run(self, method: str, inputs: Sequence, *,
             slots: Sequence[int] | None = None) -> tuple[Transition, ...]:
        if slots is None:
            slots = tuple(range(self.instances))
        futures = [self._pool.submit(getattr(self._envs[slot], method), value)
                   for slot, value in zip(slots, inputs)]
        wait(futures)
        try:
            results = tuple(future.result() for future in futures)
        except Exception:
            try:
                self.close()
            except Exception:
                pass
            raise
        if len(slots) == self.instances:
            self._last = results
        else:
            updated = list(self._last)
            for slot, result in zip(slots, results):
                updated[slot] = result
            self._last = tuple(updated)
        return self._last

    def reset(self, config: str, seeds: Sequence[int]) -> tuple[Transition, ...]:
        """Start one fresh process per seed and return their tick-1 views."""
        if self._closed:
            raise RuntimeError("batch is closed")
        if not isinstance(config, str) or not config:
            raise ValueError("config must be a nonempty episode name")
        if len(seeds) != self.instances or any(
                type(seed) is not int or not 0 <= seed < 2**64 for seed in seeds):
            raise ValueError("seeds must supply one unsigned 64-bit integer per instance")
        self._ready = False
        self._last = ()
        futures = [self._pool.submit(env.reset, config, seed)
                   for env, seed in zip(self._envs, seeds)]
        wait(futures)
        try:
            results = tuple(future.result() for future in futures)
        except Exception:
            try:
                self.close()
            except Exception:
                pass
            raise
        self._ready = True
        self._last = results
        return results

    def reset_slot(self, slot: int, config: str, seed: int) -> Transition:
        """Restart one slot; all other slots keep their current state and tick.

        This can also replace an active episode deliberately. A failed reset
        closes the batch, as a failed full reset does.
        """
        if self._closed or not self._ready:
            raise RuntimeError("reset must complete before resetting a slot")
        if type(slot) is not int or not 0 <= slot < self.instances:
            raise ValueError("slot must be an existing integer slot index")
        if not isinstance(config, str) or not config:
            raise ValueError("config must be a nonempty episode name")
        if type(seed) is not int or not 0 <= seed < 2**64:
            raise ValueError("seed must be an unsigned 64-bit integer")
        try:
            turn = self._envs[slot].reset(config, seed)
        except Exception:
            try:
                self.close()
            except Exception:
                pass
            raise
        self._last = self._last[:slot] + (turn,) + self._last[slot + 1:]
        return turn

    def step(self, commands: Sequence[Mapping[int, str | dict] | None]) \
            -> tuple[Transition, ...]:
        """Advance all slots by one step, requiring every slot to be active."""
        if self._closed or not self._ready:
            raise RuntimeError("reset must complete before a batch step")
        if any(turn.terminated for turn in self._last):
            raise RuntimeError("a slot terminated; reset the batch")
        if len(commands) != self.instances:
            raise ValueError("commands must supply one mapping per instance")
        normalized = [self._normalize_commands(index, env, block)
                      for index, (env, block) in enumerate(zip(self._envs, commands))]
        return self._run("step", normalized)

    def step_active(self, commands: Sequence[Mapping[int, str | dict] | None]) \
            -> tuple[Transition, ...]:
        """Advance each active slot once and retain completed slot transitions.

        Supply one command block per slot. A terminal slot accepts only None
        or an empty mapping, and receives no dispatch or tick request. All
        blocks are checked before any active slot advances.
        """
        if self._closed or not self._ready:
            raise RuntimeError("reset must complete before a batch step")
        if len(commands) != self.instances:
            raise ValueError("commands must supply one mapping per instance")
        slots = []
        normalized = []
        for index, (env, block) in enumerate(zip(self._envs, commands)):
            if self._last[index].terminated:
                if block is None:
                    continue
                if not isinstance(block, Mapping):
                    raise TypeError(f"slot {index} commands must be a mapping")
                if block:
                    raise ValueError(f"slot {index} has terminated; commands must be empty")
                continue
            slots.append(index)
            normalized.append(self._normalize_commands(index, env, block))
        if not slots:
            return self._last
        return self._run("step", normalized, slots=slots)

    @staticmethod
    def _normalize_commands(index: int, env: ThawMultiSeat,
                            block: Mapping[int, str | dict] | None) -> Mapping:
        if block is None:
            block = {}
        if not isinstance(block, Mapping):
            raise TypeError(f"slot {index} commands must be a mapping")
        for seat, action in block.items():
            if type(seat) is not int or seat not in env.agent_ids:
                raise ValueError(f"slot {index} has unknown seat {seat!r}")
            if not isinstance(action, (str, dict)):
                raise TypeError(f"slot {index} seat {seat} action is not a wire value")
            json.dumps(action, allow_nan=False)
        return block

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        self._ready = False
        first_error = None
        try:
            self._pool.shutdown(wait=True)
        except Exception as exc:
            first_error = exc
        for env in self._envs:
            try:
                env.close()
            except Exception as exc:
                if first_error is None:
                    first_error = exc
        if first_error is not None:
            raise first_error

    def __enter__(self) -> ThawBatch:
        return self

    def __exit__(self, _type, _value, _trace) -> None:
        if _type is None:
            self.close()
        else:
            try:
                self.close()
            except Exception:
                pass
