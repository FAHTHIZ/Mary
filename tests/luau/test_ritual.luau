-- The VOID ritual's rules (scripts/ritual.luau) and its isolation from the six endings.
local R = require("scripts/ritual")
local S = require("scripts/state")
local Endings = require("scripts/endings")
local T = {}

-- He turns on the spot at (cx, cz), pouring: points on a circle of the pour radius, from angle
-- a0 through `sweep` degrees, `step` degrees at a time.
local function turn(t, cx, cz, a0, sweep, step, r)
    r = r or R.POUR_AHEAD
    local a = a0
    local n = math.floor(math.abs(sweep) / step)
    for _ = 0, n do
        local x, z = cx + r * math.cos(math.rad(a)), cz + r * math.sin(math.rad(a))
        if R.wants(t, x, z) then R.add(t, x, z) end
        a += step * (if sweep < 0 then -1 else 1)
    end
end

function T.a_full_turn_on_the_spot_closes_a_ring_round_him()
    local t = R.new_trail()
    turn(t, 5.5, 3.3, 0, 300, 2)
    assert(R.closed(t, 5.5, 3.3) == nil, "five sixths of a turn is not a ring")
    turn(t, 5.5, 3.3, 302, 70, 2)   -- on past the start: the ends overlap
    local i, j = R.closed(t, 5.5, 3.3)
    assert(i and j, "a full turn and a little more closes it")
    local ring = R.ring(t, i, j)
    assert(R.inside(ring, 5.5, 3.3))
    assert(R.inside(ring, 5.6, 3.25), "he can shift his feet")
    assert(not R.inside(ring, 6.2, 3.3), "stepping over it is leaving it")
end

function T.either_direction()
    local t = R.new_trail()
    turn(t, 0, 0, 90, -380, 3)
    assert(R.closed(t, 0, 0))
end

function T.a_visible_gap_is_not_a_ring()
    local t = R.new_trail()
    turn(t, 0, 0, 0, 170, 2)
    R.lift(t)                       -- he let go of Hold
    turn(t, 0, 0, 200, 200, 2)      -- and went on from further round: a 30-degree gap
    assert(R.closed(t, 0, 0) == nil)
end

function T.a_quick_swing_is_filled_in_but_a_jump_is_a_gap()
    local t = R.new_trail()
    R.add(t, 0, 0)
    R.add(t, 0.15, 0)               -- 15 cm in one frame: filled with grains
    assert(#t.pts >= 3)
    local s = t.stroke
    R.add(t, 0.5, 0)                -- 35 cm: a gap
    assert(t.stroke == s + 1)
end

function T.not_round_him_is_not_a_ring()
    local t = R.new_trail()
    turn(t, 2, 2, 0, 380, 2)        -- a ring, but drawn round a point two metres away
    assert(R.closed(t, 0, 0) == nil)
    local t2 = R.new_trail()
    turn(t2, 0, 0, 0, 380, 2, 0.2)  -- too tight: the salt is under his own feet
    assert(R.closed(t2, 0, 0) == nil)
    local t3 = R.new_trail()
    turn(t3, 0, 0, 0, 380, 1, 1.6)  -- round the whole room is not round him
    assert(R.closed(t3, 0, 0) == nil)
end

function T.the_canister_runs_out()
    local t = R.new_trail()
    for k = 1, R.CAPACITY + 50 do
        local x = k * R.STEP * 1.01
        if R.wants(t, x, 0) then R.add(t, x, 0) end
    end
    assert(t.poured == R.CAPACITY)
end

function T.window_is_stage_five_and_leaves_room_for_the_wait_and_the_dark()
    assert(R.OPEN == S.at(3, 2))
    assert(R.LATEST + R.WAIT + R.DARK < S.at(3, 10), "complete before the 3:10 verdict")
    assert(R.LATEST == S.at(3, 4, 49))
    assert(R.WAIT == 300 and R.DARK == 10)
    assert(R.eligible(true, "pauls_room", S.at(3, 2)))
    assert(R.eligible(true, "pauls_room", R.LATEST))
    assert(not R.eligible(true, "pauls_room", R.LATEST + 1), "too late: it could not finish by 3:10")
    assert(not R.eligible(true, "pauls_room", S.at(3, 1, 59)), "not before Stage V")
    assert(not R.eligible(false, "pauls_room", S.at(3, 3)), "only with all eight")
    assert(not R.eligible(true, "marys_room", S.at(3, 3)), "only in his room")
end

function T.the_darkening_is_smooth_and_exactly_ten_seconds()
    assert(R.dark(0) == 0 and R.dark(R.DARK) == 1 and R.dark(R.DARK + 5) == 1)
    local last = -1
    for k = 0, 100 do
        local f = R.dark(k / 10)
        assert(f >= last)
        last = f
    end
    assert(math.abs(R.dark(5) - 0.5) < 1e-9)
end

function T.void_is_never_resolved_and_not_one_of_the_six()
    for _, e in Endings.ALL do assert(e ~= "VOID") end
    assert(#Endings.ALL == 6)
    assert(Endings.SECRET[1] == "VOID")
    assert(Endings.script("VOID"), "it has a script")
    local cases = {
        { enough = true }, { looking_at_mirror = true, gaze = 90 }, { lost_alone = true }, { room = "pauls_room" },
        { room = "marys_room", holding_hand = true, looking_at_face = true, tenderness = 80, gaze = 10 },
        { room = "marys_room" }, { room = "void" },
    }
    for _, c in cases do assert(Endings.resolve(c) ~= "VOID") end
    for _, e in Endings.ALL do assert(Endings.script(e), e) end
end

function T.void_script_ends_in_the_card_and_credits_and_never_injures()
    local steps = Endings.script("VOID")
    assert(steps[#steps].kind == "credits")
    local card, dev = nil, {}
    for _, st in steps do
        if st.kind == "card" then card = st end
        if st.kind == "dev" then dev[st.pose] = true end
        assert(st.kind ~= "mary_dies", "VOID is out of the world: it does not stage her death")
    end
    assert(card and card.text == "AN EVIL BANANA PRODUCTION" and card.sub == "Thanks for finding us.")
    for pose in dev do
        assert(pose == "typing" or pose == "rubbing" or pose == "slumped" or pose == "noticing" or pose == "looking")
    end
end

return T
