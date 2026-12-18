-- Baked bounce light that follows the lamps (PRODUCTION_BIBLE §8, research/12 §3).
-- VICTUS has no real-time bounce, so tools/bake_house.py bakes one lightmap per lamp state below
-- (sky light and every bounce of the lit lamps; their direct light stays real-time). This script,
-- on the Environment, keeps the lightmap whose lamps are all lit, choosing the one with the most
-- lamps: a lamp that is on but not in the bake only loses its bounce, while a bake never shows
-- bounce from a lamp that is off. Lamps are named by their first light (a shaded lamp's
-- Downlight follows its switch). tools/bake_house.py reads STATES from this file.
local S = require("scripts/state")

local Bounce = {}

Bounce.STATES = {
    { name = "dark", lamps = {} },
    { name = "marys", lamps = { "Mary's Room Lamp" } },
    { name = "kitchen", lamps = { "Kitchen Bulb" } },
    { name = "night", lamps = { "Mary's Room Lamp", "Kitchen Bulb" } },
    { name = "night_paul", lamps = { "Mary's Room Lamp", "Kitchen Bulb", "Paul's Room Bulb" } },
    { name = "cellar", lamps = { "Kitchen Bulb", "Cellar Bulb" } },
}

function Bounce.path(name) return "lighting/" .. name .. ".vlightmap" end

-- lit: set of lamp names that are lit. Returns the name of the best state.
function Bounce.choose(lit)
    local best, n = "dark", -1
    for _, st in Bounce.STATES do
        local ok = true
        for _, l in st.lamps do
            if not lit[l] then ok = false break end
        end
        if ok and #st.lamps > n then best, n = st.name, #st.lamps end
    end
    return best
end

function Bounce:start()
    self.current = nil
    -- Every bake is shown for one frame first, so a lamp switched later does not wait for a load.
    self.preload = 1
end

function Bounce:set(name)
    if name ~= self.current then
        self.current = name
        self.entity:set("Environment", { lightmap = Bounce.path(name) })
    end
end

function Bounce:update(dt)
    if self.preload then
        local st = Bounce.STATES[self.preload]
        if st then
            self:set(st.name)
            self.preload += 1
            return
        end
        self.preload = nil
    end
    -- A lamp counts as lit halfway up its tungsten fade (lamp.luau): 0.07 s on, 0.17 s off.
    local lit = {}
    for name, lamp in S.lamps or {} do
        if (lamp.level or 0) > 0.5 then lit[name] = true end
    end
    self:set(Bounce.choose(lit))
end

return Bounce
