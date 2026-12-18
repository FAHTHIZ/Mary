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

-- X02, the posture beat: in Stage III and IV the first care task is answered, once per Stage.
function T.posture_beat_once_per_stage_three_and_four()
    assert(not A.posture_beat(2, true, {}), "not before Stage III")
    assert(not A.posture_beat(5, true, {}), "not in Stage V")
    assert(not A.posture_beat(3, false, {}), "only while his eyes are on a task")
    assert(A.posture_beat(3, true, {}) and A.posture_beat(4, true, {}))
    assert(not A.posture_beat(3, true, { [3] = true }), "once per Stage")
    assert(A.posture_beat(4, true, { [3] = true }), "Stage IV has its own")
    assert(A.posture_beat(3, true, nil))
end

function T.posture_beat_ignores_the_director_and_the_gap()
    -- may_change would refuse here (RELAX, just after a change); the beat does not ask it.
    assert(not A.may_change(3, "RELAX", 0, 1, 0, true))
    assert(A.posture_beat(3, true, {}))
end

function T.nearest_first_orders_by_distance_without_mutating()
    local from = vector.create(0, 0, 0)
    local opts = { { at = vector.create(5, 0, 0), n = "far" }, { at = vector.create(1, 0, 0), n = "near" },
                   { at = vector.create(0, 0, 3), n = "mid" } }
    local o = A.nearest_first(opts, from)
    assert(o[1].n == "near" and o[2].n == "mid" and o[3].n == "far")
    assert(opts[1].n == "far", "input order kept")
end

return T
