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

return T
