-- Tess's three messages from earlier in the week, on the kitchen answering machine (a 1990s
-- microcassette machine; the red LED blinks the count). He has not played them: he has been
-- awake 41 hours and has not wanted to hear his sister. One message per Interact, in order;
-- a fourth press rewinds and plays nothing. The third gives the fourth towel rule (the mouth)
-- and is the first time the game says "the scar".
-- At 2:16 the machine clicks and its motor runs for a second by itself (a dropped call on the
-- line as the ice loads it): an explainable sound, placed to send him to the kitchen once.
local S = require("scripts/state")
local Voice = require("scripts/voice")

local Machine = {}
Machine.MESSAGES = { "tess_msg_1", "tess_msg_2", "tess_msg_3" }

function Machine:start()
    S.keep(self)   -- crash recovery (state.luau)
    self.played = self.played or 0
    self.busy_until = 0
    self.led = self.entity:find_child("Machine LED")
    self.blink = 0
end

function Machine:on_event(name, p)
    if name == "answering_machine" then
        audio.play("audio/sfx/machine_click.wav", { volume = 0.5, bus = "Sfx", position = self.entity.world_position })
        events.emit("sound", { kind = "machine", position = self.entity.world_position, volume = 0.5, source = "house" })
        return
    end
    if name ~= "interact" or not p or p.name ~= self.entity.name then return end
    if time.now() < self.busy_until then return end
    local pos = self.entity.world_position + vector.create(0, 0.08, 0)
    if self.played >= #Machine.MESSAGES then
        audio.play("audio/sfx/machine_rewind.wav", { volume = 0.4, bus = "Sfx", position = pos })
        Voice.show("End of messages.", 2)
        self.busy_until = time.now() + 2.5
        return
    end
    self.played += 1
    audio.play("audio/sfx/machine_beep.wav", { volume = 0.45, bus = "Sfx", position = pos })
    local id = Machine.MESSAGES[self.played]
    self.pending = { id = id, at = time.now() + 0.9 }
    self.busy_until = time.now() + 1
end

function Machine:update(dt)
    if S.paused then
        -- Pausing truly stops the clock: a message waiting to play waits with it.
        if self.pending then self.pending.at += dt end
        self.busy_until += dt
        return
    end
    if self.pending and time.now() >= self.pending.at then
        local id = self.pending.id
        self.pending = nil
        local hold = Voice.say(id, { position = self.entity.world_position + vector.create(0, 0.08, 0), volume = 0.7, bus = "Voice" })
        self.busy_until = time.now() + hold + 0.5
        S.fire("heard_" .. id)
        if id == "tess_msg_3" and not S.knows[4] then
            S.knows[4] = S.clock
            events.emit("rule_learned", { rule = 4, source = "tess" })
        end
    end
    -- The LED blinks the number of new messages: n short flashes, then a pause.
    if self.led then
        local left = #Machine.MESSAGES - self.played
        self.blink = (self.blink + dt) % (0.5 * left + 1.4)
        local on = left > 0 and self.blink < 0.5 * left and (self.blink % 0.5) < 0.22
        if left == 0 then on = true end
        self.led:set_emissive(vector.create(1, 0.08, 0.05), if on then 3 else 0)
    end
end

function Machine:save_state() return { played = self.played } end
function Machine:load_state(d) self.played = (d and d.played) or 0 end

return Machine
