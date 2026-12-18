-- The shadow leak (scripts/shadow_leak.luau, research/08 C10, ROADMAP G-25).
local L = require("scripts/shadow_leak")
local T = {}

local v = vector.create
local PAUL, FWD = v(0, 0, 0), v(0, 0, -1)       -- facing -Z
local BODY = v(0.3, 0, 1.6)                     -- behind him (+Z), slightly to the side

function T.only_frontstage_and_at_most_one_step_in_four()
    local st = {}
    assert(not L.decide(st, "RELAX", 0), "never in RELAX")
    assert(not L.decide({}, "FADE", 0))
    local leaks, steps = 0, 400
    st = {}
    local last = -100
    for i = 1, steps do
        if L.decide(st, "BUILD", 0) then
            assert(i - last >= L.EVERY, "at most one in four")
            last = i
            leaks += 1
        end
    end
    assert(leaks == steps // L.EVERY, "with every roll low it leaks exactly one step in four")
    assert(L.decide({}, "PEAK", 0), "the first frontstage step may leak")
    assert(not L.decide({}, "PEAK", 0.9), "a high roll does not")
end

function T.the_lamp_must_be_behind_him_and_behind_it()
    assert(L.casts(v(0, 2, 4), 9, BODY, PAUL, FWD), "lamp behind, further back: the shadow falls ahead")
    assert(not L.casts(v(0, 2, -3), 9, BODY, PAUL, FWD), "a lamp in front throws it behind him")
    assert(not L.casts(v(0, 2, 1.0), 9, BODY, PAUL, FWD), "a lamp between them throws it away from him")
    assert(not L.casts(v(0, 2, 12), 9, BODY, PAUL, FWD), "too far for a shadow to read")
    assert(not L.casts(v(0, 2, 4), 9, BODY, PAUL, v(0, 1, 0)), "no horizontal facing, no verdict")
end

function T.pick_takes_the_nearest_lit_clear_lamp()
    local far = { pos = v(0, 2, 6), range = 9, lit = true }
    local near = { pos = v(0, 2, 3), range = 9, lit = true }
    local dark = { pos = v(0, 2, 2.5), range = 9, lit = false }
    assert(L.pick({ far, near, dark }, BODY, PAUL, FWD) == near)
    assert(L.pick({ far, near }, BODY, PAUL, FWD, function(p) return p.z > 5 end) == far, "a wall hides the near one")
    assert(L.pick({ dark }, BODY, PAUL, FWD) == nil, "after the fuse: no lamps, no shadows")
end

return T
