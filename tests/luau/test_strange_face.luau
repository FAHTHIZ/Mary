-- The Strange Face (scripts/strange_face.luau, GAME_DESIGN 6.2).
local SF = require("scripts/strange_face")
local T = {}

local function run(st, secs, c)
    local bonus = 0
    for _ = 1, math.floor(secs / 0.1 + 0.5) do
        local ev = SF.step(st, 0.1, c)
        bonus += ev.bonus or 0
    end
    return bonus
end

local DARK3 = { looking = true, lux = 0.4, stage = 3, gaze = 10 }

function T.phases_follow_the_design_table()
    assert(SF.phase(5) == "normal" and SF.phase(25) == "drift" and SF.phase(45) == "swim")
    assert(SF.phase(65) == "walter" and SF.phase(80) == "mother" and SF.phase(95) == "none")
end

function T.it_runs_only_in_the_dark_while_looking()
    local st = SF.new()
    run(st, 10, { looking = true, lux = 5, stage = 3 })
    assert(st.t == 0)
    run(st, 10, DARK3)
    assert(math.abs(st.t - 10) < 0.01)
end

function T.looking_away_halves_it_then_it_leaks()
    local st = SF.new()
    run(st, 30, DARK3)
    SF.step(st, 0.1, { looking = false, lux = 0.4, stage = 3 })
    assert(math.abs(st.t - 15) < 0.1, st.t)
    run(st, 5, { looking = false })
    assert(st.t < 10.2 and st.t > 9.8, st.t)
end

function T.the_torch_kills_it()
    local st = SF.new()
    run(st, 50, DARK3)
    SF.step(st, 0.1, { looking = true, lux = 0.4, stage = 3, torch = true })
    assert(st.t == 0)
end

function T.before_stage_three_it_stops_at_the_swim_unless_gaze_is_high()
    local st = SF.new()
    run(st, 120, { looking = true, lux = 0.2, stage = 2, gaze = 50 })
    assert(st.t == SF.CAP and SF.phase(st.t) == "walter" and SF.look(st.t).walter == 0)
    local hi = SF.new()
    run(hi, 120, { looking = true, lux = 0.2, stage = 2, gaze = 51 })
    assert(hi.t > 100)
end

function T.staying_the_whole_way_pays_gaze_once()
    local st = SF.new()
    assert(run(st, 200, DARK3) == SF.BONUS)
    run(st, 10, { looking = false })
    assert(run(st, 200, DARK3) == 0)
end

function T.the_faces_come_in_order()
    local n = SF.look(10)
    assert(n.drift == 0 and n.walter == 0 and n.mother == 0 and n.no_eyes == 0 and n.turn == 0)
    assert(SF.look(35).drift == 1 and math.abs(SF.look(45).grey - 0.05) < 1e-6)
    assert(SF.look(50).swim == 1 and SF.look(50).walter == 0)
    assert(math.abs(SF.look(70).walter - 0.3) < 1e-6 and SF.look(70).mother == 0)
    local m = SF.look(85)
    assert(m.mother == 1 and m.walter == 0 and m.no_eyes == 0)
    local z = SF.look(120)
    assert(z.no_eyes == 1 and z.turn == 1)
end

function T.regard_steers_the_faces()
    assert(math.abs(SF.look(85, "him").walter - 1) < 1e-6 and SF.look(85, "him").mother == 0)
    assert(math.abs(SF.look(70, "her").mother - 0.3) < 1e-6 and SF.look(70, "her").walter == 0)
    assert(SF.look(85, "glass").mother == 1)
end

function T.weights_are_bounded_and_the_eyes_close_at_the_end()
    for _, t in { 0, 25, 45, 70, 85, 120 } do
        for k, v in SF.weights(SF.look(t), t * 1.7) do assert(v >= 0 and v <= 1, k) end
    end
    local w = SF.weights(SF.look(120), 3)
    assert(w.strangeNoEyes == 1 and w.eyeBlinkLeft == 1 and w.eyeBlinkRight == 1)
    local quiet = SF.weights(SF.look(5), 3)
    for k, v in quiet do assert(v == 0, k) end
end

function T.the_head_turns_behind_itself()
    local pos, fwd = vector.create(0, 1.7, 0), vector.create(0, 0, -1)
    assert(SF.turn_target(pos, fwd, 0) == nil)
    local p = SF.turn_target(pos, fwd, 1)
    assert(p.z > 0.5 and p.x < -0.5, "behind and over the left shoulder")
end

return T
