-- Paul's eyes (the camera). Estimates illuminance at the eyes from every lit lamp
-- (inverse square, blocked by walls) plus the torch, and notices when he is looking at a
-- mirror or at Mary's face. Those facts feed Nerve and the presence (sweetheart.luau).
local S = require("scripts/state")
local Lost = require("scripts/lost")
local Glass = require("scripts/glass")
local Regard = require("scripts/regard")

local Eyes = {}
Eyes.interval = 0.2   -- seconds between light samples (raycasts are not free)

function Eyes:start()
    self.t = 0
    S.regard = S.regard or Regard.new()
    -- The things of the regard channels (regard.luau), found once.
    self.regarded = {}
    for channel, names in Regard.NAMES do
        for _, n in names do
            local e = scene.find(n)
            if e then table.insert(self.regarded, { e = e, channel = channel }) end
        end
    end
end


local function visible_from(eye, p, ignore)
    local to = p - eye
    local d = vector.magnitude(to)
    if d < 0.05 then return true, d end
    local hit = physics.raycast(eye, to / d, d, nil, ignore)
    return (not hit) or hit.distance > d - 0.3, d
end

-- Illuminance at a point from every lit lamp (inverse square, walls block, a little bounce).
local function lux_at(p, ignore)
    local lux = 0
    for _, lamp in S.lamps or {} do
        if lamp.entity.valid and lamp.level > 0.02 then
            local ok, d = visible_from(p, lamp.entity.world_position, ignore)
            lux += Glass.lux_from(lamp.lumens, lamp.level, d, ok)
        end
    end
    return lux
end
Eyes.lux_at = lux_at

-- Section 24: whose things he keeps looking at. One channel per sample at most.
function Eyes:regard(eye, fwd)
    local channel
    if S.looking_at_face then channel = "her"
    elseif S.looking_at_mirror and S.mirror_seen and S.mirror_seen.valid
        and Regard.in_view(eye, fwd, S.mirror_seen.world_position) then channel = "glass"
    else
        for _, r in self.regarded do
            if r.e.valid and Regard.in_view(eye, fwd, r.e.world_position)
                and visible_from(eye, r.e.world_position, S.paul) then
                channel = r.channel
                break
            end
        end
    end
    if channel then Regard.add(S.regard, channel, self.interval) end
    S.regard_lead = Regard.dominant(S.regard)
end

-- Light makes doors (section 17): every glass surface, every sample.
function Eyes:doors(eye, fwd)
    local powered = S.power.upstairs ~= false
    local open = 0
    for _, m in scene.tagged("mirror") do
        local id = m.id
        local door = S.doors[id]
        if not door then
            local mc = m:get("Mirror")
            door = { kind = Glass.kind(m:tags()), base = (mc and mc.reflectance) or 0.2, weight = -1, name = m.name }
            S.doors[id] = door
        end
        local normal = m.world_forward * -1          -- a Mirror faces its local +Z
        local front = m.world_position + normal * 0.3
        door.covered = m:has_tag("covered")
        door.refl = if door.kind == "mirror" then 1 else Glass.reflectance(door.kind, lux_at(front, S.paul), Glass.L_OUT + (S.outside_lux or 0))
        local looking, d = Glass.in_view(eye, fwd, m.world_position)
        if looking and vector.dot(m.world_position - eye, normal) < 0 and visible_from(eye, m.world_position, S.paul) then
            door.seen_at = S.clock
        end
        door.open = Glass.is_open(door.refl, door.covered, door.seen_at, S.clock, powered)
        if m:has_tag("hand_mirror") then door.open = not door.covered end   -- raised: always open
        if door.open then open += 1 end
        local w = Glass.render_weight(door.kind, door.refl, door.covered)
        if math.abs(w - door.weight) > 0.03 then
            door.weight = w
            m:set("Mirror", { reflectance = door.base * w, visible = not door.covered })
        end
    end
    S.doors_open = open
end

function Eyes:sample()
    local eye = self.entity.world_position
    local paul = S.paul
    S.lux = lux_at(eye, paul) + (S.torch_lux or 0) * 0.3
    self:doors(eye, self.entity.world_forward)
    -- What is he looking at?
    local fwd = self.entity.world_forward   -- world space: the eyes are a child of the turning body
    if not S.looking_at_mirror then S.mirror_time = (S.mirror_time or 0) * 0.5 end
    S.looking_at_mirror = false
    S.mirror_seen = nil
    -- Raised, the hand mirror is what he is looking into (section 18).
    local hand = S.hand_mirror
    if S.hand_mirror_raised and hand and hand.valid then
        S.looking_at_mirror = true
        S.mirror_seen = hand
        S.mirror_time = (S.mirror_time or 0) + self.interval
        S.mirror_entities[hand.id] = hand
    end
    for _, m in scene.tagged("mirror") do
        if S.looking_at_mirror then break end
        local door = S.doors[m.id]
        if door and door.covered then continue end   -- a towel over it: nothing to look into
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
    -- (Not the hand mirror: it goes where he goes, there is nowhere in front of it to leave him.)
    local glass = S.mirror_seen
    if glass and glass:has_tag("hand_mirror") then glass = nil end
    Lost.remember(S.mirror_looks, if glass then glass.id else nil, self.interval)
    S.looking_at_face = false
    local was_face = self.face_t
    self.face_t = 0
    local mary = S.mary_entity
    if mary and mary.valid then
        local face = if S.mary_face and S.mary_face.valid then S.mary_face.world_position
            else mary.world_position + vector.create(0, 0.25, 0)
        local to = face - eye
        local d = vector.magnitude(to)
        if d < 3 and vector.dot(to / d, fwd) > 0.95 then
            S.looking_at_face = true
            self.face_t = (was_face or 0) + self.interval
            if self.face_t > 3 then S.add("gaze", -1 * self.interval) end
        end
    end
    self:regard(eye, fwd)
end

function Eyes:update(dt)
    if S.paused then return end  -- pausing truly stops the clock (hud.luau)
    self.t -= dt
    if self.t <= 0 then
        self.t = self.interval
        self:sample()
    end
end

return Eyes
