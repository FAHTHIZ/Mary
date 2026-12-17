-- The morphine dropper (scripts/dropper.luau, GAME_DESIGN.md section 5.1).
local D = require("scripts/dropper")
local T = {}

local function hold(d, seconds)
    local t = 0
    while t < seconds - 1e-6 do D.draw(d, 0.1, true) t += 0.1 end
    return d.ml
end

function T.draws_005_ml_per_04_s()
    local d = { ml = 0, t = 0 }
    assert(math.abs(hold(d, 0.4) - 0.05) < 1e-4)
    assert(math.abs(hold(d, 1.6) - 0.25) < 1e-4, "0.25 mL takes 2 s")
end

function T.release_keeps_the_fill_and_resets_progress()
    local d = { ml = 0, t = 0 }
    D.draw(d, 0.3, true)
    D.draw(d, 0.1, false)
    assert(d.ml == 0 and d.t == 0)
    D.draw(d, 0.3, true)
    assert(d.ml == 0, "a tap does not draw")
end

function T.caps_at_one_ml()
    local d = { ml = 0, t = 0 }
    assert(math.abs(hold(d, 30) - D.CAPACITY) < 1e-4)
end

function T.large_dt_does_not_skip_the_rate()
    local d = { ml = 0, t = 0 }
    D.draw(d, 2.0, true)
    assert(math.abs(d.ml - 0.25) < 1e-4)
end

function T.marks_are_reported()
    assert(D.seen(0.2, 0.25) == "The fill line touches the 0.25 mark.")
    assert(D.seen(0.45, 0.5) == "The fill line touches the 0.5 mark.")
    assert(D.seen(0.1, 0.15) == nil)
    assert(D.seen(0.95, 1.0) == "The dropper is full.")
end

function T.enough_needs_two_full_droppers()
    assert(2.0 / D.CAPACITY >= 2)
    assert(2.0 / D.STEP_ML * D.STEP_S >= 16 - 1e-4)
end

function T.shaking_hands_spill_only_when_breaking()
    local ml, s = D.given(0.25, 80, 0.0)
    assert(ml == 0.25 and not s)
    ml, s = D.given(0.25, 30, 0.1)
    assert(math.abs(ml - 0.2) < 1e-4 and s)
    ml, s = D.given(0.25, 30, 0.9)
    assert(ml == 0.25 and not s)
    assert(D.given(0, 10, 0) == 0)
end

return T
