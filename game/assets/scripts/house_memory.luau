-- The house remembers what moved (design/GAME_DESIGN.md section 19, story/STORY_BIBLE.md
-- "The house remembers what moved"). Records the baseline at the start of the night and lets the Sweetheart
-- change one fact at a time where Paul cannot see: two hallway photos trade places, a door
-- he left shut stands open (or one he left open is shut), or the bathroom tap is running.
-- Rules are in anomalies.luau. Restoring: interact on any photo puts the row back; a door is
-- restored by setting it back; the tap by turning it off at the sink (fixtures.luau).
--
-- Nothing changes by itself (acts.luau, research/08 C11): a change is asked of the Sweetheart
-- ("act_request"), and made only when its body has been there and done it ("act_done").
local S = require("scripts/state")
local A = require("scripts/anomalies")
local Voice = require("scripts/voice")

local Memory = {}

-- What Paul knows about each photo (left to right as Mary hung them).
local CAPTIONS = {
    ["Hall Photo Wedding"] = "Mary and Walter on their wedding day, 1953. She is not smiling at the camera; she is looking past it.",
    ["Hall Photo Crane"] = "Walter in the cab of the slab-yard crane, thumbs up, 1979.",
    ["Hall Photo Communion"] = "Paul at his First Communion, 1968, in a borrowed jacket.",
    ["Hall Photo Tess"] = "Tess, Christmas 1997, holding up the drawing she made for her grandmother.",
    ["Hall Photo Mother"] = "Zuzana Kostelnik in this front room, 1943. Behind her, a mirror with a towel over it.",
}
-- Doors it may move. Not the outside doors (a cold draught is its own event) or the cellar.
local DOORS = { "Front Room Door", "Kitchen Door W", "Kitchen Door Hall", "Mary's Door", "Paul's Door",
    "Bathroom Door", "Back Bedroom Door" }

local function door_open(e)
    local js = e:joint_state()
    return js ~= nil and js.active and math.abs(js.angle or 0) > 20   -- degrees
end

function Memory:start()
    S.keep(self)   -- crash recovery (state.luau)
    self.since = 0
    self.t = 0
    self.open = {}            -- open anomalies: { kind, name, noticed_at, ignored }
    self.photos = {}
    for _, e in scene.tagged("hall_photo") do table.insert(self.photos, e) end
    table.sort(self.photos, function(a, b) return a.position.x < b.position.x end)
    self.slots = {}
    self.baseline = { photos = {}, doors = {} }
    for i, e in self.photos do
        self.slots[i] = e.position.x
        self.baseline.photos[i] = e.name
    end
    self.order = table.clone(self.baseline.photos)
    self.doors = {}
    for _, n in DOORS do
        local e = scene.find(n)
        if e then self.doors[n] = e end
    end
    self.recorded = false
    self.beats = self.beats or {}   -- posture beats sent, by Stage (anomalies.luau, X02)
    self.beat_failed = {}           -- by Stage: "kind:name" of beat changes that were refused
    self.tap = scene.find("Bathroom Tap Water")
    self.sink = scene.find("Sink")
    -- The Zenith: the model and its dark screen turn together about the cabinet's centre.
    self.tv = {}
    local cab = scene.find("Zenith TV")
    self.tv_pivot = cab and cab.position or nil
    for _, n in { "Zenith TV Model", "Zenith Screen" } do
        local e = scene.find(n)
        if e then table.insert(self.tv, { e = e, pos = e.position, rot = e.rotation }) end
    end
end

Memory.TV_TURN = 18   -- degrees: enough that its glass now holds the hall door, not her chair

-- Turn the Zenith by `deg` from where it stood at 1:58 (0: put back). Positions turn about the
-- cabinet's centre with the same yaw (VICTUS: +yaw takes +z toward +x).
function Memory:turn_tv(deg)
    if not self.tv_pivot then return end
    local r = math.rad(deg)
    local c, sn = math.cos(r), math.sin(r)
    for _, t in self.tv do
        local d = t.pos - self.tv_pivot
        t.e.position = self.tv_pivot + vector.create(c * d.x + sn * d.z, d.y, -sn * d.x + c * d.z)
        t.e.rotation = vector.create(t.rot.x, t.rot.y + deg, t.rot.z)
    end
end

function Memory:record_doors()
    -- Doors settle into their authored angles over the first seconds; record after that.
    for n, e in self.doors do self.baseline.doors[n] = door_open(e) end
    self.recorded = true
end

function Memory:place_photos()
    for i, name in self.order do
        for _, e in self.photos do
            if e.name == name then
                local p = e.position
                e.position = vector.create(self.slots[i], p.y, p.z)
                local print_ = scene.find(name .. " Print")   -- the print inside the frame moves with it
                if print_ then
                    local q = print_.position
                    print_.position = vector.create(self.slots[i], q.y, q.z)
                end
            end
        end
    end
