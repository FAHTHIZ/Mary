-- The posture of a care task (scripts/posture.luau, research/10 C23).
local P = require("scripts/posture")
local T = {}

function T.eyes_go_down_to_the_bed_but_the_head_still_moves()
    local yaw, pitch = P.clamp(10, 20, 0, 1)
    assert(math.abs(yaw - 10) < 1e-6, "inside the free band yaw is untouched")
    assert(pitch == P.PITCH_MAX)
    yaw = P.clamp(120, -30, 0, 1)
    assert(math.abs(yaw - P.YAW_FREE) < 1e-6)
end

function T.eased_not_snapped()
    local _, pitch = P.clamp(0, 40, 0, 0.1)
    assert(pitch < 40 and pitch > P.PITCH_MAX)
end

function T.wraps_across_180()
    local yaw = P.clamp(-170, -30, 170, 1)
    assert(math.abs(((yaw - 190) + 180) % 360 - 180) < 1e-6, "-170 is 20 degrees from 170")
end

function T.yaw_points_down_minus_z_at_zero()
    assert(math.abs(P.yaw_to(vector.create(0, 0, 0), vector.create(0, 0, -1))) < 1e-6)
end

function T.every_care_task_has_a_duration_under_five_seconds()
    for _, s in P.SECONDS do assert(s > 1 and s <= 5) end
end

return T
