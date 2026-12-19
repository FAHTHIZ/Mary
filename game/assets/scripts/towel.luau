-- One of Mary's five embroidered dish towels (scripts/towels.luau has the rules and the logic).
-- Properties: rule (1-5), glass (name of the mirror it covers at 1:58, or "" if folded away),
-- forced_stage (a stage in which it slips off as soon as nobody is looking, 0 = never forced).
--
-- States: "hung" (over a glass: the glass is tagged "covered", eyes.luau stops treating it as a
-- door), "loose" (folded on a shelf or fallen on the floor), "carried" (in Paul's hand: at most
-- one), "covering" (he is hanging it: 3 s standing in front of the glass, looking into it).
--
-- Interact on it: take it (from a glass: reads its rule and uncovers the glass). Interact on a
-- coverable glass while carrying it: start hanging it. Interact on nothing: drop it.
local S = require("scripts/state")
local Towels = require("scripts/towels")
local Voice = require("scripts/voice")

local Towel = {}
Towel.rule = 1
Towel.glass = ""
Towel.forced_stage = 0

local FOLDED = vector.create(0.30, 0.03, 0.22)

local function size_of(m)
    local mc = m:get("Mirror")
    local sz = mc and mc.size
    if not sz then return 0.6, 0.6 end
    return (sz.x or sz[1] or 0.6), (sz.y or sz[2] or 0.6)
end

function Towel:start()
    S.keep(self)   -- crash recovery (state.luau)
    S.knows = S.knows or {}
    self.state = "loose"
    self.progress = 0
    self.unseen = 0
    self.forced_done = false
    self.home = self.entity.position
    if self.glass ~= "" then
        local m = scene.find(self.glass)
        if m and m.valid then self:hang(m) end
    end
end

function Towel:hang(m)
    self.on = m
    self.state = "hung"
    local w, h = size_of(m)
    local n = m.world_forward * -1   -- a Mirror faces its local +Z
    self.entity.position = m.world_position + n * 0.012 + vector.create(0, -0.04, 0)
    self.entity.rotation = m.rotation
    self.entity.scale = vector.create(w + 0.10, h + 0.16, 0.012)
    m:add_tag("covered")
    self.entity:set_visible(true)
end

function Towel:unhang()
    local m = self.on
    if m and m.valid then m:remove_tag("covered") end
    self.on = nil
end

function Towel:fold_at(p)
    self.state = "loose"
    self.entity.position = p
    self.entity.rotation = vector.create(0, 0, 0)
    self.entity.scale = FOLDED
end

function Towel:eyes()
    local paul = S.paul
    if not paul or not paul.valid then return nil end
    local e = paul:find_child("Paul's Eyes")
    if not e then return nil end
    return e.world_position, e.world_forward
end

-- In the hand: low and to the right of his view.
function Towel:follow_hand(t)
    local eye, fwd = self:eyes()
    if not eye then return end
    local right = vector.normalize(vector.cross(fwd, vector.create(0, 1, 0)))
    local hand = eye + fwd * 0.45 + right * 0.18 + vector.create(0, -0.40, 0)
    if self.state == "covering" and self.target_glass and self.target_glass.valid then
        -- Lifted toward the glass as he hangs it.
        local k = math.clamp(t or 0, 0, 1)
        hand = hand + (self.target_glass.world_position - hand) * (0.6 * k)
    end
    self.entity.position = hand
    self.entity.rotation = vector.create(0, 0, 0)
    self.entity.scale = FOLDED
end

function Towel:take()
    local was = self.state
    if was == "hung" then
        self:unhang()
        local text = Towels.reading(self.rule)
        if text then Voice.show(text, 4.5) end
        if not S.knows[self.rule] then
            S.knows[self.rule] = S.clock
            table.insert(S.events_log, { id = "knows_rule_" .. self.rule, t = S.clock, source = "towel" })
        end
        events.emit("glass_uncovered", { glass = self.glass, rule = self.rule })
    elseif was == "loose" and not S.knows[self.rule] then
        -- Folded, the stitching is inside: unfolding it to look is reading it.
        local text = Towels.reading(self.rule)
        if text then Voice.show(text, 4.5) end
        S.knows[self.rule] = S.clock
        table.insert(S.events_log, { id = "knows_rule_" .. self.rule, t = S.clock, source = "towel" })
    end
    self.state = "carried"
    S.carrying = self.entity.name
    audio.play("audio/sfx/cloth_take.wav", { volume = 0.35, bus = "Sfx", position = self.entity.world_position })
end

-- The coverable glass nearest the thing he interacted with (the mirror or its frame).
local function glass_near(name)
    local e = scene.find(name)
    if not e or not e.valid then return nil end
    if e:has_tag("coverable") then return e end
    local best, bd = nil, 0.6
    for _, m in scene.tagged("coverable") do
        local d = vector.magnitude(m.world_position - e.world_position)
        if d < bd then best, bd = m, d end
    end
    return best
end

