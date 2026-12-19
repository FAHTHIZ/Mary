-- Paul's body (R16-7, tools/make_paul.py): the rules for the two copies of his rig. "Paul Rig" is
-- the whole man and is drawn only into mirrors; "Paul FP Rig" (no head) is drawn only by his eyes.
-- Both play anim/paul.vanim: Idle to Walk on `speed`, Crouch_Idle to Crouch_Walk once `crouched`.
--
-- Pure rules here; paul.luau feeds them each frame and opening.luau hides the mirror body while he
-- is lying down.
local Rig = {}

Rig.STILL = 0.08       -- m/s under which he is standing, not shuffling (no foot slide at rest)
Rig.WALK = 1.6         -- the controller's Walk point: the clip's own pace in m/s
Rig.CROUCH_WALK = 0.9  -- the controller's Crouch_Walk point

-- The `speed` parameter for a horizontal ground speed in m/s. Clamped so a stumble or a shove
-- from the camera feel never asks for more than the walk; zero while still.
function Rig.speed(v, crouched)
    if type(v) ~= "number" or v ~= v or v < Rig.STILL then return 0 end
    return math.min(v, if crouched then Rig.CROUCH_WALK else Rig.WALK)
end

-- Every entity under (and including) e that draws something. set_visible is not recursive, and a
-- rig is a pivot, an Animator, bones and mesh entities.
function Rig.meshes(e, out)
    out = out or {}
    if not e or not e.valid then return out end
    if e:has("MeshRenderer") then table.insert(out, e) end
    for _, c in e:children() do Rig.meshes(c, out) end
    return out
end

function Rig.set_visible(e, v)
    for _, m in Rig.meshes(e) do m:set_visible(v) end
end

-- Push the parameters into each Animator (skips rigs that are gone).
function Rig.drive(rigs, v, crouched)
    local s = Rig.speed(v, crouched)
    for _, r in rigs do
        if r and r.valid then
            r:set_anim_param("speed", s)
            r:set_anim_param("crouched", crouched == true)
        end
    end
    return s
end

return Rig
