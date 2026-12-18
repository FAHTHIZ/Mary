-- The backstage happens for real (research/08 C11, ROADMAP G-26). Every consequence the player
-- finds (a door at its stop, a towel on the floor, the photos traded, the tap running, the Zenith
-- turned) is made by the Sweetheart's body physically doing it, off camera, at the real place,
-- with the real sound from there. Nothing is teleported into its end state.
--
-- How: the system that owns a fact (house_memory.luau, towel.luau) does not change it. It asks
-- for an act ("act_request"); the Sweetheart (sweetheart.luau) leaves where it stood, takes its
-- steps to a floor spot beside the thing, waits until that spot is out of Paul's sight, does the
-- act for the act's time (its body is there all that while, on the reflection-only layer, so a
-- mirror or a lit window that holds the spot can show it: the leak is the scare), and only then
-- answers "act_done". The owner applies the change on that answer and emits its "anomaly".
-- If Paul turns to the spot while it works, the act stops half done and the fact is unchanged.
--
-- Every act and every consequence goes into S.events_log, and Acts.verify checks the rule over
-- a whole log: each consequence has its act, ending at the same thing within 3 s before it.
-- Pure rules; no scene access.
local Acts = {}

-- Per kind: seconds of work at the spot, and the spot's distance from the thing.
Acts.KINDS = {
    door   = { work = 1.4, stand = 0.55 },  -- a hand on the knob, the leaf eased round
    photos = { work = 2.6, stand = 0.45 },  -- two frames lifted off their nails and rehung
    tap    = { work = 1.1, stand = 0.45 },  -- the cold handle turned
    tv     = { work = 2.2, stand = 0.55 },  -- the cabinet walked round on its feet
    towel  = { work = 0.9, stand = 0.45 },  -- the cloth drawn off the glass and let go
}
Acts.STEP = 0.7            -- metres per step it takes to get there
Acts.STEP_TIME = 0.55      -- seconds per step
Acts.MAX_STEPS = 6         -- it does not cross the house in plain time: at most this many heard
Acts.WAIT_SEEN = 8         -- seconds it waits for the spot to be out of sight before giving up
Acts.WINDOW = 3            -- verify: an act must end within this long before its consequence

local next_id = 0

-- A new act. from: where the body stood (or nil), spot: where it will stand.
function Acts.new(kind, name, spot, from)
    assert(Acts.KINDS[kind], "unknown act kind " .. tostring(kind))
    next_id += 1
    local d = if from and spot then vector.magnitude(spot - from) else 0
    local steps = math.clamp(math.ceil(d / Acts.STEP), 1, Acts.MAX_STEPS)
    return { id = next_id, kind = kind, name = name, spot = spot, phase = "GO", t = 0,
             steps = steps, stepped = 0, waited = 0 }
end

-- Advance one act. seen: Paul can see the spot now. Returns a list of what happened:
--   "step"    a footstep, heard at the spot's side of the house (sweetheart.luau plays it)
--   "arrive"  the body is at the spot (placed while unseen)
--   "work"    the work began (the sound of it plays at the spot)
--   "done"    the work is finished: the owner applies the change now
--   "abort"   seen at the spot or kept waiting too long: nothing changes
function Acts.step(a, dt, seen)
    local out = {}
    if a.phase == "DONE" or a.phase == "ABORT" then return out end
    a.t += dt
    if a.phase == "GO" then
        while a.stepped < a.steps and a.t >= (a.stepped + 1) * Acts.STEP_TIME do
            a.stepped += 1
            table.insert(out, "step")
        end
        if a.stepped >= a.steps then
            -- The last step lands at the spot only where he cannot see it.
            if seen then
                a.waited += dt
                if a.waited >= Acts.WAIT_SEEN then a.phase = "ABORT" table.insert(out, "abort") end
                return out
            end
            a.phase, a.t = "WORK", 0
            table.insert(out, "arrive")
            table.insert(out, "work")
        end
        return out
    end
    if a.phase == "WORK" then
        if seen then
            a.phase = "ABORT"
            table.insert(out, "abort")
            return out
        end
        if a.t >= Acts.KINDS[a.kind].work then
            a.phase = "DONE"
            table.insert(out, "done")
        end
    end
    return out
end

function Acts.busy(a)
    return a ~= nil and (a.phase == "GO" or a.phase == "WORK")
end

-- Is its body at the spot (drawn there, for the reflections that can catch it)?
function Acts.at_spot(a)
    return a ~= nil and a.phase == "WORK"
end

-- Candidate spots around a thing, nearest-first to `toward` (Paul's side of the house is not
-- wanted: prefer the side away from him). Returns horizontal unit directions, 8 of them.
function Acts.directions(away)
    local dirs = {}
    for i = 0, 7 do
        local a = i * math.pi / 4
        table.insert(dirs, vector.create(math.sin(a), 0, math.cos(a)))
    end
    if away then
        table.sort(dirs, function(p, q) return vector.dot(p, away) > vector.dot(q, away) end)
    end
    return dirs
end

-- The rule over a whole night's log (S.events_log): every consequence has an act that ended
-- ("act_done") for the same name within WINDOW seconds before it. Returns the list of
-- consequences that do not (empty when the backstage is real).
function Acts.verify(log)
    local missing = {}
    for i, e in log do
        if e.id == "consequence" then
            local ok = false
            for j = i, 1, -1 do
                local f = log[j]
                if f.t < e.t - Acts.WINDOW then break end
                if f.id == "act_done" and f.name == e.name and f.kind == e.kind and f.t <= e.t then ok = true break end
            end
            if not ok then table.insert(missing, e) end
        end
    end
    return missing
end

return Acts
