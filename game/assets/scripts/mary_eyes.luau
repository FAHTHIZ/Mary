-- Her eyes are where it is (design/GAME_DESIGN.md section 3.4, story/STORY_BIBLE.md section 10).
-- Mary cannot speak except "Who's that?", but her eyes still work, and they are the one honest
-- sense in the house. Pure rules; mary.luau aims the irises.
--
--   backstage (it stands at the head of her bed)   she looks up and back, at it
--   frontstage, Paul in her room                  she looks past his shoulder, at it
--   the Hag at her bedside                        between it and Paul, 1.5 s each (G-23)
--   Paul in her room otherwise                    at him (his face), if he is in front of her
--   just after Continue, he is not in her room     the door he left by (research/08 C18)
--   away in the house, doing something (C11)        towards it, as far as her eyes turn
--   alone                                         the ceiling, drifting
--   agonal breathing or dead                      half closed, fixed
local MaryEyes = {}

MaryEyes.SWITCH = 1.5        -- seconds per glance in the Hag's alternation
MaryEyes.SACCADE = 25        -- how fast the irises travel (1/s, exponential)
MaryEyes.FIELD_COS = math.cos(math.rad(80))   -- she lies face up; she can look 80 deg off "up"

-- What to look at. s: { alive, breathing, where = "front" | "back" | nil, paul_in_room,
-- paralysis, t, watching_door } -> "sweetheart" | "paul" | "door" | "ceiling" | "closed"
function MaryEyes.target(s)
    if not s.alive or s.breathing == "agonal" or s.breathing == "none" then return "closed" end
    if s.paralysis and s.paul_in_room then
        return if math.floor((s.t or 0) / MaryEyes.SWITCH) % 2 == 0 then "sweetheart" else "paul"
    end
    -- Quitting was stepping out: when he comes back she is waiting for him at the door.
    if s.watching_door and not s.paul_in_room then return "door" end
    if s.where == "back" then return "sweetheart" end
    -- Away doing something in the house (acts.luau): her eyes follow it there.
    if s.where == "act" then return "sweetheart" end
    if s.where == "front" and s.paul_in_room then return "sweetheart" end
    if s.paul_in_room then return "paul" end
    return "ceiling"
end

-- Direction the iris should sit along from the centre of the eye, given her face's up vector
-- (face_up) and the point to look at. Clamped to the cone she can turn her eyes through.
function MaryEyes.aim(eye, face_up, point)
    local to = point - eye
    local d = vector.magnitude(to)
    if d < 1e-4 then return face_up end
    local dir = to / d
    local c = vector.dot(dir, face_up)
    if c >= MaryEyes.FIELD_COS then return dir end
    -- Rotate toward the target only as far as the cone's edge.
    local side = dir - face_up * c
    local m = vector.magnitude(side)
    if m < 1e-4 then return face_up end
    side /= m
    local s = math.sqrt(1 - MaryEyes.FIELD_COS * MaryEyes.FIELD_COS)
    return face_up * MaryEyes.FIELD_COS + side * s
end

-- Ease the current direction toward the wanted one (renormalised).
function MaryEyes.ease(cur, want, dt)
    local k = 1 - math.exp(-MaryEyes.SACCADE * dt)
    local v = cur + (want - cur) * k
    local m = vector.magnitude(v)
    if m < 1e-4 then return want end
    return v / m
end

return MaryEyes
