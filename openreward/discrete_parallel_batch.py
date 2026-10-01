"""Local training batch for independent discrete PettingZoo teams."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor, wait
from copy import deepcopy
from functools import partial

import numpy as np

from openreward.pettingzoo_discrete_parallel import ThawDiscreteParallelEnv


class ThawDiscreteParallelBatch:
    """Step independent team episodes concurrently and return them in slot order.

    This is a local training convenience, not a PettingZoo vector API. Each
    slot owns a separate simulator. Finished slots wait for reset_slot.
    """

    _env_type = ThawDiscreteParallelEnv

    def __init__(self, instances: int, configs: str | Sequence[str] = "level0_12x",
                 *, own_role_features: bool = False, ticks_per_step: int = 1):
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
                envs.append(self._env_type(
                    config, own_role_features=own_role_features,
                    ticks_per_step=ticks_per_step))
            agents = tuple(envs[0].possible_agents)
            if any(tuple(env.possible_agents) != agents for env in envs[1:]):
                raise ValueError("configs must declare the same scientist agents")
        except Exception:
            for env in envs:
                env.close()
            raise
        self._envs = tuple(envs)
        self.possible_agents = agents
        self._pool = ThreadPoolExecutor(max_workers=instances,
                                        thread_name_prefix="thaw-parallel-batch")
        self.single_action_space = envs[0].action_space(agents[0])
        self.single_observation_space = envs[0].observation_space(agents[0])
        self._last: tuple[tuple[dict, dict, dict, dict, dict], ...] = ()
        self._ready = False
        self._closed = False

    @property
    def instances(self) -> int:
        return len(self._envs)

    @property
    def active_slots(self) -> tuple[int, ...]:
        if not self._ready or self._closed:
            return ()
        return tuple(slot for slot, env in enumerate(self._envs) if env.agents)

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

    def _batch(self):
        observations = {
            agent: {
                key: np.stack([row[0][agent][key] for row in self._last])
                for key in self._last[0][0][agent]
            }
            for agent in self.possible_agents
        }
        rewards = {agent: np.asarray([row[1][agent] for row in self._last],
                                     dtype=np.float32)
                   for agent in self.possible_agents}
        terminations = {agent: np.asarray([row[2][agent] for row in self._last],
                                          dtype=np.bool_)
                        for agent in self.possible_agents}
        truncations = {agent: np.asarray([row[3][agent] for row in self._last],
                                         dtype=np.bool_)
                       for agent in self.possible_agents}
        return observations, rewards, terminations, truncations, tuple(
            deepcopy(row[4]) for row in self._last)

    def reset(self, seeds: Sequence[int]):
        """Start every slot at tick 1 with explicit unsigned 64-bit seeds."""
        if self._closed:
            raise RuntimeError("batch is closed")
        if (len(seeds) != self.instances
                or any(type(seed) is not int or not 0 <= seed < 2**64
                       for seed in seeds)):
            raise ValueError("seeds must supply one unsigned 64-bit integer per instance")
        self._ready = False
        self._last = ()
        results = self._run([(slot, partial(env.reset, seed=seed))
                             for slot, (env, seed) in enumerate(zip(self._envs, seeds))])
        self._last = tuple((observations,
                            {agent: 0.0 for agent in self.possible_agents},
                            {agent: False for agent in self.possible_agents},
                            {agent: False for agent in self.possible_agents}, infos)
                           for _, (observations, infos) in results)
        self._ready = True
        observations, _, _, _, infos = self._batch()
        return observations, infos

    def reset_slot(self, slot: int, seed: int):
        """Restart one slot without advancing its peers."""
        self._check_ready()
        if type(slot) is not int or not 0 <= slot < self.instances:
            raise ValueError("slot must be an existing integer slot index")
        if type(seed) is not int or not 0 <= seed < 2**64:
            raise ValueError("seed must be an unsigned 64-bit integer")
        try:
            observations, infos = self._envs[slot].reset(seed=seed)
        except Exception:
            try:
                self.close()
            except Exception:
                pass
            raise
        updated = list(self._last)
        updated[slot] = (observations,
                         {agent: 0.0 for agent in self.possible_agents},
                         {agent: False for agent in self.possible_agents},
                         {agent: False for agent in self.possible_agents}, infos)
        self._last = tuple(updated)
        return deepcopy(observations), deepcopy(infos)

    def step_active(self, actions: Sequence[Mapping[str, int] | None]):
        """Step active teams once; hold finished teams with zero later reward.

        A finished slot requires None. Validate every action block before any
        simulator advances, so invalid input cannot partially step a batch.
        """
        self._check_ready()
        if len(actions) != self.instances:
            raise ValueError("actions must supply one mapping per instance")
        calls = []
        for slot, (env, block) in enumerate(zip(self._envs, actions)):
            if not env.agents:
                if block is not None:
                    raise ValueError(f"slot {slot} has ended; actions must be None")
                continue
            if not isinstance(block, Mapping) or set(block) != set(env.agents):
                raise ValueError(f"slot {slot} actions must include exactly the live agents")
            for agent, action in block.items():
                if not env.action_space(agent).contains(action):
                    raise ValueError(f"slot {slot} {agent} action is outside the discrete space")
            calls.append((slot, partial(env.step, dict(block))))
        updated = [(row[0], {agent: 0.0 for agent in self.possible_agents},
                    row[2], row[3], row[4]) for row in self._last]
        for slot, result in self._run(calls):
            updated[slot] = result
        self._last = tuple(updated)
        return self._batch()

    def step(self, actions: Sequence[Mapping[str, int]]):
        """Step all slots, requiring every team to be active."""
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
