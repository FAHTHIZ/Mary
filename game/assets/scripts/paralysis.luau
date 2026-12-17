-- The Hag: sleep paralysis (story/STORY_BIBLE.md, the Hag; design/GAME_DESIGN.md section 6.4).
-- Paul has been awake for 41 hours. In Stage III, if he stays still for 20 s he falls asleep
-- where he is, once per night. He wakes unable to move: only his eyes answer. Something stands
-- at the top right of his view, drawn only in peripheral vision (sweetheart.luau edge mode,
-- which honours S.paralysis). It is gone when he looks at it, and back when he looks away.
--
-- Pure logic: phases, timings and eyelid cover. night.luau drives it and applies the effects.
--
--   DROWSY    4.0 s  lids sink, he forces them open once, they close
--   ASLEEP    5.0 s  black; he slumps (crouches) where he is
--   WAKING    2.0 s  lids part to a slit; the room goes under water (paralysis_onset.wav)
--   PARALYSED 24 s   look only, at a third of the speed; lids fight to stay open.
--                    Struggling (holding any move input) ends it sooner, at a Nerve cost.
--   RELEASE   1.5 s  lids open, he can move again
local Paralysis = {}

Paralysis.still_seconds = 20
Paralysis.stage = 3
Paralysis.DURATION = { DROWSY = 4.0, ASLEEP = 5.0, WAKING = 2.0, PARALYSED = 24.0, RELEASE = 1.5 }
Paralysis.ORDER = { "DROWSY", "ASLEEP", "WAKING", "PARALYSED", "RELEASE" }
Paralysis.struggle_rate = 0.5      -- extra seconds of paralysis spent per second of struggle
Paralysis.question_at = 8          -- seconds into PARALYSED: Mary's "Who's... that?" at her bedside
Paralysis.look_scale = 1 / 3

local function smooth(x)
    x = math.clamp(x, 0, 1)
    return x * x * (3 - 2 * x)
end

-- The fatigue limit: once the fatigue ceiling (S.fatigue_ceiling, 100 at 1:58 falling to 70 at
-- 3:10) is at or below this, his body no longer waits for 20 s of stillness, and Stage IV counts
-- too. A player who never stops moving through Stage III still meets the Hag, the first time he
-- sits with her for 8 s.
Paralysis.fatigue_limit = 80
Paralysis.exhausted_still_seconds = 8

-- Should he fall asleep now? Once per night (fired is S.fired): Stage III after 20 s still, or,
-- past the fatigue limit, Stage III or IV after 8 s still.
function Paralysis.should_start(stage, sitting, fired, paused, ceiling)
    if paused or (fired and fired["hag"]) then return false end
    if (ceiling or 100) <= Paralysis.fatigue_limit and (stage == 3 or stage == 4) then
        return sitting >= Paralysis.exhausted_still_seconds
    end
    return stage == Paralysis.stage and sitting >= Paralysis.still_seconds
end

-- Eyelid cover (0 open, 1 shut) for a phase at t seconds into it.
function Paralysis.lid(phase, t)
    if phase == "DROWSY" then
        -- Sink to 70 %, snap back to 20 % (he catches himself), then close for good.
        if t < 1.2 then return 0.7 * smooth(t / 1.2) end
        if t < 1.6 then return 0.7 - 0.5 * smooth((t - 1.2) / 0.4) end
        return 0.2 + 0.8 * smooth((t - 1.6) / 2.4)
    elseif phase == "ASLEEP" then
        return 1
    elseif phase == "WAKING" then
        return 1 - 0.85 * smooth(t / Paralysis.DURATION.WAKING)
    elseif phase == "PARALYSED" then
        -- A slit that keeps trying to close: slow, irregular (two incommensurate periods).
        return 0.15 + 0.08 * (0.5 + 0.5 * math.sin(t * 1.3)) * (0.5 + 0.5 * math.sin(t * 0.37 + 1))
    elseif phase == "RELEASE" then
        return 0.15 * (1 - smooth(t / Paralysis.DURATION.RELEASE))
    end
    return 0
end

function Paralysis.new()
    return { phase = nil, t = 0, question = false }
end

-- What the body may do in a phase: "free", "none" (asleep) or "look" (paralysed).
function Paralysis.control(phase)
    if phase == nil or phase == "RELEASE" then return "free" end
    if phase == "PARALYSED" then return "look" end
    return "none"
end

-- True while the figure should be there (S.paralysis).
function Paralysis.figure(phase)
    return phase == "WAKING" or phase == "PARALYSED"
end

function Paralysis.begin(p)
    p.phase = "DROWSY"
    p.t = 0
    p.question = false
end

-- Advance by dt. struggling: any move input held. at_bedside: Paul is in Mary's room and she is
-- alive. Returns a list of what happened this step: "enter:<PHASE>", "question", "end".
function Paralysis.step(p, dt, struggling, at_bedside)
    local out = {}
    if not p.phase then return out end
    p.t += dt
    if p.phase == "PARALYSED" then
        if struggling then p.t += dt * Paralysis.struggle_rate end
        if at_bedside and not p.question and p.t >= Paralysis.question_at then
            p.question = true
            table.insert(out, "question")
        end
    end
    while p.phase and p.t >= Paralysis.DURATION[p.phase] do
        p.t -= Paralysis.DURATION[p.phase]
        local i = table.find(Paralysis.ORDER, p.phase)
        p.phase = Paralysis.ORDER[i + 1]
        if p.phase then
            table.insert(out, "enter:" .. p.phase)
        else
            p.t = 0
            table.insert(out, "end")
        end
    end
    return out
end

return Paralysis
