-- Add a small ore vein to zone 2 after the outpost has been operating for a
-- while. The saved state prevents the rule from creating it again.
function tick(tick, nodes, state)
    state = state or {}
    if tick == 8 and not state.deposit_added then
        state.deposit_added = true
        return {
            {
                kind = "add_resource_deposit",
                zone_id = 2,
                resource = "geothermal_ore",
                quantity = 12,
                quality = 0.7,
                regen_rate = 0.25,
            },
        }, state
    end
    return {}, state
end
