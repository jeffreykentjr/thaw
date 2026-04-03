# Canonical Episodes

This directory is the canonical runtime surface for static playability checks. Every retained config here is expected to pass `tools/config_feasibility.py analyze episodes` as statically feasible with positive modeled demand before horizon.

Removed duplicate variants:
- `or_standard_8agent_nodisaster.toml`: covered by `or_standard_8agent.toml` and `or_no_disaster.toml`.
- `or_standard_percept30.toml`: perception-only duplicate of `or_standard.toml` for static playability.
- `or_standard_percept60.toml`: perception-only duplicate of `or_standard.toml` for static playability.

Added canonical import:
- `or_human.toml`: copied into this repo so the canonical set does not depend on the `web-client` checkout.
