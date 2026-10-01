-- User-authored rule: clean up to 0.25 pollution from each existing zone per tick.
-- This uses the episode's existing extraction-pollution setting and can restore
-- xenoflora recovery as the local pollution level falls.
function tick(tick, nodes, state, routes, researched, zones)
    state = state or {}
    local effects = {}
    for _, zone in ipairs(zones) do
        local pollution = zone.pollution
        if pollution and pollution > 0 then
            local delta = -0.25
            if pollution < 0.25 then
                delta = -pollution
            end
            table.insert(effects, {
                kind = "adjust_zone_pollution",
                zone_id = zone.id,
                pollution_delta = delta,
            })
        end
    end
    state.ticks = (state.ticks or 0) + 1
    return effects, state
end
