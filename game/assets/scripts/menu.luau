-- The title screen and the options screen: pure logic (scripts/boot.luau draws them).
--
-- Title: Begin the night (or Continue the night), Options, The toy (scripts/toy.luau),
-- Credits, Quit. Quit works on the first press, every time (GAME_DESIGN.md section 12).
-- Options: four tabs (Picture, Sound, Controls, Accessibility) of the rows in
-- Settings.OPTIONS. Up and down choose a row; left and right (or Interact) change it; on the
-- tab line, left and right change the tab. Back (the pause input) returns.
--
-- inp = { x = -1..1, y = -1..1 (up is +1), activate = bool, back = bool, tap = row|nil }
local Settings = require("scripts/settings")

local Menu = {}

Menu.TITLE_ROWS = {
    { key = "begin", label = "Begin the night" },
    { key = "options", label = "Options" },
    { key = "toy", label = "The toy on the shelf" },
    { key = "credits", label = "Credits" },
    { key = "quit", label = "Quit" },
}
Menu.CONTINUE_LABEL = "Continue the night"

Menu.TITLE_SAY = {
    begin = "1:58 AM. Your mother is dying in the room across the hall. About an hour and ten minutes, in real time.",
    options = "Picture, sound, controls and accessibility.",
    toy = "Yours, from 1978. Four lights. It still works.",
    credits = "Who made this, and the recordings, scans and code it is made from.",
    quit = "Close the game. A night in progress is saved as it is.",
}

local REPEAT_FIRST, REPEAT_NEXT = 0.45, 0.12

-- A held direction moves once, then repeats. Returns -1, 0 or +1 for this frame.
local function repeat_axis(r, v, dt)
    local dir = 0
    if v > 0.5 then dir = 1 elseif v < -0.5 then dir = -1 end
    if dir == 0 then
        r.held = 0
        return 0
    end
    if r.held ~= dir then
        r.held, r.t = dir, REPEAT_FIRST
        return dir
    end
    r.t -= dt
    if r.t <= 0 then
        r.t = REPEAT_NEXT
        return dir
    end
    return 0
end

function Menu.new(resumed)
    return {
        screen = "title", sel = 1, resumed = resumed == true,
        tab = 1, osel = 0,   -- options: osel 0 is the tab line, 1..n the rows, n+1 Back
        ry = { held = 0, t = 0 }, rx = { held = 0, t = 0 },
    }
end

function Menu.title_text(m, i)
    local row = Menu.TITLE_ROWS[i]
    if row.key == "begin" and m.resumed then return Menu.CONTINUE_LABEL end
    return row.label
end

-- The rows of the current options tab.
function Menu.tab_rows(m)
    local name = Settings.TABS[m.tab]
    local rows = {}
    for _, o in Settings.OPTIONS do
        if o.tab == name then table.insert(rows, o) end
    end
    return rows
end

-- The tab line: "Picture   [Sound]   Controls   Accessibility".
function Menu.tab_line(m)
    local parts = {}
    for i, t in Settings.TABS do
        local n = Settings.TAB_NAMES[t]
        table.insert(parts, if i == m.tab then "[" .. n .. "]" else n)
    end
    return table.concat(parts, "     ")
end

-- The line under the options screen for the selected row.
function Menu.options_say(m)
    if m.osel == 0 then return "Left and right change the page." end
    local rows = Menu.tab_rows(m)
    local o = rows[m.osel]
    if not o then return "Back to the title." end
    return Settings.option_say(o)
end

-- One frame of the title or options screen. Returns:
--   "begin", "quit", "toy", "credits" (go there), "changed" (redraw),
--   "setting" (a value changed: redraw and apply), "back" (options closed), or nil.
function Menu.step(m, s, inp, dt)
    local dy = -repeat_axis(m.ry, inp.y or 0, dt)   -- up the list is -1 in rows
    local dx = repeat_axis(m.rx, inp.x or 0, dt)
    if m.screen == "title" then
        if inp.back then return nil end
        local out = nil
        if dy ~= 0 then
            m.sel = math.clamp(m.sel + dy, 1, #Menu.TITLE_ROWS)
            out = "changed"
        end
        local act = inp.activate
        if inp.tap then
            if inp.tap ~= m.sel then
                m.sel = inp.tap
                return "changed"
            end
            act = true
        end
        if act then
            local key = Menu.TITLE_ROWS[m.sel].key
            if key == "options" then
                m.screen, m.osel, m.tab = "options", 0, 1
                return "changed"
            end
            return key
        end
        return out
    end
    if m.screen == "options" then
        local rows = Menu.tab_rows(m)
        local n = #rows
        if inp.back then
            m.screen = "title"
            return "back"
        end
        local out = nil
        if dy ~= 0 then
            m.osel = math.clamp(m.osel + dy, 0, n + 1)
            out = "changed"
        end
        if inp.tap then
            if inp.tap ~= m.osel then
                m.osel = math.clamp(inp.tap, 0, n + 1)
                return "changed"
            end
            if m.osel == 0 then dx = 1 end
            if m.osel >= 1 and m.osel <= n then dx = 1 end
            if m.osel == n + 1 then
                m.screen = "title"
                return "back"
            end
        end
        if m.osel == 0 then
            if dx ~= 0 or inp.activate then
                m.tab = (m.tab - 1 + (if dx ~= 0 then dx else 1)) % #Settings.TABS + 1
                return "changed"
            end
            return out
        end
        if m.osel == n + 1 then
            if inp.activate then
                m.screen = "title"
                return "back"
            end
            return out
        end
        local o = rows[m.osel]
        if dx ~= 0 or inp.activate then
            local dir = if dx ~= 0 then dx else 1
            if o.kind == "number" and dx == 0 then
                -- Interact on a number steps up and wraps at the top, so a single button works.
                if s[o.key] >= o.max - 1e-6 then s[o.key] = o.min else Settings.nudge(s, o.key, 1) end
            else
                Settings.nudge(s, o.key, dir)
            end
            return "setting"
        end
        return out
    end
    return nil
end

return Menu
