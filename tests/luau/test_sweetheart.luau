-- The Sweetheart's distance rule (design/GAME_DESIGN.md section 7).
local Sweet = require("scripts/sweetheart")
local T = {}

function T.distance_closes_over_the_night()
    assert(math.abs(Sweet.distance(0, 0, 100) - 3.0) < 1e-6)
    assert(math.abs(Sweet.distance(72 * 60, 0, 100) - 1.2) < 1e-6)
    assert(Sweet.distance(36 * 60, 0, 100) < 3.0 and Sweet.distance(36 * 60, 0, 100) > 1.2)
end

function T.distance_never_below_minimum()
    assert(Sweet.distance(72 * 60, 1, 0) == Sweet.min_distance)
end

function T.peripheral_band_is_inside_its_standing_angle()
    assert(Sweet.peripheral_inner < Sweet.peripheral_outer)
    assert(Sweet.edge_angle > Sweet.peripheral_outer, "it must be fully drawn where it stands")
end

function T.facing_yaw_turns_plus_z_toward_the_target()
    local o = vector.create(0, 0, 0)
    assert(math.abs(Sweet.facing_yaw(o, vector.create(0, 0, 2))) < 1e-6)
    assert(math.abs(Sweet.facing_yaw(o, vector.create(2, 5, 0)) - 90) < 1e-6, "height is ignored")
    assert(math.abs(math.abs(Sweet.facing_yaw(o, vector.create(0, 0, -1))) - 180) < 1e-6)
    assert(Sweet.facing_yaw(o, vector.create(0, 3, 0)) == nil, "straight above: no yaw")
    -- the rotated +Z, (sin y, 0, cos y), points at the target
    local y = math.rad(Sweet.facing_yaw(vector.create(1, 0, 1), vector.create(4, 0, 5)))
    assert(math.abs(math.sin(y) - 0.6) < 1e-6 and math.abs(math.cos(y) - 0.8) < 1e-6)
end

function T.the_hag_at_her_bedside_only_in_her_room_while_she_lives()
    local S = require("scripts/state")
    local saved = { S.paralysis, S.room, S.mary.alive }
    S.paralysis, S.room, S.mary.alive = true, "marys_room", true
    assert(Sweet.bedside())
    S.room = "hall"
    assert(not Sweet.bedside(), "elsewhere it takes the edge of his view")
    S.room, S.mary.alive = "marys_room", false
    assert(not Sweet.bedside())
    S.mary.alive, S.paralysis = true, false
    assert(not Sweet.bedside())
    S.paralysis, S.room, S.mary.alive = saved[1], saved[2], saved[3]
end

return T
