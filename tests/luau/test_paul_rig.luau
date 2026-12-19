-- Paul's body rig rules (scripts/paul_rig.luau, R16-7).
local Rig = require("scripts/paul_rig")
local T = {}

function T.speed_is_zero_when_still_and_clamped_to_the_clip()
    assert(Rig.speed(0, false) == 0)
    assert(Rig.speed(0.05, false) == 0, "no shuffle at rest")
    assert(Rig.speed(0 / 0, false) == 0, "NaN is still")
    assert(Rig.speed(nil, false) == 0)
    assert(Rig.speed(1.1, false) == 1.1, "walking")
    assert(Rig.speed(3, false) == Rig.WALK, "never past the walk")
    assert(Rig.speed(3, true) == Rig.CROUCH_WALK, "crouched clamps lower")
end

local function fake(name, mesh, kids)
    local e = { valid = true, name = name, shown = nil, params = {} }
    function e:has(c) return c == "MeshRenderer" and mesh end
    function e:children() return kids or {} end
    function e:set_visible(v) self.shown = v end
    function e:set_anim_param(k, v) self.params[k] = v end
    return e
end

function T.set_visible_reaches_every_mesh_under_the_pivot()
    local a, b = fake("Paul_Body[0]", true), fake("Paul_Clothes[3]", true)
    local bone = fake("Hips", false, { b })
    local rig = fake("Paul Rig", false, { fake("Rig", false, { fake("Paul_Body", false, { a }), bone }) })
    local pivot = fake("Paul Body", false, { rig })
    assert(#Rig.meshes(pivot) == 2)
    Rig.set_visible(pivot, false)
    assert(a.shown == false and b.shown == false)
    assert(pivot.shown == nil, "the pivot has no renderer and is not touched")
end

function T.drive_sets_both_rigs()
    local r1, r2 = fake("Paul Rig"), fake("Paul FP Rig")
    local gone = fake("x"); gone.valid = false
    Rig.drive({ r1, gone, r2 }, 1.2, true)
    assert(r1.params.speed == 0.9 and r1.params.crouched == true)
    assert(r2.params.speed == 0.9 and gone.params.speed == nil)
end

function T.hand_pitch_follows_the_eyes_with_a_lag()
    assert(Rig.hand_pitch(nil, 30, 0.016) == 30, "first frame snaps to the eyes")
    local h = Rig.hand_pitch(0, 30, 0.016)
    assert(h > 0 and h < 30, "partway after one frame")
    local x = 0
    for _ = 1, 60 do x = Rig.hand_pitch(x, 30, 1 / 60) end
    assert(math.abs(x - 30) < 0.01, "there within a second")
    assert(Rig.hand_pitch(10, 10, 0) == 10)
end

function T.torch_rests_below_and_ahead_and_points_with_the_pitch()
    local level = Rig.torch_pose(0, 1.68)
    assert(level.x > 0.15, "right hand")
    assert(level.y < 1.68 - 0.3 and level.y > 1.1, "chest height")
    assert(level.z < -0.25, "ahead of the eyes")
    local up, down = Rig.torch_pose(60, 1.68), Rig.torch_pose(-80, 1.68)
    assert(up.y > level.y and down.y < level.y, "the arm rises and falls with the view")
    -- Grip within reach of the first-person shoulder (0.24 m back, arm 0.527 m).
    for _, p in { -80, -40, 0, 40, 75 } do
        local lens = Rig.torch_pose(p, 1.68)
        local r = math.rad(p)
        local grip = lens - vector.create(0, math.sin(r), -math.cos(r)) * Rig.TORCH_GRIP
        local shoulder = vector.create(0.19, 1.68 - 0.22, 0.22)
        assert(vector.magnitude(grip - shoulder) < 0.52, "reachable at pitch " .. p)
    end
    local crouch = Rig.torch_pose(0, 1.08)
    assert(math.abs((level.y - crouch.y) - 0.6) < 1e-4, "drops with the eyes")
end

function T.the_crouched_body_slides_back_looking_down()
    assert(Rig.fp_back(-80, 0) == 0, "standing: unchanged")
    assert(math.abs(Rig.fp_back(-10, 1) - Rig.CROUCH_BASE) < 1e-9, "crouched, level: the base slide")
    assert(math.abs(Rig.fp_back(-70, 1) - Rig.CROUCH_BACK) < 1e-9)
    local a, b = Rig.fp_back(-35, 1), Rig.fp_back(-50, 1)
    assert(a > Rig.CROUCH_BASE and b > a and b < Rig.CROUCH_BACK)
    assert(math.abs(Rig.fp_back(-70, 0.5) - Rig.CROUCH_BACK / 2) < 1e-9, "eases with the crouch")
    assert(Rig.fp_back(0 / 0, 1) == 0)
end

function T.planar_velocity_is_in_his_own_frame()
    local fwd, right = vector.create(0, 0, 1), vector.create(-1, 0, 0)   -- facing +z
    local x, z = Rig.planar(vector.create(0, 0, 1.1), fwd, right, false)
    assert(math.abs(x) < 1e-5 and math.abs(z - 1.1) < 1e-5, "ahead (vectors are float32)")
    x, z = Rig.planar(vector.create(0, 0, -0.77), fwd, right, false)
    assert(z < -0.7, "backing up")
    x, z = Rig.planar(vector.create(-1.0, 0, 0), fwd, right, false)
    assert(math.abs(x - 1.0) < 1e-5 and math.abs(z) < 1e-5, "to his right")
    x, z = Rig.planar(vector.create(0.03, 0, 0.03), fwd, right, false)
    assert(x == 0 and z == 0, "still")
    x, z = Rig.planar(vector.create(0, 0, 3), fwd, right, true)
    assert(math.abs(z - Rig.CROUCH_WALK) < 1e-5, "never past the crouch walk")
end

return T
