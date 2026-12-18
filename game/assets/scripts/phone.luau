-- The call to Tess (story/STORY_BIBLE.md section 5, Stage II). Pure: no engine calls, so the
-- whole call is tested in tests/luau/test_phone.luau. telephone.luau plays what step() returns.
--
-- The kitchen phone is a 1990s cordless (a 46-49 MHz handset on a wall base). Paul dials Tess
-- in Pittsburgh; she answers on the second ring; she asks about mottling; she asks him to put
-- the handset by Mary's ear, which he can only do by carrying it upstairs to the bed. Mary knows
-- Tess's voice (the one time in the game she knows anyone). At 2:23 the ice brings the line
-- down: wherever the call is, it ends in a hiss and then nothing.
local Phone = {}

Phone.DIAL = 4.5         -- dialling eleven digits on a tone pad, and the long-distance pause
Phone.RING = 3.0         -- per ring; Tess picks up after two
Phone.EAR_DISTANCE = 1.3 -- the handset reaches Mary's ear from this close
Phone.WAIT_LIMIT = 150   -- if he never brings it upstairs she says goodbye anyway

-- state: { phase, t, rings }; ctx: { alive, near_mary, line_done }
-- returns state, list of cues ({cue=..., line=...})
function Phone.new() return { phase = "idle", t = 0, rings = 0, done = false } end

function Phone.pick_up(s, alive)
    if s.phase ~= "idle" then return s, {} end
    if not alive then
        s.phase = "dead_handset"
        return s, { { cue = "dead_line" } }
    end
    if s.done then return s, { { cue = "dial_tone" } } end
    s.phase, s.t = "dialling", 0
    return s, { { cue = "dial" } }
end

function Phone.step(s, dt, ctx)
    local out = {}
    if s.phase == "idle" or s.phase == "ended" then return s, out end
    s.t += dt
    if not ctx.alive and s.phase ~= "dead_handset" and s.phase ~= "cut" then
        s.phase, s.t = "cut", 0
        table.insert(out, { cue = "line_dies" })
        return s, out
    end
    if s.phase == "dialling" and s.t >= Phone.DIAL then
        s.phase, s.t = "ringing", 0
        table.insert(out, { cue = "ring" })
    elseif s.phase == "ringing" and s.t >= Phone.RING then
        s.rings += 1
        s.t = 0
        if s.rings >= 2 then
            s.phase = "open"
            table.insert(out, { cue = "line", line = "tess_call_open" })
        else
            table.insert(out, { cue = "ring" })
        end
    elseif s.phase == "open" and ctx.line_done and s.t > 1.5 then
        s.phase, s.t = "mottling", 0
        table.insert(out, { cue = "line", line = "tess_call_mottling" })
    elseif s.phase == "mottling" and ctx.line_done then
        if ctx.near_mary then
            s.phase, s.t = "ear", 0
            table.insert(out, { cue = "line", line = "tess_call_ear" })
        elseif s.t > Phone.WAIT_LIMIT then
            s.phase, s.t = "goodbye", 0
            table.insert(out, { cue = "line", line = "tess_call_end" })
        end
    elseif s.phase == "ear" and ctx.line_done and s.t > 1 then
        s.phase, s.t = "known", 0
        table.insert(out, { cue = "mary_knows" })
    elseif s.phase == "known" and s.t > 3.5 then
        s.phase, s.t = "break", 0
        table.insert(out, { cue = "line", line = "tess_call_break" })
    elseif s.phase == "break" and ctx.line_done and s.t > 1 then
        s.phase, s.t = "goodbye", 0
        table.insert(out, { cue = "line", line = "tess_call_end" })
    elseif s.phase == "goodbye" and ctx.line_done and s.t > 1 then
        s.phase, s.done = "ended", true
        table.insert(out, { cue = "hang_up", reached = s.reached })
    elseif s.phase == "cut" and s.t > 2.5 then
        s.phase, s.done = "ended", true
        table.insert(out, { cue = "silence" })
    elseif s.phase == "dead_handset" and s.t > 3 then
        s.phase = "idle"
    end
    if s.phase == "ear" or s.phase == "known" then s.reached = true end
    return s, out
end

-- Put the handset back down (Interact again while on the call, any time but the ear scene).
function Phone.hang_up(s)
    if s.phase == "idle" or s.phase == "ended" then return s, {} end
    local was_talking = s.phase ~= "dialling" and s.phase ~= "ringing" and s.phase ~= "dead_handset"
    s.phase = if was_talking or s.done then "ended" else "idle"
    if was_talking then s.done = true end
    return s, { { cue = "hang_up", reached = s.reached } }
end

function Phone.on_call(s)
    return s.phase ~= "idle" and s.phase ~= "ended" and s.phase ~= "dead_handset"
end

return Phone
