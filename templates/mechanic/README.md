# Add a Thaw mechanic

This template shows how to describe and validate a mechanic supported by the
simulator, using the built-in `resource_plague` and opt-in `vein_shedding`
examples. It is an authoring aid, not a general plug-in loader. New built-in
mechanics, actions, events, and resource types need compiled Rust support.
The experimental Lua hook currently allows bounded changes to the regrowth
rate, quantity, or quality of existing resource nodes. The WASM hook has one
selected outpost-buffer effect. Neither is a general plugin API. The current
access check validates direct Bevy system parameters. Declarations also list
caller-prepared values and deferred writes, and startup checks those entries
against known simulator types. It does not inspect Rust function bodies, so
those external accesses still need review when an effect or its caller changes.

1. Copy `declaration.rs.txt` into a compiled mechanic module. Name every
   state read and write, random stream, observation, action, event, snapshot
   version and certification card, if any. Register it in
   `thaw-sim/src/mechanics/mod.rs`. The working example is
   `thaw-sim/src/mechanics/plague.rs`. A config-only example is
   `thaw-sim/src/mechanics/shedding.rs`.
2. For a mechanic with an event or condition, add it to the versioned content
   registry and implement its handler. The current registry accepts
   only the built-in plague event and recovery condition; another kind needs
   a code change and tests. Copy `descriptor.template.json` and fill its IDs
   and repository-relative paths. For a config-only mechanic, omit `event_id`
   and `condition_id` as `vein_shedding.example.json` shows.
3. For benchmark admission, write a certification card and adapter covering
   the scenario and its matched control, oracle and scripted evidence,
   minimum effect, legibility, and a replay witness. The current adapter
   supports one archived certification card.
4. Build `thaw-sim` and run the one-command walkthrough in
   `docs/reboot/platform_a1_slice.md`. A failed model-discrimination gate
   still blocks benchmark admission, even if the scripted and witness checks
   pass.

To try vein shedding, put this on one `[[resources]]` entry in an episode:

```toml
vein_shedding = { interval_ticks = 120, amount = 2.0 }
```

That node loses two units at ticks 120, 240, and so on. Nearby scientists see
the reduced quantity in their normal filtered observation and can gather less
from it. Nodes without the option keep their existing behavior. The descriptor
check verifies the compiled declaration and direct access metadata. The Rust
startup check also validates declared prepared and deferred type names. With no
certification card, it explicitly reports no certification or benchmark admission.

`resource_plague.example.json` and `vein_shedding.example.json` are working
fixtures for the current compiled contracts. The latter reports certification
as not provided. `broken_event.example.json` demonstrates a failed link.
The template descriptor intentionally cannot validate until its placeholders
are replaced and the corresponding handler and card exist.
