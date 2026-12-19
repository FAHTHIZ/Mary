-- Last offices (research/08_DISTURBING_STUDY.md C14, ROADMAP G-29). Pure; tests/luau/test_last_offices.luau.
--
-- After the death beat, in every ending but ALONE (and the VOID, where she does not die), Paul
-- is at the bedside in real time and the game gives him the body back. Nothing is asked of him.
-- What he can do is what carers do, and every verb is optional:
--
--   eyes   Hold at her face: fingertips on the lids, 30 s of it. Let go early and they come up
--          again. Once closed they open by themselves, half, 40-90 s later, silently, looking
--          past his shoulder. He closes them again; they open once more. What keeps them shut
--          is a soft cloth and a small bag of rice laid over them (the rice is in the kitchen,
--          downstairs past the hall mirror). With the rice on, they stay closed.
--   jaw    Interact at her with a towel in his hand: rolled under her chin. Her mouth stays as
--          it is (mary_face.luau honours S.mary.jaw_supported).
--   wash   Interact at her with nothing in his hand: her face, her left hand, her right hand,
--          for Tess. Each one is 4 s of staying with her.
--
-- It ends when he sits down at the bedside (crouch, in her room) or at 3:25, and the ending's
-- own last images follow (Lorraine's 9:04 card). Until the death beat she has not been touched
-- by any of this; mary.luau reads lids() and looking() for her eyes and face.
local LO = {}

LO.CLOSE_SECONDS = 30
LO.SPRING_BACK = 3        -- seconds of progress lost per second when he lets go early
LO.REOPEN_MIN, LO.REOPEN_MAX = 40, 90
LO.REOPENS = 2            -- they open twice; after that they open again only without the rice
LO.DRIFT_SECONDS = 6      -- the lids come up this slowly
LO.HALF = 0.45            -- how closed "half open" is (eyeBlink weight)
LO.WASH_SECONDS = 4
LO.WASH = { "face", "left hand", "right hand" }
LO.END_CLOCK = 3 * 3600 + 25 * 60 - (1 * 3600 + 58 * 60)   -- S.clock counts from 1:58 (state.luau)

LO.SKIP = { ALONE = true, VOID = true }

function LO.applies(ending) return ending ~= nil and not LO.SKIP[ending] end

-- At death the eyes are not shut: they rest a little open (most do).
-- ending: SWEETHEART keeps one thing for the glass (see view()).
function LO.new(ending)
    return { glass = ending == "SWEETHEART", eyes = "half", lid = LO.HALF, progress = 0, reopen_at = nil, reopens = 0, t = 0,
             jaw = false, rice = false, washed = 0, washing = 0, done = false, why = nil }
end

-- How closed her lids are (0 open, 1 shut). Shut lids hide the eyes (the "Mary Lids" part).
function LO.lids(st) return st.lid end
function LO.shut(st) return st.eyes == "closed" end

-- Where the open eyes point: past him (Grip.past), never at him.
function LO.looking(st) if LO.shut(st) then return "closed" end return "past" end

-- What he sees, given whether he is looking into glass right now (S.looking_at_mirror).
-- SWEETHEART: closed in the room, open in every mirror. Whenever he sees her in a reflection her
-- eyes are open, and on him; turn round and they are shut, the way he left them.
-- -> lids (0..1 closed), looking ("closed" | "past" | "paul")
function LO.view(st, in_glass)
    if st.glass and in_glass and LO.shut(st) then return LO.HALF, "paul" end
    return st.lid, LO.looking(st)
end

local function lid_target(st)
    if st.eyes == "closed" then return 1 end
    if st.eyes == "closing" then return LO.HALF + (1 - LO.HALF) * math.min(1, st.progress / LO.CLOSE_SECONDS) end
    return LO.HALF
end

-- One frame. i: { dt, clock, at_face (looking at her face, in her room), hold, interact (pressed
--   at her), carrying ("towel" | "rice" | nil), sit (pressed crouch in her room), r (0..1 random,
--   used for the reopen delay) }
-- -> list of what happened: "closing", "let_go", "closed", "drift", "reopened", "jaw", "rice",
--   "need_closed", "wash:<part>", "washed", "end".
function LO.step(st, i)
    local out = {}
    if st.done then return out end
    local dt = i.dt or 0
    st.t += dt

    -- Interact: a towel is for her jaw, the rice for her eyes, empty hands wash her.
    if i.interact then
        if i.carrying == "towel" and not st.jaw then
            st.jaw = true
            table.insert(out, "jaw")
        elseif i.carrying == "rice" and not st.rice then
            if st.eyes == "closed" then
                st.rice = true
                st.reopen_at = nil
                table.insert(out, "rice")
            else
                table.insert(out, "need_closed")
            end
        elseif i.carrying == nil and st.washed < #LO.WASH and st.washing == 0 then
            st.washing = 0.001
        end
    end
    if st.washing > 0 then
        if i.at_face then
            st.washing += dt
            if st.washing >= LO.WASH_SECONDS then
                st.washing = 0
                st.washed += 1
                table.insert(out, "wash:" .. LO.WASH[st.washed])
                if st.washed == #LO.WASH then table.insert(out, "washed") end
            end
        else
            st.washing = 0     -- he stepped away: that one is not done
        end
    end

    -- Her eyes.
    if st.eyes == "half" or st.eyes == "closing" then
        if i.hold and i.at_face then
            if st.eyes == "half" then table.insert(out, "closing") end
            st.eyes = "closing"
            st.progress += dt
            if st.progress >= LO.CLOSE_SECONDS then
                st.eyes = "closed"
                st.progress = 0
                if not st.rice and st.reopens < LO.REOPENS then
                    st.reopen_at = st.t + LO.REOPEN_MIN + (LO.REOPEN_MAX - LO.REOPEN_MIN) * (i.r or 0.5)
                end
                table.insert(out, "closed")
            end
        elseif st.eyes == "closing" then
            st.progress = math.max(0, st.progress - LO.SPRING_BACK * dt)
            if st.progress == 0 then
                st.eyes = "half"
                table.insert(out, "let_go")
            end
        end
    elseif st.eyes == "closed" and st.reopen_at and st.t >= st.reopen_at then
        st.eyes = "drifting"
        st.reopen_at = nil
        st.reopens += 1
        table.insert(out, "drift")
    end
    -- The lids ease to where they are going; drifting open is slow and makes no sound.
    local want = lid_target(st)
    if st.eyes == "drifting" then
        st.lid = math.max(LO.HALF, st.lid - (1 - LO.HALF) / LO.DRIFT_SECONDS * dt)
        if st.lid <= LO.HALF then st.eyes = "half" table.insert(out, "reopened") end
    elseif st.eyes == "closed" then
        st.lid = 1
    else
        local k = math.min(1, dt * 6)
        st.lid += (want - st.lid) * k
        if math.abs(want - st.lid) < 1e-3 then st.lid = want end
    end

    if i.sit or (i.clock or 0) >= LO.END_CLOCK then
        st.done = true
        st.why = if i.sit then "sat" else "clock"
        table.insert(out, "end")
    end
    return out
end

-- What the caption says for each thing that happened (Voice.show), or nil for nothing.
LO.CAPTION = {
    closing = "Your fingertips on her eyelids. They are still warm.",
    let_go = nil,
    closed = "Her eyes are closed.",
    drift = nil,             -- silent; he notices, or he does not
    reopened = nil,
    jaw = "You roll the towel and set it under her chin.",
    rice = "A soft cloth, and the little bag of rice over it. They stay closed now.",
    need_closed = "Close her eyes first.",
    ["wash:face"] = "You wash her face. For Tess.",
    ["wash:left hand"] = "Her left hand. Every finger.",
    ["wash:right hand"] = "Her right hand, the one that held yours.",
    washed = nil,
}

-- The one line that says the scene is there to be had. Shown once, quietly, when it opens.
LO.OPEN = "There is no hurry now. Sit with her when you are ready."

return LO
