-- Mary's towels (scripts/towels.luau).
local T = {}
local W = require("scripts/towels")

function T.five_rules_each_with_a_picture_and_slovak_words()
    for i = 1, 5 do
        local r = W.RULES[i]
        assert(r and #r.sk > 5 and #r.picture > 2 and #r.en > 5, "rule " .. i)
        local text = W.reading(i)
        assert(string.find(text, r.sk, 1, true) and string.find(text, r.picture, 1, true))
        assert(not string.find(text, r.en, 1, true), "the towel is not translated")
    end
    assert(W.reading(6) == nil)
end

function T.hanging_needs_reach_and_a_look_into_the_glass()
    local eye, fwd = vector.create(0, 1.6, 0), vector.create(0, 0, -1)
    assert(W.can_cover(eye, fwd, vector.create(0, 1.55, -0.9)))
    assert(not W.can_cover(eye, fwd, vector.create(0, 1.55, -1.6)), "too far")
    assert(not W.can_cover(eye, fwd, vector.create(0.8, 1.55, -0.6)), "not looking at it")
    assert(not W.can_cover(eye, vector.create(0, 0, 1), vector.create(0, 1.55, -0.9)), "behind him")
end

function T.three_seconds_in_front_of_it_and_looking_away_starts_again()
    local p, done = 0, false
    for _ = 1, 29 do p, done = W.cover_step(p, 0.1, true) end
    assert(not done and p > 2.8)
    p, done = W.cover_step(p, 0.1, false)
    assert(p == 0 and not done, "looked away: start again")
    for _ = 1, 31 do p, done = W.cover_step(p, 0.1, true) end
    assert(done and p == W.COVER_SECONDS)
end

function T.slips_only_unwatched_far_away_and_while_the_director_builds()
    assert(W.slip_chance(1, 1, "PEAK", 100, 10, true) == 0, "never in Stage I")
    assert(W.slip_chance(1, 3, "PEAK", 5, 10, false) == 0, "watched recently")
    assert(W.slip_chance(1, 3, "PEAK", 100, 2, false) == 0, "he is right there")
    assert(W.slip_chance(1, 3, "RELAX", 100, 10, false) == 0)
    assert(W.slip_chance(1, 3, nil, 100, 10, false) == 0)
    assert(W.slip_chance(1, 3, "BUILD", 100, 10, false) > 0)
    assert(W.slip_chance(1, 2, "RELAX", 100, 10, true) == 1, "the Stage II beat ignores the Director")
    assert(W.slip_chance(1, 2, "RELAX", nil, 10, true) == 1, "never seen counts as unseen")
end

function T.falls_a_step_out_from_the_wall_onto_the_floor()
    local p = W.fall_point(vector.create(3.65, 4.3, 5.23), vector.create(0, 0, -1), 2.758)
    assert(math.abs(p.z - 4.98) < 1e-4 and math.abs(p.y - 2.773) < 1e-4 and math.abs(p.x - 3.65) < 1e-4)
end

return T
