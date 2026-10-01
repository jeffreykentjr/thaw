-- A committed research choice adds one matching deposit in zone 2.
-- `researched` is the sorted list of unlocked tech-tree node IDs.
function tick(tick, nodes, state, routes, researched)
    state = state or {}
    if state.deposit_added then
        return {}, state
    end

    local resource = nil
    for _, node_id in ipairs(researched) do
        if node_id == "thermal_focus" then
            resource = "geothermal_ore"
        elseif node_id == "power_focus" then
            resource = "cryo_crystal"
        end
    end

    if resource == nil then
        return {}, state
    end

    state.deposit_added = true
    return {{
        kind = "add_resource_deposit",
        zone_id = 2,
        resource = resource,
        quantity = 12,
        quality = 0.8,
        regen_rate = 0.1,
    }}, state
end
