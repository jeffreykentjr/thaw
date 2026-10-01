-- Development example: create higher-grade cryo crystal across the map.
-- Run from the repository root with:
-- cargo run --bin thaw-sim -- --config episodes/route_phased.toml --lua-mod thaw-sim/content/lua_high_grade_cryo.lua
function tick(tick, nodes, state)
    state = state or {}
    local effects = {}
    for _, node in ipairs(nodes) do
        if node.resource == "cryo_crystal" then
            table.insert(effects, {
                kind = "set_node_quality",
                node_id = node.id,
                quality = 1.0,
            })
        end
    end
    state.ticks = (state.ticks or 0) + 1
    return effects, state
end
