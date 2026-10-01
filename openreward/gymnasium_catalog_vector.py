"""Standard Gymnasium vector interface for filtered scientist catalogs."""

from __future__ import annotations

from collections.abc import Sequence
from functools import partial

import numpy as np
from gymnasium.vector import AutoresetMode, SyncVectorEnv

from openreward.gymnasium_catalog_single import ThawCatalogSeatEnv


class _VectorCatalogSeatEnv(ThawCatalogSeatEnv):
    """Give automatic resets a deterministic new simulator seed."""

    def __init__(self, config: str, *, seat: str, default_seed: int,
                 own_role_features: bool = False):
        super().__init__(config, seat=seat, default_seed=default_seed,
                         own_role_features=own_role_features)
        self._has_reset = False

    def reset(self, *, seed: int | None = None, options: dict | None = None):
        if seed is None:
            seed = (int(self.np_random.integers(0, 2**63, dtype=np.int64))
                    if self._has_reset else self.default_seed)
        result = super().reset(seed=seed, options=options)
        self._has_reset = True
        return result


class ThawCatalogVectorEnv(SyncVectorEnv):
    """Batch independent catalog seats with Gymnasium's vector contract.

    NEXT_STEP autoreset returns the exact terminal view on the ending step.
    On the following step, only that slot resets; its supplied action is
    ignored while other slots advance normally.
    """

    def __init__(self, num_envs: int, configs: str | Sequence[str] = "level0_12x",
                 *, seat: str = "scientist_0", default_seed: int = 0,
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
        env_fns = [partial(_VectorCatalogSeatEnv, config, seat=seat,
                           default_seed=default_seed + slot,
                           own_role_features=own_role_features)
                   for slot, config in enumerate(configs)]
        super().__init__(env_fns, autoreset_mode=AutoresetMode.NEXT_STEP)

    def __enter__(self):
        return self

    def __exit__(self, _type, _value, _trace):
        self.close()
