-- Baseline facts and anomalies (scripts/anomalies.luau, GAME_DESIGN.md section 19).
local A = require("scripts/anomalies")
local T = {}

local eye = vector.create(0, 1.6, 0)
local fwd = vector.create(0, 0, -1)

function T.only_where_he_cannot_see()
    assert(not A.unseen(eye, fwd, vector.create(0, 1.6, -3), false), "straight ahead is seen")
    assert(not A.unseen(eye, fwd, vector.create(1.5, 1.6, -3), false), "peripheral counts as seen")
    assert(A.unseen(eye, fwd, vector.create(0, 1.6, 3), false), "behind him")
    assert(A.unseen(eye, fwd, vector.create(3, 1.6, 0), false), "at his side")
    assert(A.unseen(eye, fwd, vector.create(0, 1.6, -3), true), "behind a wall")
end

function T.only_in_stage_two_onwards_while_building()
    assert(not A.may_change(1, "BUILD", 999, 1, 0))
    assert(not A.may_change(2, "RELAX", 999, 1, 0))
    assert(not A.may_change(2, "FADE", 999, 1, 0))
    assert(not A.may_change(2, "BUILD", 10, 1, 0), "one change per gap")
    assert(A.may_change(2, "BUILD", 999, 1, 0))
    assert(A.may_change(4, "PEAK", 999, 1, 0))
    assert(not A.may_change(2, "BUILD", 999, 1, 0.5), "a chance, not a certainty")
end

function T.swap_and_restore()
    local base = { "a", "b", "c" }
    local o = A.swapped(base, 1, 2)
    assert(o[1] == "b" and o[2] == "a" and o[3] == "c")
    assert(base[1] == "a", "the baseline is not touched")
    assert(not A.same(o, base))
    assert(A.same(A.swapped(o, 1, 2), base))
    assert(A.same(true, true) and not A.same(true, false))
end

function T.noticed_then_ignored_once()
    local a = {}
    assert(A.tick(a, 0, false) == nil)
    assert(A.tick(a, 5, true) == "noticed")
    assert(A.tick(a, 6, true) == nil)
    assert(A.tick(a, 5 + A.IGNORED_AFTER, false) == "ignored")
    assert(A.tick(a, 900, false) == nil, "pushes only once")
end

function T.posture_beat_is_certain_once_per_stage_from_three()
    assert(not A.posture_beat(2, "BUILD", 999, true, 0), "not before Stage III")
    assert(A.posture_beat(3, "BUILD", 999, true, 0), "Stage III, a new care task: certain")
    assert(A.posture_beat(5, "PEAK", 999, true, nil), "no beats yet counts as none")
    assert(not A.posture_beat(3, "BUILD", 999, false, 0), "only as a task begins")
    assert(not A.posture_beat(3, "BUILD", 999, true, 1), "once per stage")
    assert(not A.posture_beat(4, "RELAX", 999, true, 0), "never in a breather")
    assert(not A.posture_beat(4, "BUILD", 10, true, 0), "not straight after another change")
    assert(not A.posture_beat(6, "PEAK", 999, true, 0), "not after the night's end")
end

function T.posture_beat_prefers_the_nearest_door()
    local spots = { ["Far Door"] = vector.create(9, 0, 0), ["Near Door"] = vector.create(1, 0, 0) }
    local opts = { { kind = "photos", i = 1 }, { kind = "door", name = "Far Door" }, { kind = "door", name = "Near Door" } }
    local o = A.beat_choice(opts, vector.create(0, 0, 0), function(c) return spots[c.name] end)
    assert(o.name == "Near Door", "the door nearest where he works")
    local only = { { kind = "tap", name = "Bathroom Tap" } }
    assert(A.beat_choice(only, vector.create(0, 0, 0), function() return nil end).kind == "tap", "no door: any change")
end

return T
