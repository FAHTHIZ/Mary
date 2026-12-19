-- The cigarette on the back porch (scripts/cigarette.luau, GAME_DESIGN 4.1).
local C = require("scripts/cigarette")
local T = {}

local function run(st, secs, room)
    local out = { drags = 0, bonus = 0 }
    for _ = 1, math.floor(secs / 0.1 + 0.5) do
        local ev = C.step(st, 0.1, room)
        if ev.drag then out.drags += 1 end
        if ev.finished then out.finished = true end
        if ev.stubbed then out.stubbed = true end
        out.bonus += ev.bonus or 0
    end
    return out
end

function T.it_lights_only_from_the_pocket_on_the_stoop()
    local st = C.new()
    assert(not C.light(st, "back_porch"), "no pack yet")
    assert(C.take(st) and not C.take(st))
    assert(not C.light(st, "kitchen"), "not in the house")
    assert(not C.light(st, "outside"), "not in the yard")
    assert(C.light(st, "back_porch") and st.state == "lit")
end

function T.three_full_minutes_give_twenty_five_once()
    local st = C.new(); C.take(st); C.light(st, "back_porch")
    local a = run(st, 179, "back_porch")
    assert(a.bonus == 0 and not a.finished)
    local b = run(st, 2, "back_porch")
    assert(b.finished and b.bonus == 25)
    assert(st.state == "done" and not C.light(st, "back_porch"), "one cigarette a night")
    assert(run(st, 200, "back_porch").bonus == 0)
end

function T.going_in_early_stubs_it_for_a_share()
    local st = C.new(); C.take(st); C.light(st, "back_porch")
    run(st, 90, "back_porch")
    local r = run(st, 1, "kitchen")
    assert(r.stubbed and r.bonus == 12, tostring(r.bonus))
    assert(st.state == "done")
end

function T.paused_time_does_not_burn()
    local st = C.new(); C.take(st); C.light(st, "back_porch")
    for _ = 1, 1000 do C.step(st, 0, "back_porch") end
    assert(st.t == 0 and st.state == "lit")
end

function T.he_draws_about_ten_times_and_the_ember_follows()
    local st = C.new(); C.take(st); C.light(st, "back_porch")
    assert(math.abs(C.ember(st) - 0.25) < 1e-6)
    local r = run(st, 6.3, "back_porch")
    assert(r.drags == 1 and C.ember(st) > 0.9)
    run(st, 2, "back_porch")
    assert(math.abs(C.ember(st) - 0.25) < 1e-6)
    local rest = run(st, 180, "back_porch")
    local total = 1 + rest.drags
    assert(total >= 9 and total <= 11, tostring(total))
    assert(C.ember(st) == 0 and C.left(st) == 0)
end

return T
