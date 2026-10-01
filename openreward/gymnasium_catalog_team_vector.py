"""Standard Gymnasium vector interface for independent catalog teams."""

from __future__ import annotations

from collections.abc import Sequence
from functools import partial

import numpy as np
from gymnasium.vector import AutoresetMode, SyncVectorEnv

from openreward.gymnasium_catalog_team import ThawCatalogTeamEnv
from openreward.sim_manager import SimManager


class _VectorCatalogTeamEnv(ThawCatalogTeamEnv):
    """Give automatic resets a deterministic new simulator seed."""

    def __init__(self, config: str, *, default_seed: int,
                 own_role_features: bool = False):
        super().__init__(config, default_seed=default_seed,
                         own_role_features=own_role_features)
        self._vector_default_seed = default_seed
        self._has_reset = False

    def reset(self, *, seed: int | None = None, options: dict | None = None):
        if seed is None:
            seed = (int(self.np_random.integers(0, 2**63, dtype=np.int64))
                    if self._has_reset else self._vector_default_seed)
        result = super().reset(seed=seed, options=options)
        self._has_reset = True
        return result


class ThawCatalogTeamVectorEnv(SyncVectorEnv):
    """Batch independent complete teams with Gymnasium's vector contract.

    Each slot receives a joint action with one catalog row per scientist.
    NEXT_STEP autoreset exposes the terminal team view before resetting only
    the finished slot on the following step.
    """

    def __init__(self, num_envs: int, configs: str | Sequence[str] = "level0_12x",
                 *, default_seed: int = 0,
                 own_role_features: bool = False):
        if type(num_envs) is not int or not 1 <= num_envs <= 64:
            raise ValueError("num_envs must be an integer from 1 to 64")
        if isinstance(configs, str):
            configs = (configs,) * num_envs
        else:
            configs = tuple(configs)
        if (len(configs) != num_envs
                or any(not isinstance(config, str) or not config for config in configs)):
            raise ValueError("configs must supply one nonempty episode name per slot")
        if (type(default_seed) is not int or default_seed < 0
                or default_seed + num_envs > 2**64):
            raise ValueError("default_seed must fit every slot's unsigned 64-bit seed")
        counts = [SimManager(config, tick_rate=None, realtime=False).agent_count
                  for config in configs]
        if len(set(counts)) != 1:
            raise ValueError("all vector slots must have the same scientist count")
        env_fns = [partial(_VectorCatalogTeamEnv, config,
                           default_seed=default_seed + slot,
                           own_role_features=own_role_features)
                   for slot, config in enumerate(configs)]
        super().__init__(env_fns, autoreset_mode=AutoresetMode.NEXT_STEP)

    def __enter__(self):
        return self

    def __exit__(self, _type, _value, _trace):
        self.close()
