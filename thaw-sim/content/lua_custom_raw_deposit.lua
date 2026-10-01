function tick(tick, nodes, state)
    state = state or {}
    if state.placed then
        return {}, state
    end
    return {
        {
            kind = "add_resource_deposit",
            zone_id = 0,
            resource = "obsidian",
            quantity = 3.0,
            quality = 0.9,
            regen_rate = 0.0,
        },
    }, { placed = true }
end
