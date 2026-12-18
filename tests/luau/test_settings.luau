-- The pre-night screen (scripts/settings.luau, drawn by scripts/boot.luau).
local Settings = require("scripts/settings")
local T = {}

local function key_row(key)
    for i, r in Settings.ROWS do if r.key == key then return i end end
    error("no row " .. key)
end

function T.defaults_and_bad_saves()
    local s = Settings.merge({ subtitles = false, vigil = "yes", junk = true })
    assert(s.subtitles == false, "a saved boolean is kept")
    assert(s.vigil == false, "a wrong type falls back to the default")
    assert(s.junk == nil, "unknown keys are dropped")
    assert(s.pause_bleed == true and s.photosensitive == false)
    assert(Settings.merge(nil).subtitles == true)
end

function T.begin_is_selected_first()
    local m = Settings.menu(false)
    local s = Settings.merge(nil)
    assert(Settings.step(m, s, { y = 0, activate = true }, 0.016) == "begin",
        "one press of Interact starts the night")
end

function T.choose_and_toggle_vigil()
    local m = Settings.menu(false)
    local s = Settings.merge(nil)
    Settings.step(m, s, { y = 1 }, 0.016)      -- up one row
    assert(m.sel == key_row("vigil"))
    Settings.step(m, s, { y = 1 }, 0.016)      -- still held: no move until the repeat
    assert(m.sel == key_row("vigil"))
    Settings.step(m, s, { y = 0, activate = true }, 0.016)
    assert(s.vigil == true)
end

function T.held_direction_repeats()
    local m = Settings.menu(false)
    local s = Settings.merge(nil)
    for _ = 1, 60 do Settings.step(m, s, { y = 1 }, 0.05) end
    assert(m.sel == 1, "holding up reaches the top and stops")
end

function T.vigil_is_fixed_for_a_resumed_night()
    local m = Settings.menu(true)
    local s = Settings.merge(nil)
    m.sel = key_row("vigil")
    Settings.step(m, s, { activate = true }, 0.016)
    assert(s.vigil == false, "Vigil is chosen before the night")
    assert(string.find(Settings.row_text(Settings.ROWS[m.sel], s, true, true), "set for this night", 1, true))
    assert(Settings.row_text(Settings.ROWS[#Settings.ROWS], s, true, false) == Settings.CONTINUE_LABEL)
end

function T.tap_selects_then_changes()
    local m = Settings.menu(false)
    local s = Settings.merge(nil)
    local r = key_row("subtitles")
    Settings.step(m, s, { tap_row = r }, 0.016)
    assert(m.sel == r and s.subtitles == true, "the first tap only selects")
    Settings.step(m, s, { tap_row = r }, 0.016)
    assert(s.subtitles == false)
end

function T.stingers_are_six_db_softer_in_vigil()
    assert(Settings.sting(0.8, false) == 0.8)
    assert(math.abs(Settings.sting(0.8, true) - 0.4) < 1e-6)
end

function T.every_row_but_begin_says_what_it_does()
    for _, r in Settings.ROWS do
        if r.key ~= "begin" then
            assert(type(r.say) == "string" and #r.say > 20, r.key)
            assert(Settings.DEFAULTS[r.key] ~= nil, r.key)
        end
    end
end

return T
