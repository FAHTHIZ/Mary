-- Paul's eyes (the camera). Estimates illuminance at the eyes from every lit lamp
-- (inverse square, blocked by walls) plus the torch, and notices when he is looking at a
-- mirror or at Mary's face. Those facts feed Nerve and the presence (sweetheart.luau).
local S = require("scripts/state")
local Lost = require("scripts/lost")

local Eyes = {}
Eyes.interval = 0.2   -- seconds between light samples (raycasts are not free)

function Eyes:start()
    self.t = 0
end

local function visible_from(eye, p, ignore)
    local to = p - eye
    local d = vector.magnitude(to)
    if d < 0.05 then return true, d end
    local hit = physics.raycast(eye, to / d, d, nil, ignore)
    return (not hit) or hit.distance > d - 0.3, d
end

function Eyes:sample()
    local eye = self.entity.world_position
    local paul = S.paul
    local lux = 0
    for _, lamp in S.lamps or {} do
        if lamp.entity.valid and lamp.level > 0.02 then
            local ok, d = visible_from(eye, lamp.entity.world_position, paul)
            if ok then
                lux += lamp.lumens * lamp.level / (4 * math.pi * math.max(d * d, 0.25))
            else
                -- Light reaching round a doorway: a little bounce.
                lux += 0.03 * lamp.lumens * lamp.level / (4 * math.pi * math.max(d * d, 1))
            end
        end
    end
    S.lux = lux + (S.torch_lux or 0) * 0.3
    -- What is he looking at?
    local fwd = self.entity.world_forward   -- world space: the eyes are a child of the turning body
    if not S.looking_at_mirror then S.mirror_time = (S.mirror_time or 0) * 0.5 end
    S.looking_at_mirror = false
    S.mirror_seen = nil
    for _, m in scene.tagged("mirror") do
        local to = m.world_position - eye
        local d = vector.magnitude(to)
        if d < 4 and d > 0.1 and vector.dot(to / d, fwd) > 0.93 then
            S.looking_at_mirror = true
            S.mirror_seen = m
            if S.lux < 3 then S.add("gaze", 0.5 * self.interval) end
            S.mirror_time = (S.mirror_time or 0) + self.interval
            S.mirror_entities[m.id] = m
            if S.mirror_time > 40 then S.add_nerve(-1 * self.interval) end
            break
        end
    end
    -- Remember which glass he looks into (lost minutes return him to it).
    Lost.remember(S.mirror_looks, if S.mirror_seen then S.mirror_seen.id else nil, self.interval)
    S.looking_at_face = false
    local was_face = self.face_t
    self.face_t = 0
    local mary = S.mary_entity
    if mary and mary.valid then
        local face = mary.world_position + vector.create(0, 0.25, 0)
        local to = face - eye
        local d = vector.magnitude(to)
        if d < 3 and vector.dot(to / d, fwd) > 0.95 then
            S.looking_at_face = true
            self.face_t = (was_face or 0) + self.interval
            if self.face_t > 3 then S.add("gaze", -1 * self.interval) end
        end
    end
end

function Eyes:update(dt)
    self.t -= dt
    if self.t <= 0 then
        self.t = self.interval
        self:sample()
    end
end

return Eyes
