-- Her hand closes (scripts/grip.luau, JUMPSCARE_CATALOGUE X03).
local G = require("scripts/grip")
local T = {}

local function s(o)
    local b = { stage = 4, held_for = 10, done = false, lucid = false, alive = true, paralysis = false }
    for k, v in o or {} do b[k] = v end
    return b
end

function T.once_in_stage_four_after_holding_on()
    assert(G.should(s()), "Stage IV, held 10 s")
    assert(not G.should(s({ stage = 3 })), "not in Stage III")
    assert(not G.should(s({ stage = 5 })), "not in Stage V")
    assert(not G.should(s({ held_for = 2 })), "not as he takes it")
    assert(not G.should(s({ done = true })), "once in the night")
    assert(not G.should(s({ alive = false })))
end

function T.never_over_the_look_or_the_paralysis()
    assert(not G.should(s({ lucid = true })), "the Look owns her eyes")
    assert(not G.should(s({ paralysis = true })), "the paralysis owns her eyes")
end

function T.she_looks_past_him()
    local her, his = vector.create(0, 1, 0), vector.create(0, 1, 1)
    local p = G.past(her, his)
    assert(math.abs(p.z - (1 + G.PAST)) < 1e-4 and math.abs(p.y - 1) < 1e-4, "beyond him on her line to him")
end

return T
