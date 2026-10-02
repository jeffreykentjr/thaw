function tick(tick, nodes, state, routes, researched, zones, used_controls)
    state = state or {}
    if state.placed then
        return {}, state
    end
    for _, interaction_id in ipairs(used_controls or {}) do
        if interaction_id == 1 then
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
    end
    return {}, state
end
