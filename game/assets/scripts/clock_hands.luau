-- The house's two clocks (the kitchen wall clock, the alarm clock on her nightstand) keep the
-- night's time: the hands turn with S.clock from 1:58, and stop with it when the game is paused.
-- tools/build_house.py clock_hands() gives each hand a pivot and the angle it was modelled at.
local S = require("scripts/state")

local Clock = {}
Clock.hour_node = ""
Clock.minute_node = ""
Clock.second_node = ""
Clock.hour_base = 0
Clock.minute_base = 0
Clock.second_base = 0

-- Pure: degrees clockwise from 12 for each hand at t seconds after midnight. The second hand
-- ticks (whole seconds); the others sweep.
function Clock.angles(t)
    local s = t % 60
    local m = (t / 60) % 60
    local h = (t / 3600) % 12
    return h * 30, m * 6, math.floor(s) * 6
end

function Clock:start()
    self.pivots = {}
    for _, k in { "hour", "minute", "second" } do
        local n = self[k .. "_node"]
        local e = if n ~= "" then scene.find(self.entity.name .. " / " .. n .. " Pivot") else nil
        if e and e.valid then self.pivots[k] = e end
    end
    self.shown = -1
    self:update(0)
end

function Clock:update(dt)
    local t = S.START + (S.clock or 0)
    if math.floor(t) == self.shown then return end   -- nothing moves visibly within a second
    self.shown = math.floor(t)
    local a = {}
    a.hour, a.minute, a.second = Clock.angles(self.shown)
    for k, e in self.pivots do
        -- +z turns the hand anticlockwise seen from the front: clockwise is negative.
        e.rotation = vector.create(0, 0, self[k .. "_base"] - a[k])
    end
end

return Clock
