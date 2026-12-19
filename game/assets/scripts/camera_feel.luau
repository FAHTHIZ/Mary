-- How Paul's eyes move on top of where he looks (research/17_PHOTOREALISM_GAP_AUDIT.md, section 4).
--
-- A real head is not a camera on a rail. Everything here is a small offset added to the
-- pitch / yaw / roll and eye height that paul.luau already computes, and every part is pure so
-- tests/luau/test_camera_feel.luau can check it without a scene.
--
--   trauma   Eiserloh, "Juicing Your Cameras With Math" (GDC 2016): a value in [0, 1] that
--            scares add to and that falls linearly. Shake = trauma^2 times smooth noise, on the
--            rotation only (moving the eye point through walls reads wrong in 3D).
--   inertia  The head trails a fast turn by a few degrees and rolls into it, like the body-cam
--            rigs people build for Unrecord-style footage: an under-damped spring, small
--            overshoot, settles in about 0.3 s.
--   footfall Each step lands: the eye drops about 6 mm and pitches 0.25 degrees for ~120 ms.
--   breath   Standing still the chest still rises: 2 mm and 0.12 degrees at the breath rate.
--   sway     The exhausted / frightened drift (was three sines in paul.luau) is now noise, so it
--            never visibly repeats.
-- Options "head bob" (S.bob_scale) scales inertia, footfall and breath; 0 turns them off. The
-- trauma shake follows S.shake_scale if set, otherwise the head bob option too.
local Feel = {}

Feel.TRAUMA_DECAY = 0.8      -- per second (a full 1.0 is gone in 1.25 s)
Feel.MAX_PITCH = 2.2         -- degrees at trauma 1
Feel.MAX_YAW = 1.6
Feel.MAX_ROLL = 2.8
Feel.SHAKE_FREQ = 9          -- noise samples per second (a startled flinch, not a quake)
Feel.LAG_K = 120             -- spring stiffness (1/s^2): ~1.75 Hz
Feel.LAG_D = 16              -- damping (1/s): ratio ~0.73, a little overshoot
Feel.LAG_MAX = 6             -- degrees the head may trail the body
Feel.ROLL_PER_DPS = 0.012    -- degrees of roll per degree/second of turn
Feel.ROLL_MAX = 2.5
Feel.STEP_DIP = 0.006        -- metres
Feel.STEP_PITCH = 0.25       -- degrees
Feel.STEP_TIME = 0.12        -- seconds
Feel.BREATH_UP = 0.002
Feel.BREATH_PITCH = 0.12

-- Smooth 1D value noise in [-1, 1]: a hashed lattice with a quintic fade. Seeds keep axes apart.
local function hash(i: number, seed: number): number
    local x = math.sin(i * 127.1 + seed * 311.7) * 43758.5453
    return (x - math.floor(x)) * 2 - 1
end

function Feel.noise(t: number, seed: number?): number
    local s = seed or 0
    local i = math.floor(t)
    local f = t - i
    local u = f * f * f * (f * (f * 6 - 15) + 10)
    local a, b = hash(i, s), hash(i + 1, s)
    return a + (b - a) * u
end

function Feel.new()
    return { trauma = 0, lag = 0, lag_v = 0, roll = 0, step_t = 99, t = 0, last_yaw = nil }
end

function Feel.add_trauma(f, amount: number)
    f.trauma = math.clamp(f.trauma + amount, 0, 1)
end

-- A step has landed (paul.luau footstep()). Heavier when hurrying.
function Feel.step(f, weight: number?)
    f.step_t = 0
    f.step_w = weight or 1
end

local function wrap(a: number): number
    return ((a + 180) % 360) - 180
end

-- One frame. inp: { yaw (deg, the body), stress 0..1, breath 0..1 phase or nil, bob 0..1,
-- shake 0..1 }. Returns pitch, yaw, roll offsets (degrees) and a y offset (metres).
function Feel.update(f, dt: number, inp)
    f.t += dt
    local bob = inp.bob or 1
    local shake_opt = inp.shake or 1

    -- Trauma.
    f.trauma = math.max(0, f.trauma - Feel.TRAUMA_DECAY * dt)
    local k = f.trauma * f.trauma * shake_opt
    local nt = f.t * Feel.SHAKE_FREQ
    local p = Feel.MAX_PITCH * k * Feel.noise(nt, 1)
    local y = Feel.MAX_YAW * k * Feel.noise(nt, 2)
    local r = Feel.MAX_ROLL * k * Feel.noise(nt, 3)

    -- Turn inertia: the head is a spring that the body's yaw drags along.
    local rate = 0
    if f.last_yaw ~= nil and dt > 0 then rate = wrap(inp.yaw - f.last_yaw) / dt end
    f.last_yaw = inp.yaw
    if dt > 0 then
        -- The body moved by rate*dt this frame; the head offset is left behind by that much.
        f.lag -= rate * dt
        local acc = -Feel.LAG_K * f.lag - Feel.LAG_D * f.lag_v
        f.lag_v += acc * dt
        f.lag += f.lag_v * dt
        f.lag = math.clamp(f.lag, -Feel.LAG_MAX, Feel.LAG_MAX)
        local want_roll = math.clamp(-rate * Feel.ROLL_PER_DPS, -Feel.ROLL_MAX, Feel.ROLL_MAX)
        f.roll += (want_roll - f.roll) * (1 - math.exp(-6 * dt))
    end
    y += f.lag * bob
    r += f.roll * bob

    -- Footfall.
    local dy = 0
    if f.step_t < Feel.STEP_TIME then
        local s = math.sin(math.pi * f.step_t / Feel.STEP_TIME) * (f.step_w or 1) * bob
        dy -= Feel.STEP_DIP * s
        p -= Feel.STEP_PITCH * s
    end
    f.step_t += dt

    -- Breath (standing chest rise) and the noise sway of a frightened man.
    if inp.breath then
        -- breath.luau: the inhale is phase 0..0.4, the exhale 0.4..1.
        local ph = inp.breath
        local q = if ph < 0.4 then ph / 0.4 else 1 - (ph - 0.4) / 0.6
        local b = q * q * (3 - 2 * q)
        dy += Feel.BREATH_UP * b * bob
        p -= Feel.BREATH_PITCH * b * bob
    end
    local st = inp.stress or 0
    p += (Feel.noise(f.t * 0.35, 4) * 0.5 + Feel.noise(f.t * 1.3, 5) * 0.15) * st
    r += Feel.noise(f.t * 0.25, 6) * 0.7 * st
    return p, y, r, dy
end

return Feel
