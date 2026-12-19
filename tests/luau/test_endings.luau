-- Endings (scripts/endings.luau): every ending is reachable, the order holds, scripts are whole.
local E = require("scripts/endings")
local T = {}

local function base()
    return { enough = false, looking_at_mirror = false, gaze = 10, lost_alone = false, holding_hand = true,
        looking_at_face = true, tenderness = 70, mic = false, answer = "NONE", hummed = 0, room = "marys_room" }
end
local function with(t)
    local c = base()
    for k, v in t do c[k] = v end
    return c
end

function T.palko_is_the_held_hand_and_the_face()
    assert(E.resolve(base()) == "PALKO")
end

function T.vigil_needs_the_name_and_the_hum()
    assert(E.resolve(with({ mic = true, answer = "SPOKE_NAME", hummed = 25 })) == "VIGIL")
    assert(E.resolve(with({ mic = true, answer = "SILENT", hummed = 25 })) == "PALKO")
end

function T.enough_wins_over_everything()
    assert(E.resolve(with({ enough = true, looking_at_mirror = true, gaze = 90, room = "cellar" })) == "ENOUGH")
end

function T.sweetheart_from_the_glass_or_from_the_whole_night()
    assert(E.resolve(with({ looking_at_mirror = true, gaze = 45 })) == "SWEETHEART")
    assert(E.resolve(with({ holding_hand = false, gaze = 50 })) == "SWEETHEART")
end

function T.alone_when_he_is_not_there()
    assert(E.resolve(with({ room = "kitchen" })) == "ALONE")
    assert(E.resolve(with({ lost_alone = true })) == "ALONE")
end

function T.stranger_in_the_room_but_not_with_her()
    assert(E.resolve(with({ holding_hand = false })) == "STRANGER")
    assert(E.resolve(with({ tenderness = 30 })) == "STRANGER")
    assert(E.resolve(with({ looking_at_face = false })) == "STRANGER")
end

function T.every_ending_has_a_whole_script()
    local kinds = { lock = true, wait = true, line = true, sound = true, fade = true, card = true, note = true,
        mary_dies = true, free = true, credits = true, offices = true }
    for _, name in E.ALL do
        local s = E.script(name)
        assert(s and #s > 3, name .. " has a script")
        local died, credits = false, false
        for i, step in s do
            assert(kinds[step.kind], name .. " step " .. i .. " kind " .. tostring(step.kind))
            if step.kind == "mary_dies" then died = true end
            if step.kind == "credits" then credits = (i == #s) end
        end
        assert(credits, name .. " ends in the credits")
        -- Last offices (G-29): every ending but ALONE gives him the bedside after she dies.
        local offices, died_at, offices_at = false, nil, nil
        for i, step in s do
            if step.kind == "mary_dies" then died_at = i end
            if step.kind == "offices" then offices, offices_at = true, i end
        end
        assert(offices == (name ~= "ALONE"), name .. " last offices")
        if offices and died_at then assert(offices_at > died_at, name .. ": offices after her death") end
        if offices then assert(s[offices_at + 1].kind == "lock", name .. ": the body taken again after") end
        assert(died or name == "ENOUGH", name .. ": she dies on screen (ENOUGH: she already has)")
        local len = E.length(s)
        assert(len > 15 and len < 240, name .. " length " .. len)
    end
end

return T
