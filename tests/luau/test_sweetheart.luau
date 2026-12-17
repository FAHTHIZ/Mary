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

return T
