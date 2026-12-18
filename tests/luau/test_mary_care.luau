-- What interact at Mary's bed does (scripts/mary.luau Mary.care_choice).
local Mary = require("scripts/mary")
local S = require("scripts/state")
local T = {}

local function ctx(o)
    local m = { side = o.side or "back", last_turn_t = o.last_turn_t or S.at(23 - 24, 50),
        dressing_changed = o.changed or false }
    return { dropper_ml = o.ml or 0, has_dressing = o.has or false, stage = o.stage or 1,
        mary = m, clock = o.clock or S.at(1, 58) }
end

function T.first_touch_turns_her_off_her_back()
    assert(Mary.care_choice(ctx({})) == "turn")
end

function T.dropper_comes_first()
    assert(Mary.care_choice(ctx({ ml = 0.25, has = true, stage = 2, side = "left" })) == "morphine")
end

function T.dressing_is_possible_long_after_the_turn()
    -- Turned at 2:00, the pad found at 2:30: the old rule (within 10 min of a turn) made this impossible.
    local c = ctx({ has = true, stage = 2, side = "left", last_turn_t = S.at(2, 0), clock = S.at(2, 30) })
    assert(Mary.care_choice(c) == "dressing")
end

function T.dressing_waits_until_she_is_on_her_side()
    assert(Mary.care_choice(ctx({ has = true, stage = 2, clock = S.at(2, 10) })) == "turn")
end

function T.dressing_only_once_and_from_stage_two()
    assert(Mary.care_choice(ctx({ has = true, stage = 1, side = "left", last_turn_t = S.at(2, 0), clock = S.at(2, 5) })) == "swab")
    assert(Mary.care_choice(ctx({ has = true, stage = 2, side = "left", changed = true, last_turn_t = S.at(2, 0), clock = S.at(2, 20) })) == "swab")
end

return T
