-- Her eyes are where it is (scripts/mary_eyes.luau).
local E = require("scripts/mary_eyes")
local T = {}

local function near(a, b, eps) return math.abs(a - b) < (eps or 1e-5) end

function T.she_looks_at_it_wherever_it_is()
    assert(E.target({ alive = true, breathing = "normal", where = "back", paul_in_room = false }) == "sweetheart")
    assert(E.target({ alive = true, breathing = "normal", where = "back", paul_in_room = true }) == "sweetheart")
    assert(E.target({ alive = true, breathing = "normal", where = "front", paul_in_room = true }) == "sweetheart",
        "past his shoulder")
    assert(E.target({ alive = true, breathing = "normal", where = "front", paul_in_room = false }) == "ceiling",
        "it is with him, elsewhere")
    assert(E.target({ alive = true, breathing = "normal", paul_in_room = true }) == "paul")
end

function T.closed_when_agonal_or_dead()
    assert(E.target({ alive = true, breathing = "agonal", where = "back" }) == "closed")
    assert(E.target({ alive = false, breathing = "none" }) == "closed")
end

function T.the_hag_alternates_between_it_and_paul()
    local s = { alive = true, breathing = "irregular", where = "front", paul_in_room = true, paralysis = true }
    s.t = 0.5 assert(E.target(s) == "sweetheart")
    s.t = 2.0 assert(E.target(s) == "paul")
    s.t = 3.2 assert(E.target(s) == "sweetheart")
end

function T.aim_is_clamped_to_what_her_eyes_can_reach()
    local up = vector.create(0, 1, 0)
    local eye = vector.create(0, 0, 0)
    local d = E.aim(eye, up, vector.create(0, 2, 1))
    assert(near(vector.magnitude(d), 1) and d.z > 0 and d.y > 0.8)
    -- Straight down through the pillow: as far as the cone allows, 80 deg from up.
    local c = E.aim(eye, up, vector.create(1, -5, 0))
    assert(near(vector.dot(c, up), E.FIELD_COS, 1e-4) and c.x > 0)
end

function T.ease_moves_toward_and_stays_unit()
    local a = E.ease(vector.create(0, 1, 0), vector.create(1, 0, 0), 0.05)
    assert(near(vector.magnitude(a), 1) and a.x > 0.5)
end

-- research/08 C18: after Continue she waits at the door; once he is in the room, she looks at him.
function T.after_continue_she_watches_the_door()
    assert(E.target({ alive = true, breathing = "restless", watching_door = true }) == "door")
    assert(E.target({ alive = true, breathing = "restless", watching_door = true, paul_in_room = true }) == "paul")
    assert(E.target({ alive = true, breathing = "agonal", watching_door = true }) == "closed")
end

return T
