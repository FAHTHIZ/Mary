-- Every control Paul has, from keyboard and mouse, a gamepad, or a phone's screen
-- (design/PRODUCTION_BIBLE.md §9.3). VICTUS has no on-screen sticks; games read touches
-- (input.touch_count, input.touch). Nothing is drawn: there is nothing on screen that is not
-- the house. The touch layout:
--
--   left half    a floating move stick where the thumb lands; pushed past its edge he hurries
--                double tap: crouch          two-finger tap: flashlight
--   right half   drag to look              tap: Interact
--                long press: Hold (her hand, his breath, the hand mirror)
--                tap, then press and keep holding: Interact held (draw the dropper)
--                two-finger press: Speak (keep holding at her hand to hum)
--                a fast flick down: look back over the shoulder (held 1.2 s)
--   anywhere     three fingers: pause (and again to return)
--
-- Touch.step is pure (testable without a screen); Controls.* merges it with the engine's
-- input actions. Controls.update runs once per frame however many scripts call it.
local Controls = {}
local Touch = {}
Controls.Touch = Touch

Touch.SPLIT = 0.45          -- left part of the screen (fraction of width) is the stick
Touch.STICK_R = 0.09        -- stick radius, fraction of screen height
Touch.HURRY = 1.15          -- past the edge of the stick
Touch.TAP_T = 0.25          -- seconds
Touch.TAP_MOVE = 0.02       -- fraction of height
Touch.LONG_T = 0.45
Touch.DOUBLE_T = 0.35
Touch.LOOK_DEG = 140        -- degrees of yaw for a drag across the whole screen height
Touch.FLICK_DY = 0.12       -- fraction of height, downward, within TAP_T
Touch.BACK_HOLD = 1.2

function Touch.new()
    return { fingers = {}, held = {}, pressed = {}, released = {}, stick = vector.create(0, 0, 0),
             look = vector.create(0, 0, 0), last_left_tap = -99, back_until = -1, speak_on = false }
end

local function count(t) local n = 0 for _ in t do n += 1 end return n end

