-- The storm (scripts/storm.luau).
local Storm = require("scripts/storm")
local T = {}

local function run(seconds, dt, ctx_fn)
    local s = Storm.new(7)
    local out = {}
    local t = 0
    while t < seconds do
        for _, e in Storm.step(s, dt, ctx_fn and ctx_fn(t) or { clock = t }) do
            e.at = t
            table.insert(out, e)
        end
        t += dt
    end
    return s, out
end

function T.thunder_follows_light_at_the_speed_of_sound()
    assert(math.abs(Storm.thunder_delay(343) - 1) < 1e-6)
    assert(math.abs(Storm.thunder_delay(1800) - 5.248) < 0.01)
end

function T.the_cell_passes_only_between_2_10_and_2_55()
    assert(Storm.cell_distance(5 * 60) == nil)
    assert(Storm.cell_distance(70 * 60) == nil)
    local near = math.huge
    for t = Storm.CELL_FROM, Storm.CELL_TO, 10 do near = math.min(near, Storm.cell_distance(t)) end
    assert(near <= Storm.CELL_NEAR + 1, "comes overhead: " .. near)
end

function T.strikes_happen_and_none_outside_the_cell()
    local _, out = run(72 * 60, 0.5)
    local flashes = 0
    for _, e in out do
        if e.kind == "flash" then
            flashes += 1
            assert(e.at >= Storm.CELL_FROM - 1 and e.at <= Storm.CELL_TO + 1, "flash at " .. e.at)
        end
    end
    assert(flashes >= 20 and flashes <= 90, "a believable cell: " .. flashes)
end

function T.no_thunder_during_a_peak_or_right_after_a_scare()
    local s = Storm.new(1)
    assert(not Storm.thunder_allowed(s, { state = "PEAK" }))
    s.t = 100
    Storm.scare(s)
    s.t = 110
    assert(not Storm.thunder_allowed(s, {}))
    s.t = 130
    assert(Storm.thunder_allowed(s, {}))
end

function T.rain_never_leaves_its_range_and_gusts_vary()
    local s, out = run(30 * 60, 0.5)
    assert(s.rain >= 0 and s.rain <= 1 and s.wind >= 0 and s.wind <= 1)
    local gusts = {}
    for _, e in out do if e.kind == "gust" then table.insert(gusts, e.strength) end end
    assert(#gusts >= 20, "gusts: " .. #gusts)
    local lo, hi = 1, 0
    for _, g in gusts do lo = math.min(lo, g); hi = math.max(hi, g) end
    assert(hi - lo > 0.3, "gusts are not all the same")
end

function T.no_clip_repeats_within_two()
    local s = Storm.new(3)
    local pool = { "a", "b", "c", "d" }
    local prev = {}
    for i = 1, 60 do
        local c = Storm.pick(s, "x", pool)
        assert(c ~= prev[1] and c ~= prev[2], "repeat at " .. i)
        prev = { c, prev[1] }
    end
end

function T.save_and_load_keep_the_schedule()
    local s = Storm.new(11)
    for _ = 1, 200 do Storm.step(s, 0.5, { clock = 900 }) end
    local d = Storm.save(s)
    local r = Storm.load(d)
    assert(r.seed == s.seed and r.next_strike == s.next_strike)
end

function T.lightning_opens_every_window()
    local s = Storm.new(2)
    s.flash = 1
    assert(Storm.outside_lux(s) >= 300)
end

return T
