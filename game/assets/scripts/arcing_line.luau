-- The downed 7.2 kV line in the east yard (story boundary). It arcs where it touches the iced
-- ground: a crackle and a blue-white flash at irregular intervals. Paul was a union
-- electrician for 26 years; he will not walk toward it. Within 6 m he stops and says so,
-- and Nerve drops. It is a boundary with a reason, not an invisible wall.
local S = require("scripts/state")

local Line = {}
Line.refuse_radius = 6

function Line:start()
    self.next = 2
    S.no_go = S.no_go or {}
    table.insert(S.no_go, { pos = self.entity.world_position, r = self.refuse_radius, why = "line" })
end

function Line:update(dt)
    if S.paused then return end   -- the clock is stopped (hud.luau, boot.luau)
    self.next -= dt
    if self.next <= 0 then
        self.next = 1.5 + math.random() * 6
        audio.play("audio/sfx/arc_crackle.wav", { volume = 0.9, bus = "Sfx", position = self.entity.world_position })
    end
end

return Line
