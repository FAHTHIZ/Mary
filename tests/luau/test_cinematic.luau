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

function T.the_opening_is_well_formed_and_under_a_minute()
    local ok, why = Cine.valid(Opening.SHOTS)
    assert(ok, why)
    local len = Cine.length(Opening.SHOTS)
    assert(len >= 45 and len <= 60, "length " .. len)
    local last = Opening.SHOTS.cues[#Opening.SHOTS.cues]
    assert(last.cue == "control", "the take ends by giving him his body")
end

function T.the_opening_ends_where_paul_stands_facing_the_door()
    local tr = Opening.SHOTS.tracks
    local p = Cine.sample(tr.pos, 51)
    assert(near(p.x, Opening.BODY.x) and near(p.z, Opening.BODY.z), "camera over his feet")
    assert(near(Cine.sample(tr.yaw, 51, true) % 360, 180, 0.5))
    assert(near(Cine.sample(tr.roll, 51), 0))
end

function T.the_first_image_is_the_monitor()
    -- Before he sits up the camera looks along the pillow at the receiver.
    local tr = Opening.SHOTS.tracks
    local yaw = Cine.sample(tr.yaw, 15, true)
    local pos = Cine.sample(tr.pos, 15)
    local want = Cine.yaw_to(pos, vector.create(5.8, 2.758 + 0.67, 0.5))
    assert(near(yaw, want, 0.5))
end

function T.the_lightning_lands_while_he_is_looking_into_the_window()
    -- PRODUCTION_BIBLE 4.1 rule 5: the glass is introduced by showing it, then breaking it.
    local tr = Opening.SHOTS.tracks
    local flash
    for _, c in Opening.SHOTS.cues do if c.cue == "lightning" then flash = c.t end end
    local pos = Cine.sample(tr.pos, flash)
    local want = Cine.yaw_to(pos, vector.create(5.6, 2.758 + 1.42, -0.06))
    assert(math.abs(((Cine.sample(tr.yaw, flash, true) - want + 180) % 360) - 180) < 6)
    local body
    for _, c in Opening.SHOTS.cues do if c.cue == "body" then body = c.t end end
    assert(body and body < flash, "his reflection exists before the window shows it")
end

function T.the_first_human_sound_is_his_breath()
    local first
    for _, c in Opening.SHOTS.cues do
        if c.cue == "breath_in" or c.cue == "mary_pain" or c.cue == "paul_wake" then first = first or c.cue end
    end
    assert(first == "breath_in")
end

-- Peak per-frame acceleration of a track sampled at 60 fps (units per second squared).
local function peak_accel(track, angle, len)
    local dt = 1 / 60
    local function at(t)
        local v = Cine.sample(track, t, angle)
        return if type(v) == "number" then v else vector.magnitude(v)
    end
    local function comp(t, k)
        local v = Cine.sample(track, t, angle)
        if type(v) == "number" then return v end
        return if k == 1 then v.x elseif k == 2 then v.y else v.z
    end
    local worst = 0
    local comps = if type(track[1].v) == "number" then 1 else 3
    for k = 1, comps do
        local t = 0
        while t < len do
            local a, b, c = comp(t, k), comp(t + dt, k), comp(t + 2 * dt, k)
            local d1, d2 = b - a, c - b
            if angle then
                d1 = ((d1 + 180) % 360) - 180
                d2 = ((d2 + 180) % 360) - 180
            end
            worst = math.max(worst, math.abs(d2 - d1) / (dt * dt))
            t += dt
        end
    end
    local _ = at
    return worst
end

function T.the_opening_camera_never_jolts()
    -- A held key followed by a move must start from rest: no track may change speed faster than
    -- a head can (the old "heavy" ease went from still to 49 deg/s in one frame when he sat up).
    local tr = Opening.SHOTS.tracks
    local len = Cine.length(Opening.SHOTS)
    assert(peak_accel(tr.pos, false, len) < 3, "position " .. peak_accel(tr.pos, false, len))
    for _, name in { "yaw", "pitch", "roll" } do
        local a = peak_accel(tr[name], name == "yaw", len)
        assert(a < 300, name .. " " .. a)
    end
end

function T.eases_start_from_rest_except_out()
    for name, f in Cine.EASE do
        if name ~= "out" and name ~= "linear" then
            assert(f(0.001) < 0.0005, name .. " starts at full speed")
        end
    end
end

function T.the_take_ends_where_play_begins()
    -- paul.luau draws the eyes at eye_height (1.68) less 1.5 cm, facing BODY_YAW, pitch -4, level.
    local tr = Opening.SHOTS.tracks
    local len = Cine.length(Opening.SHOTS)
    local pos = Cine.sample(tr.pos, len)
    assert(near(pos.y - Opening.BODY.y, 1.68 - 0.015) and near(pos.x, Opening.BODY.x) and near(pos.z, Opening.BODY.z))
    assert(near(Cine.sample(tr.yaw, len, true) % 360, Opening.BODY_YAW % 360))
    assert(near(Cine.sample(tr.pitch, len), -4) and near(Cine.sample(tr.roll, len), 0))
    assert(near(Cine.sample(tr.sway, len), 0))
end

return T
