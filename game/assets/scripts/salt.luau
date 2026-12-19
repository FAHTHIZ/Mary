-- The salt canister in the kitchen and the VOID ritual it can start
-- (design/SECRET_CONTENT_AND_VOID_ENDING.md section 6; the rules are scripts/ritual.luau).
--
-- Interact takes it (it is carried like a towel: one thing in his hand; Interact on nothing sets it
-- down at his feet). Hold while carrying it pours: a thin stream falls just in front of his feet
-- and stays on the floor as a white line. Turning on the spot while pouring rings him.
--
-- A closed ring round him in Paul's room, with all eight Evil Bananas found, inside the window
-- (Stage V, 3:02 to 3:04:49), starts the wait: five minutes of unpaused night in the ring. No
-- timer, no sound for it. Stepping out, leaving the room, pouring again or interacting with
-- anything ends the attempt (the collection is kept; the salt stays on the floor). After the
-- five minutes the house loses its light over exactly ten seconds and the night ends in VOID.
local S = require("scripts/state")
local R = require("scripts/ritual")
local Collection = require("scripts/collection")
local Controls = require("scripts/controls")
local Voice = require("scripts/voice")
local Ui = require("scripts/ui_fx")

local Salt = {}
Salt.POUR_CLIP = "audio/sfx/salt_pour.wav"

function Salt:start()
    S.keep(self)
    self.trail = R.new_trail()
    self.state = "shelf"           -- shelf | carried | down
    self.pouring = false
    self.pour_sound = 0
    self.ring = nil
    self.wait_from = nil
    self.dark_t = nil
    self.grains = 0
    self.template = scene.find("Salt Grain")
    if self.template and self.template.valid then self.template:set_visible(false) end
    self.parts = {}
    for _, c in self.entity:children() do table.insert(self.parts, c) end
    S.salt_script = self
end

function Salt:show(on)
    self.entity:set_visible(on)
    for _, c in self.parts do if c.valid then c:set_visible(on) end end
end

function Salt:take()
    self.state = "carried"
    S.carrying = self.entity.name
    self:show(false)
    self.entity:remove_tag("interactable")
    if not self.read_once then
        self.read_once = true
        Voice.show("Morton Salt. Her canister, the girl with the umbrella. Nearly full.", 3.5)
    end
    audio.play("audio/sfx/cloth_take.wav", { volume = 0.25, pitch = 1.4, bus = "Sfx", position = self.entity.world_position })
end

function Salt:set_down()
    local paul = S.paul
    if not (paul and paul.valid) then return end
    local at = paul.position + Salt.flat(paul) * 0.35
    local hit = physics.raycast(at + vector.create(0, 1.0, 0), vector.create(0, -1, 0), 2.0, nil, paul)
    local y = if hit then hit.point.y else paul.position.y
    self.entity.position = vector.create(at.x, y + 0.0685, at.z)
    self.entity.rotation = vector.create(0, 0, 0)
    self.state = "down"
    S.carrying = nil
    self:show(true)
    self.entity:add_tag("interactable")
    audio.play("audio/sfx/cloth_drop.wav", { volume = 0.2, pitch = 1.6, bus = "Sfx", position = self.entity.world_position })
end

-- His body's facing on the floor plane.
function Salt.flat(paul)
    local f = paul.forward
    local v = vector.create(f.x, 0, f.z)
    local m = vector.magnitude(v)
    if m < 1e-4 then return vector.create(0, 0, -1) end
    return v / m
end

-- Where the stream lands: POUR_AHEAD in front of his feet, along his body's facing.
function Salt:pour_point()
    local paul = S.paul
    return paul.position + Salt.flat(paul) * R.POUR_AHEAD
end

-- The salt has to land on walkable floor at his own level: not on a bed, a box or a rug's edge.
function Salt:floor_at(p)
    local feet = S.paul.position.y
    local hit = physics.raycast(vector.create(p.x, feet + 0.9, p.z), vector.create(0, -1, 0), 1.2, nil, S.paul)
    if not hit then return nil end
    if math.abs(hit.point.y - feet) > 0.05 then return nil end
    if hit.normal and hit.normal.y < 0.9 then return nil end
    return hit.point.y
end

function Salt:grain(x, y, z)
    if not (self.template and self.template.valid) then return end
    self.grains += 1
    local g = scene.spawn("Salt Trail " .. self.grains)
    g:set("MeshRenderer", self.template:get("MeshRenderer"))
    g.position = vector.create(x, y + 0.002, z)
    g.rotation = vector.create(0, math.random() * 360, 0)
    local s = self.template.scale
    local k = 0.8 + 0.4 * math.random()
    g.scale = vector.create(s.x * k, s.y, s.z * (0.8 + 0.4 * math.random()))
    g:set_visible(true)
end

function Salt:cancel(why)
    if not self.ring then return end
    self.ring = nil
    self.wait_from = nil
    S.ritual = nil
    table.insert(S.events_log, { id = "ritual_cancel", t = S.clock, why = why })
    log.info("ritual: cancelled (" .. why .. ")")
end

