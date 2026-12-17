-- The Hag (scripts/paralysis.luau).
local P = require("scripts/paralysis")
local T = {}

local function near(a, b, eps) return math.abs(a - b) < (eps or 1e-6) end

local function run(p, seconds, struggling, bedside, dt)
    dt = dt or 0.1
    local all = {}
    local n = math.floor(seconds / dt + 0.5)
    for _ = 1, n do
        for _, w in P.step(p, dt, struggling, bedside) do table.insert(all, w) end
    end
    return all
end

function T.stage_three_after_twenty_still_seconds_once()
    assert(not P.should_start(3, 19.9, {}, false))
    assert(P.should_start(3, 20, {}, false))
    assert(not P.should_start(2, 60, {}, false), "Stage III only")
    assert(not P.should_start(4, 60, {}, false))
    assert(not P.should_start(3, 60, { hag = 100 }, false), "once per night")
    assert(not P.should_start(3, 60, {}, true), "not while paused")
end

function T.fatigue_limit_shortens_stillness_and_reaches_stage_four()
    assert(not P.should_start(3, 8, {}, false, 81), "above the limit: still 20 s")
    assert(P.should_start(3, 8, {}, false, 80))
    assert(not P.should_start(3, 7.9, {}, false, 75))
    assert(P.should_start(4, 8, {}, false, 72), "Stage IV once exhausted")
    assert(not P.should_start(5, 60, {}, false, 70), "never in Stage V")
    assert(not P.should_start(2, 60, {}, false, 70))
    assert(not P.should_start(4, 60, { hag = 1 }, false, 70), "still once per night")
end

function T.phases_run_in_order_and_end()
    local p = P.new()
    P.begin(p)
    assert(P.control(p.phase) == "none" and not P.figure(p.phase))
    local seen = run(p, 4 + 5 + 2 + 24 + 1.5 + 0.2, false, false)
    local expect = { "enter:ASLEEP", "enter:WAKING", "enter:PARALYSED", "enter:RELEASE", "end" }
    assert(#seen == #expect, "got " .. table.concat(seen, ","))
    for i, w in expect do assert(seen[i] == w, w) end
    assert(p.phase == nil and P.control(p.phase) == "free")
end

function T.paralysed_is_look_only_with_figure()
    local p = P.new()
    P.begin(p)
    run(p, 11.5, false, false)
    assert(p.phase == "PARALYSED", tostring(p.phase))
    assert(P.control(p.phase) == "look")
    assert(P.figure(p.phase) and P.figure("WAKING"))
    assert(not P.figure("RELEASE") and not P.figure("ASLEEP"))
end

function T.struggling_shortens_it()
    local a, b = P.new(), P.new()
    P.begin(a) P.begin(b)
    run(a, 11.2, false, false) run(b, 11.2, false, false)
    run(a, 17, false, false) run(b, 17, true, false)
    assert(a.phase == "PARALYSED", "still held after 17 s")
    assert(b.phase == "RELEASE" or b.phase == nil, "17 s of struggle is worth 25.5 s")
end

function T.mary_asks_only_at_her_bedside()
    local p = P.new()
    P.begin(p)
    local seen = run(p, 40, false, true)
    assert(table.find(seen, "question"))
    local q = P.new()
    P.begin(q)
    assert(not table.find(run(q, 40, false, false), "question"))
end

function T.eyelids_close_then_part_to_a_slit()
    assert(near(P.lid("DROWSY", 0), 0))
    assert(P.lid("DROWSY", 1.2) > 0.65 and P.lid("DROWSY", 1.6) < 0.25, "he catches himself once")
    assert(near(P.lid("DROWSY", 4), 1) and P.lid("ASLEEP", 2) == 1)
    assert(near(P.lid("WAKING", 2), 0.15))
    for t = 0, 24, 0.5 do
        local l = P.lid("PARALYSED", t)
        assert(l >= 0.15 and l <= 0.23, "slit " .. l)
    end
    assert(near(P.lid("RELEASE", 1.5), 0) and P.lid(nil, 0) == 0)
end

return T
