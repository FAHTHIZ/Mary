-- The Sweetheart (design/GAME_DESIGN.md section 7). Not a chaser: a positional rule.
-- It stands behind whoever is looking. Anchor: 15 degrees toward Paul's left shoulder, on the
-- floor, at d = lerp(3.0, 1.2, t / 72 min) - 0.4 * tension - 0.3 * (1 - nerve / 100), never
-- closer than 0.9 m. It is only placed on real floor with nothing solid between it and Paul.
-- It never moves while it is seen (in a mirror he is looking at). When it moves it takes a
-- step, with the same footstep library Paul uses.
--
-- Backstage (section 3.4): when it is not frontstage it stands at the head of Mary's bed, against
-- the wall, where only her eyes can see it (mary_eyes.luau). S.sweetheart_where says which.
--
-- Rendering: the main camera never shows it directly. Its body (child entities tagged
-- sweetheart_body) is on the render layer "reflection_only" (VICTUS ADR-0282), so it appears
-- only in the planar reflection of the mirror or night window nearest the camera. The
-- SWEETHEART ending switches the layer to "all": the one time it is seen with your own eyes.
--
-- Edge of vision (GAME_DESIGN.md section 6.3): from Stage IV in the upstairs hall, and during
-- sleep paralysis (S.paralysis), it also stands in front of Paul, about 32 degrees to one side,
-- drawn in the main view with peripheral visibility (VICTUS ADR-0284): invisible within 10
-- degrees of the centre of view, solid beyond 25. It moves only when it is not visible: when
-- Paul turns to look at it, it is already somewhere else.
--
-- The Hag at her bedside (G-23): if he wakes paralysed in Mary's room, it does not stand at his
-- edge. It stands at the head of her bed, where it always is backstage, but now drawn in his
-- view (peripheral, so it is gone at the centre of his gaze). Her eyes go between it and him
-- (mary_eyes.luau): she is looking at it, and he can only see it by looking at her.
-- It always faces Paul when it is placed (the mesh faces local +Z).
--
-- The backstage is real (acts.luau, research/08 C11): when the house changes, it is because the
-- body went there and did it. S.sweetheart_where is "act" while it is away doing so.
local S = require("scripts/state")
local Regard = require("scripts/regard")
local Lost = require("scripts/lost")
local Silence = require("scripts/silence")
local Acts = require("scripts/acts")
local A = require("scripts/anomalies")
local Leak = require("scripts/shadow_leak")

local Sweet = {}
Sweet.min_distance = 0.9
Sweet.step_clip = "audio/sfx/step_wood_2.wav"
Sweet.peripheral_inner = 10   -- degrees from the centre of view: invisible
Sweet.peripheral_outer = 25   -- degrees: fully drawn
Sweet.edge_angle = 32         -- where it stands, off Paul's line of sight
Sweet.edge_distance = 2.2

function Sweet:start()
    S.keep(self)   -- crash recovery (state.luau)
    self.pos = nil
    self.whispered = {}
    self.parts = {}
    for _, name in { "Sweetheart Body" } do   -- tools/make_sweetheart.py
        local part = self.entity:find_descendant(name)
        if part then
            part:set_render_layer("reflection_only")
            part:set_visible(false)
            table.insert(self.parts, part)
        end
    end
    self:make_shadow()
    self.leak_st = {}
    self.leaking = false
    self.shown = false
    self.edge = false
    self.edge_side = 1
    self.close = 0          -- metres gained on Paul by steps taken while frontstage (section 22)
    self.act = nil          -- the act it is doing (acts.luau), if any
    S.sweetheart = self
    S.act_busy = false
end

-- ---------------------------------------------------------------- the backstage, for real (C11)

