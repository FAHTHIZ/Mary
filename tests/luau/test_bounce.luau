-- The baked bounce light follows the lamps (scripts/bounce.luau).
local Bounce = require("scripts/bounce")
local T = {}

local function set(...)
    local s = {}
    for _, n in { ... } do s[n] = true end
    return s
end

function T.chooses_the_bake_with_the_most_lit_lamps()
    assert(Bounce.choose(set("Mary's Room Lamp", "Kitchen Bulb")) == "night")
    assert(Bounce.choose(set("Mary's Room Lamp", "Kitchen Bulb", "Paul's Room Bulb")) == "night_paul")
    assert(Bounce.choose(set("Kitchen Bulb")) == "kitchen")
    assert(Bounce.choose(set("Kitchen Bulb", "Cellar Bulb")) == "cellar")
    assert(Bounce.choose(set()) == "dark")
end

function T.never_shows_bounce_from_a_lamp_that_is_off()
    -- The fuse takes the upstairs circuit: Mary's lamp goes, the kitchen stays.
    assert(Bounce.choose(set("Kitchen Bulb", "Paul's Room Bulb")) == "kitchen")
    -- A lamp no bake covers only loses its bounce.
    assert(Bounce.choose(set("Mary's Room Lamp", "Kitchen Bulb", "Bathroom Bulb")) == "night")
    assert(Bounce.choose(set("Cellar Bulb")) == "dark")
    for _, st in Bounce.STATES do
        local lit = {}
        for _, l in st.lamps do lit[l] = true end
        assert(Bounce.choose(lit) == st.name, st.name)
    end
end

return T
