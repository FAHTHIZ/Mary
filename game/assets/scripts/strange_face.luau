-- The Strange Face (GAME_DESIGN 6.2): Paul's reflection, looked at long enough in the dark,
-- stops being Paul. The timer runs only while he holds a mirror's eye under ~1 lux; looking away
-- halves it; the torch kills it. Before Stage III it cannot pass the swim (60 s) unless Gaze > 50.
--
--   0-20 s   nothing
--  20-40     the eyes drift, a little off where they should be; the skin greys 5 %
--  40-60     the mouth corners swim, not together
--  60-75     Walter's features, 30 %
--  75-90     an old woman: Mary's mother, the 1943 photograph
--  90+       no eyes, the skin smooth; then the head turns to look behind itself
--
-- Regard (section 24) steers it: a man who looks at her body (`her`) gets her mother early and
-- whole; a man who looks at his own hands and face (`him`) gets his father all the way.
--
-- Pure rules. reflection_face.luau feeds it and pushes the weights into Paul's mirror rig
-- (tools/make_paul.py bakes strangeWalter, strangeMother and strangeNoEyes into his head).
local SF = {}

SF.DARK = 1          -- lux under which it runs
SF.CAP = 60          -- before Stage III, unless Gaze is above GAZE_PAST
SF.GAZE_PAST = 50
SF.FULL = 90         -- stayed for the whole of it
SF.BONUS = 25        -- Gaze, once
SF.TURN_AT = 96      -- the head begins to turn
SF.TURN_TIME = 4

function SF.new()
    return { t = 0, looking = false, full = false, peak = 0 }
end

local function ramp(t, a, b)
    if t <= a then return 0 end
    if t >= b then return 1 end
    local x = (t - a) / (b - a)
    return x * x * (3 - 2 * x)
end
SF.ramp = ramp

-- c: { looking, lux, torch, stage, gaze }. Returns events: { bonus = number?, phase = string }.
function SF.step(st, dt, c)
    local ev = {}
    if c.torch then
        st.t = 0
    elseif c.looking and (c.lux or 99) < SF.DARK then
        st.t += dt
        if (c.stage or 1) < 3 and (c.gaze or 0) <= SF.GAZE_PAST then st.t = math.min(st.t, SF.CAP) end
    elseif st.looking then
        st.t *= 0.5                      -- the break: half of it stays
    elseif not c.looking then
        st.t = math.max(0, st.t - dt)    -- and then it leaks away
    end
    st.looking = c.looking == true and not c.torch
    st.peak = math.max(st.peak, st.t)
    if st.t >= SF.FULL and not st.full then
        st.full = true
        ev.bonus = SF.BONUS
    end
    ev.phase = SF.phase(st.t)
    return ev
end

function SF.phase(t)
    if t < 20 then return "normal" end
    if t < 40 then return "drift" end
    if t < 60 then return "swim" end
    if t < 75 then return "walter" end
    if t < 90 then return "mother" end
    return "none"
end

-- The look at time t. lead: Regard.dominant ("her", "him", "glass", "away" or nil).
function SF.look(t, lead)
    local l = {
        drift = ramp(t, 20, 30),
        grey = 0.05 * ramp(t, 20, 40),
        swim = ramp(t, 40, 46) * (1 - 0.6 * ramp(t, 75, 80)),
        walter = 0, mother = 0,
        no_eyes = ramp(t, 90, 93),
        turn = ramp(t, SF.TURN_AT, SF.TURN_AT + SF.TURN_TIME),
    }
    local w_in, m_in = ramp(t, 60, 63), ramp(t, 75, 79)
    if lead == "him" then
        l.walter = 0.3 * w_in + 0.7 * m_in       -- his father, all of him
    elseif lead == "her" then
        l.mother = 0.3 * w_in + 0.7 * m_in       -- her mother, from the first
    else
        l.walter = 0.3 * w_in * (1 - m_in)
        l.mother = m_in
    end
    return l
end

-- Morph weights for the head at time t (wobble is the clock, so the swim is not a loop).
function SF.weights(l, clock)
    local a, b = math.sin(clock * 0.37), math.sin(clock * 0.23 + 1.7)
    local d = l.drift * 0.22
    local sl = l.swim * 0.45 * (0.5 + 0.5 * math.sin(clock * 1.3))
    local fr = l.swim * 0.45 * (0.5 + 0.5 * math.sin(clock * 0.9 + 2.1))
    return {
        eyeLookOutLeft = d * math.max(0, a), eyeLookInLeft = d * math.max(0, -a),
        eyeLookInRight = d * math.max(0, b), eyeLookOutRight = d * math.max(0, -b),
        eyeLookUpLeft = d * 0.4, eyeLookDownRight = d * 0.3,   -- not together: one up, one down
        mouthSmileLeft = sl, mouthFrownRight = fr,
        strangeWalter = l.walter, strangeMother = l.mother,
        strangeNoEyes = l.no_eyes,
        eyeBlinkLeft = l.no_eyes, eyeBlinkRight = l.no_eyes,
    }
end

-- Where the turned head looks: behind its own left shoulder. pos is the head, fwd the way the body
-- faces (horizontal), k the turn 0..1. nil before it starts.
function SF.turn_target(pos, fwd, k)
    if k <= 0 then return nil end
    local f = vector.normalize(vector.create(fwd.x, 0, fwd.z))
    local right = vector.create(-f.z, 0, f.x)
    local ahead = pos + f
    local behind = pos - f * 1.0 - right * 0.9
    return ahead + (behind - ahead) * k
end

return SF
