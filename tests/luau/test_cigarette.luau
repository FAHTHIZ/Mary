-- The cigarette on the back porch (scripts/cigarette.luau, GAME_DESIGN 4.1): +25, once, over
-- three minutes, and only while he stays out there.
local C = require("scripts/cigarette")
local T = {}

function T.the_porch_is_the_deck_outside_the_back_door()
    assert(C.on_porch(vector.create(3.6, 0.9, 10.9)))
    assert(not C.on_porch(vector.create(3.6, 0.9, 9.0)))      -- the kitchen
    assert(not C.on_porch(vector.create(3.6, 0.9, 13.0)))     -- the yard
    assert(not C.on_porch(nil))
end

function T.three_minutes_on_the_porch_give_twenty_five()
    local st, total, done = { t = 0 }, 0, nil
    for _ = 1, 200 do
        local g, d = C.step(st, 1.0, true)
        total += g
        if d then done = d break end
    end
    assert(done == "finished")
    assert(math.abs(total - 25) < 1e-6)
    assert(st.t == 180)
end

function T.walking_off_drops_the_rest()
    local st, total = { t = 0 }, 0
    for _ = 1, 60 do total += (C.step(st, 1.0, true)) end
    local g, d = C.step(st, 1.0, false)
    assert(d == "dropped" and g == 0)
    assert(math.abs(total - 25 / 3) < 1e-6)
end

return T
