-- A light bulb on a household circuit. Properties: lumens (450 = 40 W incandescent, 800 = 60 W),
-- on. Engine intensity is derived from lumens with the same uncalibrated factor the house
-- builder uses (LUMEN_TO_INTENSITY in tools/build_house.py). When the fuse for its floor blows,
-- it goes out with a short filament glow, the way a tungsten bulb really dies.
-- Lamps register themselves so eyes.luau can estimate the lux at Paul's eyes (used by Nerve).
local S = require("scripts/state")

local Lamp = {}
Lamp.lumens = 800
Lamp.on = true
Lamp.switch = nil   -- property: the entity whose interact flips it (a wall plate, the shade)
Lamp.SHADE_GLOW = 1.2   -- emissive strength of a lit lampshade (build_house.py SHADE_GLOW)
Lamp.glow = 0       -- property: emissive strength of "<name> Glass" at full brightness (build_house.py fixture())
Lamp.LUMEN_TO_INTENSITY = 0.015

S.lamps = S.lamps or {}

local function circuit_for(y)
    if y < -0.5 then return "cellar" end
    if y > 2.6 then return "upstairs" end
    return "downstairs"
end

function Lamp:start()
    S.keep(self)   -- crash recovery (state.luau)
    self.circuit = circuit_for(self.entity.world_position.y)
    self.level = if self.on then 1 else 0
    self.flicker = 0
    S.lamps[self.entity.name] = self
    -- A shaded lamp (build_house.py bulb(shade=True)): the fabric glows with the bulb.
    local shade = scene.find(self.entity.name .. " Shade")
    self.shade = if shade and shade.valid then shade else nil
    -- A ceiling fixture's bulb or glass dish glows with the filament.
    local glass = scene.find(self.entity.name .. " Glass")
    self.glass = if glass and glass.valid and self.glow > 0 then glass else nil
    self:apply()
end

function Lamp:lit()
    return self.on and S.power[self.circuit] ~= false
end

function Lamp:apply()
    -- S.house_light: 1 always, except the VOID ritual's ten-second darkening (salt.luau).
    local l = self.level * (S.house_light or 1)
    self.entity:set("Light", { intensity = self.lumens * self.LUMEN_TO_INTENSITY * l })
    if self.shade then
        -- The fabric (0.85, 0.72, 0.52) lit from inside by a 2700 K bulb; strength as in the
        -- saved scene (build_house.py SHADE_GLOW), dimming with the filament.
        self.shade:set_emissive(vector.create(0.85, 0.283, 0.049), self.SHADE_GLOW * l * l)
    end
    if self.glass then
        -- A filament dims redder as it cools: colour follows the level, as in the fuse blow.
        self.glass:set_emissive(vector.create(1.0, 0.55 + 0.17 * l, 0.25 + 0.18 * l), self.glow * l * l)
    end
end

function Lamp:update(dt)
    if S.paused then return end   -- the clock is stopped (hud.luau, boot.luau)
    local target = if self:lit() then 1 else 0
    if self.flicker > 0 then
        self.flicker -= dt
        target *= if math.random() < 0.4 then 0.2 else 1
    end
    -- Tungsten has thermal lag: about 0.1 s up, 0.25 s down.
    local rate = if target > self.level then 10 else 4
    local nl = self.level + (target - self.level) * (1 - math.exp(-rate * dt))
    if math.abs(nl - self.level) > 0.002 then
        self.level = nl
        self:apply()
    end
end

function Lamp:on_event(name, p)
    if name == "fuse_blown" then
        -- The 2:47 fuse takes the upstairs circuit (the oxygen concentrator was on it).
        if self.circuit == "upstairs" then
            -- Photosensitivity mode (GAME_DESIGN section 16): the light simply goes.
            self.flicker = if S.photosensitive then 0 else 0.3
            S.power.upstairs = false
        end
    elseif name == "fuse_replaced" then
        if p and p.circuit == self.circuit then S.power[self.circuit] = true end
    elseif name == "interact" and p and (p.name == self.entity.name or (self.switch and p.name == self.switch)) then
        self.on = not self.on
        -- The two halves of a shaded lamp share one switch: only the first plays the click.
        if not (self.switch and string.find(self.entity.name, " Downlight", 1, true)) then
            audio.play("audio/sfx/switch.wav", { volume = 0.5, bus = "Sfx", position = self.entity.world_position })
        end
    end
end

function Lamp:save_state() return { on = self.on } end
function Lamp:load_state(d) self.on = d.on ~= false end

return Lamp
