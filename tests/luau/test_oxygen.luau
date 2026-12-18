-- The oxygen falls (scripts/oxygen.luau, ROADMAP G-42) and the monitor filter (scripts/voice.luau, G-12).
local O = require("scripts/oxygen")
local V = require("scripts/voice")
local T = {}

function T.the_hiss_falls_slowly_and_only_after_the_fuse()
    assert(O.hiss_pitch(nil) == 1, "no fuse, no fall")
    assert(O.hiss_pitch(0) == 1)
    assert(O.hiss_pitch(-5) == 1)
    local prev = 1
    for t = 10, 900, 10 do
        local p = O.hiss_pitch(t)
        assert(p <= prev, "never rises")
        assert(prev - p < 0.01, "too slow to hear move in ten seconds")
        prev = p
    end
    assert(math.abs(O.hiss_pitch(O.FALL) - O.FLOOR) < 1e-6)
    assert(O.hiss_pitch(1e6) == O.FLOOR, "bottoms out")
    assert(O.hiss_pitch(30) > 0.995, "the first minute sounds like nothing")
end

function T.oxygen_rules_unchanged()
    assert(O.supplied(true, false))
    assert(O.supplied(false, true))
    assert(not O.supplied(false, false))
    assert(select(1, O.distress(10)) == 0)
    assert(select(1, O.distress(60)) > 0)
end

function T.the_monitor_is_a_telephone_band()
    assert(V.MONITOR.highpass >= 200 and V.MONITOR.highpass <= 400)
    assert(V.MONITOR.lowpass >= 3000 and V.MONITOR.lowpass <= 4000)
    assert(V.MONITOR.distortion > 0 and V.MONITOR.distortion < 0.5)
    local o = V.through_monitor({ volume = 0.5 })
    assert(o.volume == 0.5 and o.lowpass == V.MONITOR.lowpass and o.highpass == V.MONITOR.highpass)
    assert(V.through_monitor().distortion == V.MONITOR.distortion)
end

return T
