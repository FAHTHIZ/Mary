-- The regard profile (scripts/regard.luau): only patterns count.
local R = require("scripts/regard")
local T = {}

function T.single_looks_do_nothing()
    local p = R.new()
    R.add(p, "glass", 20)
    assert(R.dominant(p) == nil, "under a minute of regard is not a pattern")
end

function T.a_clear_lead_is_a_pattern()
    local p = R.new()
    R.add(p, "glass", 50) R.add(p, "her", 30)
    assert(R.dominant(p) == "glass")
end

function T.a_near_tie_is_no_pattern()
    local p = R.new()
    R.add(p, "her", 40) R.add(p, "away", 35)
    assert(R.dominant(p) == nil)
end

function T.unknown_channels_are_ignored()
    local p = R.new()
    R.add(p, "nothing", 100)
    assert(R.dominant(p) == nil)
end

function T.regard_is_twelve_degrees_and_four_metres()
    local eye, fwd = vector.create(0, 0, 0), vector.create(0, 0, -1)
    assert(R.in_view(eye, fwd, vector.create(0, 0, -3)))
    assert(not R.in_view(eye, fwd, vector.create(0, 0, -5)), "too far")
    assert(not R.in_view(eye, fwd, vector.create(1, 0, -3)), "about 18 degrees off")
end

return T
