-- After the fuse: silence (scripts/silence.luau).
local Si = require("scripts/silence")
local T = {}

local function near(a, b, eps) return math.abs(a - b) < (eps or 1e-6) end

function T.only_after_the_fuse()
    assert(Si.active(false) and not Si.active(true) and not Si.active(nil))
    assert(Si.gain("hurry_step", false) == 0)
end

function T.noise_costs_distance()
    assert(Si.gain("hurry_step", true) == 0.15 and Si.gain("drop", true) == 0.4)
    assert(Si.gain("spoke", true) == 0.2 and Si.gain("gasp", true) == 0.2)
    assert(Si.gain("step", true) == 0, "walking is quiet enough")
    assert(Si.gain("sweetheart_step", true) == 0)
end

function T.holding_breath_gives_back_and_ends_in_a_gasp()
    local b = { held = 0, rest = 0 }
    local total = 0
    local gasps = 0
    for _ = 1, 210 do
        local holding, gasped, give = Si.breath(b, 0.1, true, true)
        total += give
        if gasped then gasps += 1 end
    end
    assert(gasps == 1, "one gasp at 20 s, then a rest: " .. gasps)
    assert(near(total, 0.05 * 19.9, 0.02), "about 1 m back: " .. total)
    -- Rest: no holding for 4 s after the gasp.
    local holding = Si.breath(b, 0.1, true, true)
    assert(not holding)
end

function T.letting_go_is_quiet_and_needs_silence()
    local b = { held = 0, rest = 0 }
    Si.breath(b, 5, true, true)
    local holding, gasped = Si.breath(b, 0.1, false, true)
    assert(not holding and not gasped and b.held == 0)
    holding = Si.breath(b, 0.1, true, false)
    assert(not holding, "with the lights on it is just Hold")
end

function T.it_can_be_pushed_back_at_most_a_metre()
    assert(Si.apply(0, -2) == -1 and near(Si.apply(0.2, 0.15), 0.35))
end

function T.leds_follow_loudness()
    assert(Si.leds(0.05) == 0 and Si.leds(0.1) == 1 and Si.leds(0.35) == 2 and Si.leds(0.9) == 5 and Si.leds(5) == 5)
    assert(Si.heard(1, 9) == 0 and Si.heard(1, 0.2) == 1 and near(Si.heard(1, 2), 0.25))
end

return T
