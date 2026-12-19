-- Shared state for the night. Every script `require`s this module and gets the same table
-- (VICTUS caches modules by path in one VM), so it works as the game's blackboard.
-- Nothing here touches the scene; it is plain data plus pure helpers, so it is easy to test.
local State = {}

-- ------------------------------------------------------------------ the clock (real time, 1:1)
State.START = 1 * 3600 + 58 * 60      -- 1:58:00 AM, in seconds after midnight
State.END = 3 * 3600 + 10 * 60        -- 3:10:00 AM
State.clock = 0                        -- seconds since 1:58:00
State.paused = false

-- Stage boundaries in seconds since 1:58 (story/STORY_BIBLE.md section 5).
State.STAGES = {
    { id = 1, name = "Restless",  from = 0,    to = 14 * 60 },   -- 1:58-2:12
    { id = 2, name = "Mottled",   from = 14 * 60, to = 30 * 60 }, -- 2:12-2:28
    { id = 3, name = "Breathing", from = 30 * 60, to = 48 * 60 }, -- 2:28-2:46
    { id = 4, name = "Rattle",    from = 48 * 60, to = 64 * 60 }, -- 2:46-3:02
    { id = 5, name = "3:10",      from = 64 * 60, to = 72 * 60 }, -- 3:02-3:10
}
State.stage = 1

function State.at(h, m, s)
    -- Seconds since 1:58 for a clock time, e.g. State.at(2, 23) for 2:23 AM.
    return h * 3600 + m * 60 + (s or 0) - State.START
end

function State.clock_text(t)
    local abs = State.START + math.floor(t or State.clock)
    local h = math.floor(abs / 3600)
    local m = math.floor((abs % 3600) / 60)
    return string.format("%d:%02d", h, m)
end

function State.stage_for(t)
    for _, s in State.STAGES do
        if t < s.to then return s.id end
    end
    return 5
end

-- ------------------------------------------------------------------ Paul
State.room = "pauls_room"
State.nerve = 72              -- 0-100, never shown (design/GAME_DESIGN.md section 4.1)
State.fatigue_ceiling = 100   -- falls to 70 by 3:10 (41 hours awake)
State.lux = 0                 -- measured illuminance at Paul's eyes
State.holding_hand = false
State.looking_at = nil        -- tag of what the eye ray hits ("mirror", "mary", ...)
State.looking_at_face = false
State.looking_at_mirror = false
State.sitting = 0             -- seconds sat still
State.doors = {}              -- glass id -> { kind, refl, covered, seen_at, open } (glass.luau)
State.doors_open = 0          -- how many glass doors are open right now
State.paralysis = false       -- the Hag: the figure stands at the edge of his view (paralysis.luau)
State.body_control = "free"   -- "free", "look" (paralysed: eyes only) or "none" (asleep)
State.cigarette_used = false
State.carrying = nil          -- name of the towel in Paul's hand (towel.luau), at most one
State.offices = nil           -- last offices after her death (last_offices.luau, epilogue.luau)
State.ritual = nil            -- the VOID ritual (salt.luau): nil, "wait" or "dark"; not saved
State.house_light = 1         -- multiplier on every lamp and the torch (1 except the darkening)
State.void = false            -- the VOID ritual completed (night.luau writes the ending)
State.has_hand_mirror = false -- found in the third hat box (hat_boxes.luau)
State.hand_mirror_wanted = false   -- paul.luau: Hold with the mirror and free hands
State.hand_mirror_raised = false   -- hand_mirror.luau: fully up (an open door)
State.has_kit = false         -- the comfort kit, taken from the fridge (comfort_kit.luau)
State.dropper_ml = 0          -- what is drawn in the dropper now
State.drawing = false         -- paul.luau: Interact held with the kit and nothing in reach
State.knows = {}              -- rule index -> clock time he first read it (telemetry only; section 20)
State.water_cooldown = 0
State.sober_spoken_stage = 0

function State.nerve_band(n)
    n = n or State.nerve
    if n >= 70 then return "steady" end
    if n >= 40 then return "shaken" end
    return "breaking"
end

function State.add_nerve(delta)
    State.nerve = math.clamp(State.nerve + delta, 0, State.fatigue_ceiling)
end

-- ------------------------------------------------------------------ hidden metrics
State.tenderness = 0
State.neglect = 0
State.gaze = 0
State.answer = "NONE"          -- NONE | SILENT | FLED | SPOKE_NAME
State.hummed_stage5 = 0
State.mic = false              -- the microphone is listening tonight (listen.luau, from the settings)
State.mary_fear_next = false   -- a loud noise: her next words are the whisper

