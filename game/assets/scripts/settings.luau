-- The player's choices before the night (GAME_DESIGN.md sections 12, 16 and 27), and the pure
-- logic of the screen that asks for them (scripts/boot.luau draws it).
--
-- Kept in the "settings" save slot, so they carry over from one launch to the next. Vigil mode
-- is chosen before the night and belongs to that night: a resumed night keeps the Vigil it began
-- with (it is in the night's snapshot, state.luau), and the row is shown but cannot be changed.
local Settings = {}

Settings.SLOT = "settings"
Settings.DEFAULTS = { subtitles = true, photosensitive = false, pause_bleed = true, mic = false, vigil = false, real_hour = false }

-- The rows, in order. `say` is the line under the row when it is selected: what it does,
-- exactly (section 27: "The menu says exactly that").
Settings.ROWS = {
    { key = "subtitles", label = "Subtitles",
      say = "Every spoken line, with who says it, when you are close enough to hear it." },
    { key = "photosensitive", label = "Photosensitivity mode",
      say = "No flicker when the fuse goes. Lightning is a soft glow instead of a strobe." },
    { key = "pause_bleed", label = "Pause-menu bleed",
      say = "Twice a night, something of the house carries on while the game is paused. Off: pausing is always silent." },
    { key = "mic", label = "Listen for my voice",
      say = require("scripts/listen").CONSENT },
    { key = "vigil", label = "Vigil mode",
      say = "No lost minutes and no fourth-wall events, and the sudden sounds are 6 dB softer. The story, everything you do for her, and the endings are unchanged." },
    { key = "real_hour", label = "Begin at the real hour",
      say = "The night waits until your own clock reads 1:58 AM, and runs to 3:10 AM by it. Off: it begins now." },
    { key = "begin", label = "Begin" },
}
Settings.CONTINUE_LABEL = "Continue the night"

Settings.WARNING = "This game is about the last hour of a woman dying at home, and her son, who is caring for her. "
    .. "It contains terminal illness, the death of a parent, end-of-life morphine, an implied suicide (heard, not shown), "
    .. "domestic violence, implied danger to a child (never shown) and pressure wounds."

-- A fresh copy of the defaults merged with what was saved (unknown keys dropped, wrong types ignored).
function Settings.merge(saved)
    local s = {}
    for k, v in Settings.DEFAULTS do s[k] = v end
    if type(saved) == "table" then
        for k, v in saved do
            if Settings.DEFAULTS[k] ~= nil and type(v) == "boolean" then s[k] = v end
        end
    end
    return s
end

function Settings.load()
    if save and save.available() and save.exists(Settings.SLOT) then
        local ok, d = pcall(save.read, Settings.SLOT)
        if ok then return Settings.merge(d) end
    end
    return Settings.merge(nil)
end

function Settings.store(s)
    if save and save.available() then save.write(Settings.SLOT, s, "Mary - settings") end
end

-- Silence the house while paused or before the night: every bus but Ui, which is where the
-- pause-menu bleed plays (hud.luau, baby_monitor.luau). The engine takes a bus name.
Settings.HOUSE_BUSES = { "Music", "Sfx", "Ambient", "Voice" }
function Settings.mute_house(on)
    if not (audio and audio.set_muted) then return end
    for _, b in Settings.HOUSE_BUSES do audio.set_muted(b, on == true) end
end

-- Volume of a sudden sound (a stinger): 6 dB softer in Vigil mode.
function Settings.sting(volume, vigil)
    return if vigil then volume * 0.5 else volume
end

-- The text of a row. locked: Vigil is fixed for a resumed night.
function Settings.row_text(row, s, resumed, locked)
    if row.key == "begin" then return if resumed then Settings.CONTINUE_LABEL else row.label end
    local v = if s[row.key] then "On" else "Off"
    if locked then v ..= (if row.key == "vigil" then " (set for this night)" else " (already begun)") end
    return row.label .. ":  " .. v
end

-- The screen: a selection, and keyboard/pad repeat. Pure.
function Settings.menu(resumed)
    return { sel = #Settings.ROWS, resumed = resumed == true, held = 0, repeat_t = 0 }
end

function Settings.locked(m, key)
    return (key == "vigil" or key == "real_hour") and m.resumed
end

-- Begin at the real hour (research 08 C16): seconds from a local time of day (seconds after
-- midnight) until 1:58 AM. 0 within the minute 1:58, so the night starts as soon as it is due.
Settings.REAL_START = 1 * 3600 + 58 * 60
function Settings.wait_seconds(now)
    local d = (Settings.REAL_START - math.floor(now)) % 86400
    if d > 86400 - 60 then return 0 end
    return d
end

-- "11:42 PM" for a local time of day in seconds.
function Settings.clock_text(now)
    local m = math.floor(now / 60) % 1440
    local h, mm = m // 60, m % 60
    local h12 = if h % 12 == 0 then 12 else h % 12
    return string.format("%d:%02d %s", h12, mm, if h < 12 then "AM" else "PM")
end

function Settings.waiting_text(now)
    return "The night begins at 1:58 AM by your clock. It is " .. Settings.clock_text(now) .. " now.\n"
        .. "Interact (or a tap) goes back."
end

-- One frame. inp = { y = -1..1 (move forward is +1, up the list), activate = bool, tap_row = n|nil }.
-- Returns "begin" when the night should start, "changed" when a value or the selection changed.
function Settings.step(m, s, inp, dt)
    local out = nil
    local dir = 0
    if inp.y and inp.y > 0.5 then dir = -1 elseif inp.y and inp.y < -0.5 then dir = 1 end
    if dir ~= 0 then
        if m.held ~= dir then
            m.held, m.repeat_t = dir, 0.45
            m.sel = math.clamp(m.sel + dir, 1, #Settings.ROWS)
            out = "changed"
        else
            m.repeat_t -= dt
            if m.repeat_t <= 0 then
                m.repeat_t = 0.15
                m.sel = math.clamp(m.sel + dir, 1, #Settings.ROWS)
                out = "changed"
            end
        end
    else
        m.held = 0
    end
    local act = inp.activate
    if inp.tap_row and Settings.ROWS[inp.tap_row] then
        -- A tap on a row selects it; a tap on the selected row changes it.
        if m.sel ~= inp.tap_row then
            m.sel = inp.tap_row
            return "changed"
        end
        act = true
    end
    if act then
        local row = Settings.ROWS[m.sel]
        if row.key == "begin" then return "begin" end
        if not Settings.locked(m, row.key) then
            s[row.key] = not s[row.key]
            out = "changed"
        end
    end
    return out
end

return Settings