end

function Memory:eyes()
    local paul = S.paul
    if not paul or not paul.valid then return nil end
    local e = paul:find_child("Paul's Eyes")
    if not e then return nil end
    return e.world_position, e.world_forward
end

-- target: the entity itself (a ray that hits it is not blocked).
function Memory:unseen(target)
    local eye, fwd = self:eyes()
    if not eye then return false end
    local p = target.world_position
    local to = p - eye
    local d = vector.magnitude(to)
    local blocked = false
    if d > 0.05 then
        local hit = physics.raycast(eye, to / d, d, nil, S.paul)
        blocked = hit ~= nil and hit.entity ~= target and hit.distance < d - 0.05
    end
    return A.unseen(eye, fwd, p, blocked), d, blocked
end

function Memory:in_view(target)
    local unseen, d = self:unseen(target)
    return (not unseen) and d <= A.NOTICE_RANGE
end

function Memory:is_open(kind, name)
    for _, a in self.open do if a.kind == kind and (name == nil or a.name == name) then return true end end
    return false
end

-- Where the work is done, for each kind of change (the act's target).
function Memory:act_at(o)
    if o.kind == "photos" then
        local a, b
        for _, e in self.photos do
            if e.name == self.order[o.i] then a = e end
            if e.name == self.order[o.i + 1] then b = e end
        end
        if a and b then return (a.world_position + b.world_position) * 0.5 end
    elseif o.kind == "door" then
        local e = self.doors[o.name]
        return e and e.valid and e.world_position or nil
    elseif o.kind == "tap" then
        return self.sink and self.sink.world_position or nil
    elseif o.kind == "tv" then
        return self.tv[2] and self.tv[2].e.world_position or nil
    end
    return nil
end

-- Try one change: choose it and send the Sweetheart to make it. Returns true if it was sent.
-- beat: the posture beat (X02): the change nearest Paul, so it lands while his eyes are on her.
function Memory:change(beat)
    if S.act_busy or self.pending then return false end
    local options = {}
    -- Photos: two neighbours, both out of sight, trade places.
    if #self.photos >= 2 and not self:is_open("photos") then
        for i = 1, #self.order - 1 do
            local a, b = self.photos[1], nil
            for _, e in self.photos do
                if e.name == self.order[i] then a = e end
                if e.name == self.order[i + 1] then b = e end
            end
            if b and self:unseen(a) and self:unseen(b) then
                table.insert(options, { kind = "photos", i = i })
            end
        end
    end
    for n, e in self.doors do
        if not self:is_open("door", n) and door_open(e) == self.baseline.doors[n] and self:unseen(e) then
            table.insert(options, { kind = "door", name = n })
        end
    end
    -- The tap: only when he is out of the bathroom and cannot see the basin.
    if self.tap and self.sink and not S.tap_running and not self:is_open("tap")
        and S.room ~= "bathroom" and self:unseen(self.sink) then
        table.insert(options, { kind = "tap", name = "Bathroom Tap" })
    end
    if #self.tv == 2 and not S.tv_turn and not self:is_open("tv") and S.room ~= "front_room"
        and self:unseen(self.tv[2].e) then
        table.insert(options, { kind = "tv", name = "Zenith TV" })
    end
    if #options == 0 then return false end
    local o, at
    if beat and S.paul and S.paul.valid then
        local placed = {}
        local failed = self.beat_failed[S.stage] or {}
        for _, c in options do
            local p = self:act_at(c)
            if p and not failed[c.kind .. ":" .. (c.name or "Hall Photos")] then
                table.insert(placed, { o = c, at = p })
            end
        end
        if #placed == 0 then return false end
        local first = A.nearest_first(placed, S.paul.position)[1]
        o, at = first.o, first.at
        o.beat = S.stage
    else
        o = options[math.random(1, #options)]
        at = self:act_at(o)
    end
    if not at then return false end
    o.name = o.name or "Hall Photos"
    self.pending = o
    events.emit("act_request", { kind = o.kind, name = o.name, at = at })
    return true
end

-- The act is done: the change is made now, by its hands.
function Memory:apply(o)
    table.insert(S.events_log, { id = "consequence", t = S.clock, kind = o.kind, name = o.name })
    if o.beat then   -- X02: the beat landed (its act was done, so the change is real)
        table.insert(S.events_log, { id = "posture_beat", t = S.clock, kind = o.kind, name = o.name, stage = o.beat })
    end
    if o.kind == "photos" then
        self.order = A.swapped(self.order, o.i, o.i + 1)
        self:place_photos()
        table.insert(self.open, { kind = "photos", name = "Hall Photos" })
        events.emit("anomaly", { kind = "photo_order", name = self.order[o.i] })
    elseif o.kind == "tv" then
        S.tv_turn = if math.random() < 0.5 then Memory.TV_TURN else -Memory.TV_TURN
        self:turn_tv(S.tv_turn)
        table.insert(self.open, { kind = "tv", name = o.name })
        events.emit("anomaly", { kind = "tv", name = o.name })
    elseif o.kind == "tap" then
        S.tap_running = true
        self.tap:play_audio()
        table.insert(self.open, { kind = "tap", name = o.name })
        events.emit("anomaly", { kind = "tap", name = o.name })
    else
        events.emit("door_push", { name = o.name })
        table.insert(self.open, { kind = "door", name = o.name })
        events.emit("anomaly", { kind = "door", name = o.name })
    end
end

function Memory:update(dt)
    if S.paused then return end
    self.t += dt
    if not self.recorded then
        if self.t > 3.0 then self:record_doors() end
        return
    end
    self.since += dt
    local busy = S.posture ~= nil and time.now() < S.posture.until_t
    if S.mary.alive ~= false and A.posture_beat(S.stage, busy, self.beats) and time.now() >= (self.beat_retry_at or 0)
        and self:change(true) then
        self.beats[S.stage] = true
        self.since = 0
    elseif A.may_change(S.stage, S.director_state, self.since, dt, math.random(), busy) and self:change() then
        self.since = 0
    end
    -- Restored facts close; noticed ones left alone push the Director.
    local keep = {}
    for _, a in self.open do
        local restored, where
        if a.kind == "photos" then
            restored = A.same(self.order, self.baseline.photos)
            where = self.photos[3] or self.photos[1]
        elseif a.kind == "tv" then
            restored = not S.tv_turn
            where = self.tv[2] and self.tv[2].e
        elseif a.kind == "tap" then
            restored = not S.tap_running
            where = self.sink
        else
            local e = self.doors[a.name]
            restored = (not e) or (not e.valid) or door_open(e) == self.baseline.doors[a.name]
            where = if e and e.valid then e else nil
        end
        -- A door takes a second or two to swing; do not close it as restored before it moves.
        if a.kind == "door" and not a.moved then
            a.moved = not restored
            a.age = (a.age or 0) + dt
            if not a.moved and a.age < 4 then restored = false end
        end
        if not restored then
            local step = A.tick(a, S.clock or 0, where ~= nil and self:in_view(where))
            if step == "noticed" or step == "ignored" then events.emit("unexplained", { kind = a.kind, name = a.name }) end
            table.insert(keep, a)
        end
    end
    self.open = keep
end

function Memory:on_event(name, p)
    local o = self.pending
    if o and p and p.kind == o.kind and p.name == o.name then
        if name == "act_done" then
            self.pending = nil
            self:apply(o)
            return
        elseif name == "act_abort" then
            -- Seen, or nowhere to stand: nothing moved. It may try again a little sooner.
            -- A posture beat that failed is still owed: it tries again a second later, in this
            -- task or the next one in the Stage. If that change itself could not be made (no floor
            -- out of sight to stand on, or he saw the spot), the beat moves on to the next nearest
            -- change instead of asking for the same one again. A body busy elsewhere (the Hag, the
            -- edge of vision) is not the change's fault.
            if o.beat then
                self.beats[o.beat] = nil
                self.beat_retry_at = time.now() + 1
                if p.reason ~= "busy" then
                    self.beat_failed[o.beat] = self.beat_failed[o.beat] or {}
                    self.beat_failed[o.beat][o.kind .. ":" .. o.name] = true
                end
            end
            self.pending = nil
            self.since = math.max(0, A.GAP - 20)
            return
        end
    end
    if name == "tv_restore" then self:turn_tv(0) return end   -- fixtures.luau: he set it back
    if name ~= "interact" or not p or not CAPTIONS[p.name] then return end
    if not A.same(self.order, self.baseline.photos) then
        self.order = table.clone(self.baseline.photos)
        self:place_photos()
        Voice.show("He puts them back the way she hung them.", 3)
        audio.play("audio/sfx/cloth_take.wav", { volume = 0.15, pitch = 0.7, bus = "Sfx", position = S.paul and S.paul.position })
    else
        Voice.show(CAPTIONS[p.name], 6)
    end
end

function Memory:save_state()
    local beats = {}
    for st, v in self.beats do if v then table.insert(beats, st) end end
    return { order = self.order, open = self.open, doors = self.baseline.doors, recorded = self.recorded, beats = beats }
end

function Memory:load_state(d)
    if type(d) ~= "table" then return end
    if d.order and #d.order == #self.photos then self.order = d.order self:place_photos() end
    self.open = d.open or {}
    self.beats = {}
    for _, st in d.beats or {} do self.beats[st] = true end
    if d.recorded then self.baseline.doors = d.doors or {} self.recorded = true end
    -- S.tap_running comes back with the night snapshot; the water has to be heard again.
    if S.tap_running and self.tap then self.tap:play_audio() end
    if S.tv_turn then self:turn_tv(S.tv_turn) end
end

return Memory
