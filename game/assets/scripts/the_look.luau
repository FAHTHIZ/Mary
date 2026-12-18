-- The Look (research/08 C12, ROADMAP G-27). Once per night, in Stage IV after the 1943 scene or
-- anywhere in Stage V, Mary's eyes clear for about 20 seconds and she looks at Paul's face,
-- properly, for the first time all night. Terminal lucidity: a parent who is suddenly present,
-- and who looks at you as if you are a stranger, or as someone she has been afraid of her whole
-- life. Not a diagnosis; what a carer sees.
--
-- What she does is the verdict of the night so far, shown before the ending gives it:
--   away     he has spent the night in the glass (Gaze high, or the regard profile leads with
--            glass): she knows the face from 1943 and pulls the sheet up with her good hand,
--            away from him
--   toward   he has cared for her (Tenderness high and above Gaze): her good hand comes out from
--            under the sheet towards his
--   still    neither: she only looks, and then she is gone again
--
-- Rules: no speech (she says nothing, not even her phrase, for the whole Look; "Palko" stays the
-- PALKO ending's one word); it overrides her closed agonal eyes, because that is what terminal
-- lucidity is; it never happens during the Hag, in ENOUGH, or with him out of the room. If he
-- leaves while she is looking, it ends, and it does not come back. Pure rules; mary.luau drives
-- the eyes, the quilt and the caption.
local Look = {}

Look.OPEN = 1.5        -- lids part, the eyes find him
Look.HOLD = 20.0       -- she looks at him
Look.ACT_AT = 11.0     -- seconds into HOLD when her hand moves (the verdict)
Look.CLOSE = 2.5       -- gone again
Look.FACE_SECONDS = 1.0  -- he must have been looking at her face this long first
Look.GAZE_AWAY = 40    -- Gaze at or above this: she pulls away
Look.TENDER = 30       -- Tenderness at or above this (and above Gaze): she reaches
Look.SHEET_PULL = 0.05 -- metres the quilt and sheet travel towards her chin

-- May it begin now? c: { stage, fired (S.fired), alive, enough, paul_in_room, face_t, paralysis, paused }
function Look.can_begin(c)
    if c.paused or not c.alive or c.enough or c.paralysis then return false end
    if (c.fired or {})["the_look"] then return false end
    if not c.paul_in_room then return false end
    local stage = c.stage or 1
    if stage < 4 then return false end
    if stage == 4 and not (c.fired or {})["1943"] then return false end
    return (c.face_t or 0) >= Look.FACE_SECONDS
end

-- The verdict: "away", "toward" or "still". dominant is Regard.dominant of the profile (or nil).
function Look.verdict(gaze, tenderness, dominant)
    gaze, tenderness = gaze or 0, tenderness or 0
    if gaze >= Look.GAZE_AWAY or (dominant == "glass" and gaze > tenderness) then return "away" end
    if tenderness >= Look.TENDER and tenderness > gaze then return "toward" end
    return "still"
end

function Look.new()
    return { phase = "NONE", t = 0, verdict = nil, acted = false, held = false }
end

function Look.begin(l, verdict)
    l.phase, l.t, l.verdict, l.acted, l.held = "OPEN", 0, verdict, false, false
end

-- Advance. Returns a list of what happened this step: "open", "act", "close", "done", "broken".
-- in_room: Paul is still in her room. A broken Look (he left) closes at once.
function Look.step(l, dt, in_room)
    local out = {}
    if l.phase == "NONE" or l.phase == "DONE" then return out end
    if not in_room and (l.phase == "OPEN" or l.phase == "HOLD") then
        l.phase, l.t = "CLOSE", 0
        table.insert(out, "broken")
        return out
    end
    l.t += dt
    if l.phase == "OPEN" and l.t >= Look.OPEN then
        l.phase, l.t = "HOLD", l.t - Look.OPEN
        table.insert(out, "open")
    end
    if l.phase == "HOLD" then
        if not l.acted and l.t >= Look.ACT_AT then
            l.acted = true
            table.insert(out, "act")
        end
        if l.t >= Look.HOLD then
            l.phase, l.t = "CLOSE", l.t - Look.HOLD
            table.insert(out, "close")
        end
    end
    if l.phase == "CLOSE" and l.t >= Look.CLOSE then
        l.phase, l.t = "DONE", 0
        table.insert(out, "done")
    end
    return out
end

-- Is she looking at him (eyes open and on his face) in this phase?
function Look.eyes_on_him(phase)
    return phase == "OPEN" or phase == "HOLD"
end

-- Is the Look under way (her voice is held, the eyes are hers)?
function Look.active(phase)
    return phase == "OPEN" or phase == "HOLD" or phase == "CLOSE"
end

-- How far (0..1) the quilt has been drawn up towards her chin, for the "away" verdict: eased over
-- 2.5 s from the act, held through the rest of the night (she does not let it go).
function Look.sheet_u(l)
    if l.verdict ~= "away" or not l.acted then return 0 end
    if l.phase ~= "HOLD" then return 1 end
    local u = math.clamp((l.t - Look.ACT_AT) / 2.5, 0, 1)
    return u * u * (3 - 2 * u)
end

-- The caption for the act. The game shows care in short first-person text (mary.luau's dressing
-- and turn); this is the same voice.
Look.CAPTION = {
    away = "Her good hand finds the edge of the sheet and pulls it up to her chin. Away from you.",
    toward = "Her good hand comes out from under the sheet. Towards yours.",
    still = "She looks at you as if she is trying to remember who you are.",
}

-- Taking her hand while it is out (the "toward" verdict, after the act, before it closes).
function Look.can_take_hand(l)
    return l.verdict == "toward" and l.acted and l.phase == "HOLD"
end

return Look
