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
    self.goal = self.open_deg
    self.driving = self.open_deg > 1
    self.dir = 1
end

function Door:angle()
    local js = self.entity:joint_state()
    if js and js.valid then return math.deg(js.angle or 0) end
    return 0
end

function Door:on_event(name, p)
    if name ~= "interact" or not p or p.name ~= self.entity.name then return end
    local a = math.abs(self:angle())
    self.goal = if a > 20 then 0 else self.open_angle
    self.driving = true
    audio.play("audio/sfx/door_latch.wav", { volume = 0.6, bus = "Sfx", position = self.entity.world_position })
end

function Door:fixed_update(dt)
    if not self.driving then return end
    local a = self:angle()
    local err = self.goal - math.abs(a)
    if math.abs(err) < 2 then
        self.entity:set_motor(false, 0)
        self.driving = false
        if self.goal == 0 then
            audio.play("audio/sfx/door_close.wav", { volume = 0.7, bus = "Sfx", position = self.entity.world_position })
        end
        return
    end
    local sign = if a < -1 then -1 else 1
    self.entity:set_motor(true, sign * (if err > 0 then 1 else -1) * self.swing_speed)
    -- Something heavy is in the way (Paul, a chair): the motor is weak enough that it stalls,
    -- and after a moment we give up instead of grinding (anti-trap).
    self.stall = if math.abs(a - (self.last or a)) < 0.05 then (self.stall or 0) + dt else 0
    self.last = a
    if self.stall > 0.6 then
        self.entity:set_motor(false, 0)
        self.driving = false
        self.stall = 0
    end
end

function Door:save_state() return { goal = self.goal } end
function Door:load_state(d) self.goal = d.goal or 0 end

return Door
