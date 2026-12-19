-- Paul's flashlight: a 1990s two-D-cell incandescent torch, not a modern LED. About 3 lux at
-- 1 m in a narrow warm spot. The batteries are old: output sags over the night and it
-- browns out for a moment when he is shaking. It moves with his hand, so Nerve tremor
-- (9 Hz physiological tremor, scaled by stress) shows up in the beam.
-- F (gamepad Y) toggles it. The entity is the torch in his right hand (D-82): the lens, beam down
-- -z; the spot is its child "Torch Beam", and the hand holds "Torch Grip" (paul_rig.luau).
local Controls = require("scripts/controls")
local S = require("scripts/state")
local Nerve = require("scripts/nerve")
local Rig = require("scripts/paul_rig")

local Torch = {}
Torch.peak_intensity = 0.9     -- engine units for ~3 lux at 1 m (uncalibrated, see lamp.luau)
Torch.battery = 0.62           -- 0-1 charge at 1:58
Torch.drain_per_hour = 0.35

function Torch:start()
    S.keep(self)   -- crash recovery (state.luau)
    self.on = false
    self.dip = 0
    self.base = self.entity.position
    self.beam = self.entity:find_child("Torch Beam") or self.entity
    self.hand_pitch = nil
    S.torch = self
end

function Torch:update(dt)
    if S.paused then return end  -- pausing truly stops the clock (hud.luau)
    -- A directed scene can hold the torch dead (cellar_1943.luau: the batteries "die" on the stair).
    local held_dead = (S.torch_dead_until or 0) > time.now()
    if Controls.pressed("flashlight") and not S.cinematic then
        self.on = not self.on
        audio.play("audio/sfx/torch_click.wav", { volume = 0.45, bus = "Sfx" })
    end
    if self.on then self.battery = math.max(0, self.battery - dt * self.drain_per_hour / 3600) end
    -- Bulb output falls faster than voltage: roughly the cube of remaining charge.
    local out = if self.on then self.peak_intensity * (0.25 + 0.75 * self.battery ^ 3) else 0
    if self.on and self.dip <= 0 and math.random() < dt * 0.02 * (1 + 4 * Nerve.stress()) then
        self.dip = 0.12 + math.random() * 0.3
    end
    if held_dead then out = 0 end
    out *= S.house_light or 1   -- the VOID ritual's darkening (salt.luau); 1 otherwise
    if self.dip > 0 then
        self.dip -= dt
        out *= 0.35
    end
    self.beam:set("Light", { intensity = out })
    S.torch_lux = if out > 0 then 3 * out / self.peak_intensity else 0
    -- Hand tremor.
    local t = time.now()
    local tr = Nerve.tremor_deg()
    self.hand_pitch = Rig.hand_pitch(self.hand_pitch, S.view_pitch or 0, dt)
    if S.eye_y then self.entity.position = Rig.torch_pose(self.hand_pitch, S.eye_y) end
    self.entity.rotation = vector.create(self.hand_pitch + math.sin(t * 56.5) * tr, math.sin(t * 61.3 + 1) * tr, 0)
end

function Torch:save_state() return { on = self.on, battery = self.battery } end
function Torch:load_state(d) self.on = d.on or false; self.battery = d.battery or self.battery end

return Torch
