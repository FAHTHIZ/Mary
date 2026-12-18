-- Baseline facts and anomalies (design/GAME_DESIGN.md section 19). Pure rules; house_memory.luau
-- applies them to the scene. The house as it was at 1:58 is the baseline. From Stage II, while
-- the Director is building or peaking, the Sweetheart may change one fact at a time (the order of
-- the hallway photos, whether a door stands open), and only where Paul cannot see it. A change
-- he has noticed and left alone keeps pushing the Director, the way an unexplained sound does.
local Anomalies = {}

Anomalies.VIEW_COS = 0.42     -- about 65 degrees each side: his peripheral vision counts as seen
Anomalies.GAP = 90            -- seconds between changes at most once
Anomalies.CHANCE_PER_S = 1 / 60
Anomalies.IGNORED_AFTER = 120 -- seconds after he notices it, left as it is
Anomalies.NOTICE_RANGE = 5.0

-- Could Paul see point p? blocked: a wall is between them.
function Anomalies.unseen(eye, fwd, p, blocked)
    if blocked then return true end
    local to = p - eye
    local d = vector.magnitude(to)
    if d < 0.05 then return false end
    return vector.dot(to / d, fwd) < Anomalies.VIEW_COS
end

Anomalies.BUSY_BOOST = 4      -- his eyes are on a care task (posture.luau, research/10 C23)

-- May the house change now? since: seconds since the last change. busy: he is doing a care
-- task, eyes down at her: the few seconds the house waits for.
function Anomalies.may_change(stage, director_state, since, dt, r, busy)
    if stage < 2 or stage >= 6 then return false end
    if director_state ~= "BUILD" and director_state ~= "PEAK" then return false end
    if since < Anomalies.GAP then return false end
    return r < Anomalies.CHANCE_PER_S * dt * (if busy then Anomalies.BUSY_BOOST else 1)
end

-- The posture beat (JUMPSCARE_CATALOGUE X02; research/11 issue 4). The chance boost above makes
-- a change likelier while his eyes are on her; this makes one certain. From Stage III, the
-- first care task he begins in each stage, outside a breather, sends the Sweetheart to the
-- nearest door it can reach unseen in the task's seconds. He hears it behind him while he works
-- and cannot turn until the task lets him go. Once per stage, so it is a beat and not a rule
-- the player learns to dread every time.
Anomalies.POSTURE_STAGE = 3
Anomalies.POSTURE_GAP = 30    -- seconds since the last change: not straight after another

-- stage: the night's stage. director_state: pacing. since: seconds since the last change.
-- new_task: a care task has just begun. beats: posture beats already played in this stage.
function Anomalies.posture_beat(stage, director_state, since, new_task, beats)
    if not new_task then return false end
    if stage < Anomalies.POSTURE_STAGE or stage >= 6 then return false end
    if director_state == "RELAX" or director_state == "FADE" then return false end
    if since < Anomalies.POSTURE_GAP then return false end
    return (beats or 0) == 0
end

-- Of the options for a beat, the door nearest `at` (where he is working); else any option.
function Anomalies.beat_choice(options, at, where)
    local best, bd
    for _, o in options do
        if o.kind == "door" then
            local p = where(o)
            if p and at then
                local d = vector.magnitude(p - at)
                if not bd or d < bd then best, bd = o, d end
            end
        end
    end
    return best or options[1]
end

-- Is the fact back as it was? (photo order: list of names; door: open boolean)
function Anomalies.same(a, b)
    if type(a) ~= "table" then return a == b end
    if #a ~= #b then return false end
    for i = 1, #a do if a[i] ~= b[i] then return false end end
    return true
end

-- Swap two entries of an order (a copy).
function Anomalies.swapped(order, i, j)
    local o = table.clone(order)
    o[i], o[j] = o[j], o[i]
    return o
end

-- Bookkeeping for one open anomaly: returns "noticed", "ignored" or nil for this step.
function Anomalies.tick(a, now, in_view)
    if not a.noticed_at then
        if in_view then a.noticed_at = now return "noticed" end
        return nil
    end
    if not a.ignored and now - a.noticed_at >= Anomalies.IGNORED_AFTER then
        a.ignored = true
        return "ignored"
    end
    return nil
end

return Anomalies
