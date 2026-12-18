-- Her hand closes (JUMPSCARE_CATALOGUE X03; research/16). Holding her hand is the one safe place
-- in the house (Nerve settles there, the ending reads it). Once in the night, in Stage IV, the
-- safe place answers: when he has held on for a while she squeezes once, hard, and for those
-- seconds her eyes are not on him but past his shoulder, at the room behind him. Her body is
-- the cue, never a sting. Pure rules; mary.luau plays it.
local Grip = {}

Grip.STAGE = 4          -- Stage IV only
Grip.HOLD_AFTER = 6.0   -- seconds of holding on before it can happen
Grip.SECONDS = 2.5      -- how long she holds hard and looks past him
Grip.PAST = 2.5         -- metres behind his eyes, along her line to them, where she looks

-- May it begin now? s: { stage, held_for, done, lucid, alive, paralysis }
function Grip.should(s)
    if s.done or not s.alive then return false end
    if s.stage ~= Grip.STAGE then return false end
    if s.lucid or s.paralysis then return false end   -- the Look and the paralysis own her eyes
    return (s.held_for or 0) >= Grip.HOLD_AFTER
end

-- Where she looks while it lasts: beyond him, on the line from her eye through his.
function Grip.past(her_eye, his_eye)
    local d = his_eye - her_eye
    local m = vector.magnitude(d)
    if m < 1e-4 then return his_eye end
    return his_eye + d / m * Grip.PAST
end

Grip.CAPTION = "Her hand closes on yours. Hard. She is looking past you."
Grip.LET_GO = "Her fingers stay curled round nothing."

return Grip
