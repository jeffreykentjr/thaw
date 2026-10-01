-- Close the causeway between zones 0 and 1 for the first three ticks of each
-- four-tick cycle. Movement can use the open detour through zone 2 instead.
function tick(tick, nodes, state, routes)
    local causeway
    for _, route in ipairs(routes) do
        if route.id == 0 then
            causeway = route.id
            break
        end
    end

    if causeway == nil then
        return {}, state
    end

    local open = tick % 4 == 0
    return {{kind = "set_route_open", route_id = causeway, open = open}}, state
end
