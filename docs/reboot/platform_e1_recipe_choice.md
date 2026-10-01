# Processing choices

An episode can set `params.geothermal_fuel_recipe = true`. A scientist carrying
geothermal ore or cryo crystal then sees the matching choices in a nearby
station's filtered `can_process.recipes`:

| Recipe ID | Product | Yield factor | Outpost use |
|---|---|---:|---|
| `geothermal_ore_to_heat_cell` | HeatCell | 0.8 | Thermal buffer |
| `geothermal_ore_to_fuel_rod` | FuelRod | 0.4 | Power buffer |
| `cryo_crystal_to_fuel_rod` | FuelRod | 0.6 | Power buffer |
| `cryo_crystal_to_filter_compound` | FilterCompound | 0.35 | Biofilter buffer |

Send `{"Process":{"input_slot":0,"station":0,"recipe_id":"geothermal_ore_to_fuel_rod"}}`
to choose geothermal fuel, or use `cryo_crystal_to_filter_compound` when carrying
cryo crystal to make biofilter supply. The model `process` tool accepts the
same optional `recipe_id` and its action offer lists the choices when
available. Omitting `recipe_id` still makes the usual heat cell from
geothermal ore or fuel rod from cryo crystal. An invalid recipe fails before
work starts.
Changing the recipe while processing interrupts that work, and a new process
must start. With the option off, the choices are absent and the usual
processing command remains unchanged.

Run the free pair with:

```
THAW_SIM_BINARY=/absolute/path/to/thaw-sim .venv/bin/python -m pytest -q openreward/test_e1_recipe_choice.py
```

It uses short development configs derived from `level0_1x`. The cryo pair
starts with an empty biofilter and unavailable xenoflora: the lower-yield
filter recipe restores the biofilter, while the fuel recipe supplies power.
This is one gameplay slice of E1, not a certified supply chain or planner.
