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

-- His ground velocity in the body's own frame, for the directional blend spaces (D-98):
-- x to his right, z ahead, in m/s, scaled down as a whole so it never asks for more than the
-- walk (or the crouch walk), and zero while still. Backing up plays Walk_Back and sidestepping
-- Walk_Left/Right, so his boots go where his body goes instead of sliding under a forward walk.
function Rig.planar(vel, fwd, right, crouched)
    if not (vel and fwd and right) then return 0, 0 end
    local x = vel.x * right.x + vel.z * right.z
    local z = vel.x * fwd.x + vel.z * fwd.z
    local m = math.sqrt(x * x + z * z)
    if m ~= m or m < Rig.STILL then return 0, 0 end
    local k = Rig.speed(m, crouched) / m
    return x * k, z * k
end

-- Push the parameters into each Animator (skips rigs that are gone).
function Rig.drive(rigs, v, crouched, vx, vz)
    local s = Rig.speed(v, crouched)
    for _, r in rigs do
        if r and r.valid then
            r:set_anim_param("speed", s)
            r:set_anim_param("vx", vx or 0)
            r:set_anim_param("vz", vz or s)
            r:set_anim_param("crouched", crouched == true)
        end
    end
    return s
end

-- ---------------------------------------------------------------- the torch in his right hand (D-82)
-- The Flashlight entity is the torch's own frame (lens at the origin, beam down -z), a child of the
-- player. The hand is where the IK puts it (build_house.py: Hand.R aims at "Torch Grip" with
-- match_rotation), so only the torch moves here. It swings about the right shoulder with the
-- view's pitch, a hand's lag behind the eyes, and points where he looks.
Rig.TORCH_PIVOT = vector.create(0.21, -0.23, 0.04)  -- from the eyes' height: the shoulder, roughly
Rig.TORCH_ARM = vector.create(0, -0.20, -0.26)      -- pivot to the grip at level gaze
Rig.TORCH_GRIP = 0.15                               -- grip to lens along the barrel
Rig.TORCH_SWING = 0.6                               -- the arm rises 0.6 of the pitch; the wrist does the rest
Rig.TORCH_LAG = 14                                  -- 1/s: the hand follows the eyes in about 70 ms

local function rot_x(v, deg)
    local r = math.rad(deg)
    local c, s = math.cos(r), math.sin(r)
    return vector.create(v.x, v.y * c - v.z * s, v.y * s + v.z * c)
end

-- The hand's pitch one frame on: exponential follow of the eyes, never past the pitch clamp.
function Rig.hand_pitch(hand, eyes, dt)
    if type(hand) ~= "number" or hand ~= hand then return eyes end
    local k = 1 - math.exp(-Rig.TORCH_LAG * math.max(0, dt))
    return hand + (eyes - hand) * k
end

-- The torch's local position (the lens) for a hand pitch in degrees and the eyes' height above
-- the feet: the grip swings about the shoulder by TORCH_SWING of the pitch, then the barrel points
-- along the full pitch.
function Rig.torch_pose(pitch, eye_y)
    local pivot = Rig.TORCH_PIVOT + vector.create(0, eye_y, 0)
    local grip = pivot + rot_x(Rig.TORCH_ARM, pitch * Rig.TORCH_SWING)
    return grip + rot_x(vector.create(0, 0, -Rig.TORCH_GRIP), pitch)
end

-- How much further back (m) the first-person body sits, crouched and looking down. Crouched, his
-- belly and the sweater hem come up under the eyes; looking down past 20 degrees the near plane
-- cut the hem into a thin band across the view (the paul_crouch still, D-96). Games with a
-- full first-person body slide it back with pitch; this slides it up to 12 cm by 70 degrees down.
-- Crouched at all, the pose's forward lean brings his neck and collar to 13 cm of the eyes
-- (D-98, once the crouch pose really played): a 5 cm base slide keeps them 15 cm clear.
Rig.CROUCH_BACK = 0.12
Rig.CROUCH_BASE = 0.065
function Rig.fp_back(pitch, crouch)
    if type(pitch) ~= "number" or pitch ~= pitch then return 0 end
    local c = math.clamp(crouch or 0, 0, 1)
    local down = math.clamp((-pitch - 20) / 50, 0, 1)
    return c * (Rig.CROUCH_BASE + (Rig.CROUCH_BACK - Rig.CROUCH_BASE) * down * down * (3 - 2 * down))
end

return Rig
