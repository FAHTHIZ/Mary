-- The backstage happens for real (scripts/acts.luau, research/08 C11, ROADMAP G-26).
local Acts = require("scripts/acts")
local T = {}

local function run(a, seconds, seen)
    local all = {}
    local t = 0
    while t < seconds - 1e-9 do
        for _, w in Acts.step(a, 0.05, seen) do table.insert(all, w) end
        t += 0.05
    end
    return all
end

local function count(list, what)
    local n = 0
    for _, w in list do if w == what then n += 1 end end
    return n
end

function T.it_walks_there_then_works_then_answers()
    local a = Acts.new("door", "Mary's Door", vector.create(3, 0, 0), vector.create(0, 0, 0))
    assert(a.steps == 5, tostring(a.steps))  -- 3 m at 0.7 m a step
    local w = run(a, a.steps * Acts.STEP_TIME + Acts.KINDS.door.work + 0.2, false)
    assert(count(w, "step") == 5 and count(w, "arrive") == 1 and count(w, "work") == 1 and count(w, "done") == 1,
        table.concat(w, ","))
    assert(w[#w] == "done" and a.phase == "DONE")
    -- The order is the rule: every step, then arrival, then work, then done.
    local order = table.concat(w, ",")
    assert(string.find(order, "step,arrive,work,done", 1, true), order)
end

function T.it_never_crosses_the_house_in_one_breath()
    local a = Acts.new("tv", "Zenith TV", vector.create(40, 0, 0), vector.create(0, 0, 0))
    assert(a.steps == Acts.MAX_STEPS)
    local b = Acts.new("tap", "Bathroom Tap", vector.create(0, 0, 0), nil)
    assert(b.steps == 1, "from nowhere: at least one step is heard")
end

function T.the_change_is_not_made_while_he_watches_the_spot()
    local a = Acts.new("photos", "Hall Photos", vector.create(1, 0, 0), vector.create(0, 0, 0))
    local w = run(a, Acts.STEP_TIME * a.steps + 2, true)
    assert(count(w, "arrive") == 0 and count(w, "done") == 0, "it waits out of sight")
    w = run(a, Acts.WAIT_SEEN, true)
    assert(count(w, "abort") == 1 and a.phase == "ABORT")
end

function T.turning_to_it_mid_work_leaves_it_half_done()
    local a = Acts.new("towel", "Towel 1", vector.create(1, 0, 0), vector.create(0, 0, 0))
    run(a, Acts.STEP_TIME * a.steps + 0.1, false)
    assert(a.phase == "WORK" and Acts.at_spot(a))
    local w = Acts.step(a, 0.05, true)
    assert(w[1] == "abort" and a.phase == "ABORT" and not Acts.busy(a))
end

function T.every_kind_has_work_and_a_place_to_stand()
    for kind, k in Acts.KINDS do
        assert(k.work > 0.5 and k.work < 4, kind)
        assert(k.stand > 0.3 and k.stand < 0.8, kind)
    end
    local ok = pcall(Acts.new, "teleport", "x", vector.create(0, 0, 0))
    assert(not ok, "no act without a body to do it")
end

function T.directions_prefer_the_far_side()
    local d = Acts.directions(vector.create(1, 0, 0))
    assert(#d == 8)
    assert(d[1].x > 0.99, "away from him first")
    assert(d[8].x < -0.99, "his side last")
end

function T.verify_finds_a_consequence_without_its_act()
    local good = {
        { id = "act_begin", t = 10, kind = "door", name = "Mary's Door" },
        { id = "act", t = 12, kind = "door", name = "Mary's Door" },
        { id = "act_done", t = 13.4, kind = "door", name = "Mary's Door" },
        { id = "consequence", t = 13.4, kind = "door", name = "Mary's Door" },
        { id = "act_done", t = 40, kind = "towel", name = "Towel 2" },
        { id = "consequence", t = 41.5, kind = "towel", name = "Towel 2" },
    }
    assert(#Acts.verify(good) == 0)
    local bad = {
        { id = "act_done", t = 10, kind = "door", name = "Mary's Door" },
        { id = "consequence", t = 20, kind = "door", name = "Mary's Door" },    -- too late
        { id = "act_done", t = 30, kind = "door", name = "Paul's Door" },
        { id = "consequence", t = 30.5, kind = "door", name = "Bathroom Door" }, -- wrong thing
        { id = "consequence", t = 50, kind = "tap", name = "Bathroom Tap" },     -- no act at all
        { id = "act_abort", t = 59, kind = "tv", name = "Zenith TV" },
        { id = "consequence", t = 60, kind = "tv", name = "Zenith TV" },         -- the act was not finished
    }
    assert(#Acts.verify(bad) == 4, tostring(#Acts.verify(bad)))
end

return T
