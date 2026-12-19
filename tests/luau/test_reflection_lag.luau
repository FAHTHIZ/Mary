-- The reflection lags (scripts/reflection_lag.luau, JUMPSCARE_CATALOGUE X04).
local L = require("scripts/reflection_lag")
local T = {}

local function s(o)
    local b = { done = false, stage = 3, state = "BUILD", mirror = { hall_mirror = true, covered = false },
                watched = 3, turn_rate = 90, paralysis = false, cinematic = false, vigil = false, power = true }
    for k, v in o or {} do b[k] = v end
    return b
end

function T.once_from_stage_three_while_he_turns_at_the_hall_mirror()
    assert(L.should(s()), "Stage III, BUILD, watching the hall mirror, turning")
    assert(L.should(s({ state = "PEAK", stage = 5, turn_rate = -60 })), "either direction, later stages")
    assert(not L.should(s({ stage = 2 })), "not before Stage III")
    assert(not L.should(s({ done = true })), "once in the night")
    assert(not L.should(s({ turn_rate = 10 })), "only when he turns his head")
    assert(not L.should(s({ watched = 0.5 })), "only once he has been looking into it")
end

function T.never_in_a_breather_or_over_other_states()
    assert(not L.should(s({ state = "RELAX" })))
    assert(not L.should(s({ state = "FADE" })))
    assert(not L.should(s({ paralysis = true })))
    assert(not L.should(s({ cinematic = true })))
    assert(not L.should(s({ vigil = true })))
    assert(not L.should(s({ power = false })), "the glass is shut after the fuse")
end

function T.only_the_hall_mirror_uncovered()
    local none = s()
    none.mirror = nil   -- (a nil in the override table would not replace the default)
    assert(not L.should(none), "no mirror in view")
    assert(not L.should(s({ mirror = { hall_mirror = false } })), "not the windows or the cabinet")
    assert(not L.should(s({ mirror = { hall_mirror = true, covered = true } })), "a towel over it")
end

-- He turns 90 degrees in 0.5 s at 60 fps, then holds still.
local function turn(h, from, to, secs, t0)
    local t = t0
    local n = math.floor(secs * 60)
    for i = 0, n do
        t = t0 + i / 60
        L.record(h, t, from + (to - from) * i / n)
    end
    return t
end

function T.the_body_runs_a_fraction_behind_then_catches_up()
    local h = L.new()
    L.record(h, 0, 0)
    L.begin(h, 0.0)
    local t = turn(h, 0, 90, 0.5, 0)
    local off = L.offset(h, t, 90)
    -- 0.32 s behind a 180 deg/s turn: about 57.6 deg back, but it was still turning only 0.18 s
    -- before the end, so the delayed yaw is 90 * (0.5 - 0.32) / 0.5 = 32.4 -> offset -57.6.
    assert(math.abs(off + 57.6) < 2, "lags by DELAY: " .. off)
    -- He stops; within DELAY the reflection reaches him and it ends by itself.
    for i = 1, 30 do L.record(h, t + i / 60, 90) end
    local o2 = L.offset(h, t + 0.5, 90)
    assert(math.abs(o2) < 0.5 and not h.active, "caught up and done: " .. o2)
end

function T.never_longer_than_longest_and_lets_go_smoothly()
    local h = L.new()
    L.record(h, 0, 0)
    L.begin(h, 0)
    -- He keeps turning for 3 s.
    local t = turn(h, 0, 540, 3, 0)
    local mid = L.offset(h, L.LONGEST + L.DELAY / 2, 0)   -- yaw value irrelevant to the fade test
    assert(h.active, "still letting go")
    local last = L.offset(h, L.LONGEST + L.DELAY + 0.01, 0)
    assert(last == 0 and not h.active, "ended after LONGEST + DELAY")
    assert(t > L.LONGEST)
    assert(math.abs(mid) <= 180, "fading offset stays a real angle")
end

function T.unwraps_across_180()
    local h = L.new()
    L.record(h, 0, 170)
    L.record(h, 0.1, -170)   -- turned 20 degrees through the seam
    local y = L.yaw_at(h, 0.05)
    assert(math.abs(L.wrap(y - 180)) < 0.01, "midway is 180, not 0: " .. y)
    assert(math.abs(L.turn_rate(h, 0.1) - 200) < 0.5, "20 deg in 0.1 s")
end

function T.inactive_is_zero()
    local h = L.new()
    L.record(h, 0, 30)
    assert(L.offset(h, 0, 30) == 0)
end

return T
