-- Render interpolation of Paul's eyes between physics steps (scripts/interp.luau).
local Interp = require("scripts/interp")
local T = {}

local FIXED = 1 / 60

-- Simulates the engine loop (gameplay.cpp Simulation::tick) for a body walking at `speed` m/s,
-- drawing at `hz`, and returns the drawn x of every frame.
local function run(hz, speed, frames, interp)
    local st = Interp.new()
    local acc, x, out = 0, 0, {}
    local dt = 1 / hz
    for _ = 1, frames do
        acc += dt
        while acc >= FIXED do
            Interp.step(st, vector.create(x, 0, 0), FIXED)   -- scripts' fixed_update, then the step
            x += speed * FIXED
            acc -= FIXED
        end
        local o = Interp.frame(st, vector.create(x, 0, 0), dt, FIXED)
        table.insert(out, if interp then x + o.x else x)
    end
    return out
end

local function spread(xs)
    -- Largest difference between consecutive per-frame movements: 0 for perfectly even motion.
    local lo, hi = math.huge, -math.huge
    for i = 20, #xs do
        local d = xs[i] - xs[i - 1]
        lo, hi = math.min(lo, d), math.max(hi, d)
    end
    return hi - lo
end

function T.walking_is_even_on_a_144_hz_screen()
    local raw = spread(run(144, 1.4, 300, false))
    local smooth = spread(run(144, 1.4, 300, true))
    assert(raw > 0.02, "raw steps should judder: " .. raw)   -- 0 or 2.3 cm a frame
    assert(smooth < 1e-4, "interpolated: " .. smooth)
end

function T.walking_is_even_at_60_and_30()
    assert(spread(run(60, 1.4, 300, true)) < 1e-4)
    assert(spread(run(30, 1.4, 300, true)) < 1e-4)
    assert(spread(run(90, 1.4, 300, true)) < 1e-4)
end

function T.never_more_than_one_step_behind()
    local st = Interp.new()
    Interp.step(st, vector.create(0, 0, 0), FIXED)
    local o = Interp.frame(st, vector.create(0.0233, 0, 0), 0, FIXED)
    assert(math.abs(o.x + 0.0233) < 1e-6 and o.y == 0)
    o = Interp.frame(st, vector.create(0.0233, 0, 0), FIXED, FIXED)
    assert(math.abs(o.x) < 1e-6)
end

function T.a_teleport_is_a_cut()
    local st = Interp.new()
    Interp.step(st, vector.create(0, 0, 0), FIXED)
    local o = Interp.frame(st, vector.create(4, 0, 0), 0.001, FIXED)
    assert(vector.magnitude(o) == 0)
end

return T
