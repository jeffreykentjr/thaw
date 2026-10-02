-- Operating the shelf control starts a one-time local thaw pulse.
-- The continuation remembers the activation so the cumulative control list
-- cannot apply the same pulse again after later ticks or snapshot restore.
function tick(tick, nodes, state, routes, researched, zones, used_controls)
    state = state or {}
    local effects = {}
    if not state.shelf_thawed then
        for _, interaction_id in ipairs(used_controls) do
            if interaction_id == 1 then
                table.insert(effects, {
                    kind = "adjust_zone_thaw",
                    zone_id = 1,
                    thaw_delta = 0.25,
                })
                state.shelf_thawed = true
                break
            end
        end
    end
    return effects, state
end
