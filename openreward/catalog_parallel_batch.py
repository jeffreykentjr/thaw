"""Concurrent local training batch for catalog-action scientist teams."""

from __future__ import annotations

from openreward.discrete_parallel_batch import ThawDiscreteParallelBatch
from openreward.pettingzoo_catalog_parallel import ThawCatalogParallelEnv


class ThawCatalogParallelBatch(ThawDiscreteParallelBatch):
    """Batch independent catalog teams with explicit per-slot terminal reset.

    The inherited batch lifecycle stacks each scientist's fixed candidate
    table by slot. Each team still owns its own simulator and filtered wires.
    This is a local training helper, not a PettingZoo vector API.
    """

    _env_type = ThawCatalogParallelEnv