-- A floor spot `stand` metres from `at`, with nothing solid between the spot and the thing,
-- preferring the side away from Paul. nil if there is none.
function Sweet:act_spot(at, stand)
    local away = nil
    if S.paul and S.paul.valid then
        local d = at - S.paul.position
        d = vector.create(d.x, 0, d.z)
        if vector.magnitude(d) > 1e-3 then away = d / vector.magnitude(d) end
    end
    for _, dir in Acts.directions(away) do
        local chest = vector.create(at.x, at.y, at.z)
        local hit = physics.raycast(chest, dir, stand + 0.25, nil, S.paul)
        if not hit then
            local p = chest + dir * stand
            local floor = physics.raycast(p, vector.create(0, -1, 0), 2.6, nil, S.paul)
            if floor and at.y - floor.point.y < 2.4 then return floor.point end
        end
    end
    return nil
end

-- Can Paul see the spot (a 1.4 m-high point above it) right now?
function Sweet:spot_seen(spot)
    local eye, fwd = Sweet.view()
    if not eye then return false end
    local p = spot + vector.create(0, 1.4, 0)
    local to = p - eye
    local d = vector.magnitude(to)
    if d < 0.05 then return true end
    local hit = physics.raycast(eye, to / d, d, nil, S.paul)
    local blocked = hit ~= nil and hit.distance < d - 0.3
    return not A.unseen(eye, fwd, p, blocked)
end

function Sweet:act_log(id, a)
    table.insert(S.events_log, { id = id, t = S.clock, kind = a.kind, name = a.name,
        pos = if a.spot then { a.spot.x, a.spot.y, a.spot.z } else nil })
end

-- reason (an abort): "seen" (he looked at the spot) or "busy" (the body was taken back).
function Sweet:act_end(a, how, reason)
    self:act_log(if how == "done" then "act_done" else "act_abort", a)
    events.emit(if how == "done" then "act_done" else "act_abort", { id = a.id, kind = a.kind, name = a.name, reason = reason })
    self.act = nil
    S.act_busy = false
    self.pos = nil   -- it goes back to its places from here, by the usual rules
end

-- Returns true while the act owns the body this frame.
function Sweet:update_act(dt)
    local a = self.act
    if not a then return false end
    -- The Hag, the edge of vision and the endings take the body back: the act is left undone.
    if S.paralysis == true or self.edge or not S.mary.alive then self:act_end(a, "abort", "busy") return false end
    for _, what in Acts.step(a, dt, self:spot_seen(a.spot)) do
        if what == "step" then
            -- Steps are heard from the spot's side of the house: where it is going, not where it was.
            local at = if self.pos then self.pos + (a.spot - self.pos) * (a.stepped / a.steps) else a.spot
            local vol = 0.08 + 0.04 * S.stage
            audio.play(self.step_clip, { volume = vol, pitch = 0.9, bus = "Sfx", position = at })
            events.emit("sound", { kind = "sweetheart_step", position = at, volume = vol, source = "sweetheart" })
            self:show(false)   -- between places it is nowhere a reflection could find it
        elseif what == "arrive" then
            self.pos = a.spot
            self.entity.position = a.spot
            if a.at then
                local yaw = Sweet.facing_yaw(a.spot, a.at)
                if yaw then self.entity.rotation = vector.create(0, yaw, 0) end
            end
            S.sweetheart_pos = a.spot
            self:show(true)
            self:act_log("act", a)
        elseif what == "done" then
            self:act_end(a, "done")
        elseif what == "abort" then
            self:act_end(a, "abort", "seen")
        end
    end
    S.sweetheart_where = "act"
    return true
end

-- Body on or off (off while it has no place to stand, so it never lingers in a stale spot).
function Sweet:show(on)
    self:cast(on and self.leaking)
    if self.shown == on then return end
    self.shown = on
    for _, part in self.parts do
        if part.valid then part:set_visible(on) end
    end
end

-- The shadow twin (shadow_leak.luau): the body's mesh on the shadow_only layer, made at start so
-- the generated house needs no second figure. Without an engine that has the layer, no leak.
function Sweet:make_shadow()
    self.shadow = nil
    local body = self.parts[1]
    if not (body and body.valid) then return end
    local mr = body:get("MeshRenderer")
    if not mr then return end
    local sh = self.entity:find_descendant("Sweetheart Shadow") or scene.spawn("Sweetheart Shadow", self.entity)
    sh:set("MeshRenderer", mr)
    sh.position = body.position
    sh.rotation = body.rotation
    sh.scale = body.scale
    if not pcall(sh.set_render_layer, sh, "shadow_only") then
        scene.destroy(sh)
        return
    end
    sh:set_cast_shadows(true)
    sh:set_visible(false)
    self.shadow = sh
