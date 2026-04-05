#!/usr/bin/env python3
"""Shared clean-slate experiment paths and identifiers."""

from __future__ import annotations

import os
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
POST_RETUNE_NAMESPACE = "post_retune_r1"
RUN_NAME_SUFFIX = POST_RETUNE_NAMESPACE
RL_EXPANSION_NAMESPACE = "post_retune_r3"

POST_RETUNE_SNAPSHOT_ROOT = PROJECT_ROOT / "paper" / "data" / POST_RETUNE_NAMESPACE
POST_RETUNE_LOCAL_SNAPSHOT_ROOT = POST_RETUNE_SNAPSHOT_ROOT / "local"
POST_RETUNE_ANALYSIS_ROOT = POST_RETUNE_SNAPSHOT_ROOT / "analysis"
POST_RETUNE_DB_PATH = PROJECT_ROOT / "results" / POST_RETUNE_NAMESPACE / "experiments.db"

RL_EXPANSION_SNAPSHOT_ROOT = PROJECT_ROOT / "paper" / "data" / RL_EXPANSION_NAMESPACE
RL_EXPANSION_ANALYSIS_ROOT = RL_EXPANSION_SNAPSHOT_ROOT / "analysis"

DEFAULT_SNAPSHOT_ROOT = Path(
    os.environ.get("THAW_EXTENDED_SNAPSHOT_ROOT", str(POST_RETUNE_SNAPSHOT_ROOT))
)
DEFAULT_DB_PATH = Path(
    os.environ.get("THAW_EXPERIMENT_DB", str(POST_RETUNE_DB_PATH))
)

LOCAL_CAMPAIGN_MODEL_FILTERS = {
    "llm_local_gemma_2x2_post_retune_r1": {"gemma-4-e4b-it"},
    "llm_local_lfm2_2x2_post_retune_r1": {"liquid/lfm2-24b-a2b"},
}

DEFAULT_LOCAL_CAMPAIGN_IDS = [
    "llm_local_gemma_2x2_post_retune_r1",
    "llm_local_lfm2_2x2_post_retune_r1",
]

BLOCKING_FEASIBILITY_CONFIGS = [
    "baseline",
    "or_biosphere_surge",
    "or_flood_cascade",
    "or_no_disaster",
    "or_predator_surge",
    "or_resource_boom",
    "or_single_plague",
    "or_standard",
    "or_standard_8agent",
    "or_standard_16agent",
    "or_trust_inference",
    "standard",
    "validation",
]
