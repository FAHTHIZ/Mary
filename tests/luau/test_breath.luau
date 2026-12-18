-- Paul's breath (scripts/breath.luau).
local B = require("scripts/breath")
local Silence = require("scripts/silence")
local T = {}

function T.rest_is_slow_and_fear_and_effort_speed_it_up()
    local rest = B.bpm(0, false, 100)
    assert(rest == 14)
    assert(B.bpm(0, true, 100) > rest)
    assert(B.bpm(1, true, 100) > B.bpm(0, true, 100))
    assert(B.bpm(0, false, 10) > rest)
    assert(B.bpm(1, true, 0) < 45, "never comic")
end

function T.exertion_builds_hurrying_and_takes_half_a_minute_to_fall()
    local b = B.new()
    for _ = 1, 600 do B.exert(b, 1 / 60, true, false) end   -- 10 s hurrying
    assert(b.exert > 0.4)
    local high = b.exert
    for _ = 1, 60 * 20 do B.exert(b, 1 / 60, false, false) end
    assert(b.exert < high * 0.6 and b.exert > high * 0.3)
end

function T.cycle_gives_in_then_out_and_mutes()
    local b = B.new()
    local seen = {}
    for _ = 1, 60 * 10 do
        local e = B.step(b, 1 / 60, 14, false)
        if e then table.insert(seen, e) end
    end
    assert(#seen >= 4 and seen[1] == "out" and seen[2] == "in")
    assert(B.step(b, 1, 14, true) == nil and b.phase == 0)
end

function T.shaky_only_when_frightened()
    assert(B.kind(90, 0, 0.0) == "breath")
    assert(B.kind(5, 0, 0.3) == "shaky")
end

function T.never_the_same_clip_twice_in_a_row()
    local b = B.new()
    local last
    for i = 1, 40 do
        local c = B.pick(b, "breath", (i % 4) / 4 + 0.01)
        assert(c ~= last)
        last = c
    end
end

function T.hard_breath_is_a_noise_only_after_the_fuse()
    assert(B.audible(0.8) and not B.audible(0.2))
    assert(Silence.gain("hard_breath", true) > 0 and Silence.gain("hard_breath", false) == 0)
end

function T.catches_with_her_only_at_the_bed()
    assert(B.catch(20, 1.0) == B.CATCH_MAX)
    assert(B.catch(5, 1.0) == 5)
    assert(B.catch(20, 6.0) == 0)
end

function T.heart_is_calm_and_silent_at_rest_and_never_races_absurdly()
    assert(B.heart_bpm(100, 0, 0) == 62)
    assert(B.heart_volume(100, 0) == 0)
    assert(B.heart_bpm(0, 1, 1) <= 118)
    assert(B.heart_volume(10, 0) > 0 and B.heart_volume(0, 1) <= B.HEART_MAX)
    assert(B.heart_bpm(80, 0, 1) > B.heart_bpm(80, 0, 0), "it being close raises it")
end

return T
