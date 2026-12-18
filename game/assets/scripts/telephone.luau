-- The kitchen cordless (Wall Phone). Pick up: dial Tess (phone.luau runs the call). While the
-- call is open the handset is in Paul's hand and her voice is at his ear wherever he walks;
-- Interact on the base again hangs up. After 2:23 the line is dead: a click, a hiss, and once,
-- only once, Mary's breathing from upstairs comes out of the earpiece.
local S = require("scripts/state")
local Voice = require("scripts/voice")
local Phone = require("scripts/phone")

local Tel = {}

function Tel:start()
    S.keep(self)   -- crash recovery (state.luau)
    self.call = Phone.new()
    self.line_until = 0
end

function Tel:ear()
    local p = S.paul_script
    if p and p.eyes and p.eyes.valid then
        return p.eyes.world_position + p.eyes.world_right * 0.12
    end
    return self.entity.world_position
end

function Tel:play(cues)
    for _, c in cues do
        if c.cue == "dial" then
            audio.play("audio/sfx/phone_dial.wav", { volume = 0.35, bus = "Sfx", position = self:ear() })
        elseif c.cue == "ring" then
            audio.play("audio/sfx/phone_ringback.wav", { volume = 0.25, bus = "Sfx", position = self:ear() })
        elseif c.cue == "line" then
            local hold = Voice.say(c.line, { position = self:ear(), volume = 0.55 })
            self.line_until = time.now() + hold + 0.4
        elseif c.cue == "mary_knows" then
            if S.mary_entity and S.mary_entity.valid then
                Voice.say("mary_recognition", { position = S.mary_entity.world_position, volume = 0.8 })
            end
            S.add("tenderness", 10)
            S.add_nerve(12)
            table.insert(S.events_log, { id = "mary_knew_tess", t = S.clock })
        elseif c.cue == "hang_up" then
            audio.play("audio/sfx/phone_hangup.wav", { volume = 0.4, bus = "Sfx", position = self.entity.world_position })
            S.called_tess = true
            S.on_call = false
        elseif c.cue == "line_dies" then
            audio.play("audio/sfx/phone_line_dies.wav", { volume = 0.4, bus = "Sfx", position = self:ear() })
            S.add_nerve(-6)
        elseif c.cue == "silence" then
            S.on_call = false
            S.called_tess = S.called_tess or self.call.reached == true
        elseif c.cue == "dial_tone" then
            audio.play("audio/sfx/phone_dial_tone.wav", { volume = 0.25, bus = "Sfx", position = self:ear() })
        elseif c.cue == "dead_line" then
            audio.play("audio/sfx/phone_click.wav", { volume = 0.35, bus = "Sfx", position = self:ear() })
            if S.mary.alive and S.fire("dead_phone_breath") then
                audio.play("audio/sfx/phone_breath.wav", { volume = 0.22, bus = "Voice", position = self:ear() })
                S.add_nerve(-10)
            end
        end
    end
end

function Tel:on_event(name, p)
    if name == "interact" and p and p.name == self.entity.name then
        local cues
        if Phone.on_call(self.call) then
            self.call, cues = Phone.hang_up(self.call)
        else
            self.call, cues = Phone.pick_up(self.call, S.phone_alive)
            if Phone.on_call(self.call) then S.on_call = true end
        end
        self:play(cues)
    elseif name == "phone_dead" then
        S.phone_alive = false
    end
end

function Tel:update(dt)
    if S.paused or self.call.phase == "idle" or self.call.phase == "ended" then return end
    local near = false
    local m = S.mary_entity
    local pl = S.paul_script
    if m and m.valid and pl and pl.entity.valid then
        near = vector.magnitude(m.world_position - pl.entity.world_position) < Phone.EAR_DISTANCE + 0.4
    end
    local cues
    self.call, cues = Phone.step(self.call, dt, {
        alive = S.phone_alive, near_mary = near, line_done = time.now() >= self.line_until,
    })
    self:play(cues)
end

function Tel:save_state() return { done = self.call.done } end
function Tel:load_state(d) self.call = Phone.new(); self.call.done = d and d.done or false end

return Tel
