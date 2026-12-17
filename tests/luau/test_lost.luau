-- Lost minutes (design/GAME_DESIGN.md section 22).
local Lost = require("scripts/lost")
local T = {}

local function near(a, b, eps) return math.abs(a - b) < (eps or 1e-6) end

function T.duration_is_90_to_240_seconds()
    assert(Lost.duration(0) == 90 and Lost.duration(1) == 240)
    assert(near(Lost.duration(0.5), 165))
end

function T.once_per_stage_never_in_beats_or_vigil()
    assert(Lost.allowed(3, {}, false, false))
    assert(not Lost.allowed(3, { [3] = true }, false, false))
    assert(Lost.allowed(4, { [3] = true }, false, false))
    assert(not Lost.allowed(3, {}, true, false), "not in sleep paralysis")
    assert(not Lost.allowed(3, {}, false, true), "not in Vigil")
end

function T.longest_recent_gaze_wins()
    local looks = {}
    Lost.remember(looks, "hall", 20)
    Lost.remember(looks, "cabinet", 10)
    assert(Lost.pick(looks) == "hall")
    -- Ten minutes later, a short look at the cabinet beats the old long one.
    Lost.remember(looks, nil, 600)
    Lost.remember(looks, "cabinet", 4)
    assert(Lost.pick(looks) == "cabinet")
end

function T.stands_in_front_facing_the_glass()
    local p, yaw = Lost.stand(vector.create(2, 1.5, 0), vector.create(0, 0, 1))
    assert(near(p.x, 2) and near(p.z, 0.9) and near(p.y, 1.5))
    -- Facing the glass means looking along -Z: yaw 0 in VICTUS (forward = (-sin, 0, -cos)).
    local f = vector.create(-math.sin(math.rad(yaw)), 0, -math.cos(math.rad(yaw)))
    assert(near(f.z, -1) and near(f.x, 0))
    local p2, yaw2 = Lost.stand(vector.create(0, 0, 0), vector.create(-1, 0, 0))
    local f2 = vector.create(-math.sin(math.rad(yaw2)), 0, -math.cos(math.rad(yaw2)))
    assert(near(p2.x, -0.9) and near(f2.x, 1), "faces +X toward a glass facing -X")
end

function T.six_minutes_alone()
    assert(not Lost.alone(359, false))
    assert(Lost.alone(360, false))
    assert(not Lost.alone(400, true))
end

return T
