-- Zuzana's hand mirror (scripts/hand_mirror.luau) and the hat boxes that hold it.
local H = require("scripts/hand_mirror")
local B = require("scripts/hat_boxes")
local T = {}

function T.raised_only_with_it_and_free_hands_away_from_her()
    assert(H.wanted(true, true, false, false, nil, "free"))
    assert(not H.wanted(false, true, false, false, nil, "free"), "not found yet")
    assert(not H.wanted(true, false, false, false, nil, "free"), "not holding")
    assert(not H.wanted(true, true, true, false, nil, "free"), "holding her hand")
    assert(not H.wanted(true, true, false, true, nil, "free"), "at her: Hold is her hand")
    assert(not H.wanted(true, true, false, false, "Towel (a face)", "free"), "a towel in his hand")
    assert(not H.wanted(true, true, false, false, nil, "none"), "asleep")
    assert(H.wanted(true, true, false, false, nil, "look"), "paralysed, the arm is already up")
end

function T.rises_from_below_the_view_to_the_left()
    local low, up = H.local_position(0), H.local_position(1)
    assert(low.y < -0.4, "out of view lowered")
    assert(up.x < 0 and up.z < 0 and up.y > low.y, "raised: left of and in front of the eye")
    local mid = H.local_position(0.5)
    assert(mid.y > low.y and mid.y < up.y)
end

function T.the_third_hat_box_holds_it()
    assert(#B.LINES == 3 and string.find(B.LINES[3], "mirror", 1, true))
end

return T
