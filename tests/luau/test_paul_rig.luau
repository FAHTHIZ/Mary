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

return T