end

function Sweet:cast(on)
    on = on == true
    if self.casting == on then return end
    self.casting = on
    if self.shadow and self.shadow.valid then self.shadow:set_visible(on) end
end

-- A frontstage step: does this one leak, and from which lamp?
function Sweet:leak_now()
    if not self.shadow or not self.pos then return false end
    if not Leak.decide(self.leak_st, S.director_state, math.random()) then return false end
    local eye, _, flat = Sweet.view()
    if not eye then return false end
    local chest = self.pos + vector.create(0, Leak.CHEST, 0)
    local lights = {}
    for name, lamp in S.lamps or {} do
        local e = lamp.entity
        if e and e.valid then
            local l = e:get("Light")
            table.insert(lights, { name = name, pos = e.world_position, range = (l and l.range) or 9,
                lit = lamp:lit() and (lamp.level or 1) > 0.5 })
        end
    end
    local function clear(p)
        local to = chest - p
        local d = vector.magnitude(to)
        if d < 1e-3 then return true end
        local hit = physics.raycast(p, to / d, d, nil, S.paul)
        return hit == nil or hit.distance >= d - 0.3
    end
    local lamp = Leak.pick(lights, chest, eye, flat, clear)
    if not lamp then return false end
    table.insert(S.events_log, { id = "shadow_leak", t = S.clock, lamp = lamp.name })
    events.emit("shadow_leak", { lamp = lamp.name })
    return true
end

function Sweet.distance(t, tension, nerve)
    local f = math.clamp(t / (72 * 60), 0, 1)
    local d = 3.0 + (1.2 - 3.0) * f - 0.4 * (tension or 0) - 0.3 * (1 - (nerve or 100) / 100)
    return math.max(Sweet.min_distance, d)
end

function Sweet:anchor()
    local paul = S.paul
    if not paul or not paul.valid then return nil end
    local yaw = math.rad((paul.rotation.y or 0) + 180 + 15)
    -- A player who keeps looking into glass finds it standing closer (regard.luau).
    local glass = if S.regard_lead == "glass" then Regard.ANCHOR_GLASS else 0
    local d = math.max(self.min_distance, Sweet.distance(S.clock, S.tension or 0, S.nerve) - (self.close or 0) - glass)
    return self:place(vector.create(-math.sin(yaw), 0, -math.cos(yaw)), d)
end

-- Floor point `d` metres from Paul along the horizontal direction `dir`, short of walls.
function Sweet:place(dir, d)
    local paul = S.paul
    local base = paul.position
    -- Walls: stop short of anything solid between Paul and the anchor.
    -- (from waist height: the controller origin is at the feet, on the floor)
    local hit = physics.raycast(base + vector.create(0, 0.9, 0), dir, d, nil, paul)
    if hit then
        d = hit.distance - 0.3
        if d < self.min_distance then return nil end
    end
    local p = base + dir * d
    -- Floor: there must be floor under it within 1.5 m (no standing in the stairwell void).
    local floor = physics.raycast(p + vector.create(0, 0.5, 0), vector.create(0, -1, 0), 2.0, nil, paul)
    if not floor then return nil end
    return floor.point
end

function Sweet:seen()
    -- Seen = Paul is looking into a mirror (its reflection would contain the space behind him).
    -- Only through a door (section 17): a window in a dark room shows the night, not the room.
    local m = S.mirror_seen
    local door = m and S.doors[m.id]
    return S.looking_at_mirror and S.lux < 30 and (door == nil or door.open == true)
end

-- True while it should stand at the edge of Paul's vision instead of behind him.
function Sweet.edge_mode()
    if S.ending == "SWEETHEART" then return false end
    if S.paralysis == true then return true end   -- an S beat: ignores the Director
    if not (S.stage >= 4 and S.room == "hall") then return false end
    -- Frontstage only while the Director builds or peaks (section 23); once there, it stays
    -- until the Director fades.
    local st = S.director_state
    return st == nil or st == "BUILD" or st == "PEAK"
