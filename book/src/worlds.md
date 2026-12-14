# Create a world

Try a twelve-site valley. The generator writes a TOML scenario that you can edit. Use a new filename to preserve an earlier experiment.

```sh
.venv/bin/python tools/worlds/generate.py \
    --seed 731 --zones 12 --layout valley --output target/valley.toml
.venv/bin/python tools/seat/continuous.py \
    --config target/valley.toml --seed 731 --pace 10
```

Try `ridge` or `basin` for a different route network. The generator accepts three to 128 zones. A zone ID names a site, so never assume that two consecutive numbers mean neighboring sites. Read the routes.

## Change one decision

Find the geothermal ore in the TOML file. Move it to a more distant site by changing its zone ID to one on the map. Leave the deadline and initial supplies alone. Can the crew still deliver heat in time? Check what the scientists can see on departure, which routes are open and how long processing takes.

A connected map can still be impossible to win. Test from the original start using only available actions. Keep the config, simulator build, seed and timed commands so you can repeat a successful attempt. The packaged mission verifier only covers the scenarios in its collection.

In the checkout, start with `tools/worlds/README.md` for the generator and `episodes/README.md` for runnable examples. The rulebook in `docs/rulebook.md` explains the simulation. For custom events and the limits of Lua rules, see `docs/reboot/platform_k6_slice.md`.
