-- The player's choices before the night (GAME_DESIGN.md sections 12, 16 and 27), and the pure
-- logic of the screen that asks for them (scripts/boot.luau draws it).
--
-- Kept in the "settings" save slot, so they carry over from one launch to the next. Vigil mode
-- is chosen before the night and belongs to that night: a resumed night keeps the Vigil it began
-- with (it is in the night's snapshot, state.luau), and the row is shown but cannot be changed.
local Settings = {}

Settings.SLOT = "settings"
Settings.DEFAULTS = { subtitles = true, photosensitive = false, pause_bleed = true, mic = false, vigil = false, real_hour = false,
    toy_best = 0 }   -- the toy on the title screen (scripts/toy.luau): the best run

-- The options screen (scripts/menu.luau): picture, sound and controls, kept in the same slot.
-- kind: "bool", "choice" (one of `values`) or "number" (min..max in steps of `step`).
-- `show` turns the stored value into what the row says.
local function pct(v) return string.format("%d%%", math.floor(v * 100 + 0.5)) end
Settings.OPTIONS = {
    { tab = "Picture", key = "quality", label = "Quality", kind = "choice", default = "auto",
      values = { "auto", "low", "medium", "high", "ultra" },
      names = { auto = "Automatic", low = "Low", medium = "Medium", high = "High", ultra = "Ultra" },
      say = "Shadows, reflections and anti-aliasing. Automatic picks from your graphics card and memory." },
    { tab = "Picture", key = "render_scale", label = "Resolution", kind = "number", default = 1.0, min = 0.5, max = 1.0, step = 0.05,
      show = pct, say = "How much of the screen's resolution the house is drawn at. Lower is faster and softer." },
    { tab = "Picture", key = "brightness", label = "Brightness", kind = "number", default = 0, min = -1, max = 1, step = 0.1,
      show = function(v) return string.format("%+.1f", v) end,
      say = "In stops: +1 is twice the light. The house is meant to be dark; raise it only if you cannot find the doors." },
    { tab = "Picture", key = "fov", label = "Field of view", kind = "number", default = 62, min = 55, max = 80, step = 1,
      show = function(v) return string.format("%d degrees", v) end,
      say = "Vertical angle of view. 62 is a person's eyes at this distance from the screen." },
    { tab = "Picture", key = "film_grain", label = "Film grain", kind = "bool", default = true,
      say = "The fine grain over the image, which grows when something is close." },
    { tab = "Picture", key = "head_bob", label = "Head movement", kind = "bool", default = true,
      say = "His head rises and sways with each step. Off: the view stays level while he walks." },
    { tab = "Sound", key = "vol_master", label = "Master volume", kind = "number", default = 1, min = 0, max = 1, step = 0.05, show = pct,
      say = "Everything. Headphones are best: some sounds are placed behind you." },
    { tab = "Sound", key = "vol_voice", label = "Voices", kind = "number", default = 1, min = 0, max = 1, step = 0.05, show = pct,
      say = "Mary, Paul, the telephone and the baby monitor." },
    { tab = "Sound", key = "vol_sfx", label = "Effects", kind = "number", default = 1, min = 0, max = 1, step = 0.05, show = pct,
      say = "Footsteps, doors, the house." },
    { tab = "Sound", key = "vol_ambient", label = "Storm and house", kind = "number", default = 1, min = 0, max = 1, step = 0.05, show = pct,
      say = "The ice storm, the furnace, the oxygen concentrator." },
    { tab = "Controls", key = "look_sensitivity", label = "Look sensitivity", kind = "number", default = 1, min = 0.2, max = 3, step = 0.1,
      show = function(v) return string.format("%.1f", v) end,
      say = "How far he turns for a movement of the mouse, stick or finger." },
    { tab = "Controls", key = "invert_y", label = "Invert vertical look", kind = "bool", default = false,
      say = "Pushing up looks down." },
    { tab = "Access", key = "subtitles", label = "Subtitles", kind = "bool", default = true, say = nil },
    { tab = "Access", key = "photosensitive", label = "Photosensitivity mode", kind = "bool", default = false, say = nil },
    { tab = "Access", key = "pause_bleed", label = "Pause-menu bleed", kind = "bool", default = true, say = nil },
}
Settings.TABS = { "Picture", "Sound", "Controls", "Access" }
Settings.TAB_NAMES = { Picture = "Picture", Sound = "Sound", Controls = "Controls", Access = "Accessibility" }
for _, o in Settings.OPTIONS do
    if Settings.DEFAULTS[o.key] == nil then Settings.DEFAULTS[o.key] = o.default end
end
Settings.OPTION = {}
for _, o in Settings.OPTIONS do Settings.OPTION[o.key] = o end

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
            local d = Settings.DEFAULTS[k]
            if d ~= nil and type(v) == type(d) then
                local o = Settings.OPTION[k]
                if type(v) == "number" then
                    if v == v and o then s[k] = Settings.snap(o, v) elseif v == v then s[k] = v end
                elseif type(v) == "string" then
                    if o and table.find(o.values, v) then s[k] = v end
                else
                    s[k] = v
                end
            end
        end
    end
    return s
end

-- A number option's value on its grid, within its range.
function Settings.snap(o, v)
    v = math.clamp(v, o.min, o.max)
    local n = math.floor((v - o.min) / o.step + 0.5)
    return math.clamp(o.min + n * o.step, o.min, o.max)
end

-- Move an option one notch (dir -1 or +1; bools and choices wrap, numbers stop at the ends).
function Settings.nudge(s, key, dir)
    local o = Settings.OPTION[key]
    if o.kind == "bool" then
        s[key] = not s[key]
    elseif o.kind == "choice" then
        local i = table.find(o.values, s[key]) or 1
        s[key] = o.values[(i - 1 + dir) % #o.values + 1]
    else
        s[key] = Settings.snap(o, s[key] + dir * o.step)
    end
end

-- What an option's row says: "Quality:  Automatic", "Master volume:  80%".
function Settings.option_text(o, s)
    local v = s[o.key]
    local shown
    if o.kind == "bool" then shown = if v then "On" else "Off"
    elseif o.kind == "choice" then shown = o.names[v] or v
    else shown = if o.show then o.show(v) else tostring(v) end
    return o.label .. ":  " .. shown
end

-- What an option says when selected (the accessibility rows share the pre-night lines).
function Settings.option_say(o)
    if o.say then return o.say end
    for _, r in Settings.ROWS do if r.key == o.key then return r.say end end
    return ""
end

-- The parts of the settings that act on the engine and the night, as plain numbers. Pure.
Settings.BASE_EXPOSURE_COMP = -0.7   -- tools/build_house.py Environment
function Settings.effects(s)
    return {
        quality = s.quality,
        render_scale = s.render_scale,
        exposure_compensation = Settings.BASE_EXPOSURE_COMP + s.brightness,
        fov = s.fov,
        grain_scale = if s.film_grain then 1 else 0,
        bob_scale = if s.head_bob then 1 else 0,
        look_scale = s.look_sensitivity,
        invert_y = s.invert_y,
        volumes = { Master = s.vol_master, Voice = s.vol_voice, Sfx = s.vol_sfx, Ambient = s.vol_ambient },
    }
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