end

function Sweet:set_edge(on)
    if self.edge == on then return end
    self.edge = on
    self.leaking = false
    self:cast(false)
    self.pos = nil
    for _, part in self.parts do
        if part.valid then
            part:set_render_layer(if on then "all" else "reflection_only")
            if on then part:set_peripheral(self.peripheral_inner, self.peripheral_outer)
            else part:set_peripheral(0, 0) end
        end
    end
end

-- Paul's eyes: position and horizontal forward (nil before Paul exists).
function Sweet.view()
    local paul = S.paul
    if not paul or not paul.valid then return nil end
    local eyes = paul:find_child("Paul's Eyes")
    if not eyes then return nil end
    local f = eyes.world_forward
    local flat = vector.create(f.x, 0, f.z)
    local m = vector.magnitude(flat)
    if m < 1e-3 then return nil end
    return eyes.world_position, f, flat / m
end

-- Angle in degrees between Paul's line of sight and its chest.
function Sweet:view_angle()
    local eye, fwd = Sweet.view()
    if not eye or not self.pos then return 180 end
    local to = self.pos + vector.create(0, 1.0, 0) - eye
    local d = vector.magnitude(to)
    if d < 1e-3 then return 0 end
    return math.deg(math.acos(math.clamp(vector.dot(to / d, fwd), -1, 1)))
end

-- Yaw in degrees that turns the mesh's +Z toward `to` from `from` (rotation y: +Z -> (sin, 0, cos)).
function Sweet.facing_yaw(from, to)
    local d = to - from
    if d.x * d.x + d.z * d.z < 1e-6 then return nil end
    return math.deg(math.atan2(d.x, d.z))
end

function Sweet:face_paul()
    if not self.pos or not S.paul or not S.paul.valid then return end
    local yaw = Sweet.facing_yaw(self.pos, S.paul.world_position)
    if yaw then self.entity.rotation = vector.create(0, yaw, 0) end
end

-- True while the Hag finds him in her room: the figure stands behind her bed instead.
function Sweet.bedside()
    return S.paralysis == true and S.room == "marys_room" and S.mary.alive
end

function Sweet:update_bedside()
    local a = self:backstage()
    if not a then self.pos = nil self:show(false) return end
    if not self.pos or vector.magnitude(a - self.pos) > 0.05 then
        self.pos = a
        self.entity.position = a
        self:face_paul()
    end
    S.sweetheart_pos = a
    self:show(true)
end

function Sweet:update_edge(dt)
    if Sweet.bedside() then return self:update_bedside() end
    local eye, _, flat = Sweet.view()
    if not eye then self:show(false) return end
    local angle = self:view_angle()
    -- Visible (beyond the inner angle, still inside the picture): it holds still and is felt.
    if self.pos and angle > self.peripheral_inner and angle < 50 then
        if angle >= self.peripheral_outer then S.add("gaze", 2 * dt) end
        self:show(true)
        return
    end
    -- Looked at, or left behind: it is already elsewhere, on the other side of his vision.
    -- In the Hag it is always on his right (side -1): wherever he looks, it is top right.
    if S.paralysis == true then self.edge_side = -1
    elseif self.pos then self.edge_side = -self.edge_side end
    local a = math.rad(self.edge_angle * self.edge_side)
    local dir = vector.create(flat.x * math.cos(a) + flat.z * math.sin(a), 0, -flat.x * math.sin(a) + flat.z * math.cos(a))
    local p = self:place(dir, self.edge_distance)
    if not p then
        self.edge_side = -self.edge_side
        a = -a
        dir = vector.create(flat.x * math.cos(a) + flat.z * math.sin(a), 0, -flat.x * math.sin(a) + flat.z * math.cos(a))
        p = self:place(dir, self.edge_distance)
    end
    if not p then self.pos = nil self:show(false) return end
    self.pos = p
    self.entity.position = p
    self:face_paul()
    self:show(true)
    S.sweetheart_pos = p
