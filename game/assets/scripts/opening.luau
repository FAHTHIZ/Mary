-- The opening (story/STORY_BIBLE.md section 5, design/PRODUCTION_BIBLE.md section 4.1).
-- One continuous take, 52 seconds, from black to control. No cuts, no letterbox, no music.
--
--   0.0   Black. Only the freezing rain on the roof, and the house.
--   3.5   Far thunder, nine kilometres off (the cell has not arrived yet).
--   6.2   His breath, surfacing out of sleep: the first human sound is the player's own body.
--   8.0   The monitor's squelch. 8.6: Mary, through it: "Who's that. Who's that. Who's that." (pain)
--  12.5   His eyes open halfway, sink, and open: face-down on his childhood bed, shoes on, cheek on
--         the pillow. The first image of the game is the receiver 60 cm away, its LEDs moving
--         with her voice. We see her before we see anything, as a light that answers sound.
--  17.5   She calls again; the LEDs reach amber. 19.0: "Okay. Okay. I'm up."
--  19.5   He sits up (a heavy, slow ease) and stays there, on the edge of the bed, looking down
--         between his shoes. Two breaths. Forty-one hours awake; nobody gets up fast at 2 AM.
--  28.6   The house settles out in the hall, by his door. His head lifts toward it, and waits.
--  31.0   He stands. On his feet, his reflection exists (the mirror body is shown).
--  35.0   Turning, the dark front window comes through the frame and holds him: a man standing in
--         a lit room, reflected in black glass. The player has not been told what glass is.
--  39.6   Lightning: for a fifth of a second the window is a window, the yard is there, and he is
--         not. Thunder follows in 5.2 s (1.8 km).
--  41.0   He turns away from it to the door and the dark hall. 45.0: the title, over the black
--         of the doorway, and gone.
--  51.5   Control. The night has been running since the first frame: the clock is real.
--
-- It plays once. A resumed autosave starts in the body, not in a cinematic. A replay can skip it
-- by holding Interact for 1.5 s (no prompt; the controls help card says so).
local Rig = require("scripts/paul_rig")
local S = require("scripts/state")
local Cine = require("scripts/cinematic")
local Voice = require("scripts/voice")
local Ui = require("scripts/ui_fx")
local D = require("scripts/data/dialogue")
local Controls = require("scripts/controls")

local Opening = {}

local UP = 2.758
Opening.BODY = vector.create(5.9, UP + 0.02, 1.4)    -- where his feet are when he gets control
Opening.BODY_YAW = 180                                  -- facing north, the door
local MONITOR = vector.create(5.8, UP + 0.67, 0.5)
local LYING = vector.create(6.42, UP + 0.66, 0.62)

-- The front window of his room (build_house.py "Pane Front U 5.2"): where he sees himself.
local PANE = vector.create(5.6, UP + 1.42, -0.06)
-- Where paul.luau draws the eyes standing still (eye_height 1.68 less its 1.5 cm), so the take
-- hands over without a jump.
Opening.EYE_Y = 1.665
local EYE = Opening.BODY + vector.create(0, Opening.EYE_Y, 0)
local SIT = vector.create(6.30, UP + 1.22, 1.05)
local HALL_DOOR = vector.create(4.6, UP + 1.0, 4.1)

