-- The house clocks keep the night's time (scripts/clock_hands.luau).
local Clock = require("scripts/clock_hands")
local T = {}

local function near(a, b) return math.abs(a - b) < 1e-6 end

function T.hands_at_known_times()
    local h, m, s = Clock.angles(1 * 3600 + 58 * 60)        -- 1:58:00, the night begins
    assert(near(h, 59) and near(m, 348) and s == 0)
    h, m, s = Clock.angles(3 * 3600 + 10 * 60 + 30)         -- 3:10:30
    assert(near(h, 95.25) and near(m, 63) and s == 180)
    local _, _, s2 = Clock.angles(3 * 3600 + 10 * 60 + 30.7) -- the second hand ticks, it does not sweep
    assert(s2 == 180)
    h, m = Clock.angles(12 * 3600)
    assert(near(h, 0) and near(m, 0))
end

return T
