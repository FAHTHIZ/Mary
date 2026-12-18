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

-- research/08 C9 rule 1: morphine never silences her.
function T.dosing_never_lowers_the_stage_baseline()
    for stage = 1, 4 do
        local relieved = Mary.utterance_gap(stage, 0)
        local hurting = Mary.utterance_gap(stage, 0.9)
        assert(relieved ~= nil, "every Stage up to IV has a baseline")
        assert(hurting <= relieved, "pain only makes it more often")
        assert(relieved == Mary.UTTERANCE_GAP[stage])
    end
    assert(Mary.utterance_gap(5, 0) == nil)
end

function T.intonation_reads_her_state()
    assert(Mary.utterance(0.9, false, "RELAX", 0, 0.9) == "mary_pain")
    assert(Mary.utterance(0.2, true, "PEAK", 0, 0.9) == "mary_fear")
    assert(Mary.utterance(0.2, true, "RELAX", 40, 0.9) == "mary_recognition")
    local id, vol = Mary.utterance(0.2, false, "RELAX", 40, 0.9)
    assert(id == "mary_pain" and vol < 1)
end

return T
