-- The opening (story/STORY_BIBLE.md section 5, design/PRODUCTION_BIBLE.md section 4.1).
-- One continuous take, 38 seconds, from black to control. No cuts, no letterbox, no music.
--
--   0.0   Black. Only the freezing rain on the roof, and the house.
--   3.5   Far thunder, nine kilometres off (the cell has not arrived yet).
--   8.0   The monitor's squelch. 8.6: Mary, through it: "Who's that. Who's that. Who's that." (pain)
--  12.5   His eyes open halfway, sink, and open: face-down on his childhood bed, shoes on, cheek on
--         the pillow. The first image of the game is the receiver 60 cm away, its LEDs moving
--         with her voice. We see her before we see anything, as a light that answers sound.
--  17.5   She calls again; the LEDs reach amber. 19.0: "Okay. Okay. I'm up."
--  19.5   He sits up (a heavy, slow ease), looking down between his shoes.
--  27.0   He stands, turning to the door and the dark hall.
--  31.5   Lightning: for a fifth of a second the window is a window and not a mirror. Thunder
--         follows in 5.2 s (1.8 km). 32.5: the title, over the doorway, and gone.
--  37.5   Control. The night has been running since the first frame: the clock is real.
--
-- It plays once. A resumed autosave starts in the body, not in a cinematic. A replay can skip it
-- by holding Interact for 1.5 s (no prompt; the controls help card says so).
local S = require("scripts/state")
local Cine = require("scripts/cinematic")
local Voice = require("scripts/voice")
local Ui = require("scripts/ui_fx")
local D = require("scripts/data/dialogue")

local Opening = {}

local UP = 2.758
Opening.BODY = vector.create(5.9, UP + 0.02, 1.4)    -- where his feet are when he gets control
Opening.BODY_YAW = 180                                  -- facing north, the door
local MONITOR = vector.create(5.8, UP + 0.67, 0.5)
local LYING = vector.create(6.42, UP + 0.66, 0.62)

Opening.SHOTS = {
    tracks = {
        pos = {
            { t = 0, v = LYING },
            { t = 19.5, v = LYING },
            { t = 24.0, v = vector.create(6.30, UP + 1.22, 1.05), ease = "heavy" },
            { t = 27.0, v = vector.create(6.26, UP + 1.20, 1.08), ease = "smooth" },
            { t = 30.5, v = Opening.BODY + vector.create(0, 1.68, 0), ease = "inout" },
        },
        yaw = {
            { t = 0, v = Cine.yaw_to(LYING, MONITOR) },
            { t = 19.5, v = Cine.yaw_to(LYING, MONITOR) },
            { t = 24.0, v = 95, ease = "heavy" },
            { t = 27.0, v = 100, ease = "smooth" },
            { t = 30.5, v = 180, ease = "inout" },
        },
        pitch = {
            { t = 0, v = -3 },
            { t = 19.5, v = -3 },
            { t = 24.0, v = -48, ease = "heavy" },
            { t = 27.0, v = -44, ease = "smooth" },
            { t = 30.5, v = -4, ease = "inout" },
        },
        roll = {
            { t = 0, v = -72 },
            { t = 19.5, v = -72 },
            { t = 23.0, v = -6, ease = "heavy" },
            { t = 24.5, v = 0, ease = "smooth" },
        },
        sway = {
            { t = 0, v = 1.0 }, { t = 27, v = 0.8 }, { t = 37.5, v = 0.0, ease = "smooth" },
        },
    },
    cues = {
        { t = 0.0, cue = "black" },
        { t = 3.5, cue = "thunder_far" },
        { t = 8.0, cue = "squelch" },
        { t = 8.6, cue = "mary_pain" },
        { t = 12.5, cue = "eyes_half" },
        { t = 14.0, cue = "eyes_sink" },
        { t = 15.0, cue = "eyes_open" },
        { t = 17.5, cue = "mary_pain_loud" },
        { t = 19.0, cue = "paul_wake" },
        { t = 19.6, cue = "bed_creak" },
        { t = 27.2, cue = "step" },
        { t = 28.6, cue = "step" },
        { t = 31.5, cue = "lightning" },
        { t = 32.5, cue = "title" },
        { t = 37.5, cue = "control" },
    },
}

function Opening:start()
    Ui.init()
    self.t = 0
    self.ci = 1
    self.skip_held = 0
    self.done = false
    self.begun = false
    -- Black from the first frame, so nothing of the room flashes up before the take begins.
    if not Opening.disabled then
        S.cinematic = "camera"
        Ui.fade(1, 0)
    end
end