-- One frame. touches: list of { x, y, id } normalized to the window (0..1, y down), aspect:
-- width / height, now: seconds. Fills t.stick, t.look (yaw, pitch degrees this frame), and
-- t.held / t.pressed / t.released for the action names.
function Touch.step(t, touches, aspect, now)
    t.pressed, t.released = {}, {}
    t.look = vector.create(0, 0, 0)
    local seen = {}
    -- positions in height units, so a centimetre is the same both ways
    for _, f in touches do
        local x, y = f.x * aspect, f.y
        seen[f.id] = true
        local s = t.fingers[f.id]
        if not s then
            s = { x0 = x, y0 = y, x = x, y = y, t0 = now, left = f.x < Touch.SPLIT, moved = 0, long = false }
            -- Tap, then press and keep holding on the right: Interact held (the dropper).
            if not s.left and now - (t.last_right_tap or -99) < Touch.DOUBLE_T then
                s.ihold = true
                t.last_right_tap = -99
            end
            t.fingers[f.id] = s
        else
            if not s.left then
                t.look += vector.create(-(x - s.x) * Touch.LOOK_DEG, -(y - s.y) * Touch.LOOK_DEG, 0)
            end
            s.x, s.y = x, y
        end
        s.moved = math.max(s.moved, math.sqrt((x - s.x0) ^ 2 + (y - s.y0) ^ 2))
    end
    -- lifted fingers: taps, double taps, flicks
    for id, s in t.fingers do
        if not seen[id] then
            local dt = now - s.t0
            if s.left then
                if dt < Touch.TAP_T and s.moved < Touch.TAP_MOVE and not s.multi then
                    if now - t.last_left_tap < Touch.DOUBLE_T then
                        t.pressed.crouch = true
                        t.last_left_tap = -99
                    else
                        t.last_left_tap = now
                    end
                end
            else
                if dt < Touch.TAP_T and (s.y - s.y0) > Touch.FLICK_DY then
                    t.back_until = now + Touch.BACK_HOLD
                elseif s.ihold then
                    if t.ihold_on then t.released.interact = true end
                elseif dt < Touch.TAP_T and s.moved < Touch.TAP_MOVE and not s.multi then
                    t.pressed.interact = true
                    t.last_right_tap = now
                end
            end
            t.fingers[id] = nil
        end
    end
    -- what is down now
    local left, rights, lefts = nil, 0, 0
    for _, s in t.fingers do
        if s.left then
            lefts += 1
            if not left or s.t0 < left.t0 then left = s end
        else
            rights += 1
        end
    end
    if lefts >= 2 then
        for _, s in t.fingers do if s.left then s.multi = true end end
        if not t.flash_down then t.pressed.flashlight = true end
        t.flash_down = true
    else
        t.flash_down = false
    end
    if left and not left.multi then
        local v = vector.create((left.x - left.x0) / Touch.STICK_R, -(left.y - left.y0) / Touch.STICK_R, 0)
        local m = vector.magnitude(v)
        t.held.hurry = m > Touch.HURRY or nil
        if m > 1 then v = v / m end
        t.stick = v
    else
        t.stick = vector.create(0, 0, 0)
        t.held.hurry = nil
    end
    -- Pause: three fingers anywhere (the phone has no Escape key).
    if lefts + rights >= 3 then
        for _, s in t.fingers do s.multi = true end
        if not t.pause_down then t.pressed.pause = true end
        t.pause_down = true
    elseif lefts + rights == 0 then
        t.pause_down = false
    end
    -- Speak: two fingers on the right. Hold: one still finger on the right, long enough.
    local speak = rights >= 2
    if speak then for _, s in t.fingers do if not s.left then s.multi = true end end end
    if speak and not t.speak_on then t.pressed.speak = true end
    if t.speak_on and not speak then t.released.speak = true end
    t.speak_on = speak
    t.held.speak = speak or nil
    local hold = false
    for _, s in t.fingers do
        if not s.left and not s.multi and not s.ihold and (s.long or (now - s.t0 >= Touch.LONG_T and s.moved < Touch.TAP_MOVE * 1.5)) then
            s.long = true
            hold = true
        end
    end
    t.held.hold = hold or nil
    local ihold = false
    for _, s in t.fingers do if s.ihold and not s.multi then ihold = true end end
    t.ihold_on = ihold
    t.held.interact = ihold or nil
    t.held.look_back = (now < t.back_until) or nil
    return t
end

-- ---------------------------------------------------------------- engine side
Controls.t = Touch.new()
Controls.frame = -1
Controls.used_touch = false

function Controls.update()
    local f = time.frame()
    if f == Controls.frame then return end
    Controls.frame = f
    local n = if input.touch_count then input.touch_count() else 0
    local list = {}
    for i = 1, n do
        local v, id = input.touch(i)
        if v then table.insert(list, { x = v.x, y = v.y, id = id or i }) end
    end
    if n > 0 then Controls.used_touch = true end
    local w, h = 16, 9
    if ui and ui.screen_size then w, h = ui.screen_size() end
    Touch.step(Controls.t, list, w / math.max(h, 1), time.now())
end

function Controls.action(name)
    Controls.update()
    return input.action(name) or Controls.t.held[name] == true
end

function Controls.pressed(name)
    Controls.update()
    return input.action_pressed(name) or Controls.t.pressed[name] == true
end

function Controls.released(name)
    Controls.update()
    return input.action_released(name) or Controls.t.released[name] == true
end

-- Move stick (x right, y forward), keyboard/pad and touch merged, at most length 1.
function Controls.move()
    Controls.update()
    local v = input.vector("move_x", "move_y") + Controls.t.stick
    local m = vector.magnitude(v)
    if m > 1 then v = v / m end
    return v
end

-- Mouse delta, or nothing while fingers are down (SDL also turns a finger into a mouse).
function Controls.mouse_delta()
    Controls.update()
    if input.touch_count and input.touch_count() > 0 then return vector.create(0, 0, 0) end
    return input.mouse_delta()
end

-- Touch look this frame, in degrees (yaw, pitch).
function Controls.touch_look()
    Controls.update()
    return Controls.t.look
end

return Controls