-- ------------------------------------------------------------------ Mary
State.mary = {
    alive = true,
    pain = 0.6,                -- 0-1; rises without morphine
    morphine_ml = {},          -- list of {t, ml}
    last_turn_t = State.at(23 - 24, 50) , -- 11:50 PM the evening before (negative)
    side = "back",
    mouth_dry = 0.3,           -- 0-1
    dressing = "clean",        -- clean | strike_through | soaked
    dressing_changed = false,
    breathing = "restless",    -- restless | normal | irregular | apnoea | rattle | agonal | none
    enough = false,            -- 2.0 ml or more in total (the ENOUGH ending)
    enough_t = 0,
    turn_overdue = false,      -- the one-time Neglect charges, kept here so a restored night
    dry_flag = false,          -- does not charge them twice
}

-- ------------------------------------------------------------------ the world
State.phone_alive = true
State.power = { upstairs = true, downstairs = true, cellar = true }
State.called_tess = false
State.fired = {}               -- event id -> clock time it fired
State.fourth_wall = 0
State.events_log = {}
State.relax_log = {}           -- RELAX windows (pacing.luau, telemetry only)
State.grip_done = false       -- her hand has closed on his (grip.luau, X03)
State.the_look = nil           -- { verdict, t, held, broken } once the Look began (the_look.luau)
State.lost_seconds = 0         -- hidden: time the Sweetheart took (section 22)
State.lost_stages = {}         -- stage -> true once lost minutes happened in it
State.mirror_looks = {}        -- mirror id -> decayed seconds of gaze (scripts/lost.luau)
State.mirror_entities = {}     -- mirror id -> entity

-- Tenderness / Neglect / Gaze are 0-100 (GAME_DESIGN.md section 4.2).
function State.add(metric, delta)
    State[metric] = math.clamp(State[metric] + delta, 0, 100)
end

State.hand_bonus = {}   -- stage -> Tenderness earned from hand-holding (max 12 per stage)
State.speak_bonus = {}  -- stage -> times Speak earned Tenderness (max 3 per stage)

function State.fire(id)
    if State.fired[id] then return false end
    State.fired[id] = State.clock
    table.insert(State.events_log, { id = id, t = State.clock })
    return true
end

-- Scripts whose own state must survive a crash (towels in his hand, notes that appeared, the
-- tub, doors, lamps...). Each registers in start(); the autosave asks each for save_state()
-- and a restored night hands it back through load_state() (night.luau, on its second frame,
-- once every script has started). The engine's own checkpoints are not used: the night save
-- is a small table, written every 60 s.
State.savers = {}            -- entity id -> script instance (not saved)
State.pending_scripts = nil  -- entity id -> saved state, until applied

function State.keep(inst)
    if inst and inst.entity and inst.entity.valid then State.savers[inst.entity.id] = inst end
end

function State.save_scripts()
    local out = {}
    for id, inst in State.savers do
        if inst.entity.valid and inst.save_state then
            local ok, d = pcall(inst.save_state, inst)
            if ok and d ~= nil then out[id] = d end
        end
    end
    return out
end

-- Hand saved states back. Returns how many were applied.
function State.apply_scripts()
    local d = State.pending_scripts
    State.pending_scripts = nil
    if type(d) ~= "table" then return 0 end
    local n = 0
    for id, data in d do
        local inst = State.savers[id]
        if inst and inst.entity.valid and inst.load_state and type(data) == "table" then
            local ok, err = pcall(inst.load_state, inst, data)
            if ok then n += 1 else log.warn("restore " .. tostring(inst.entity.name) .. ": " .. tostring(err)) end
        end
    end
    return n
end

-- Serialise the parts of the night that must survive a crash (autosave every 60 s).
function State.snapshot()
    return {
        scripts = State.save_scripts(),
        clock = State.clock, nerve = State.nerve, room = State.room,
        tenderness = State.tenderness, neglect = State.neglect, gaze = State.gaze,
        answer = State.answer, mary = State.mary, phone_alive = State.phone_alive,
        power = State.power, called_tess = State.called_tess, fired = State.fired,
        fourth_wall = State.fourth_wall, cigarette_used = State.cigarette_used,
        hand_bonus = State.hand_bonus, speak_bonus = State.speak_bonus, hummed_stage5 = State.hummed_stage5,
        lost_seconds = State.lost_seconds, lost_stages = State.lost_stages,
        knows = State.knows, carrying = State.carrying, has_hand_mirror = State.has_hand_mirror,
        has_kit = State.has_kit, dropper_ml = State.dropper_ml,
        -- Also lost on Continue before: the turns he gave her (Lorraine's nightstand note), the
        -- fresh pad in his hand, the sobriety line already spoken this Stage, the running tap.
        turns = State.turns, has_dressing = State.has_dressing,
        sober_spoken_stage = State.sober_spoken_stage, tap_running = State.tap_running,
        tv_turn = State.tv_turn, regard = State.regard, vigil = State.vigil,
        events_log = State.events_log, relax_log = State.relax_log, the_look = State.the_look,
        grip_done = State.grip_done,
    }
end

function State.restore(d)
    if type(d) ~= "table" then return end
    for k, v in d do
        if k == "scripts" then State.pending_scripts = v else State[k] = v end
    end
    State.stage = State.stage_for(State.clock)
end

return State
