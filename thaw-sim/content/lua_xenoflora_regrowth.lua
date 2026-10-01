-- User-authored example: healthy xenoflora regrows faster each tick.
-- This script can change resource nodes without adding a Rust mechanic.
-- Run from the repository root with:
-- cargo run --bin thaw-sim -- --config episodes/route_phased.toml --lua-mod thaw-sim/content/lua_xenoflora_regrowth.lua
function tick(tick, nodes, state)
    state = state or {}
    local effects = {}
    for _, node in ipairs(nodes) do
        if node.resource == "xenoflora_sample" then
            local rate = 2.0
            if node.current < 1.0 then
                rate = 3.0
            end
            table.insert(effects, {
                kind = "set_node_regen_rate",
                node_id = node.id,
                regen_rate = rate,
            })
        end
    end
    state.ticks = (state.ticks or 0) + 1
    return effects, state
end