end

function Sweet:update(dt)
    if S.paused then return end  -- pausing truly stops the clock (hud.luau)
    if not S.mary.alive and S.ending ~= "SWEETHEART" then return end
    if S.scene_1943 or S.cinematic == "camera" then
        -- 1943 and the opening: nothing behind him but himself.
        self:show(false)
        return
    end
    self:set_edge(Sweet.edge_mode())
    if self:update_act(dt) then return end
    if self.edge then
        S.sweetheart_where = "front"
        return self:update_edge(dt)
    end
    -- Two places (section 3.4): behind Paul (frontstage) or at the head of her bed (backstage).
    local front = self:goes_front()
    S.sweetheart_where = if front then "front" else "back"
    local a = if front then self:anchor() else self:backstage()
    if not a then
        self.pos = nil
        self:show(false)
        return
    end
    if self:seen() then
        if self.pos then S.add("gaze", 10 * dt / 5) end   -- +10 per 5 s it is held in view
        self:whisper()
        return
    end
    if not self.pos or vector.magnitude(a - self.pos) > 0.45 then
        if self.pos and S.stage >= 2 then
            audio.play(self.step_clip, { volume = 0.12 + 0.05 * S.stage, pitch = 0.9, bus = "Sfx", position = a })
            events.emit("sound", { kind = "sweetheart_step", position = a, volume = 0.12 + 0.05 * S.stage, source = "sweetheart" })
            if self:frontstage() then self.close += Lost.STEP_CLOSE end
        end
        self.pos = a
        self.entity.position = a
        self:face_paul()
        -- research/08 C10: now and then a lamp behind him gives it away.
        self.leaking = front and S.ending ~= "SWEETHEART" and self:leak_now()
    end
    self:show(true)
    -- Bulbs within 3 m dim 10 % (AUDIO_DESIGN.md section 8).
    S.sweetheart_pos = self.pos
    -- Light and her hand push it back; in the dark it keeps what it gained.
    -- (Held breath can leave it further back than it was: keep that.)
    if S.holding_hand or (S.room == "marys_room" and S.lux > 5) then self.close = math.min(self.close, 0) end
    if front and Sweet.distance(S.clock, S.tension or 0, S.nerve) - self.close <= Lost.TRIGGER_DISTANCE then
        self:take_time()
    end
end

-- Frontstage: the Director is building or peaking, it is dark enough to be there, and a door
-- is open somewhere (glass.luau).
function Sweet:frontstage()
    local st = S.director_state
    -- It comes in through reflections: with no glass door open in the house it stays back.
    return (st == nil or st == "BUILD" or st == "PEAK") and S.stage >= 2 and S.lux < 5
        and (S.doors_open or 0) > 0
end

-- Where it goes this frame: frontstage needs the Director, the dark and an open door; after the
-- fuse, sound (any gained ground) brings it to him instead, and held breath sends it back.
function Sweet:goes_front()
    if S.ending == "SWEETHEART" then return true end
    if Silence.active(S.power.upstairs) then return (self.close or 0) > 0 end
    return self:frontstage()
end

-- Backstage: the head of her bed, against the wall, where only her eyes can see it.
function Sweet:backstage()
    self.backstage_marker = self.backstage_marker or scene.find("Backstage")
    local m = self.backstage_marker
    if not m or not m.valid then return nil end
    return m.world_position
end

