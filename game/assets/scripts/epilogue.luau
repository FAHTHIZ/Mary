-- Plays an ending's script (scripts/endings.luau) when night.luau resolves the verdict at 3:10.
-- Nothing names the ending on screen. What the player gets is a held moment in the room, a fade,
-- at most one card with a time and place, a note in Lorraine's hand, and the credits.
local S = require("scripts/state")
local Endings = require("scripts/endings")
local Voice = require("scripts/voice")
local Ui = require("scripts/ui_fx")
local LO = require("scripts/last_offices")
local Controls = require("scripts/controls")

local Epi = {}

function Epi:start()
    self.steps = nil
    self.i = 0
    self.wait = 0
    Ui.init()
end

function Epi:where(at)
    if at == "mary" and S.mary_entity and S.mary_entity.valid then
        return (S.mary_face and S.mary_face.valid and S.mary_face.world_position) or S.mary_entity.world_position
    elseif at == "paul" and S.paul and S.paul.valid then
        return S.paul.position + vector.create(0, 1.6, 0)
    elseif at == "developer" then
        local d = scene.find("Developer")
        if d and d.valid then return d.world_position + vector.create(0, 1.2, 0) end
    elseif at == "monitor" then
        local m = scene.find("Baby Monitor")
        if m and m.valid then return m.world_position end
    end
    return nil
end

function Epi:run(step)
    local k = step.kind
    if k == "lock" then
        S.cinematic = if step.look then "look" else "none"
    elseif k == "wait" then
        self.wait = step.t
    elseif k == "line" then
        self.wait = Voice.say(step.id, { position = self:where(step.at), volume = step.volume or 1 })
    elseif k == "sound" then
        audio.play(step.clip, { volume = step.volume or 1, bus = "Music", position = self:where(step.at) })
    elseif k == "fade" then
        Ui.fade(step.to, step.t)
        self.wait = step.t
    elseif k == "card" then
        Ui.card(step.text, step.sub, step.t)
        self.wait = step.t + 1.5
    elseif k == "note" then
        Ui.card("", nil, 0)
        Voice.show(step.text, step.t)
        self.wait = step.t + 0.5
    elseif k == "void" then
        -- The void room (build_house.py void_room()): restore what the darkening took and put
        -- him on his mark facing the desk. Nothing else in the house is touched.
        if S.salt_script then S.salt_script:restore() end
        local mark = scene.find("Void Paul Mark")
        if mark and mark.valid and S.paul_script then
            S.paul_script:teleport(mark.world_position, mark.rotation.y)
        end
        S.room = "void"
        audio.set_volume("Ambient", 0)   -- the storm and the house tone do not reach the void
    elseif k == "dev" then
        -- One pose of the developer at a time: "Developer <pose> <part>" children (void_room()).
        local d = scene.find("Developer")
        if d and d.valid then
            local want = "Developer " .. step.pose .. " "
            for _, c in d:children() do c:set_visible(string.sub(c.name, 1, #want) == want) end
        end
    elseif k == "mary_dies" then
        if S.mary.alive then events.emit("mary_died", { how = "end", clock = S.clock }) end
        -- Her eyes rest half open from here on, until he closes them (last_offices.luau).
        if LO.applies(self.ending) and not S.offices then S.offices = LO.new(self.ending) end
    elseif k == "offices" then
        -- Last offices (last_offices.luau): the body back, at her bedside, for as long as he wants.
        S.cinematic = nil
        S.offices = S.offices or LO.new(self.ending)
        self.offices_on = true
        self.offices_hit = false
        Voice.show(LO.OPEN, 5)
        self.wait = 1e9
    elseif k == "free" then
        S.cinematic = nil
        self.wait = step.t
        self.free_room = step.until_room
        self.free_after = step.after or 0
    elseif k == "credits" then
        Ui.fade(1, 0.5)
        Ui.card("MARY", "An Evil Banana production.\n\nFor everyone who did the nights.", 1e9)
        -- Hospice and grief resources (GAME_DESIGN section 16), under the credits.
        local r = scene.find("Credits Resources")
        if r and r.valid then r:set_visible(true) end
        S.over = true
        self.wait = 1e9
    end
end

function Epi:update(dt)
    if S.paused then return end  -- pausing truly stops the clock (hud.luau)
    Ui.update(dt)
    if not self.steps then return end
    self.wait -= dt
    if self.offices_on and S.offices and not S.offices.done then self:offices(dt) end
    if self.free_room and S.room == self.free_room then
        self.wait = math.min(self.wait, self.free_after)
        self.free_room = nil
    end
    while self.wait <= 0 do
        self.free_room = nil
        self.i += 1
        local step = self.steps[self.i]
        if not step then self.steps = nil return end
        self:run(step)
    end
end

-- One frame of the last offices.
function Epi:offices(dt)
    local st = S.offices
    local in_room = S.room == "marys_room"
    local c = S.carrying
    local what = nil
    if c then
        local e = scene.find(c)
        if e and e.valid and e:has_tag("rice") then what = "rice"
        elseif e and e.valid and e:has_tag("towel") then what = "towel" end
    end
    local hit = self.offices_hit
    self.offices_hit = false
    -- The night's clock stopped at 3:10 (night.luau); the room's keeps going, and at 3:25 it is time.
    S.clock += dt * (require("scripts/night").time_scale or 1)
    local ev = LO.step(st, { dt = dt, clock = S.clock, at_face = in_room and S.looking_at_face,
        hold = Controls.action("hold"), interact = hit, carrying = what,
        sit = in_room and (Controls.pressed("crouch") or self.offices_sit == true), r = math.random() })
    if self.offices_sit then
        self.offices_sit = false
        -- In the chair: his eyes come down to a sitting height, facing her.
        if S.paul_script and S.paul_script.try_crouch then S.paul_script:try_crouch(true) end
    end
    for _, e in ev do
        local cap = LO.CAPTION[e]
        if cap then Voice.show(cap, 3.5) end
        if e == "closed" then S.fired["offices_closed"] = true end
        if e == "jaw" then
            S.mary.jaw_supported = true
            events.emit("offices_placed", { name = c, what = "towel" })
        elseif e == "rice" then
            events.emit("offices_placed", { name = c, what = "rice" })
        elseif e == "end" then
            table.insert(S.events_log, { id = "last_offices", t = S.clock, why = st.why, jaw = st.jaw,
                rice = st.rice, washed = st.washed, eyes = st.eyes, reopens = st.reopens })
            S.fired["last_offices"] = true
            self.wait = 0
            self.offices_on = false
        end
    end
end

function Epi:on_event(name, p)
    if name == "interact" and p and S.offices and not S.offices.done and self.offices_on then
        if p.name == "Mary" then self.offices_hit = true return end
        for _, t in p.tags or {} do
            if t == "bedside_chair" then self.offices_sit = true return end
        end
    end
    if name == "ending" and p and not self.steps then
        self.steps = Endings.script(p.ending)
        self.ending = p.ending
        -- ENOUGH: she has been dead for minutes already, eyes as they were left.
        if not S.mary.alive and LO.applies(p.ending) and not S.offices then S.offices = LO.new(self.ending) end
        self.i = 0
        self.wait = 0
        log.info("epilogue: " .. tostring(p.ending))
    end
end

return Epi
