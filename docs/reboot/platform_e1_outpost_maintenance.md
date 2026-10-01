# Outpost subsystem maintenance

Set `maintenance_enabled = true` under `[outpost]` to allow field maintenance.
The option defaults to false; disabled episodes keep their previous action and
observation behavior. A scientist at the outpost can send
`{"Maintenance":{"subsystem":"Power"}}` (or `Thermal` or `Biofilter`)
when that subsystem's health is below 100 and the scientist carries at least
one BuildingMaterial. The seat's `can_maintain` list names only currently
available subsystems. While Power has zero health, a FuelRod is omitted from
the outpost's `can_deposit` offer; an extraction depot can still accept it.
The sim validates each action again when it starts.

Maintenance spends one BuildingMaterial at start, takes the configured
`repair_duration` ticks, and charges `base_repair_cost` energy on completion,
like structure Repair. It restores 25 health, capped at 100. It does not refill
the buffer. If Power reached zero health, a FuelRod deposit is refused until
maintenance restores some health; after that, a FuelRod can refill its empty
buffer and bring it online. Interrupted work has already spent its material,
the same rule as structure Repair. A failed start spends nothing.

The live simulator test builds material and fuel from gathered raw resources,
rejects a FuelRod deposit before Power is repaired, completes maintenance,
accepts the later deposit, and compares a saved mid-action continuation with
a restored one. This establishes one recovery path, not a full supply-chain
benchmark.
