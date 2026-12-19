-- The Strange Face on Paul's mirror rig (GAME_DESIGN 6.2, rules in strange_face.luau).
-- On "Paul Rig", the copy of him drawn only in mirrors: his head mesh takes the morph weights
-- (strangeWalter, strangeMother, strangeNoEyes from tools/make_paul.py, plus the ARKit eye and mouth
-- shapes), his eyes go out at the end, and the Head joint's look_at constraint turns the reflection's
-- head to look behind itself. Paul's own body, the headless one his eyes see, never turns.
local S = require("scripts/state")
local SF = require("scripts/strange_face")

local Face = {}

local function find_named(e, name)
    if not e or not e.valid then return nil end
    if e.name == name then return e end
    for _, c in e:children() do
        local f = find_named(c, name)
        if f then return f end
    end
    return nil
end

function Face:start()
    S.keep(self)
    self.st = SF.new()
    self.head = find_named(self.entity, "Paul_Body[0]")
    self.eyes = find_named(self.entity, "Paul_Clothes[1]")
    self.joint = find_named(self.entity, "Head")
    self.sent = {}
    self.turning = false
    self.eyes_out = false
    self.grey = -1
    self.clock = 0
    S.strange_face = self.st
end

function Face:push(w)
    if not (self.head and self.head.valid) then return end
    for n, v in w do
        local old = self.sent[n]
        if old == nil or math.abs(old - v) > 0.004 then
            self.head:set_morph_weight(n, v)
            self.sent[n] = v
        end
    end
end

function Face:update(dt)
    if S.paused then return end
    self.clock += dt
    local ev = SF.step(self.st, dt, {
        looking = S.looking_at_mirror == true,
        lux = S.lux or 99,
        torch = (S.torch_lux or 0) > 0,
        stage = S.stage,
        gaze = S.gaze,
    })
    if ev.bonus then
        S.add("gaze", ev.bonus)
        S.fire("strange_face")
    end
    local l = SF.look(self.st.t, S.regard_lead)
    self:push(SF.weights(l, self.clock))
    -- 5 % grey: a cold tint, not darker than the room makes it.
    if math.abs(l.grey - self.grey) > 0.002 and self.head and self.head.valid then
        self.grey = l.grey
        local g = l.grey
        self.head:set_color(vector.create(1 - 1.6 * g, 1 - 1.1 * g, 1 - 0.8 * g))
    end
    -- No eyes: the lids are shut and sunk flat (strangeNoEyes); the eyeballs go with them.
    local out = l.no_eyes > 0.5
    if out ~= self.eyes_out and self.eyes and self.eyes.valid then
        self.eyes_out = out
        self.eyes:set_visible(not out)
    end
    -- The turn.
    local j = self.joint
    if j and j.valid then
        local body = if S.paul and S.paul.valid then S.paul else self.entity
        local tgt = SF.turn_target(j.world_position, body.world_forward, l.turn)
        if tgt then
            j:set_ik_target(tgt, math.min(1, l.turn * 1.5))
            self.turning = true
            S.strange_turn = j:ik_state()
        elseif self.turning then
            j:set_ik_target(nil)
            self.turning = false
            S.strange_turn = nil
        end
    end
end

function Face:save_state() return { t = self.st.t, full = self.st.full } end
function Face:load_state(d)
    self.st.t = d.t or 0
    self.st.full = d.full or false
end

return Face
