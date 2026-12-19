-- The night manager (design/GAME_DESIGN.md section 11). One real-time night, 1:58 to 3:10 AM.
-- No loops, no chapters, no time skips: one second of play is one second of the night.
-- It advances the clock, changes stage, fires the scheduled events once each, autosaves every
-- 60 seconds so a crash costs at most a minute, and resolves the ending at 3:10.
local Controls = require("scripts/controls")
local S = require("scripts/state")
local Settings = require("scripts/settings")
local Paralysis = require("scripts/paralysis")

local Night = {}
Night.autosave_every = 60
Night.WATCH_DOOR = 120   -- game seconds she waits at the door after Continue
Night.time_scale = 1          -- 1 = real time. Change only for testing; never ship anything else.
Night.start_at = 0            -- seconds after 1:58 to begin (testing only)

-- Scheduled world events: {id, clock time, event name}. Each fires once. Scripts that care
-- listen with on_event(name, payload). Times come from story/STORY_BIBLE.md section 5.
Night.SCHEDULE = {
    { "monitor_crosstalk_1",   S.at(2, 4),      "monitor_crosstalk" },
    { "mottling_feet",         S.at(2, 12),     "mary_mottling" },
    { "tess_voicemail",        S.at(2, 16),     "answering_machine" },
    { "phone_dies",            S.at(2, 23),     "phone_dead" },
    { "breathing_irregular",   S.at(2, 28),     "mary_breathing" },
    { "earl_porch",            S.at(2, 40),     "earl_line" },
    { "rattle_begins",         S.at(2, 46),     "mary_breathing" },
    { "fuse_blows",            S.at(2, 47, 20), "fuse_blown" },
    { "shotgun",               S.at(2, 52),     "shotgun" },
    { "mirror_fallback",       S.at(2, 58),     "mirror_fallback" },
    { "agonal",                S.at(3, 2),      "mary_breathing" },
    { "end",                   S.at(3, 10),     "night_end" },
}

function Night:start()
    S.clock = self.start_at
    S.stage = S.stage_for(S.clock)
    self.since_save = 0
    self.finished = false
    self.hag = Paralysis.new()
    self.eyelids = scene.find("Eyelids")
    -- Resume an autosave if one exists (crash recovery, not a checkpoint system).
    if save.available() and save.exists("night") then
        local d = save.read("night")
        if d then
            S.restore(d)
            -- research/08 C18: Continue resumes exactly where he was, and Mary's eyes are open
            -- and on the door he left by (or on him, if he was at her bedside).
            if S.mary.alive then S.watch_door_until = S.clock + Night.WATCH_DOOR end
        end
    end
    log.info("Night begins at " .. S.clock_text() .. ", stage " .. S.stage)
end

function Night:update(dt)
    -- A restored night: every script has started by the second frame; hand back their states.
    if S.pending_scripts then
        self.frames = (self.frames or 0) + 1
        if self.frames >= 2 then
            local n = S.apply_scripts()
            log.info("Restored " .. n .. " script states")
        end
    end
    if self.finished or S.paused then return end
    S.clock += dt * self.time_scale
    local stage = S.stage_for(S.clock)
    if stage ~= S.stage then
        S.stage = stage
        events.emit("stage", { stage = stage, clock = S.clock })
    end
    for _, e in self.SCHEDULE do
        if S.clock >= e[2] and S.fire(e[1]) then
            events.emit(e[3], { id = e[1], clock = S.clock })
        end
    end
    self:paralysis(dt)
    -- Fatigue: 41 hours awake. Nerve's ceiling falls from 100 to 70 across the night.
    S.fatigue_ceiling = 100 - 30 * math.clamp(S.clock / (S.END - S.START), 0, 1)

    self.since_save += dt
    if self.since_save >= self.autosave_every then
        self.since_save = 0
        self:save()
    end
    if S.fired["end"] and not self.finished then self:finish() end
end

function Night:save()
    self.since_save = 0
    if self.finished or not save.available() then return end
    save.write("night", S.snapshot(), "Mary - " .. S.clock_text())
end

