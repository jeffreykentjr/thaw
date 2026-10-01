-- Experimental composition of existing route-gate and node-regrowth effects.
-- The front reaches the basin on world tick 10 and the outer ridge on world
-- tick 20.
function tick(tick, nodes, state, routes)
    local stage = 0
    if tick >= 20 then
        stage = 2
    elseif tick >= 10 then
        stage = 1
    end

    local effects = {}
    for _, route in ipairs(routes) do
        local open = (route.zone_a == 0 and route.zone_b == 1 and stage >= 1)
            or (route.zone_a == 1 and route.zone_b == 2 and stage >= 2)
        table.insert(effects, {
            kind = "set_route_open",
            route_id = route.id,
            open = open,
        })
    end

    for _, node in ipairs(nodes) do
        if node.resource == "xenoflora_sample" then
            local recovered = (node.zone == 1 and stage >= 1)
                or (node.zone == 2 and stage >= 2)
            table.insert(effects, {
                kind = "set_node_regen_rate",
                node_id = node.id,
                regen_rate = recovered and 0.5 or 0.1,
            })
        end
    end

    state = state or {}
    state.front_stage = stage
    return effects, state
end
