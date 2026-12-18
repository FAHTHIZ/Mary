-- The posture of a care task (research/10 C23; The Mortuary Assistant, Thomas Grip's "playing
-- Tetris while the ghost stands behind you"). Turning her, swabbing her mouth, changing the
-- dressing and giving the drops are done looking down at her, for the few seconds the work
-- takes. The head can still move (YAW_FREE degrees either side, pitch inside a band below the
-- horizon); it cannot look away. This is never used to point the player at the Sweetheart:
-- the house uses these seconds because his eyes are busy (research/10 §4).
local Posture = {}

Posture.SECONDS = { turn = 4.0, swab = 3.0, dressing = 4.5, morphine = 2.5 }
Posture.YAW_FREE = 25
Posture.PITCH_MIN = -60
Posture.PITCH_MAX = -12

-- Yaw (degrees, engine convention: 0 looks down -Z) from eye to target.
function Posture.yaw_to(eye, target)
    local d = target - eye
    return math.deg(math.atan2(-d.x, -d.z))
end

local function wrap(a)
    a = a % 360
    if a > 180 then a -= 360 end
    return a
end

-- Clamp a look (yaw, pitch) to the posture around centre_yaw. Eased: k is 0..1 per frame.
function Posture.clamp(yaw, pitch, centre_yaw, k)
    local off = wrap(yaw - centre_yaw)
    local want_off = math.clamp(off, -Posture.YAW_FREE, Posture.YAW_FREE)
    local want_pitch = math.clamp(pitch, Posture.PITCH_MIN, Posture.PITCH_MAX)
    yaw = centre_yaw + off + (want_off - off) * k
    pitch = pitch + (want_pitch - pitch) * k
    return yaw, pitch
end

return Posture
