-- The memory toy on the title screen (scripts/toy.luau).
local Toy = require("scripts/toy")
local T = {}

-- Run the toy until it asks for input, collecting the lights it played.
local function watch(g)
    local played, voices = {}, {}
    for _ = 1, 100000 do
        if g.phase == "input" then break end
        for _, e in Toy.step(g, 0.01, nil) do
            if e[1] == "tone" then table.insert(played, e[2]) end
            if e[1] == "voice" then table.insert(played, e[2]); table.insert(voices, e[2]) end
        end
    end
    assert(g.phase == "input", "playback ends in the player's turn")
    return played, voices
end

local function answer(g, lights)
    local ev = {}
    for _, n in lights do
        for _, e in Toy.step(g, 0.05, n) do table.insert(ev, e) end
        Toy.step(g, 0.05, nil)
    end
    return ev
end

function T.idle_until_a_light_is_pressed()
    local g = Toy.new(7)
    assert(#Toy.step(g, 1, nil) == 0 and g.phase == "idle")
    Toy.step(g, 0.01, 3)
    assert(g.phase == "pause" and #g.seq == 1)
end

function T.repeat_grows_the_sequence_by_one()
    local g = Toy.new(42)
    Toy.step(g, 0.01, 1)
    for round = 1, 6 do
        local played = watch(g)
        assert(#played == round, "round " .. round .. " plays " .. round .. " lights")
        for i, n in played do assert(n == g.seq[i]) end
        local ev = answer(g, played)
        local got = false
        for _, e in ev do if e[1] == "round" and e[2] == round then got = true end end
        assert(got, "the round is reported")
    end
    assert(g.score == 6 and g.best == 6)
end

function T.a_wrong_light_buzzes_and_ends_the_game()
    local g = Toy.new(5)
    Toy.step(g, 0.01, 1)
    local played = watch(g)
    local wrong = played[1] % 4 + 1
    local ev = Toy.step(g, 0.01, wrong)
    assert(ev[1][1] == "buzz" and g.phase == "fail")
    for _ = 1, 200 do Toy.step(g, 0.01, nil) end
    assert(g.phase == "over" and g.score == 0)
    assert(string.find(Toy.caption(g), "again", 1, true))
end

function T.too_slow_buzzes()
    local g = Toy.new(9)
    Toy.step(g, 0.01, 2)
    watch(g)
    local buzzed = false
    for _ = 1, 400 do
        for _, e in Toy.step(g, 0.01, nil) do if e[1] == "buzz" then buzzed = true end end
    end
    assert(buzzed, "no press within the timeout")
end

function T.presses_during_playback_are_ignored()
    local g = Toy.new(11)
    Toy.step(g, 0.01, 1)
    for _ = 1, 5 do Toy.step(g, 0.2, 4) end
    assert(g.phase ~= "fail" and g.phase ~= "over")
end

function T.the_record_round_ends_on_a_voice_once()
    local g = Toy.new(3)
    Toy.step(g, 0.01, 1)
    local voices_total = 0
    for round = 1, Toy.RECORD + 1 do
        local played, voices = watch(g)
        voices_total += #voices
        if round == Toy.RECORD then
            assert(#voices == 1 and voices[1] == played[#played], "the last light of the record round")
        else
            assert(#voices == 0, "no voice in round " .. round)
        end
        answer(g, played)
    end
    assert(voices_total == 1)
    assert(g.best == Toy.RECORD + 1)
    assert(string.find(Toy.tape(g), "You " .. (Toy.RECORD + 1), 1, true))
end

function T.playback_speeds_up_but_stays_readable()
    assert(Toy.on_time(1) > Toy.on_time(10))
    assert(Toy.on_time(100) >= 0.2)
end

function T.same_seed_same_game()
    local a, b = Toy.new(77), Toy.new(77)
    Toy.start(a); Toy.start(b)
    for _ = 1, 10 do
        table.insert(a.seq, 0); table.insert(b.seq, 0)
    end
    assert(a.seq[1] == b.seq[1])
end

return T
