-- The night's sound and weather, applied to the house (design/AUDIO_DESIGN.md sections 12-13).
-- Rules live in scripts/storm.luau (pure). This behaviour:
--   * drives the rain and wind loops placed by tools/build_house.py (roof, each facade, the gutter),
--   * plays gusts, glass ticks and thunder (delayed by distance / 343 m/s) from the right side,
--   * strobes the Lightning light and tells glass.luau the outside is bright (S.outside_lux),
--   * muffles the outdoors when Paul is inside (the Ambient bus low-pass), opens it on the porch,
--   * runs the house mix: the concentrator's hum and sigh stop when the fuse blows and come back
--     with the power; in Stage V and during her apnoeas the storm itself is pulled down, so the
--     silence the player hears is hers.
local Ui = require("scripts/ui_fx")
local S = require("scripts/state")
local Storm = require("scripts/storm")

local Atmo = {}

local THUNDER = {
    near = { "audio/amb/thunder_near_1.wav", "audio/amb/thunder_near_2.wav" },
    mid  = { "audio/amb/thunder_mid_1.wav", "audio/amb/thunder_mid_2.wav" },
    far  = { "audio/amb/thunder_far_1.wav", "audio/amb/thunder_far_2.wav", "audio/amb/thunder_far_3.wav" },
}
local GUSTS = { "audio/amb/wind_gust_1.wav", "audio/amb/wind_gust_2.wav", "audio/amb/wind_gust_3.wav" }
local RATTLES = { "audio/sfx/window_rattle_1.wav", "audio/sfx/window_rattle_2.wav" }
local TICKS = { "audio/sfx/ice_tick_1.wav", "audio/sfx/ice_tick_2.wav", "audio/sfx/ice_tick_3.wav", "audio/sfx/ice_tick_4.wav" }

-- Loop name -> base volume. Each is an AudioSource in the scene (tools/build_house.py).
local RAIN = {
    ["Rain Roof"] = 0.55, ["Rain Front"] = 0.45, ["Rain Back"] = 0.45,
    ["Rain West"] = 0.35, ["Rain East"] = 0.3, ["Rain Outside"] = 0.9,
}
local WIND = { ["Wind Bed"] = 0.4, ["Wind Eaves"] = 0.3 }
local DRIP = { ["Gutter Drip"] = 0.35 }

function Atmo:start()
    S.keep(self)   -- crash recovery (state.luau)
    self.storm = self.storm or Storm.new(1418 + math.floor(math.random() * 997))
    self.pending = {}          -- delayed thunder
    self.loops = {}
    for _, set in { RAIN, WIND, DRIP } do
        for name, base in set do
            local e = scene.find(name)
            if e and e.valid then self.loops[name] = { e = e, base = base, v = -1 } end
        end
    end
    self.hum = scene.find("Concentrator Hum")
    self.hum_v = 1
    self.light = scene.find("Lightning")
    self.strobe = {}
    self.inside_lp = -1
    self.duck = 1
    S.outside_lux = 0
end

function Atmo:set_loop(name, v)
    local l = self.loops[name]
    if not l then return end
    v = math.clamp(v, 0, 4)
    if math.abs(v - l.v) < 0.01 then return end
    l.v = v
    l.e:set("AudioSource", { volume = v })
end

-- Where a weather sound comes from: the nearest outside wall to Paul (so it is never inside).
function Atmo:outside_point(dist)
    local p = if S.paul and S.paul.valid then S.paul.position else vector.create(3.6, 2, 5)
    local cx, cz = 3.65, 5.0
    local dx, dz = p.x - cx, p.z - cz
    if math.abs(dx) / 3.65 > math.abs(dz) / 5 then
        return vector.create(cx + (if dx > 0 then 1 else -1) * (3.9 + (dist or 0)), p.y + 1, p.z)
    end
    return vector.create(p.x, p.y + 1, cz + (if dz > 0 then 1 else -1) * (5.3 + (dist or 0)))
end

function Atmo:mix(dt)
    local st = self.storm
    local outside = S.room == "outside" or S.room == "back_porch"
    -- Stage V and her apnoeas: the storm steps back (her silence is the loudest thing).
    local want = 1
    if S.stage == 5 then want = 0.55 end
    if (S.distress_until or 0) > (S.clock or 0) then want = math.min(want, 0.6) end
    if S.ending then want = 0.35 end
    self.duck += (want - self.duck) * (1 - math.exp(-dt / 3))
    local r, w = (st.rain or 0.6) * self.duck, (st.wind or 0.3) * self.duck
    for name, l in self.loops do
        local v
        if RAIN[name] then
            if name == "Rain Outside" then v = if outside then l.base * r else 0
            else v = l.base * r * (if outside then 0.3 else 1) end
        elseif WIND[name] then v = l.base * w * (if outside then 1.6 else 1)
        else v = l.base * math.clamp(r * 1.3, 0, 1) end
        self:set_loop(name, v)
    end
    -- Indoors, the outside is behind 1922 walls and storm windows: a low-pass on the Ambient bus.
    local lp = if outside then 18000 else 2600
    if lp ~= self.inside_lp then
        self.inside_lp = lp
        audio.set_lowpass("Ambient", lp)
    end
    -- The grain (ui_fx.luau): eased, so it creeps in and out over about two seconds.
    local sw = S.sweetheart
    local front, dist = false, nil
    if sw and sw.entity and sw.entity.valid and S.paul and S.paul.valid then
        front = sw:frontstage()
        dist = vector.magnitude(sw.entity.position - S.paul.position)
    end
    local g = Ui.grain(front, dist) * (S.grain_scale or 1)   -- Options: film grain off is off
    self.grain = (self.grain or Ui.GRAIN_BASE) + (g - (self.grain or Ui.GRAIN_BASE)) * (1 - math.exp(-dt / 2))
    if math.abs(self.grain - (self.grain_set or -1)) > 0.004 then
        self.grain_set = self.grain
        self.env = self.env or scene.find("Environment")
        if self.env and self.env.valid then self.env:set("Environment", { film_grain = self.grain }) end
    end
    -- The concentrator: on the upstairs circuit (story bible section 5, Stage IV).
    local hv = if S.power.upstairs ~= false and S.mary.alive ~= false then 1 else 0
    if S.mary.enough and not S.mary.alive then hv = 1 end   -- ENOUGH: it keeps sighing for nobody
    if self.hum and self.hum.valid and hv ~= self.hum_v then
        self.hum_v = hv
        self.hum:set("AudioSource", { volume = 0.6 * hv })
    end