function Towel:on_event(name, p)
    if (name == "act_done" or name == "act_abort") and p and p.kind == "towel" and p.name == self.entity.name then
        if name == "act_done" and self.pending_fall then self:fall() else self.pending_fall = nil end
        return
    end
    if name == "interact" and p then
        if p.name == self.entity.name then
            if self.state ~= "carried" and self.state ~= "covering" and self.state ~= "placed" and not S.carrying then self:take() end
            return
        end
        if self.state == "carried" then
            local m = glass_near(p.name)
            if m and not m:has_tag("covered") then
                self.state = "covering"
                self.target_glass = m
                self.progress = 0
            end
        end
    elseif name == "offices_placed" and p and p.name == self.entity.name and self.state == "carried" then
        -- Last offices (last_offices.luau): rolled, under her chin. It stays there.
        local f = S.mary_face
        if f and f.valid then
            self.state = "placed"
            self.entity.position = f.world_position + vector.create(0, -0.07, 0.11)
            self.entity.rotation = vector.create(0, 0, 0)
            self.entity.scale = vector.create(0.20, 0.045, 0.055)
        end
        S.carrying = nil
        audio.play("audio/sfx/cloth_take.wav", { volume = 0.25, bus = "Sfx", position = self.entity.world_position })
    elseif name == "drop_carried" and self.state == "carried" then
        local eye, fwd = self:eyes()
        if not eye then return end
        local flat = vector.normalize(vector.create(fwd.x, 0, fwd.z))
        local from = eye + flat * 0.35
        local hit = physics.raycast(from, vector.create(0, -1, 0), 3.0, nil, S.paul)
        local y = if hit then hit.point.y else eye.y - 1.68
        self:fold_at(vector.create(from.x, y + 0.015, from.z))
        S.carrying = nil
        audio.play("audio/sfx/cloth_drop.wav", { volume = 0.3, bus = "Sfx", position = self.entity.world_position })
        events.emit("sound", { kind = "towel_drop", position = self.entity.world_position, volume = 0.15, source = "paul" })
    end
end

function Towel:update(dt)
    if S.paused then return end  -- pausing truly stops the clock (hud.luau)
    if self.state == "carried" then
        self:follow_hand()
    elseif self.state == "covering" then
        local eye, fwd = self:eyes()
        local m = self.target_glass
        local ok = eye and m and m.valid and not m:has_tag("covered") and Towels.can_cover(eye, fwd, m.world_position)
        local done
        self.progress, done = Towels.cover_step(self.progress, dt, ok)
        if not ok then
            self.state = "carried"   -- looked away or stepped back: still in his hand
            self:follow_hand()
            return
        end
        self:follow_hand(self.progress / Towels.COVER_SECONDS)
        if done then
            self:hang(m)
            self.glass = m.name
            S.carrying = nil
            self.unseen = 0
            audio.play("audio/sfx/cloth_take.wav", { volume = 0.3, bus = "Sfx", position = m.world_position })
            events.emit("glass_covered", { glass = m.name, rule = self.rule })
        end
    elseif self.state == "hung" then
        self:slip(dt)
    end
end

-- The house remembers what moved: off its glass while nobody watches.
function Towel:slip(dt)
    local m = self.on
    if not m or not m.valid then return end
    local door = S.doors and S.doors[m.id]
    -- A covered glass cannot be "seen" as a door, so track looking at the towel itself.
    local eye, fwd = self:eyes()
    if not eye then return end
    local to = self.entity.world_position - eye
    local d = vector.magnitude(to)
    if d > 0.01 and d < 6 and vector.dot(to / d, fwd) > 0.75 then self.unseen = 0 else self.unseen += dt end
    local forced = self.forced_stage > 0 and S.stage >= self.forced_stage and not self.forced_done
    if self.pending_fall or S.act_busy then return end
    local chance = Towels.slip_chance(dt, S.stage, S.director_state, self.unseen, d, forced)
    if chance <= 0 or math.random() >= chance then return end
    -- It does not slip: it is taken off (acts.luau, research/08 C11). The fall happens when the
    -- Sweetheart has been at the glass and drawn the cloth off.
    self.pending_fall = { forced = forced }
    events.emit("act_request", { kind = "towel", name = self.entity.name, at = self.entity.world_position })
end

function Towel:fall()
    local m = self.on
    local pending = self.pending_fall
    self.pending_fall = nil
    if not m or not m.valid or self.state ~= "hung" then return end
    local door = S.doors and S.doors[m.id]
    if pending and pending.forced then self.forced_done = true end
    table.insert(S.events_log, { id = "consequence", t = S.clock, kind = "towel", name = self.entity.name })
    local n = m.world_forward * -1
    local hit = physics.raycast(m.world_position + n * 0.25, vector.create(0, -1, 0), 3.0, nil, S.paul)
    local floor_y = if hit then hit.point.y else m.world_position.y - 1.5
    self:unhang()
    self:fold_at(Towels.fall_point(m.world_position, n, floor_y))
    if door then door.seen_at = nil end
    audio.play("audio/sfx/cloth_drop.wav", { volume = 0.18, bus = "Sfx", position = self.entity.world_position })
    table.insert(S.events_log, { id = "towel_fell", t = S.clock, glass = m.name })
    events.emit("anomaly", { kind = "towel_fell", glass = m.name })
end

function Towel:save_state()
    return { state = if self.state == "covering" then "carried" elseif self.state == "placed" then "loose" else self.state, glass = self.glass,
             pos = { self.entity.position.x, self.entity.position.y, self.entity.position.z },
             forced_done = self.forced_done }
end

function Towel:load_state(d)
    if not d then return end
    self:unhang()
    self.forced_done = d.forced_done or false
    self.glass = d.glass or self.glass
    if d.state == "hung" then
        local m = scene.find(self.glass)
        if m and m.valid then self:hang(m) return end
    end
    if d.state == "carried" then
        self.state = "carried"
        S.carrying = self.entity.name
        return
    end
    local p = d.pos
    self:fold_at(if p then vector.create(p[1], p[2], p[3]) else self.home)
end

return Towel
