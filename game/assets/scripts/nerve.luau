-- Nerve: Paul's hidden state (design/GAME_DESIGN.md section 4.1). Never drawn on screen.
-- It is read through his body: hand tremor on the flashlight, breathing, how fast he can move,
-- how steady the view is, which variant of a line he says. These are pure functions so the
-- numbers can be tuned and tested without the engine.
local S = require("scripts/state")
local Nerve = {}

-- Per-second drift. Positive = recovering, negative = losing nerve.
-- lux: illuminance at the eyes. alone: no one else in the room. sounds: unexplained sounds
-- this second (0..n). holding: holding Mary's hand.
-- distress_away: Mary is in audible distress (pain) and he is not in her room (4.1).
Nerve.DISTRESS_AWAY = 0.06
Nerve.OUTSIDE = 0.04        -- November, iced, no coat (4.1 "cold")
Nerve.SOBER_COUNT = 5       -- counting sober days out loud, once per Stage
Nerve.APNOEA_SILENCE = 2    -- the silence in an apnoea longer than 20 s, in her room
Nerve.APNOEA_LONG = 20

function Nerve.drift(lux, room, holding, unexplained, moving, distress_away)
    local d = 0
    if distress_away then d -= Nerve.DISTRESS_AWAY end
    if room == "outside" or room == "back_porch" then d -= Nerve.OUTSIDE end
    if lux < 1 then d -= 0.10 elseif lux < 5 then d -= 0.03 elseif lux > 30 then d += 0.02 end
    if room == "cellar" then d -= 0.08 end
    if room == "marys_room" then d += 0.01 end
    if holding then d += 0.12 end
    d -= 1.5 * unexplained
    if not moving then d += 0.02 end
    -- A body cannot stay at the bottom; adrenaline fades (relief rule, GAME_DESIGN 4.1).
    if S.nerve < 25 then d += 0.06 end
    return d
end

-- 0 (steady) .. 1 (breaking): use to scale tremor, sway, breath rate.
function Nerve.stress()
    return 1 - math.clamp(S.nerve / 100, 0, 1)
end

-- Walking speed multiplier. Low nerve makes him hesitate, not run faster: he is 38, sober
-- 14 months, awake 41 hours. Running in a dark house is how you fall down stairs.
function Nerve.speed_scale()
    return 1 - 0.25 * Nerve.stress() ^ 2
end

-- Breaths per minute: 14 calm, up to 28 breaking.
function Nerve.breath_rate()
    return 14 + 14 * Nerve.stress()
end

-- Flashlight hand tremor in degrees (physiological tremor is 8-12 Hz; we use 9 Hz).
function Nerve.tremor_deg()
    return 0.05 + 0.9 * Nerve.stress() ^ 1.5
end

-- Which recorded variant of a line Paul uses (tools/voice/profiles.py NERVE variants).
function Nerve.variant()
    local b = S.nerve_band()
    if b == "steady" then return "steady" elseif b == "shaken" then return "shaken" end
    return "breaking"
end

return Nerve