end

function Atmo:play(list)
    for _, ev in list do
        if ev.kind == "gust" then
            local at = self:outside_point(1)
            audio.play(Storm.pick(self.storm, "gust", GUSTS), { volume = 0.25 + 0.4 * ev.strength, bus = "Ambient",
                position = at, pitch = 0.9 + Storm.rng(self.storm) * 0.2 })
            if ev.strength > 0.6 and S.room ~= "outside" and S.room ~= "back_porch" then
                audio.play(Storm.pick(self.storm, "rattle", RATTLES), { volume = 0.3 * ev.strength, bus = "Sfx",
                    position = self:outside_point(-0.2) })
                -- A gust the player hears behind him is evidence of nothing. It still counts.
                events.emit("sound", { kind = "wind", position = self:outside_point(0), volume = 0.2, source = "storm" })
            end
        elseif ev.kind == "tick" then
            audio.play(Storm.pick(self.storm, "tick", TICKS), { volume = 0.18 + Storm.rng(self.storm) * 0.12,
                bus = "Sfx", position = self:outside_point(-0.25), pitch = 0.9 + Storm.rng(self.storm) * 0.25 })
        elseif ev.kind == "flash" then
            -- Two or three return strokes over about 0.35 s, the way lightning really flickers.
            local n = 2 + math.floor(Storm.rng(self.storm) * 2)
            if S.photosensitive then
                -- Photosensitivity mode: one soft, dimmer glow instead of a strobe.
                table.insert(self.strobe, { at = 0, len = 0.4, k = ev.strength * 0.35 })
            else
                for i = 1, n do
                    table.insert(self.strobe, { at = (i - 1) * (0.06 + Storm.rng(self.storm) * 0.09),
                        len = 0.05, k = ev.strength * (if i == 1 then 1 else 0.6) })
                end
            end
            events.emit("lightning", { strength = ev.strength, distance = ev.distance })
        elseif ev.kind == "thunder" then
            table.insert(self.pending, { t = ev.delay, size = ev.size, distance = ev.distance })
        end
    end
end

function Atmo:lightning(dt)
    local k = 0
    for i = #self.strobe, 1, -1 do
        local s = self.strobe[i]
        s.at -= dt
        if s.at <= 0 then
            k = math.max(k, s.k)
            s.len -= dt
            if s.len <= 0 then table.remove(self.strobe, i) end
        end
    end
    S.outside_lux = math.max(400 * k, Storm.outside_lux(self.storm))
    if self.light and self.light.valid then
        local v = 0.02 + 3.5 * k        -- the sky glow at rest; the only directional light
        if v ~= self.light_v then
            self.light_v = v
            self.light:set("Light", { intensity = v })
        end
    end
    for i = #self.pending, 1, -1 do
        local p = self.pending[i]
        p.t -= dt
        if p.t <= 0 then
            table.remove(self.pending, i)
            local vol = ({ near = 0.95, mid = 0.7, far = 0.45 })[p.size] * self.duck
            audio.play(Storm.pick(self.storm, "thunder_" .. p.size, THUNDER[p.size]), { volume = vol, bus = "Ambient",
                position = self:outside_point(25), priority = 220 })
            if p.size == "near" then
                -- Close thunder shakes the house: the ice in the elms, the glass, the frame.
                audio.play("audio/sfx/house_settle.wav", { volume = 0.35, bus = "Sfx", position = self:outside_point(-1) })
                events.emit("thunder", { size = p.size })
            end
        end
    end
end

function Atmo:update(dt)
    if S.paused then return end
    local out = Storm.step(self.storm, dt, { clock = S.clock, state = S.director_state })
    self:play(out)
    self:lightning(dt)
    self:mix(dt)
end

function Atmo:on_event(name, p)
    if name == "scare" then Storm.scare(self.storm)
    elseif name == "force_lightning" then
        -- Directed (the opening): one flash and its thunder, at a chosen distance.
        local d = (p and p.distance) or 1800
        self.storm.flash = math.max(self.storm.flash or 0, 0.8)
        self:play({ { kind = "flash", strength = (p and p.strength) or 0.8, distance = d },
            { kind = "thunder", delay = Storm.thunder_delay(d), distance = d,
              size = if d < 2000 then "near" elseif d < 5000 then "mid" else "far" } })
    elseif name == "force_thunder" then
        table.insert(self.pending, { t = 0, size = (p and p.size) or "far", distance = 8000 })
    end
end

function Atmo:save_state() return { storm = Storm.save(self.storm) } end
function Atmo:load_state(d) if d and d.storm then self.storm = Storm.load(d.storm) end end

return Atmo
