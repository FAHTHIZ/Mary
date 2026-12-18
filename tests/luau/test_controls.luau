-- Touch controls (scripts/controls.luau, PRODUCTION_BIBLE §9.3). Pure: Touch.step only.
local C = require("scripts/controls")
local T0 = C.Touch
local T = {}

local function run(t, frames, aspect)
    -- frames: list of { now, touches }
    for _, f in frames do T0.step(t, f[2], aspect or 2, f[1]) end
    return t
end

function T.left_thumb_is_a_floating_stick_and_hurries_past_its_edge()
    local t = T0.new()
    run(t, { { 0, { { x = 0.2, y = 0.6, id = 1 } } }, { 0.1, { { x = 0.2, y = 0.6 - 0.045, id = 1 } } } })
    assert(t.stick.y > 0.45 and t.stick.y < 0.55, "half-way up is half forward")
    assert(not t.held.hurry)
    run(t, { { 0.2, { { x = 0.2, y = 0.6 - 0.2, id = 1 } } } })
    assert(math.abs(vector.magnitude(t.stick) - 1) < 1e-4 and t.held.hurry)
    run(t, { { 0.3, {} } })
    assert(vector.magnitude(t.stick) == 0 and not t.held.hurry)
end

function T.right_tap_interacts_and_drag_looks()
    local t = T0.new()
    run(t, { { 0, { { x = 0.7, y = 0.5, id = 2 } } }, { 0.1, {} } })
    assert(t.pressed.interact)
    t = T0.new()
    run(t, { { 0, { { x = 0.7, y = 0.5, id = 2 } } }, { 0.05, { { x = 0.75, y = 0.5, id = 2 } } } })
    assert(t.look.x < 0, "dragging right turns right (yaw goes down)")
    run(t, { { 0.5, {} } })
    assert(not t.pressed.interact, "a drag is not a tap")
end

function T.long_press_is_hold_until_lifted()
    local t = T0.new()
    run(t, { { 0, { { x = 0.8, y = 0.5, id = 3 } } }, { 0.5, { { x = 0.8, y = 0.5, id = 3 } } } })
    assert(t.held.hold)
    run(t, { { 0.9, { { x = 0.85, y = 0.5, id = 3 } } } })
    assert(t.held.hold, "moving while holding keeps it (the hand mirror)")
    run(t, { { 1.0, {} } })
    assert(not t.held.hold and not t.pressed.interact)
end

function T.two_fingers_right_is_speak_with_a_release()
    local t = T0.new()
    run(t, { { 0, { { x = 0.7, y = 0.5, id = 1 }, { x = 0.8, y = 0.5, id = 2 } } } })
    assert(t.pressed.speak and t.held.speak and not t.held.hold)
    run(t, { { 0.6, { { x = 0.7, y = 0.5, id = 1 } } } })
    assert(t.released.speak)
    run(t, { { 0.7, {} } })
    assert(not t.pressed.interact, "the fingers of a speak are not taps")
end

function T.double_tap_left_crouches_and_flick_down_looks_back()
    local t = T0.new()
    run(t, { { 0, { { x = 0.2, y = 0.5, id = 1 } } }, { 0.1, {} },
             { 0.2, { { x = 0.2, y = 0.5, id = 4 } } }, { 0.3, {} } })
    assert(t.pressed.crouch)
    t = T0.new()
    run(t, { { 0, { { x = 0.7, y = 0.3, id = 5 } } }, { 0.1, { { x = 0.7, y = 0.5, id = 5 } } }, { 0.15, {} } })
    assert(t.held.look_back and not t.pressed.interact)
    run(t, { { 1.5, {} } })
    assert(not t.held.look_back)
end

function T.two_fingers_left_is_the_flashlight_once()
    local t = T0.new()
    run(t, { { 0, { { x = 0.1, y = 0.5, id = 1 }, { x = 0.3, y = 0.5, id = 2 } } } })
    assert(t.pressed.flashlight)
    run(t, { { 0.1, { { x = 0.1, y = 0.5, id = 1 }, { x = 0.3, y = 0.5, id = 2 } } } })
    assert(not t.pressed.flashlight)
end

function T.three_fingers_pause_once_and_are_not_taps()
    local t = T0.new()
    local three = { { x = 0.2, y = 0.5, id = 1 }, { x = 0.7, y = 0.5, id = 2 }, { x = 0.8, y = 0.4, id = 3 } }
    run(t, { { 0, three } })
    assert(t.pressed.pause, "three fingers pause")
    run(t, { { 0.05, three } })
    assert(not t.pressed.pause, "only once while they stay down")
    run(t, { { 0.1, {} } })
    assert(not t.pressed.interact and not t.pressed.crouch, "the fingers of a pause are not taps")
    run(t, { { 1.0, three } })
    assert(t.pressed.pause, "and again to return")
end

function T.tap_then_hold_is_interact_held()
    local t = T0.new()
    run(t, { { 0, { { x = 0.7, y = 0.5, id = 1 } } }, { 0.1, {} } })
    assert(t.pressed.interact, "the first tap is a tap")
    run(t, { { 0.2, { { x = 0.7, y = 0.5, id = 2 } } } })
    run(t, { { 1.5, { { x = 0.7, y = 0.5, id = 2 } } } })
    assert(t.held.interact, "the second press is Interact held")
    assert(not t.held.hold, "and not Hold")
    run(t, { { 1.6, {} } })
    assert(t.released.interact and not t.pressed.interact and not t.held.interact)
end

function T.a_long_press_alone_is_still_hold()
    local t = T0.new()
    run(t, { { 0, { { x = 0.7, y = 0.5, id = 1 } } }, { 1.0, { { x = 0.7, y = 0.5, id = 1 } } } })
    assert(t.held.hold and not t.held.interact)
end

return T