-- Section 22: the only hard cut in the game. Paul is standing in front of the glass he looked
-- into longest in the last five minutes, and 90-240 s have gone.
function Sweet:take_time()
    -- If it cannot take the time (no glass to leave him at, or already taken this stage), it
    -- keeps what it gained and waits just behind him: only light, her hand or held breath push
    -- it back.
    local function wait()
        self.close = Sweet.distance(S.clock, S.tension or 0, S.nerve) - Lost.TRIGGER_DISTANCE - 0.05
        return false
    end
    if not Lost.allowed(S.stage, S.lost_stages, S.paralysis, S.vigil) then return wait() end
    local id = Lost.pick(S.mirror_looks)
    local glass = id and S.mirror_entities[id]
    local paul = S.paul_script
    if not glass or not glass.valid or not paul then return wait() end
    local spot, yaw = Lost.stand(glass.world_position, glass.world_forward * -1)
    if not spot then return wait() end
    local floor = physics.raycast(spot + vector.create(0, 0.5, 0), vector.create(0, -1, 0), 3.0, nil, S.paul)
    if not floor then return wait() end
    self.close = 0
    local seconds = Lost.duration(math.random())
    local from = S.clock
    S.lost_stages[S.stage] = true
    S.clock += seconds
    S.lost_seconds += seconds
    paul:teleport(floor.point, yaw)
    self.pos = nil
    self:show(false)
    table.insert(S.events_log, { id = "lost_minutes", t = from, seconds = seconds })
    events.emit("lost_minutes", { seconds = seconds, from = from, to = S.clock, mirror = id })
    return true
end

function Sweet:whisper()
    local id
    if S.stage == 3 and (S.mirror_time or 0) > 90 then id = "sweetheart_1"
    elseif S.stage == 4 and S.holding_hand then id = "sweetheart_2"
    elseif S.stage == 4 and not self.whispered.kayla_daddy then
        -- Kayla (STORY_BIBLE.md section 5, Stage IV): the first time it is held in a mirror after
        -- the rattle starts, it speaks in his daughter's voice, close behind his left ear.
        self.whispered.kayla_daddy = true
        local Voice = require("scripts/voice")
        local p = S.paul_script
        local at = self.pos
        if p and p.eyes and p.eyes.valid then
            at = p.eyes.world_position - p.eyes.world_forward * 0.3 - p.eyes.world_right * 0.18
        end
        Voice.say("kayla_daddy", { position = at, volume = 0.55 })
        events.emit("scare", { nerve = 16, id = "kayla_daddy" })
        return
    end
    if id and not self.whispered[id] then
        self.whispered[id] = true
        local Voice = require("scripts/voice")
        Voice.say(id, { position = self.pos, volume = 0.5 })
        events.emit("scare", { nerve = 10, id = id })
    end
end

function Sweet:on_event(name, p)
    if name == "act_request" and p and p.at and Acts.KINDS[p.kind] then
        -- reason: "busy" (its body is owned elsewhere: another act, the edge of vision, the Hag,
        -- 1943) or "no_spot" (nowhere out of sight to stand beside the thing).
        if self.act or self.edge or S.paralysis == true or S.scene_1943 then
            events.emit("act_abort", { kind = p.kind, name = p.name, reason = "busy" })
            return
        end
        local spot = self:act_spot(p.at, Acts.KINDS[p.kind].stand)
        if not spot then events.emit("act_abort", { kind = p.kind, name = p.name, reason = "no_spot" }) return end
        self.act = Acts.new(p.kind, p.name, spot, self.pos)
        self.act.at = p.at
        S.act_busy = true
        self:act_log("act_begin", self.act)
        return
    end
    if name == "loud_voice" and not Silence.active(S.power.upstairs) then
        -- Section 13: the player's loud noise brings it one step closer (once per Stage, listen.luau).
        -- After the fuse the sound rule below already covers it.
        self.close += Lost.STEP_CLOSE
    end
    if name == "sound" and p and p.source == "paul" then
        -- Section 26: in the dark after the fuse it comes to sound.
        self.close = Silence.apply(self.close, Silence.gain(p.kind, Silence.active(S.power.upstairs)))
    end
    if name == "ending" and p and p.ending == "SWEETHEART" then
        -- The one time the main camera is allowed to see it.
        self:set_edge(false)
        self.leaking = false
        self:cast(false)
        for _, part in self.parts do
            if part.valid then
                part:set_render_layer("all")
                part:set_visible(true)
            end
        end
        self.shown = true
        local Voice = require("scripts/voice")
        Voice.say("sweetheart_3", { position = self.pos, volume = 0.6 })
    end
end

function Sweet:save_state() return { whispered = self.whispered } end
function Sweet:load_state(d) self.whispered = d.whispered or {} end

return Sweet
