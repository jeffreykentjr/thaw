# Quakes can damage built structures

A scheduled quake can damage structures in selected zones. The quake removes a
configured fraction of each structure's maximum health. A structure reduced to
zero health stops operating; a scientist can use the existing Repair action
to restore it. Other zones are unaffected.

Try the playable repair mission from the repository root:

```sh
cargo run --bin thaw-sim -- --config episodes/quake_repair_dev.toml
```

Gather CryoCrystal at the outpost, process it into BuildingMaterial, then build
a CommRelay in the Meltwater Basin. At tick 570, the quake removes 35 percent
of the relay's maximum health. The mission requires the relay to finish above
80 percent, so repair it before the deadline.

Add a one-shot structure damage effect to an episode's `[[disasters]]` list:

```toml
[[disasters]]
id = 1
trigger = { type = "at_tick", tick = 570 }
effect = { type = "structure_damage", zones = [1], damage_fraction = 0.35 }
```

The zone list must be nonempty, name existing zones, and contain no repeats.
`damage_fraction` must be greater than zero and at most one. The effect is
one-shot, and the event appears only in observations for seats that can see an
affected zone. The event does not predict future damage or expose structures
in unseen zones.

This is a development example of one environmental effect using Thaw's
existing structure health and repair actions. It does not add arbitrary
structure behaviors or establish a certified benchmark condition.
