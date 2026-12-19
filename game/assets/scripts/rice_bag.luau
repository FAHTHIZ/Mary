-- The little bag of rice in the kitchen (last offices, last_offices.luau, research/08 C14).
-- Before she dies it is only a bag of rice: interact says so. After the death beat he can carry
-- it upstairs (one thing in his hand at a time, like a towel) and lay it, over a soft cloth, on
-- her closed eyes. Interact on nothing drops it where he stands.
local S = require("scripts/state")
local Voice = require("scripts/voice")

local Rice = {}

local SIZE = vector.create(0.11, 0.05, 0.08)

function Rice:start()
    self.state = "shelf"
    self.home = self.entity.position
end

function Rice:eyes()
    local paul = S.paul
    if not paul or not paul.valid then return nil end
    local e = paul:find_child("Paul's Eyes")
    if not e then return nil end
    return e.world_position, e.world_forward
end

function Rice:follow_hand()
    local eye, fwd = self:eyes()
    if not eye then return end
    local right = vector.normalize(vector.cross(fwd, vector.create(0, 1, 0)))
    self.entity.position = eye + fwd * 0.42 - right * 0.16 + vector.create(0, -0.38, 0)
    self.entity.scale = SIZE
end

function Rice:on_event(name, p)
    if name == "interact" and p and p.name == self.entity.name then
        if not S.offices then
            Voice.show("A bag of rice. Long grain, half used.", 2.5)
            return
        end
        if self.state ~= "carried" and self.state ~= "placed" and not S.carrying then
            self.state = "carried"
            S.carrying = self.entity.name
            audio.play("audio/sfx/cloth_take.wav", { volume = 0.3, pitch = 1.3, bus = "Sfx", position = self.entity.world_position })
        end
    elseif name == "offices_placed" and p and p.name == self.entity.name and self.state == "carried" then
        local f = S.mary_face
        if f and f.valid then
            self.state = "placed"
            -- Over both eyes, the cloth under it (the bag's own muslin), resting on the brow.
            self.entity.position = f.world_position + vector.create(0, 0.06, -0.02)
            self.entity.scale = vector.create(0.10, 0.03, 0.05)
        end
        S.carrying = nil
    elseif name == "drop_carried" and self.state == "carried" then
        local eye, fwd = self:eyes()
        if not eye then return end
        local flat = vector.normalize(vector.create(fwd.x, 0, fwd.z))
        local from = eye + flat * 0.35
        local hit = physics.raycast(from, vector.create(0, -1, 0), 3.0, nil, S.paul)
        local y = if hit then hit.point.y else eye.y - 1.68
        self.entity.position = vector.create(from.x, y + 0.025, from.z)
        self.state = "loose"
        S.carrying = nil
    end
end

function Rice:update(dt)
    if S.paused then return end
    if self.state == "carried" then self:follow_hand() end
end

return Rice
