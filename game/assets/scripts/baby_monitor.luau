-- The baby monitor receiver on Paul's nightstand (design/GAME_DESIGN.md section 9).
-- It plays Mary's room (its hiss runs from the AudioSource in the scene). Late at night,
-- on the 49.830 MHz band, it picks up the Pruitts' monitor next door: Earl, talking on the
-- phone to his sister June. The crosstalk is scheduled by the clock, not by where Paul is.
local S = require("scripts/state")
local Regard = require("scripts/regard")
local Voice = require("scripts/voice")
local Silence = require("scripts/silence")

local Monitor = {}

local CROSSTALK = {
    { at = S.at(2, 1),  id = "earl_1" },
    { at = S.at(2, 14), id = "earl_2" },
    { at = S.at(2, 19), id = "earl_3" },
    { at = S.at(2, 40), id = "earl_4" },
    { at = S.at(2, 41), id = "earl_5" },
}

-- Sound-level LEDs, left to right: green, green, yellow, amber, red.
local LED_COLOURS = {
    vector.create(0.1, 1.0, 0.15), vector.create(0.1, 1.0, 0.15), vector.create(1.0, 0.85, 0.1),
    vector.create(1.0, 0.45, 0.05), vector.create(1.0, 0.08, 0.05),
}

function Monitor:start()
    S.keep(self)   -- crash recovery (state.luau)
    self.done = {}
    self.level = 0
    self.lit = -1
    self.leds = {}
    -- The hiss and whatever the transmitter hears come out of the same small speaker.
    local rx = scene.find("Monitor Receiver")
    if rx and rx:has("AudioSource") then rx:set("AudioSource", Voice.MONITOR) end
    for i = 1, Silence.LEDS do
        local e = scene.find("Monitor LED " .. i)
        if e then self.leds[i] = e end
    end
end

-- The transmitter is at Mary's bedside; the receiver shows what it hears.
function Monitor:hear(p)
    local mary = S.mary_entity
    if not (mary and mary.valid and p.position) then return end
    local d = vector.magnitude(p.position - mary.world_position)
    -- It picks up what Paul cannot: its steps register at full strength.
    local v = if p.source == "sweetheart" then 1.0 else (p.volume or 0.5)
    self.level = math.max(self.level, Silence.heard(v, d))
end

function Monitor:show_leds(dt)
    -- Her breathing keeps the first LED flickering while she is alive.
    local floor = if S.mary.alive then 0.1 + 0.05 * math.sin(S.clock * 1.7) else 0
    self.level = math.max(floor, self.level - dt * 1.5)   -- about 0.4 s from loud to quiet
    local n = Silence.leds(self.level)
    if n == self.lit then return end
    self.lit = n
    for i, e in self.leds do
        if e.valid then
            if i <= n then e:set_emissive(LED_COLOURS[i], 4) else e:set_emissive(vector.create(0, 0, 0), 0) end
        end
    end
end

function Monitor:update(dt)
    if S.paused then
        if self.dial_tone_at then self.dial_tone_at += dt end
        return
    end
    self:show_leds(dt)
    if self.dial_tone_at and time.now() >= self.dial_tone_at then
        self.dial_tone_at = nil
        audio.play("audio/sfx/monitor_dial_tone.wav", { volume = 0.3, bus = "Sfx", position = self.entity.world_position })
    end
    -- ENOUGH (STORY_BIBLE.md section 6): she is dead, but her breathing still plays on the
    -- monitor. Only here, never in her room: the receiver remembers what the room no longer does.
    if not S.mary.alive and S.mary.enough and not S.over then
        self.ghost_t = (self.ghost_t or 6) - dt
        if self.ghost_t <= 0 then
            self.ghost_t = 12 * (0.85 + math.random() * 0.3)   -- agonal, 5 a minute
            audio.play("audio/amb/mary_breath_agonal.wav", Voice.through_monitor({ volume = 0.35,
                pitch = 0.97 + math.random() * 0.06, bus = "Sfx", position = self.entity.world_position }))
            self.level = math.max(self.level, 0.45)
        end
    end
    for _, c in CROSSTALK do
        if not self.done[c.id] and S.clock >= c.at then
            self.done[c.id] = true
            -- One who keeps looking at the way out hears more of the way out (regard.luau).
            local v = 0.55 * (if S.regard_lead == "away" then Regard.EARL_AWAY else 1)
            Voice.say(c.id, { position = self.entity.world_position, volume = v, monitor = true })
        end
    end
end

function Monitor:on_event(name, p)
    if name == "sound" and p then
        self:hear(p)
    elseif name == "fuse_blown" then
        -- The receiver is on the upstairs circuit; it has a 9 V battery for about an hour.
        audio.play("audio/sfx/monitor_squeal.wav", { volume = 0.4, bus = "Sfx", position = self.entity.world_position })
    elseif name == "shotgun" then
        -- 2:52 (STORY_BIBLE.md section 5, Stage IV). Earl's channel: one shot through the receiver's
        -- little speaker, clipped, then the open carrier, then the dial tone of a phone left off
        -- the hook in the Pruitt kitchen. Outside, the real shot two doors down (beats.luau).
        audio.play("audio/sfx/shotgun_monitor.wav", { volume = 0.55, bus = "Sfx", position = self.entity.world_position })
        self.dial_tone_at = time.now() + 2.2
        events.emit("scare", { nerve = 14, id = "shotgun" })
    elseif name == "pause_bleed" then
        -- FW1: during the first pause after 2:28, the monitor keeps playing her breathing.
        audio.play("audio/amb/mary_breath_normal.wav", Voice.through_monitor({ volume = 0.5, bus = "Ui" }))
    end
end

function Monitor:save_state() return { done = self.done } end
function Monitor:load_state(d) self.done = d.done or {} end

return Monitor
