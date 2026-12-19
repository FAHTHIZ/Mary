-- Last offices (scripts/last_offices.luau, G-29, research/08 C14).
local LO = require("scripts/last_offices")
local T = {}

local CLOCK = (3 * 3600 + 11 * 60) - (1 * 3600 + 58 * 60)

local function run(st, secs, i)
    local all = {}
    local n = math.floor(secs / 0.1 + 0.5)
    for _ = 1, n do
        local f = { dt = 0.1, clock = CLOCK }
        for k, v in i or {} do f[k] = v end
        for _, e in LO.step(st, f) do table.insert(all, e) end
    end
    return all
end

local function has(list, x) for _, v in list do if v == x then return true end end return false end

function T.applies_to_every_ending_but_alone_and_void()
    for _, e in { "PALKO", "VIGIL", "STRANGER", "ENOUGH", "SWEETHEART" } do assert(LO.applies(e), e) end
    assert(not LO.applies("ALONE") and not LO.applies("VOID") and not LO.applies(nil))
end

function T.at_death_her_eyes_rest_half_open_and_look_past_him()
    local st = LO.new()
    assert(not LO.shut(st) and LO.lids(st) == LO.HALF)
    assert(LO.looking(st) == "past")
end

function T.closing_takes_thirty_held_seconds()
    local st = LO.new()
    local ev = run(st, 29, { hold = true, at_face = true })
    assert(has(ev, "closing") and not has(ev, "closed") and not LO.shut(st))
    ev = run(st, 1.2, { hold = true, at_face = true })
    assert(has(ev, "closed") and LO.shut(st) and LO.looking(st) == "closed")
end

function T.letting_go_early_and_they_come_up_again()
    local st = LO.new()
    run(st, 9, { hold = true, at_face = true })
    local ev = run(st, 4, {})
    assert(has(ev, "let_go") and st.eyes == "half" and st.progress == 0)
    -- Holding without looking at her face is not closing them.
    run(st, 40, { hold = true, at_face = false })
    assert(st.eyes == "half")
end

function T.they_reopen_twice_silently_then_stay_with_no_rice()
    local st = LO.new()
    local opened = 0
    for _ = 1, 3 do
        run(st, 30.2, { hold = true, at_face = true, r = 0 })
        assert(LO.shut(st))
        local ev = run(st, LO.REOPEN_MIN + LO.DRIFT_SECONDS + 1, { r = 0 })
        if has(ev, "reopened") then opened += 1 end
    end
    assert(opened == LO.REOPENS, "opened " .. opened)
    assert(LO.shut(st), "after the second time they stay closed")
end

function T.reopen_delay_is_forty_to_ninety_seconds()
    for _, r in { 0, 0.5, 1 } do
        local st = LO.new()
        run(st, 30.2, { hold = true, at_face = true, r = r })
        local d = st.reopen_at - st.t
        assert(d >= LO.REOPEN_MIN - 0.2 and d <= LO.REOPEN_MAX, tostring(d))
    end
end

function T.rice_needs_closed_eyes_and_keeps_them_closed()
    local st = LO.new()
    local ev = LO.step(st, { dt = 0.1, clock = CLOCK, interact = true, carrying = "rice" })
    assert(has(ev, "need_closed") and not st.rice)
    run(st, 30.2, { hold = true, at_face = true })
    ev = LO.step(st, { dt = 0.1, clock = CLOCK, interact = true, carrying = "rice" })
    assert(has(ev, "rice") and st.rice and st.reopen_at == nil)
    run(st, 200, {})
    assert(LO.shut(st))
end

function T.towel_supports_the_jaw_once()
    local st = LO.new()
    local ev = LO.step(st, { dt = 0.1, clock = CLOCK, interact = true, carrying = "towel" })
    assert(has(ev, "jaw") and st.jaw)
    ev = LO.step(st, { dt = 0.1, clock = CLOCK, interact = true, carrying = "towel" })
    assert(not has(ev, "jaw"))
end

function T.washing_face_then_both_hands_staying_with_her()
    local st = LO.new()
    local all = {}
    for _ = 1, 3 do
        LO.step(st, { dt = 0.1, clock = CLOCK, interact = true, at_face = true })
        for _, e in run(st, LO.WASH_SECONDS + 0.2, { at_face = true }) do table.insert(all, e) end
    end
    assert(has(all, "wash:face") and has(all, "wash:left hand") and has(all, "wash:right hand") and has(all, "washed"))
    assert(st.washed == 3)
    -- Walking away mid-wash does not count.
    local st2 = LO.new()
    LO.step(st2, { dt = 0.1, clock = CLOCK, interact = true, at_face = true })
    run(st2, 2, { at_face = true })
    run(st2, 3, { at_face = false })
    assert(st2.washed == 0 and st2.washing == 0)
end

function T.ends_when_he_sits_or_at_three_twenty_five()
    local st = LO.new()
    local ev = LO.step(st, { dt = 0.1, clock = CLOCK, sit = true })
    assert(has(ev, "end") and st.done and st.why == "sat")
    assert(#LO.step(st, { dt = 0.1, clock = CLOCK }) == 0, "done is done")
    local st2 = LO.new()
    ev = LO.step(st2, { dt = 0.1, clock = LO.END_CLOCK })
    assert(has(ev, "end") and st2.why == "clock")
end

function T.sweetheart_closed_in_the_room_open_in_every_mirror()
    local st = LO.new("SWEETHEART")
    run(st, 30.2, { hold = true, at_face = true, r = 1 })
    local lid, look = LO.view(st, false)
    assert(lid == 1 and look == "closed")
    lid, look = LO.view(st, true)
    assert(lid == LO.HALF and look == "paul", "in glass they are open, on him")
    -- Any other ending: glass shows what the room shows.
    local st2 = LO.new("PALKO")
    run(st2, 30.2, { hold = true, at_face = true, r = 1 })
    lid, look = LO.view(st2, true)
    assert(lid == 1 and look == "closed")
end

function T.every_caption_is_short()
    for k, v in LO.CAPTION do assert(#v < 90, k) end
end

return T
