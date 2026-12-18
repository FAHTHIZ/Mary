-- The call to Tess (scripts/phone.luau).
local Phone = require("scripts/phone")
local T = {}

local function run(s, seconds, ctx, log)
    for _ = 1, math.floor(seconds / 0.1) do
        local cues
        s, cues = Phone.step(s, 0.1, ctx)
        for _, c in cues do table.insert(log, c.line or c.cue) end
    end
    return s
end

local function has(log, x) for _, v in log do if v == x then return true end end return false end

function T.the_whole_call_when_he_brings_the_phone_to_her()
    local s, log = Phone.new(), {}
    s = Phone.pick_up(s, true)
    s = run(s, 20, { alive = true, near_mary = false, line_done = true }, log)
    assert(has(log, "tess_call_open") and has(log, "tess_call_mottling"))
    assert(not has(log, "tess_call_ear"))
    s = run(s, 20, { alive = true, near_mary = true, line_done = true }, log)
    for _, id in { "tess_call_ear", "mary_knows", "tess_call_break", "tess_call_end", "hang_up" } do
        assert(has(log, id), id)
    end
    assert(s.done and s.reached)
end

function T.if_he_never_goes_upstairs_she_says_goodbye()
    local s, log = Phone.new(), {}
    s = Phone.pick_up(s, true)
    s = run(s, Phone.WAIT_LIMIT + 30, { alive = true, near_mary = false, line_done = true }, log)
    assert(has(log, "tess_call_end") and not has(log, "mary_knows") and s.done)
end

function T.the_ice_cuts_the_line_mid_call()
    local s, log = Phone.new(), {}
    s = Phone.pick_up(s, true)
    s = run(s, 12, { alive = true, near_mary = false, line_done = true }, log)
    s = run(s, 5, { alive = false, near_mary = false, line_done = true }, log)
    assert(has(log, "line_dies") and has(log, "silence") and s.phase == "ended")
end

function T.after_2_23_the_handset_is_dead()
    local s = Phone.new()
    local cues
    s, cues = Phone.pick_up(s, false)
    assert(cues[1].cue == "dead_line" and not Phone.on_call(s))
end

function T.hanging_up_while_ringing_lets_him_try_again()
    local s, log = Phone.new(), {}
    s = Phone.pick_up(s, true)
    s = run(s, 5, { alive = true, line_done = true }, log)
    s = Phone.hang_up(s)
    assert(s.phase == "idle" and not s.done)
end

return T
