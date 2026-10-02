-- A committed focus starts thawing its corresponding frozen resource zone.
-- The script changes one zone by a small bounded amount per tick and stops at
-- the resource sites' configured access threshold.
function tick(tick, nodes, state, routes, researched, zones)
    local committed = {}
    for _, research_id in ipairs(researched) do
        committed[research_id] = true
    end

    local effects = {}
    for _, zone in ipairs(zones) do
        local should_thaw =
            (zone.id == 5 and committed.thermal_focus)
            or (zone.id == 6 and committed.power_focus)
        if should_thaw and zone.thaw_level < 0.5 then
            local amount = 0.1
            if 0.5 - zone.thaw_level < amount then
                amount = 0.5 - zone.thaw_level
            end
            table.insert(effects, {
                kind = "adjust_zone_thaw",
                zone_id = zone.id,
                thaw_delta = amount,
            })
        end
    end
    return effects, state
end
