-- Light makes doors (scripts/glass.luau).
local G = require("scripts/glass")
local T = {}

local function near(a, b, eps) return math.abs(a - b) < (eps or 1e-6) end

function T.kinds_from_tags()
    assert(G.kind({ "window", "mirror" }) == "window")
    assert(G.kind({ "tv", "mirror" }) == "tv")
    assert(G.kind({ "interactable", "hall_mirror", "mirror" }) == "mirror")
    assert(G.kind(nil) == "mirror")
end

function T.a_window_is_a_mirror_only_when_the_room_outshines_the_night()
    assert(G.reflectance("mirror", 0, 2) == 1)
    assert(G.reflectance("window", 0, 2) == 0, "dark room: you see out")
    assert(G.reflectance("window", 2, 2) == 0)
    assert(near(G.reflectance("window", 50, 2), 48 / 50.1))
    assert(G.reflectance("window", 3.1, 2) < G.OPEN_AT and G.reflectance("window", 3.2, 2) > G.OPEN_AT,
        "the door opens a little above 3 lux")
    assert(G.reflectance("tv", 1e6, 2) <= 1)
end

function T.open_needs_reflectance_no_towel_a_recent_glance_and_power()
    assert(G.is_open(1, false, 100, 110, true))
    assert(not G.is_open(1, true, 100, 110, true), "covered")
    assert(not G.is_open(0.3, false, 100, 110, true), "too dim to reflect")
    assert(not G.is_open(1, false, nil, 110, true), "never looked at")
    assert(G.is_open(1, false, 100, 120, true) and not G.is_open(1, false, 100, 120.1, true), "20 s memory")
    assert(not G.is_open(1, false, 100, 101, false), "after the fuse")
end

function T.view_cone_is_35_degrees_and_12_metres()
    local eye, fwd = vector.create(0, 0, 0), vector.create(0, 0, -1)
    local a = math.rad(34)
    assert(G.in_view(eye, fwd, vector.create(math.sin(a) * 3, 0, -math.cos(a) * 3)))
    a = math.rad(36)
    assert(not G.in_view(eye, fwd, vector.create(math.sin(a) * 3, 0, -math.cos(a) * 3)))
    assert(not G.in_view(eye, fwd, vector.create(0, 0, -13)))
end

function T.render_weight_and_lamp_lux()
    assert(G.render_weight("mirror", 1, false) == 1 and G.render_weight("mirror", 1, true) == 0)
    assert(G.render_weight("window", 0, false) == 0.08 and G.render_weight("window", 0.9, false) == 0.9)
    -- 800 lm at 2 m: 800 / (4 pi 4) = 15.9 lux; through a wall, a few percent of that.
    assert(near(G.lux_from(800, 1, 2, true), 800 / (16 * math.pi)))
    assert(G.lux_from(800, 1, 2, false) < 1)
end

return T
