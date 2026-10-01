# Unlock structures through research

A research choice can now make a built-in structure available during an
episode. In the example, depositing a HeatCell unlocks the CommRelay, while
depositing a FuelRod unlocks the FieldStation. The choice is permanent for the
rest of the episode.

Add `unlock_structure` to a research node's `effects` list. A node can grant
the structure and another benefit together:

```toml
[[tech_tree.nodes.effects]]
type = "unlock_structure"
structure = "CommRelay"
```

Try [`research_structure_unlock_dev.toml`](../../episodes/research_structure_unlock_dev.toml)
from the repository root:

```sh
cargo run --bin thaw-sim -- --config episodes/research_structure_unlock_dev.toml
```

Before commitment, the acting scientist's `can_build.buildable` entry reports
`unlocked = false`, and a build request fails without consuming materials.
After commitment, the team can build it. Unlocked entries omit the `unlocked`
field, which defaults to available for older clients and episodes.

This effect gates the existing FieldStation and CommRelay. It does not add
new structure types or custom structure behavior; those still require
simulator support. A structure unlock cannot be hidden until commitment,
because build availability is part of the acting scientist's observation.
