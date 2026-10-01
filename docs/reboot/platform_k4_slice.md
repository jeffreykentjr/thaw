# K4 first scenario manifest slice

Status: first implementation slice, 2026-09-27. A schema 1 TOML manifest
selects an existing episode, optionally points to a K1 certification card,
and applies a small declared set of overrides. `scenarios/p2_b1a.toml` binds
the existing scheduled-plague member and card. Its child
`scenarios/p2_b1a_short_dev.toml` is a 60-tick local replay with plague at
tick 30. Changing the effective config breaks the parent card binding.

Resolve from the repository root:

```
.venv/bin/python tools/scenario_manifest.py scenarios/p2_b1a_short_dev.toml \
    --allow-unadmitted-dev --output /tmp/thaw-p2-b1a-short.toml
thaw-sim --config /tmp/thaw-p2-b1a-short.toml
```

Without `--allow-unadmitted-dev`, the loader calls K1's
`require_benchmark_admission` and rejects this scenario. The archived P2 B1a
card's model-discrimination gate failed, so the exact parent is also denied
for benchmark admission. The JSON result reports `benchmark_admitted: false`
and `development_override: true` when local play is allowed. A missing card or
an override that changes a card's effective config is also unadmitted.

The root manifest owns `episode` and `certification_card`. Each child uses
`extends` relative to its own file. The loader walks parent to child, applying
each `[overrides]` table in order; the last value for a field wins. This slice
allows `seed`, `max_ticks`, `plague_enabled`, and `plague_tick`. It rejects
unknown fields, cycles, bad types, a plague override without exactly one
plague event, and plague resource/zone references outside K3's registry and
the episode map. The simulator validates the materialized config again at
startup. Its other fields remain in the selected episode TOML.

The loader hashes canonical JSON containing schema version 1 and the fully
resolved config. Manifest IDs and paths are provenance in the JSON result;
the report also records SHA-256 for every inherited manifest, the episode,
the card, and the K3 registry. Inherited manifests must remain within the
repository root.
These source paths and hashes do not change the effective-config hash. The
same resolved hash, seed, and sim build replay the same state trace in a live
manual-step test across parent/child and flat manifests. This slice does not
yet compose arbitrary economy, ecology, team, interface, condition, or scoring
blocks. The first
loader entry point is the CLI and Python API; existing direct episode paths
are not migrated through it yet.