-- Runs on the first update, once every script has started (Night has restored any autosave).
function Opening:begin()
    self.begun = true
    Opening.seen_before = save.available() and save.exists("opening_seen")
    local resumed = (S.clock or 0) > 5
    if resumed or Opening.disabled then
        self.done = true
        S.cinematic = nil
        Ui.fade(0, 0)
        return
    end
    -- His mirror body stands; he is lying down. Hide it until he is on his feet.
    self.body = scene.find("Paul Body")
    if self.body then self.body:set_visible(false) end
    if S.paul_script then
        S.paul_script.woke = true
        S.paul_script:teleport(Opening.BODY, Opening.BODY_YAW)
    end
end

-- Mary, through the receiver (loud, filtered by its little speaker) and through two walls (quiet).
function Opening:mary(id, loud)
    local line = D[id]
    local monitor = scene.find("Baby Monitor")
    local at = if monitor and monitor.valid then monitor.world_position else MONITOR
    Voice.say(id, { position = at, volume = if loud then 0.9 else 0.7, bus = "Voice" })
    if line and line.clip and S.mary_entity and S.mary_entity.valid then
        audio.play(line.clip, { volume = 0.12, bus = "Voice", position = S.mary_entity.world_position })
        -- The transmitter hears her at her bed: the receiver's LEDs answer (baby_monitor.luau).
        events.emit("sound", { kind = "voice", position = S.mary_entity.world_position,
            volume = if loud then 1.0 else 0.75, source = "mary" })
    end
end

function Opening:cue(c)
    if c == "black" then Ui.fade(1, 0)
    elseif c == "thunder_far" then events.emit("force_thunder", { size = "far" })
    elseif c == "squelch" then
        audio.play("audio/sfx/monitor_squelch.wav", { volume = 0.5, bus = "Sfx", position = MONITOR })
    elseif c == "mary_pain" then self:mary("mary_pain", false)
    elseif c == "mary_pain_loud" then self:mary("mary_pain", true)
    elseif c == "eyes_half" then Ui.fade(0.45, 1.2)
    elseif c == "eyes_sink" then Ui.fade(0.92, 0.6)
    elseif c == "eyes_open" then Ui.fade(0, 1.6)
    elseif c == "paul_wake" then Voice.say("paul_wake")
    elseif c == "bed_creak" then
        audio.play("audio/sfx/step_creak_2.wav", { volume = 0.5, pitch = 0.7, bus = "Sfx", position = LYING })
    elseif c == "step" then
        audio.play("audio/sfx/step_wood_" .. math.random(1, 4) .. ".wav", { volume = 0.6, bus = "Sfx", position = Opening.BODY })
    elseif c == "lightning" then events.emit("force_lightning", { strength = 0.85, distance = 1800 })
    elseif c == "title" then Ui.card("MARY", nil, 3.5)
    elseif c == "control" then self:finish()
    end
end

function Opening:finish()
    if self.done then return end
    self.done = true
    S.cinematic = nil
    Ui.fade(0, 0.3)
    if self.body then self.body:set_visible(true) end
    local p = S.paul_script
    if p then
        p.yaw = Opening.BODY_YAW
        p.pitch = -4
        p.entity.rotation = vector.create(0, p.yaw, 0)
    end
    if save.available() then save.write("opening_seen", { at = S.clock }, "Mary - opening") end
    events.emit("opening_done", { clock = S.clock })
end

function Opening:camera(t)
    local p = S.paul_script
    if not (p and p.eyes and p.eyes.valid) then return end
    local tr = Opening.SHOTS.tracks
    local pos = Cine.sample(tr.pos, t)
    local yaw = Cine.sample(tr.yaw, t, true)
    local pitch = Cine.sample(tr.pitch, t)
    local roll = Cine.sample(tr.roll, t)
    local b = Cine.breath(t, Cine.sample(tr.sway, t))
    local body = p.entity.position
    p.eyes.position = Cine.to_local(body, Opening.BODY_YAW, pos) + vector.create(0, b.y, 0)
    p.eyes.rotation = vector.create(pitch + b.pitch, yaw - Opening.BODY_YAW, roll + b.roll)
end

function Opening:update(dt)
    Ui.update(dt)
    if not self.begun then self:begin() end
    if self.done or S.paused then return end
    self.t += dt
    if input.action("interact") then self.skip_held += dt else self.skip_held = 0 end
    if self.skip_held > 1.5 and Opening.seen_before then
        self:finish()
        return
    end
    local cues = Opening.SHOTS.cues
    while self.ci <= #cues and cues[self.ci].t <= self.t do
        self:cue(cues[self.ci].cue)
        self.ci += 1
        if self.done then return end
    end
    self:camera(self.t)
end

return Opening
