-- The baby monitor receiver on Paul's nightstand (design/GAME_DESIGN.md section 9).
-- It plays Mary's room (its hiss runs from the AudioSource in the scene). Late at night,
-- on the 49.830 MHz band, it picks up the Pruitts' monitor next door: Earl, talking on the
-- phone to his sister June. The crosstalk is scheduled by the clock, not by where Paul is.
local S = require("scripts/state")
local Voice = require("scripts/voice")

local Monitor = {}

local CROSSTALK = {
    { at = S.at(2, 1),  id = "earl_1" },
    { at = S.at(2, 14), id = "earl_2" },
    { at = S.at(2, 19), id = "earl_3" },
    { at = S.at(2, 40), id = "earl_4" },
    { at = S.at(2, 41), id = "earl_5" },
}

function Monitor:start()
    self.done = {}
end

function Monitor:update(dt)
    for _, c in CROSSTALK do
        if not self.done[c.id] and S.clock >= c.at then
            self.done[c.id] = true
            Voice.say(c.id, { position = self.entity.world_position, volume = 0.55 })
        end
    end
end

function Monitor:on_event(name, p)
    if name == "fuse_blown" then
        -- The receiver is on the upstairs circuit; it has a 9 V battery for about an hour.
        audio.play("audio/sfx/monitor_squeal.wav", { volume = 0.4, bus = "Sfx", position = self.entity.world_position })
    elseif name == "pause_bleed" then
        -- FW1: during the first pause after 2:28, the monitor keeps playing her breathing.
        audio.play("audio/amb/mary_breath_normal.wav", { volume = 0.5, bus = "Ui" })
    end
end

function Monitor:save_state() return { done = self.done } end
function Monitor:load_state(d) self.done = d.done or {} end

return Monitor
