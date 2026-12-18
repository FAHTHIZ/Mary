-- The toy on the title screen: Paul's four-light memory game from 1978, still in his room.
-- The toy plays a sequence of lights and tones; the player repeats it; each round adds one.
-- On the back, a strip of masking tape in his mother's hand: "PALKO 14". Matching it is the
-- only thing that happens: the toy's last tone of that round is not the toy's.
--
-- Pure logic (no scene, no audio): the title screen (scripts/boot.luau) draws the lights and
-- plays the sounds from the events `Toy.step` returns. Tested in tests/luau/test_toy.luau.
local Toy = {}

Toy.RECORD = 14          -- the tape on the back
Toy.TIMEOUT = 3.0        -- seconds to press the next light before the toy gives up
Toy.ROUND_PAUSE = 0.8    -- between the player's last press and the next playback
Toy.PRESS_LIT = 0.22     -- how long a pressed light stays on
Toy.FAIL_TIME = 1.4      -- the buzz, then the toy waits

-- A light's on time in playback: brisk, then faster as it grows, never under 0.2 s.
function Toy.on_time(len)
    return math.max(0.2, 0.45 - 0.018 * (len - 1))
end
Toy.GAP = 0.12

-- Deterministic pseudo-random lights (a 31-bit LCG), so tests and replays agree.
local function next_light(g)
    g.rng = (g.rng * 1103515245 + 12345) % 2147483648
    return (g.rng // 65536) % 4 + 1
end

function Toy.new(seed, best)
    return { rng = (seed or 1) % 2147483648, seq = {}, phase = "idle", t = 0, i = 0, lit = nil,
             score = 0, best = best or 0, heard = false }
end

-- Start a game (any light pressed while idle, or the Start row).
function Toy.start(g)
    g.seq = { next_light(g) }
    g.score = 0
    g.phase = "pause"
    g.t = Toy.ROUND_PAUSE
    g.i = 0
    g.lit = nil
    g.heard = false
end

-- One frame. press: 1..4 or nil. Returns a list of events:
--   { "tone", n }      light n sounds (playback or a correct press)
--   { "voice", n }     light n lights, but what sounds is not the toy (once, at the record)
--   { "buzz" }         wrong light or too slow
--   { "round", len }   the player repeated a sequence of len
--   { "best", score }  a new best score
function Toy.step(g, dt, press)
    local ev = {}
    if g.phase == "idle" or g.phase == "over" then
        if press then Toy.start(g) end
        return ev
    end
    g.t -= dt
    if g.phase == "pause" then
        if g.t <= 0 then
            g.phase, g.i = "show", 0
            g.t = 0
        end
    end
    if g.phase == "show" then
        if g.t <= 0 then
            if g.lit then
                -- light off, gap
                g.lit = nil
                g.t += Toy.GAP
                if g.i >= #g.seq then
                    g.phase, g.i, g.t = "input", 0, Toy.TIMEOUT
                end
            else
                g.i += 1
                g.lit = g.seq[g.i]
                g.t += Toy.on_time(#g.seq)
                -- The record round: its last light is not answered by the toy's own tone.
                if #g.seq == Toy.RECORD and g.i == #g.seq and not g.heard then
                    g.heard = true
                    table.insert(ev, { "voice", g.lit })
                else
                    table.insert(ev, { "tone", g.lit })
                end
            end
        end
        return ev   -- presses during playback are ignored, as on the real toy
    end
    if g.phase == "input" then
        if g.lit and g.t < Toy.TIMEOUT - Toy.PRESS_LIT then g.lit = nil end
        if press then
            g.i += 1
            if press == g.seq[g.i] then
                g.lit = press
                g.t = Toy.TIMEOUT
                table.insert(ev, { "tone", press })
                if g.i == #g.seq then
                    g.score = #g.seq
                    table.insert(ev, { "round", g.score })
                    if g.score > g.best then
                        g.best = g.score
                        table.insert(ev, { "best", g.best })
                    end
                    table.insert(g.seq, next_light(g))
                    g.phase, g.t = "pause", Toy.ROUND_PAUSE
                end
            else
                g.lit = nil
                g.phase, g.t = "fail", Toy.FAIL_TIME
                table.insert(ev, { "buzz" })
            end
        elseif g.t <= 0 then
            g.lit = nil
            g.phase, g.t = "fail", Toy.FAIL_TIME
            table.insert(ev, { "buzz" })
        end
        return ev
    end
    if g.phase == "fail" then
        if g.t <= 0 then g.phase = "over" end
    end
    return ev
end

-- The line under the toy.
function Toy.caption(g)
    if g.phase == "idle" then return "Press any light to play." end
    if g.phase == "over" then
        return string.format("%d.  Press any light to play again.", g.score)
    end
    if g.phase == "input" then return "Your turn." end
    if g.phase == "fail" then return "" end
    return "Watch."
end

-- The tape on the back, and the player's best beside it.
function Toy.tape(g)
    if g.best > 0 then return string.format("PALKO %d        You %d", Toy.RECORD, g.best) end
    return string.format("PALKO %d", Toy.RECORD)
end

return Toy