-- The Hag (scripts/paralysis.luau). Drives the phase machine and applies it to the world.
function Night:paralysis(dt)
    local hag = self.hag
    if not hag.phase then
        if not Paralysis.should_start(S.stage, S.sitting, S.fired, S.paused, S.fatigue_ceiling) then return end
        S.fire("hag")
        Paralysis.begin(hag)
        events.emit("paralysis", { phase = "DROWSY" })
    end
    local struggling = vector.magnitude(Controls.move()) > 0.3
    local bedside = S.room == "marys_room" and S.mary.alive
    for _, what in Paralysis.step(hag, dt, struggling, bedside) do
        if what == "enter:ASLEEP" then
            if S.paul_script then S.paul_script:try_crouch(true) end   -- he slumps where he is
        elseif what == "enter:WAKING" then
            audio.play("audio/sfx/paralysis_onset.wav", { volume = Settings.sting(0.7, S.vigil), bus = "Sfx" })
        elseif what == "enter:PARALYSED" then
            events.emit("scare", { nerve = 15, id = "hag" })
        elseif what == "question" then
            require("scripts/voice").say("mary_question")
        elseif what == "end" then
            if S.paul_script then S.paul_script:try_crouch(false) end
            events.emit("relief", { nerve = 3, id = "hag_released" })
        end
        if string.sub(what, 1, 6) == "enter:" then
            events.emit("paralysis", { phase = string.sub(what, 7) })
        end
    end
    if struggling and hag.phase == "PARALYSED" then S.add_nerve(-1.5 * dt) end
    S.paralysis = Paralysis.figure(hag.phase)
    S.body_control = Paralysis.control(hag.phase)
    if S.body_control ~= "free" then S.sitting = 0 end
    local lid = Paralysis.lid(hag.phase, hag.t)
    if self.eyelids and self.eyelids.valid then
        self.eyelids:set_visible(lid > 0.001)
        self.eyelids:set("UiRect", { opacity = lid })
    end
end

function Night:on_event(name, payload)
    if name == "mary_died" and not self.finished then
        -- ENOUGH: she dies before 3:10, but the night continues in real time to 3:10 (STORY_BIBLE
        -- section 6); the ending is resolved then, like every other.
        S.mary.alive = false
    elseif name == "care_done" or name == "paused" then
        -- One autosave slot, written at every dose, turn and dressing change (research/08 C18),
        -- and whenever he pauses, so leaving from the pause screen keeps the night.
        self:save()
    elseif name == "phone_dead" then
        S.phone_alive = false
    elseif name == "void" and not self.finished and S.void and S.clock < S.at(3, 10) then
        -- The one exception to the 3:10 verdict (SECRET_CONTENT_AND_VOID_ENDING.md section 6):
        -- salt.luau raises it only after every precondition and the whole darkening succeeded.
        self:finish("VOID")
    end
end

-- Ending logic. design/GAME_DESIGN.md section 14. Nothing is shown to the player except
-- what happens; the name of the ending is only written to the telemetry file.
function Night.resolve_ending()
    return require("scripts/endings").resolve({
        enough = S.mary.enough, looking_at_mirror = S.looking_at_mirror, gaze = S.gaze,
        lost_alone = require("scripts/lost").alone(S.lost_seconds, S.holding_hand),
        holding_hand = S.holding_hand, looking_at_face = S.looking_at_face, tenderness = S.tenderness,
        mic = S.mic, answer = S.answer, hummed = S.hummed_stage5, room = S.room,
    })
end

function Night:finish(secret)
    self.finished = true
    local ending = secret or Night.resolve_ending()
    S.ending = ending
    events.emit("ending", { ending = ending, clock = S.clock })
    if save.available() then
        save.write("telemetry", {
            ending = ending, nerve = S.nerve, tenderness = S.tenderness, neglect = S.neglect,
            gaze = S.gaze, answer = S.answer, events = S.events_log, fourth_wall = S.fourth_wall,
            regard = S.regard, regard_lead = S.regard_lead, relax = S.relax_log,
        }, "Mary telemetry")
        save.delete("night") -- the night is over; there is no second attempt at it
    end
    log.info("Night ends: " .. ending)
end

function Night:save_state() return S.snapshot() end
function Night:load_state(d) S.restore(d) end

return Night
