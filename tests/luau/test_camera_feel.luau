-- Paul's camera feel (scripts/camera_feel.luau, research/17 section 4).
local F = require("scripts/camera_feel")
local T = {}

local function run(f, seconds, inp, fn)
    local dt = 1 / 60
    local n = math.floor(seconds / dt)
    local p, y, r, dy = 0, 0, 0, 0
    for i = 1, n do
        if fn then fn(i, inp) end
        p, y, r, dy = F.update(f, dt, inp)
    end
    return p, y, r, dy
end

function T.noise_is_smooth_and_bounded()
    local last = F.noise(0, 1)
    for i = 1, 2000 do
        local v = F.noise(i * 0.01, 1)
        assert(v >= -1 and v <= 1, "bounded")
        assert(math.abs(v - last) < 0.1, "no jumps between close samples")
        last = v
    end
    assert(F.noise(3.3, 1) ~= F.noise(3.3, 2), "seeds give different axes")
end

function T.still_and_calm_is_almost_still()
    local f = F.new()
    local inp = { yaw = 0, stress = 0, bob = 1 }
    local p, y, r, dy = run(f, 2, inp)
    assert(math.abs(p) < 1e-6 and math.abs(y) < 1e-6 and math.abs(r) < 1e-6 and math.abs(dy) < 1e-6)
end

function T.trauma_shakes_then_decays_linearly()
    local f = F.new()
    F.add_trauma(f, 1)
    F.add_trauma(f, 1)
    assert(f.trauma == 1, "clamped to 1")
    local inp = { yaw = 0, stress = 0, bob = 1 }
    local peak = 0
    for _ = 1, 30 do
        local p, y, r = F.update(f, 1 / 60, inp)
        peak = math.max(peak, math.abs(p), math.abs(y), math.abs(r))
        assert(math.abs(p) <= F.MAX_PITCH and math.abs(r) <= F.MAX_ROLL)
    end
    assert(peak > 0.2, "a full fright is visible")
    run(f, 1.3, inp)
    assert(f.trauma == 0, "gone in 1.25 s")
end

function T.shake_option_turns_it_off()
    local f = F.new()
    F.add_trauma(f, 1)
    local p, y, r = F.update(f, 1 / 60, { yaw = 0, stress = 0, bob = 1, shake = 0 })
    assert(p == 0 and y == 0 and r == 0)
end

function T.head_trails_a_turn_and_rolls_into_it_then_settles()
    local f = F.new()
    local inp = { yaw = 0, stress = 0, bob = 1 }
    F.update(f, 1 / 60, inp)
    -- Turn left (yaw increasing) at 180 degrees per second for a third of a second.
    local _, y, r = run(f, 1 / 3, inp, function(_, i) i.yaw += 3 end)
    assert(y < -0.5, "the head is left behind the turn")
    assert(y >= -F.LAG_MAX)
    assert(math.abs(r) > 0.5 and math.abs(r) <= F.ROLL_MAX, "it rolls")
    local _, y2, r2 = run(f, 1.5, inp)
    assert(math.abs(y2) < 0.05 and math.abs(r2) < 0.05, "settles once the turn stops")
end

function T.yaw_wrap_is_not_a_turn()
    local f = F.new()
    F.update(f, 1 / 60, { yaw = 179.5, stress = 0, bob = 1 })
    local _, y = F.update(f, 1 / 60, { yaw = -179.5, stress = 0, bob = 1 })
    assert(y < 0 and y > -1.5, "crossing 180 is a one degree turn left, not 359 right")
end

function T.a_step_lands()
    local f = F.new()
    local inp = { yaw = 0, stress = 0, bob = 1 }
    F.step(f, 1)
    local low = 0
    for _ = 1, 10 do
        local _, _, _, dy = F.update(f, 1 / 60, inp)
        low = math.min(low, dy)
    end
    assert(low < -0.004 and low >= -F.STEP_DIP - 1e-9)
    local _, _, _, dy = run(f, 0.3, inp)
    assert(dy == 0, "and recovers")
end

function T.head_bob_off_removes_inertia_step_and_breath()
    local f = F.new()
    local inp = { yaw = 0, stress = 0, bob = 0, breath = 0.4, shake = 0 }
    F.update(f, 1 / 60, inp)
    F.step(f, 1)
    local p, y, r, dy = run(f, 0.1, inp, function(_, i) i.yaw += 4 end)
    assert(p == 0 and y == 0 and r == 0 and dy == 0)
end

function T.breath_lifts_at_the_top_of_the_inhale()
    local f = F.new()
    local _, _, _, lo = F.update(f, 1 / 60, { yaw = 0, stress = 0, bob = 1, breath = 0 })
    local _, _, _, hi = F.update(f, 1 / 60, { yaw = 0, stress = 0, bob = 1, breath = 0.4 })
    assert(lo < 1e-6 and math.abs(hi - F.BREATH_UP) < 1e-6)
end

function T.fear_sways_without_repeating()
    local f = F.new()
    local inp = { yaw = 0, stress = 1, bob = 1 }
    local a = {}
    for i = 1, 600 do
        local p = F.update(f, 1 / 60, inp)
        a[i] = p
    end
    local moved = 0
    for i = 2, 600 do moved += math.abs(a[i] - a[i - 1]) end
    assert(moved > 0.05, "it drifts")
    for i = 1, 600 do assert(math.abs(a[i]) < 0.7) end
end

return T
