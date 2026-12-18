-- Mary's oxygen (story/STORY_BIBLE.md section 5; design/GAME_DESIGN.md section 5.4). The
-- concentrator by the bed runs on the upstairs circuit. When the fuse goes it stops: its hum and
-- its sigh end, and for the first time the house is quiet enough to hear what is in it. The green
-- E cylinder on its cart is the backup: a quarter turn of the valve and it hisses at 2 L/min.
-- Nobody tells him. If he does not open it, she labours: pain rises and the bed learns it.
-- Pure part: Oxygen.supplied / Oxygen.distress (tests/luau/test_oxygen.luau).
local S = require("scripts/state")
local Voice = require("scripts/voice")

local Oxygen = {}
Oxygen.GRACE = 45            -- seconds before air hunger shows
Oxygen.NEGLECT_CAP = 12

function Oxygen.supplied(power_upstairs, valve_open)
    return power_upstairs ~= false or valve_open == true
end

-- Seconds without oxygen -> pain added per second, neglect added per second.
function Oxygen.distress(without)
    if without < Oxygen.GRACE then return 0, 0 end
    return 1 / 400, 1 / 30
end

function Oxygen:start()
    S.keep(self)   -- crash recovery (state.luau)
    self.valve = self.valve or false
    self.without = 0
    self.neglect_added = 0
end

function Oxygen:on_event(name, p)
    if name ~= "interact" or not p or p.name ~= self.entity.name then return end
    self.valve = not self.valve
    audio.play("audio/sfx/valve_turn.wav", { volume = 0.5, bus = "Sfx", position = self.entity.world_position })
    if self.valve then
        self.entity:play_audio()
        if S.power.upstairs == false then
            Voice.show("A quarter turn. The cannula hisses.", 2.5)
            S.add("tenderness", 4)
        else
            Voice.show("The cylinder hisses. The concentrator is still running.", 3)
        end
    else
        self.entity:stop_audio()
    end
    S.o2_valve = self.valve
end

function Oxygen:update(dt)
    if S.paused or not S.mary.alive then return end
    if Oxygen.supplied(S.power.upstairs, self.valve) then
        self.without = 0
        return
    end
    self.without += dt
    local pain, neglect = Oxygen.distress(self.without)
    S.mary.pain = math.clamp(S.mary.pain + pain * dt, 0, 1)
    if self.neglect_added < Oxygen.NEGLECT_CAP then
        self.neglect_added += neglect * dt
        S.add("neglect", neglect * dt)
    end
    S.mary.air_hunger = self.without >= Oxygen.GRACE
end

function Oxygen:save_state() return { valve = self.valve } end
function Oxygen:load_state(d)
    self.valve = d and d.valve or false
    S.o2_valve = self.valve
    if self.valve then self.entity:play_audio() end
end

return Oxygen