function Salt:pour(dt)
    local paul = S.paul
    local free = S.body_control == nil or S.body_control == "free"
    local want = self.state == "carried" and Controls.action("hold") and free and not S.cinematic
        and not S.holding_hand and self.dark_t == nil
    if not want then
        if self.pouring then R.lift(self.trail) end
        self.pouring = false
        S.pouring = false
        return
    end
    if self.ring then self:cancel("poured") end
    if self.trail.poured >= R.CAPACITY then
        if not self.empty_said then
            self.empty_said = true
            Voice.show("The canister is empty.", 2.5)
        end
        self.pouring = false
        S.pouring = false
        return
    end
    self.pouring = true
    S.pouring = true
    local p = self:pour_point()
    local y = self:floor_at(p)
    if not y then
        R.lift(self.trail)   -- it fell on something that is not floor: a break in the line
    elseif R.wants(self.trail, p.x, p.z) then
        local before = #self.trail.pts
        R.add(self.trail, p.x, p.z)
        for k = before + 1, #self.trail.pts do
            local q = self.trail.pts[k]
            self:grain(q.x, y, q.z)
        end
        self:check_ring()
    end
    self.pour_sound -= dt
    if self.pour_sound <= 0 then
        self.pour_sound = 0.45
        audio.play(self.POUR_CLIP, { volume = 0.22, bus = "Sfx", position = vector.create(p.x, paul.position.y + 0.1, p.z) })
    end
end

function Salt:check_ring()
    if self.ring then return end
    local pos = S.paul.position
    local i, j = R.closed(self.trail, pos.x, pos.z)
    if not i then return end
    S.fire("salt_ring")   -- telemetry: he closed a ring round himself, eligible or not
    if not R.eligible(Collection.complete(S.eb_profile), S.room, S.clock) then return end
    self.ring = R.ring(self.trail, i, j)
    self.wait_from = S.clock
    S.ritual = "wait"
    table.insert(S.events_log, { id = "ritual_ring", t = S.clock })
    log.info("ritual: ring accepted at " .. S.clock_text())
end

function Salt:update(dt)
    if S.paused or S.over then return end   -- the clock is stopped: so is the wait
    if not (S.paul and S.paul.valid) then return end
    if self.dark_t then return self:darken(dt) end
    self:pour(dt)
    if self.ring then
        local pos = S.paul.position
        if S.room ~= "pauls_room" then return self:cancel("left_room") end
        if not R.inside(self.ring, pos.x, pos.z) then return self:cancel("left_ring") end
        if S.holding_hand or (S.body_control ~= nil and S.body_control ~= "free") then return self:cancel("body") end
        if S.clock - self.wait_from >= R.WAIT then
            self.dark_t = 0
            S.ritual = "dark"
            S.cinematic = "look"   -- he can still look round; his feet stay in the ring
            table.insert(S.events_log, { id = "ritual_dark", t = S.clock })
            self.volume = audio.volume("Master")
            Ui.fade(1, R.DARK)
            log.info("ritual: darkening at " .. S.clock_text())
        end
    end
end

-- The ten seconds: every lamp and the torch go down together, the black closes in, and the
-- sound of the house narrows to almost nothing (a low-pass falling from open to 250 Hz).
function Salt:darken(dt)
    self.dark_t += dt
    local f = R.dark(self.dark_t)
    S.house_light = 1 - f
    for _, lamp in S.lamps or {} do lamp:apply() end
    audio.set_lowpass("Master", 20000 * (250 / 20000) ^ f)
    audio.set_volume("Master", (self.volume or 1) * (1 - 0.85 * f))
    if self.dark_t >= R.DARK then
        self.dark_t = nil
        S.void = true
        table.insert(S.events_log, { id = "ritual_complete", t = S.clock })
        log.info("ritual: complete at " .. S.clock_text())
        events.emit("void", { clock = S.clock })
    end
end

-- The VOID scene restores what the darkening took (void.luau calls it).
function Salt:restore()
    S.house_light = 1
    for _, lamp in S.lamps or {} do lamp:apply() end
    audio.set_lowpass("Master", 0)
    audio.set_volume("Master", self.volume or 1)
end

function Salt:on_event(name, p)
    if name == "interact" and p then
        if p.name == self.entity.name then
            if self.state ~= "carried" and not S.carrying then self:take() end
            return
        end
        if self.ring then self:cancel("interact") end
    elseif name == "drop_carried" and p and p.name == self.entity.name and self.state == "carried" then
        self:set_down()
    end
end

-- Crash recovery: where the canister is. The trail on the floor and any attempt in progress are
-- not saved (an autosave mid-ritual resumes with the salt in his hand, not with a ring).
function Salt:save_state()
    local p = self.entity.position
    return { state = self.state, x = p.x, y = p.y, z = p.z, read = self.read_once }
end

function Salt:load_state(d)
    if not d then return end
    self.read_once = d.read
    if d.state == "carried" then
        self.state = "carried"
        self:show(false)
        self.entity:remove_tag("interactable")
    elseif d.state == "down" then
        self.state = "down"
        self.entity.position = vector.create(d.x, d.y, d.z)
    end
end

return Salt