Opening.SHOTS = {
    tracks = {
        pos = {
            { t = 0, v = LYING },
            { t = 19.5, v = LYING },
            { t = 24.0, v = SIT, ease = "heavy" },
            { t = 28.6, v = SIT + vector.create(0, -0.03, 0), ease = "smooth" },   -- he sinks a little
            { t = 31.0, v = SIT + vector.create(-0.02, 0, 0.02), ease = "smooth" },
            { t = 34.5, v = EYE, ease = "heavy" },
        },
        yaw = {
            { t = 0, v = Cine.yaw_to(LYING, MONITOR) },
            { t = 19.5, v = Cine.yaw_to(LYING, MONITOR) },
            { t = 24.0, v = 95, ease = "heavy" },
            { t = 28.6, v = 100, ease = "smooth" },
            { t = 30.6, v = Cine.yaw_to(SIT, HALL_DOOR) - 25, ease = "inout" },   -- toward the sound, not all the way
            { t = 34.5, v = 70, ease = "inout" },
            { t = 37.5, v = Cine.yaw_to(EYE, PANE), ease = "smooth" },
            { t = 41.0, v = Cine.yaw_to(EYE, PANE) + 2, ease = "smooth" },
            { t = 45.0, v = 180, ease = "inout" },
        },
        pitch = {
            { t = 0, v = -3 },
            { t = 19.5, v = -3 },
            { t = 24.0, v = -48, ease = "heavy" },
            { t = 28.6, v = -52, ease = "smooth" },
            { t = 30.6, v = -14, ease = "inout" },
            { t = 34.5, v = -6, ease = "inout" },
            { t = 37.5, v = -8, ease = "smooth" },
            { t = 41.0, v = -9, ease = "smooth" },
            { t = 45.0, v = -4, ease = "inout" },
        },
        roll = {
            { t = 0, v = -72 },
            { t = 19.5, v = -72 },
            { t = 23.0, v = -6, ease = "heavy" },
            { t = 24.5, v = 0, ease = "smooth" },
        },
        sway = {
            { t = 0, v = 1.0 }, { t = 31, v = 0.8 }, { t = 51.5, v = 0.0, ease = "smooth" },
        },
    },
    cues = {
        { t = 0.0, cue = "black" },
        { t = 3.5, cue = "thunder_far" },
        { t = 6.2, cue = "breath_in" },
        { t = 7.3, cue = "breath_out" },
        { t = 8.0, cue = "squelch" },
        { t = 8.6, cue = "mary_pain" },
        { t = 12.5, cue = "eyes_half" },
        { t = 14.0, cue = "eyes_sink" },
        { t = 15.0, cue = "eyes_open" },
        { t = 17.5, cue = "mary_pain_loud" },
        { t = 19.0, cue = "paul_wake" },
        { t = 19.6, cue = "bed_creak" },
        { t = 25.0, cue = "breath_out" },
        { t = 26.8, cue = "breath_in" },
        { t = 27.9, cue = "breath_out" },
        { t = 28.6, cue = "house_settle" },
        { t = 31.0, cue = "bed_creak" },
        { t = 33.0, cue = "body" },
        { t = 33.2, cue = "step" },
        { t = 34.3, cue = "step" },
        { t = 39.6, cue = "lightning" },
        { t = 45.0, cue = "title" },
        { t = 51.5, cue = "control" },
    },
}

Opening.SKIP_FADE = 0.4

function Opening:start()
    Ui.init()
    self.t = 0
    self.ci = 1
    self.skip_held = 0
    self.skip_t = nil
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
    if self.body then Rig.set_visible(self.body, false) end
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
    elseif c == "breath_in" or c == "breath_out" then
        -- His own breath, from inside his head (breath.luau's clips, so it is the same body).
        local B = require("scripts/breath")
        local list = if c == "breath_in" then B.CLIPS.breath else B.CLIPS.exhale
        audio.play(list[math.random(1, #list)], { volume = 0.22, pitch = 0.95 + math.random() * 0.06, bus = "Sfx" })
    elseif c == "house_settle" then
        audio.play("audio/sfx/house_settle.wav", { volume = 0.45, bus = "Sfx", position = HALL_DOOR })
    elseif c == "body" then
        if self.body then Rig.set_visible(self.body, true) end   -- on his feet: the glass can hold him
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
    if self.body then Rig.set_visible(self.body, true) end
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
    if Controls.action("interact") then self.skip_held += dt else self.skip_held = 0 end
    -- A skip goes through black: the take is never cut, from lying down to standing, on screen.
    if self.skip_t then
        self.skip_t -= dt
        if self.skip_t <= 0 then
            self:finish()
            Ui.fade(0, 0.8)
        end
        return
    end
    if self.skip_held > 1.5 and Opening.seen_before then
        self.skip_t = Opening.SKIP_FADE
        Ui.fade(1, Opening.SKIP_FADE)
        Ui.card_out(Opening.SKIP_FADE)   -- a title card goes with the picture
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
