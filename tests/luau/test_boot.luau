-- The title screen's input mapping (scripts/boot.luau): taps on rows and on the toy's lights,
-- and directions as toy presses.
local Boot = require("scripts/boot")
local T = {}

local function p(x, y) return vector.create(x, y, 0) end

function T.title_rows_are_tappable()
    for i, y in Boot.TITLE_Y do
        assert(Boot.row_at(0.5 + y / Boot.REF_H, Boot.TITLE_Y) == i, "title row " .. i)
    end
    assert(Boot.row_at(0.5 + 20 / Boot.REF_H, Boot.TITLE_Y) == nil, "between rows is nothing")
    -- The pre-night rows still default.
    assert(Boot.row_at(0.5 + Boot.ROW_Y[1] / Boot.REF_H) == 1)
end

function T.option_rows_start_with_the_tab_line()
    assert(#Boot.OPT_Y == 9)
    assert(Boot.row_at(0.5 - 220 / Boot.REF_H, Boot.OPT_Y) == 1, "tab line")
    assert(Boot.row_at(0.5 - 170 / Boot.REF_H, Boot.OPT_Y) == 2, "first option row")
end

function T.toy_lights_tap_at_any_aspect()
    for _, aspect in { 16 / 9, 4 / 3, 20 / 9 } do
        for i, c in Boot.TOY_XY do
            local tap = p(0.5 + c[1] / (Boot.REF_H * aspect), 0.5 + c[2] / Boot.REF_H)
            assert(Boot.toy_light_at(tap, aspect) == i, "light " .. i .. " at aspect " .. aspect)
        end
        assert(Boot.toy_light_at(p(0.5, 0.5 - 40 / Boot.REF_H), aspect) == nil, "the centre is no light")
    end
end

function T.a_push_is_one_press()
    local b = setmetatable({}, { __index = Boot })
    assert(b:toy_press(p(0, 1)) == 1, "up")
    assert(b:toy_press(p(0, 1)) == nil, "held is not a second press")
    assert(b:toy_press(p(0, 0)) == nil)
    assert(b:toy_press(p(1, 0)) == 2, "right")
    assert(b:toy_press(p(0, -1)) == 3, "down")
    assert(b:toy_press(p(-1, 0)) == 4, "left")
end

return T
