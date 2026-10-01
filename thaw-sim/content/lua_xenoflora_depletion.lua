-- Development example: steadily deplete one existing xenoflora node.
-- Run from the repository root:
-- cargo run --bin thaw-sim -- --config episodes/route_phased.toml --lua-mod thaw-sim/content/lua_xenoflora_depletion.lua

function tick(tick, nodes, state)
    state = state or {}
    local target = state.node_id
    if target == nil then
        for _, node in ipairs(nodes) do
            if node.resource == "xenoflora_sample" then
                target = node.id
                break
            end
        end
    end

    local effects = {}
    if target ~= nil then
        for _, node in ipairs(nodes) do
            if node.id == target then
                local next_quantity = 0
                if node.current > 0.25 then
                    next_quantity = node.current - 0.25
                end
                effects[1] = {
                    kind = "set_node_quantity",
                    node_id = node.id,
                    quantity = next_quantity,
                }
                break
            end
        end
    end

    return effects, {
        ticks = (state.ticks or 0) + 1,
        node_id = target,
    }
end
