# Wildlife grows with its food supply

Scheduled foragers can now reproduce when their habitat keeps feeding them.
This creates a visible feedback loop: the animals and scientists draw from the
same xenoflora patch, and the animal population grows only while food remains
available. The behavior is opt-in; existing episodes keep their current
forager behavior.

Try the runnable example from the repository root:

```sh
cargo run --bin thaw-sim -- --config episodes/forager_population_dev.toml
```

The example adds these settings to the existing scheduled-forager config:

```toml
[fauna.forager.reproduction]
fed_ticks = 3
max_population = 4
```

`fed_ticks` is the number of consecutive ticks a forager must eat before a new
animal is born. Moving to food, finding an empty patch, or otherwise failing
to eat resets that count. A newborn appears beside its parent and follows the
same feeding behavior. `max_population` caps animals using the built-in
`[fauna.forager]` settings, including their scheduled animals. Named species
use their own caps, so both systems can coexist in one episode. The config is
rejected if the cap is lower than the number of built-in foragers scheduled to
appear.

Remove the `[fauna.forager.reproduction]` block to keep the scheduled forager
but turn births off. Episodes without a forager configuration are unchanged.
The feature uses no random draws. The feeding streak is stored in the existing
snapshot state, and restoring an episode continues population growth exactly.

This guide covers the original single-species Xenoflora settings under
`[fauna.forager]`. For episodes with multiple named species and different
the supported diets, see the [episode-defined foraging species
guide](authored_forager_species.md).
Those species still use the compiled foraging behavior; episode data selects
its settings rather than supplying new animal logic.
