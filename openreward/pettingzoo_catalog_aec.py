"""Turn-by-turn PettingZoo view of the synchronous scientist catalog."""

from pettingzoo.utils.conversions import parallel_to_aec

from openreward.pettingzoo_catalog_parallel import ThawCatalogParallelEnv


def make_catalog_aec_env(config: str = "level0_12x", *, default_seed: int = 0,
                         message_actions: bool = False,
                         own_role_features: bool = False):
    """Collect one action per scientist, then advance the simulator one tick."""
    return parallel_to_aec(
        ThawCatalogParallelEnv(config, default_seed=default_seed,
                               message_actions=message_actions,
                               own_role_features=own_role_features)
    )
