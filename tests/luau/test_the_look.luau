-- The Look (scripts/the_look.luau, research/08 C12, ROADMAP G-27).
local L = require("scripts/the_look")
local T = {}

local function ctx(o)
    local c = { stage = 5, fired = {}, alive = true, enough = false, paul_in_room = true, face_t = 2, paralysis = false, paused = false }
    for k, v in o or {} do c[k] = v end
    return c
end

function T.only_late_and_only_once()
    assert(L.can_begin(ctx()), "Stage V, at her face")
    assert(not L.can_begin(ctx({ stage = 3 })), "never before Stage IV")
    assert(not L.can_begin(ctx({ stage = 4 })), "Stage IV only after 1943")
    assert(L.can_begin(ctx({ stage = 4, fired = { ["1943"] = 2900 } })))
    assert(not L.can_begin(ctx({ fired = { the_look = 3000 } })), "once per night")
end

function T.never_in_the_hag_enough_or_alone()
    assert(not L.can_begin(ctx({ paralysis = true })))
    assert(not L.can_begin(ctx({ enough = true })))
    assert(not L.can_begin(ctx({ alive = false })))
    assert(not L.can_begin(ctx({ paul_in_room = false })))
    assert(not L.can_begin(ctx({ paused = true })))
    assert(not L.can_begin(ctx({ face_t = 0.4 })), "he has to be looking at her")
end

function T.the_verdict_follows_the_night()
    assert(L.verdict(55, 70, nil) == "away", "a night in the glass, whatever else")
    assert(L.verdict(20, 15, "glass") == "away", "the profile leads with glass")
    assert(L.verdict(20, 45, "glass") == "toward", "glass leads but he cared more")
    assert(L.verdict(10, 45, "her") == "toward")
    assert(L.verdict(10, 20, nil) == "still")
    assert(L.verdict(30, 30, nil) == "still", "a tie is not tenderness")
end

local function run(l, seconds, in_room)
    local all = {}
    local t = 0
    while t < seconds do
        for _, w in L.step(l, 0.1, in_room ~= false) do table.insert(all, w) end
        t += 0.1
    end
    return all
end

function T.twenty_seconds_then_gone()
    local l = L.new()
    L.begin(l, "toward")
    local seen = table.concat(run(l, L.OPEN + L.HOLD + L.CLOSE + 0.5), ",")
    assert(seen == "open,act,close,done", seen)
    assert(l.phase == "DONE")
end

function T.her_eyes_are_on_him_only_while_she_looks()
    local l = L.new()
    L.begin(l, "still")
    assert(L.eyes_on_him(l.phase))
    run(l, L.OPEN + 5)
    assert(l.phase == "HOLD" and L.eyes_on_him(l.phase) and L.active(l.phase))
    run(l, L.HOLD - 5 + 0.2)
    assert(l.phase == "CLOSE" and not L.eyes_on_him(l.phase) and L.active(l.phase))
    run(l, L.CLOSE + 0.2)
    assert(not L.active(l.phase))
end

function T.leaving_breaks_it_at_once()
    local l = L.new()
    L.begin(l, "toward")
    run(l, L.OPEN + 3)
    local w = L.step(l, 0.1, false)
    assert(w[1] == "broken" and l.phase == "CLOSE")
    assert(not l.acted, "her hand never came out")
    run(l, L.CLOSE + 0.2)
    assert(l.phase == "DONE")
end

function T.the_sheet_is_drawn_up_and_kept()
    local l = L.new()
    L.begin(l, "away")
    run(l, L.OPEN + L.ACT_AT - 0.5)
    assert(L.sheet_u(l) == 0)
    run(l, 1.3)
    local mid = L.sheet_u(l)
    assert(mid > 0 and mid < 1, tostring(mid))
    run(l, 3)
    assert(math.abs(L.sheet_u(l) - 1) < 1e-6)
    run(l, L.HOLD + L.CLOSE)
    assert(l.phase == "DONE" and L.sheet_u(l) == 1, "she does not let it go")
    local k = L.new() L.begin(k, "toward") run(k, L.OPEN + L.HOLD)
    assert(L.sheet_u(k) == 0, "only the away verdict moves the sheet")
end

function T.her_hand_can_be_taken_only_while_it_is_out()
    local l = L.new()
    L.begin(l, "toward")
    run(l, L.OPEN + 2)
    assert(not L.can_take_hand(l), "not before it comes out")
    run(l, L.ACT_AT)
    assert(L.can_take_hand(l))
    run(l, L.HOLD)
    assert(not L.can_take_hand(l), "gone again")
    local a = L.new() L.begin(a, "away") run(a, L.OPEN + L.ACT_AT + 1)
    assert(not L.can_take_hand(a))
end

function T.every_verdict_has_a_caption_and_none_is_speech()
    for _, v in { "away", "toward", "still" } do
        local c = L.CAPTION[v]
        assert(type(c) == "string" and #c > 10)
        assert(not string.find(c, '"'), "no quoted speech: she says nothing")
    end
end

return T
