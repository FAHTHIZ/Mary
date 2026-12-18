-- Camera tracks (scripts/cinematic.luau) and the opening shot list (scripts/opening.luau).
local Cine = require("scripts/cinematic")
local Opening = require("scripts/opening")
local T = {}

local function near(a, b, e) return math.abs(a - b) < (e or 1e-4) end

function T.eases_start_at_zero_and_end_at_one()
    for name, f in Cine.EASE do
        assert(near(f(0), 0) and near(f(1), 1), name)
    end
end

function T.sampling_holds_the_ends_and_interpolates()
    local tr = { { t = 0, v = 0 }, { t = 10, v = 10 } }
    assert(near(Cine.sample(tr, -1), 0) and near(Cine.sample(tr, 20), 10))
    assert(near(Cine.sample(tr, 5), 5))
end

function T.angles_take_the_short_way_round()
    assert(near(Cine.lerp_angle(170, -170, 0.5) % 360, 180, 1e-3))
end

function T.yaw_convention_matches_the_engine()
    local o = vector.create(0, 0, 0)
    assert(near(Cine.yaw_to(o, vector.create(0, 0, -1)), 0))
    assert(near(math.abs(Cine.yaw_to(o, vector.create(0, 0, 1))), 180))
    assert(near(Cine.yaw_to(o, vector.create(-1, 0, 0)), 90))
end

function T.to_local_undoes_the_body_yaw()
    local o = vector.create(5, 0, 1)
    local w = vector.create(5, 1.7, 3)   -- 2 m north of a body facing north (yaw 180)
    local l = Cine.to_local(o, 180, w)
    assert(near(l.x, 0) and near(l.y, 1.7) and near(l.z, -2), "in front is local -Z")
end

function T.the_opening_is_well_formed_and_about_38_seconds()
    local ok, why = Cine.valid(Opening.SHOTS)
    assert(ok, why)
    local len = Cine.length(Opening.SHOTS)
    assert(len >= 35 and len <= 45, "length " .. len)
    local last = Opening.SHOTS.cues[#Opening.SHOTS.cues]
    assert(last.cue == "control", "the take ends by giving him his body")
end

function T.the_opening_ends_where_paul_stands_facing_the_door()
    local tr = Opening.SHOTS.tracks
    local p = Cine.sample(tr.pos, 40)
    assert(near(p.x, Opening.BODY.x) and near(p.z, Opening.BODY.z), "camera over his feet")
    assert(near(Cine.sample(tr.yaw, 40, true) % 360, 180, 0.5))
    assert(near(Cine.sample(tr.roll, 40), 0))
end

function T.the_first_image_is_the_monitor()
    -- Before he sits up the camera looks along the pillow at the receiver.
    local tr = Opening.SHOTS.tracks
    local yaw = Cine.sample(tr.yaw, 15, true)
    local pos = Cine.sample(tr.pos, 15)
    local want = Cine.yaw_to(pos, vector.create(5.8, 2.758 + 0.67, 0.5))
    assert(near(yaw, want, 0.5))
end

return T
