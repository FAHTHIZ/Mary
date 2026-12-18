-- A real door: a 20 kg dynamic body on a hinge joint (tools/build_house.py). It is pushed by the
-- hinge motor, so it swings with weight, stops against whatever is in the way (including Paul),
-- and never clips through him. Interact opens or closes it; it does not lock him in.
-- Property open_deg: how far it stands open when the night starts (0 = shut).
local S = require("scripts/state")

local Door = {}
Door.open_deg = 0
Door.swing_speed = 75      -- degrees per second, a deliberate push, not a slam
Door.open_angle = 88

function Door:start()
    S.keep(self)   -- crash recovery (state.luau)
    self.goal = self.open_deg
    self.driving = self.open_deg > 1
    self.dir = 1
end

function Door:angle()
    local js = self.entity:joint_state()
    if js and js.active then return js.angle or 0 end   -- joint_state().angle is in degrees
    return 0
end

-- interact: Paul opens or closes it. door_push (house_memory.luau): something did, out of his
-- sight; the latch is heard softer, from wherever he is.
function Door:on_event(name, p)
    if (name ~= "interact" and name ~= "door_push") or not p or p.name ~= self.entity.name then return end
    local a = math.abs(self:angle())
    self.goal = if a > 20 then 0 else self.open_angle
    self.driving = true
    local volume = if name == "door_push" then 0.25 else 0.6
    audio.play("audio/sfx/door_latch.wav", { volume = volume, bus = "Sfx", position = self.entity.world_position })
end

function Door:is_open() return math.abs(self:angle()) > 20 end

function Door:fixed_update(dt)
    if not self.driving then return end
    -- Physics runs on under the pause screen (only the game's clock stops): hold a swinging
    -- door where it is, and pick the swing up again on resume (the stall timer does not count).
    -- Not under the boot screen: the doors settle to their authored angles behind it.
    if S.paused and not S.booting then
        self.entity:set_motor(true, 0)
        self.last = nil
        return
    end
    local a = self:angle()
    local err = self.goal - math.abs(a)
    if math.abs(err) < 2 then
        -- Hinge friction: a zero-speed motor holds it where it stopped (it can still be pushed).
        self.entity:set_motor(true, 0)
        self.driving = false
        if self.goal == 0 then
            audio.play("audio/sfx/door_close.wav", { volume = 0.7, bus = "Sfx", position = self.entity.world_position })
        end
        return
    end
    local sign = if a < -1 then -1 else 1
    -- Ease in over the last 15 degrees so it arrives instead of overshooting.
    local speed = math.min(self.swing_speed, 8 + 4 * math.abs(err))
    self.entity:set_motor(true, sign * (if err > 0 then 1 else -1) * speed)
    -- Something heavy is in the way (Paul, a chair): the motor is weak enough that it stalls,
    -- and after a moment we give up instead of grinding (anti-trap).
    self.stall = if math.abs(a - (self.last or a)) < 0.05 then (self.stall or 0) + dt else 0
    self.last = a
    if self.stall > 0.6 then
        self.entity:set_motor(true, 0)
        self.driving = false
        self.stall = 0
    end
end

function Door:save_state() return { goal = self.goal } end
function Door:load_state(d)
    -- The scene starts every door at its authored angle: swing it to where it was left.
    self.goal = d.goal or 0
    self.driving = true
    self.stall = 0
end

return Door
