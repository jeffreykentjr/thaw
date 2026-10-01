"""Parallel local instances of the bounded discrete scientist environment."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from concurrent.futures import ThreadPoolExecutor, wait
from copy import deepcopy
from functools import partial

import numpy as np

from openreward.gymnasium_discrete_single import ThawDiscreteSeatEnv
from openreward.gymnasium_single import noop_partner


class ThawDiscreteSeatBatch:
    """Run independent filtered scientist seats in separate local simulators.

    This follows the headless batch model: calls run concurrently, results
    remain in slot order, and completed slots wait for an explicit reset.
    It is a training batch, not a Gymnasium VectorEnv implementation.
    """

    def __init__(self, instances: int, configs: str | Sequence[str] = "level0_12x",
                 *, seat: str = "scientist_0",
                 partner_policy: Callable[[str, dict], dict] = noop_partner,
                 ticks_per_step: int = 1):
        if type(instances) is not int or not 1 <= instances <= 64:
            raise ValueError("instances must be an integer from 1 to 64")
        if isinstance(configs, str):
            configs = (configs,) * instances
        else:
            configs = tuple(configs)
        if (len(configs) != instances
                or any(not isinstance(config, str) or not config for config in configs)):
            raise ValueError("configs must supply one nonempty episode name per instance")
        envs = []
        try:
            for config in configs:
                envs.append(ThawDiscreteSeatEnv(
                    config, seat=seat, partner_policy=partner_policy,
                    ticks_per_step=ticks_per_step,
                ))
        except Exception:
            for env in envs:
                env.close()
            raise
        self._envs = tuple(envs)
        self._pool = ThreadPoolExecutor(max_workers=instances,
                                        thread_name_prefix="thaw-discrete-batch")
        self.single_action_space = self._envs[0].action_space
        self.single_observation_space = self._envs[0].observation_space
        self._last: tuple[tuple[dict, float, bool, bool, dict], ...] = ()
        self._ready = False
        self._closed = False

    @property
    def instances(self) -> int:
        return len(self._envs)

    @property
    def active_slots(self) -> tuple[int, ...]:
        if not self._ready or self._closed:
            return ()
        return tuple(i for i, row in enumerate(self._last)
                     if not row[2] and not row[3])

    def _check_ready(self) -> None:
        if self._closed or not self._ready:
            raise RuntimeError("reset must complete before a batch step")

    def _run(self, calls):
        futures = [(slot, self._pool.submit(call)) for slot, call in calls]
        wait([future for _, future in futures])
        try:
            return [(slot, future.result()) for slot, future in futures]
        except Exception:
            try:
                self.close()
            except Exception:
                pass
            raise

    @staticmethod
    def _batch(rows):
        observations = {
            key: np.stack([row[0][key] for row in rows])
            for key in rows[0][0]
        }
        return (observations,
                np.asarray([row[1] for row in rows], dtype=np.float32),
                np.asarray([row[2] for row in rows], dtype=np.bool_),
                np.asarray([row[3] for row in rows], dtype=np.bool_),
                tuple(deepcopy(row[4]) for row in rows))

    def reset(self, seeds: Sequence[int]):
        """Start all slots at tick 1 with explicit unsigned 64-bit seeds."""
        if self._closed:
            raise RuntimeError("batch is closed")
        if (len(seeds) != self.instances
                or any(type(seed) is not int or not 0 <= seed < 2**64
                       for seed in seeds)):
            raise ValueError("seeds must supply one unsigned 64-bit integer per instance")
        self._ready = False
        self._last = ()
        calls = [(i, partial(env.reset, seed=seed))
                 for i, (env, seed) in enumerate(zip(self._envs, seeds))]
        results = self._run(calls)
        self._last = tuple((observation, 0.0, False, False, info)
                           for _, (observation, info) in results)
        self._ready = True
        observations, _, _, _, infos = self._batch(self._last)
        return observations, infos

    def reset_slot(self, slot: int, seed: int):
        """Restart one slot while all other slots keep their current tick."""
        self._check_ready()
        if type(slot) is not int or not 0 <= slot < self.instances:
            raise ValueError("slot must be an existing integer slot index")
        if type(seed) is not int or not 0 <= seed < 2**64:
            raise ValueError("seed must be an unsigned 64-bit integer")
        try:
            observation, info = self._envs[slot].reset(seed=seed)
        except Exception:
            try:
                self.close()
            except Exception:
                pass
            raise
        updated = list(self._last)
        updated[slot] = (observation, 0.0, False, False, info)
        self._last = tuple(updated)
        return deepcopy(observation), deepcopy(info)

    def step_active(self, actions: Sequence[int | None]):
        """Advance active slots once; hold finished observations and flags.

        Finished slots require None, receive zero reward, and are not stepped.
        Every action is checked before any simulator advances.
        """
        self._check_ready()
        if len(actions) != self.instances:
            raise ValueError("actions must supply one value per instance")
        calls = []
        for slot, (env, action, row) in enumerate(zip(self._envs, actions, self._last)):
            if row[2] or row[3]:
                if action is not None:
                    raise ValueError(f"slot {slot} has ended; action must be None")
            else:
                if not env.action_space.contains(action):
                    raise ValueError(f"slot {slot} action is outside the discrete action space")
                calls.append((slot, partial(env.step, int(action))))
        updated = [(row[0], 0.0, row[2], row[3], row[4]) for row in self._last]
        for slot, result in self._run(calls):
            updated[slot] = result
        self._last = tuple(updated)
        return self._batch(self._last)

    def step(self, actions: Sequence[int]):
        """Advance every slot, requiring all episodes to be active."""
        self._check_ready()
        if len(self.active_slots) != self.instances:
            raise RuntimeError("a slot has ended; use step_active or reset_slot")
        return self.step_active(actions)

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        self._ready = False
        self._pool.shutdown(wait=True)
        first_error = None
        for env in self._envs:
            try:
                env.close()
            except Exception as exc:
                if first_error is None:
                    first_error = exc
        if first_error is not None:
            raise first_error

    def __enter__(self):
        return self

    def __exit__(self, _type, _value, _trace):
        if _type is None:
            self.close()
        else:
            try:
                self.close()
            except Exception:
                pass
