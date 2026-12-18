-- Director pacing machine (design/GAME_DESIGN.md section 23).
local Pacing = require("scripts/pacing")
local T = {}

local function run(p, seconds, ctx, dt)
    dt = dt or 0.1
    for _ = 1, math.floor(seconds / dt + 0.5) do Pacing.step(p, dt, ctx) end
end

function T.starts_in_build()
    local p = Pacing.new(1)
    assert(p.state == "BUILD" and p.tension == 0)
    assert(Pacing.may_start(p))
end

function T.build_drifts_up_toward_drive_but_not_past_it()
    local p = Pacing.new(1)
    run(p, 60, { stage = 2, drive = 0.5 })
    assert(p.tension > 0.3 and p.tension <= 0.5, "tension " .. p.tension)
    assert(p.state == "BUILD")
end

function T.big_event_peaks_then_fades_then_relaxes_then_builds()
    local p = Pacing.new(3)
    run(p, 30, { stage = 3, drive = 0.6 })
    Pacing.bump(p, "huge")       -- witnessed: +0.4 on top of ~0.32
    Pacing.bump(p, "medium")
    assert(p.state == "PEAK", "state " .. p.state)
    assert(not Pacing.may_start(p), "no new events at the peak")
    assert(p.peak_length >= 3 and p.peak_length <= 5)
    run(p, 5.1, { stage = 3, drive = 0.6 })
    assert(p.state == "FADE", "state after peak " .. p.state)
    -- Tension above 0.55 keeps FADE; decay 0.02/s brings it down (about 18 s from 0.92).
    local faded = 0
    while p.state == "FADE" and faded < 60 do Pacing.step(p, 0.1, { stage = 3, drive = 0.6 }); faded += 0.1 end
    assert(p.state == "RELAX", "state " .. p.state .. " tension " .. p.tension)
    assert(faded > 15 and faded < 22, "fade took " .. faded)
    run(p, 29.5, { stage = 3, drive = 0.6 })
    assert(p.state == "RELAX", "relax lasts 30 s after Stage II")
    run(p, 0.6, { stage = 3, drive = 0.6 })
    assert(p.state == "BUILD")
    assert(p.history[1] == "PEAK" and p.history[2] == "FADE" and p.history[3] == "RELAX" and p.history[4] == "BUILD")
end

function T.relax_is_longer_early_in_the_night()
    assert(Pacing.relax_length(1) == 45 and Pacing.relax_length(2) == 45)
    assert(Pacing.relax_length(3) == 30 and Pacing.relax_length(5) == 30)
end

function T.engagement_holds_tension_and_blocks_relax()
    local p = Pacing.new(1)
    Pacing.bump(p, "huge"); Pacing.bump(p, "huge"); Pacing.bump(p, "huge")
    run(p, 5.1, { stage = 4, drive = 0 })
    assert(p.state == "FADE")
    local t = p.tension
    run(p, 60, { stage = 4, drive = 0, engaged = true })
    assert(p.tension == t, "no decay while engaged")
    assert(p.state == "FADE", "no relax while engaged")
    run(p, 30, { stage = 4, drive = 0 })
    assert(p.state == "RELAX")
end

function T.fade_needs_a_natural_break()
    local p = Pacing.new(1)
    for _ = 1, 3 do Pacing.bump(p, "huge") end
    run(p, 5.1, { stage = 4, drive = 0 })
    assert(p.state == "FADE")
    p.tension = 0.5
    Pacing.bump(p, 0.01)          -- something just happened
    run(p, 3, { stage = 4, drive = 0 })
    assert(p.state == "FADE", "a bump 3 s ago is not a break")
    run(p, 4, { stage = 4, drive = 0 })
    assert(p.state == "RELAX")
end

function T.look_back_is_small()
    local p = Pacing.new(1)
    Pacing.look_back(p)
    assert(math.abs(p.tension - 0.05) < 1e-9)
end

function T.long_quiet_ends_in_one_fake_out()
    local p = Pacing.new(1)
    run(p, 89, { stage = 2, drive = 0.1 })
    assert(not Pacing.take_quiet_fakeout(p))
    run(p, 2, { stage = 2, drive = 0.1 })
    assert(Pacing.take_quiet_fakeout(p))
    assert(not Pacing.take_quiet_fakeout(p), "once")
end

function T.drive_matches_the_old_target()
    -- Stage 3, dark, Nerve 50, ten minutes since relief: 0.24 + 0.25 + 0.15 + 0.25 = 0.89.
    assert(math.abs(Pacing.drive(3, 0.5, 50, 600, false) - 0.89) < 1e-6)
    assert(math.abs(Pacing.drive(3, 0.5, 50, 600, true) - 0.74) < 1e-6)
    assert(Pacing.drive(1, 100, 100, 0, true) == 0)
end

function T.save_and_load_round_trip()
    local p = Pacing.new(9)
    for _ = 1, 3 do Pacing.bump(p, "huge") end
    run(p, 1, { stage = 3, drive = 0 })
    local q = Pacing.load(Pacing.save(p))
    assert(q.state == p.state and q.tension == p.tension and q.peak_length == p.peak_length)
    assert(q.time_in_state == p.time_in_state)
end

function T.peaks_are_deterministic_per_seed()
    local a, b = Pacing.new(5), Pacing.new(5)
    for _ = 1, 3 do Pacing.bump(a, "huge"); Pacing.bump(b, "huge") end
    assert(a.peak_length == b.peak_length)
end

function T.relax_windows_are_logged_for_telemetry()
    local log = {}
    Pacing.log_relax(log, "BUILD", "PEAK", 10, 0.9)        -- not RELAX: nothing
    assert(#log == 0)
    Pacing.log_relax(log, "FADE", "RELAX", 20, 0.5)
    Pacing.log_relax(log, "RELAX", "BUILD", 65, 0.1)
    assert(#log == 1 and log[1].t0 == 20 and log[1].t1 == 65)
    assert(log[1].tension0 == 0.5 and log[1].tension1 == 0.1)
    for i = 1, 70 do Pacing.log_relax(log, "FADE", "RELAX", i, 0) end
    assert(#log == 64)
end

return T
