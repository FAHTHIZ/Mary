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
    Settings.step(m, s, { y = 1 }, 0.016)      -- up one row: the real hour
    assert(m.sel == key_row("real_hour"))
    Settings.step(m, s, { y = 0 }, 0.016)
    Settings.step(m, s, { y = 1 }, 0.016)      -- and one more: Vigil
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

function T.real_hour_is_off_by_default_and_waits_for_1_58()
    assert(Settings.DEFAULTS.real_hour == false)
    local at = function(h, m, sec) return h * 3600 + m * 60 + (sec or 0) end
    assert(Settings.wait_seconds(at(1, 58)) == 0)
    assert(Settings.wait_seconds(at(1, 58, 59)) == 0)
    assert(Settings.wait_seconds(at(1, 57)) == 60)
    assert(Settings.wait_seconds(at(23, 58)) == 2 * 3600)
    assert(Settings.wait_seconds(at(1, 59)) == 86400 - 60)   -- missed it: tomorrow night
    assert(Settings.clock_text(at(23, 42)) == "11:42 PM")
    assert(Settings.clock_text(at(0, 5)) == "12:05 AM")
    assert(Settings.clock_text(at(12, 0)) == "12:00 PM")
    assert(string.find(Settings.waiting_text(at(1, 0)), "1:58 AM", 1, true))
end

function T.real_hour_cannot_change_on_a_resumed_night()
    local m = Settings.menu(true)
    assert(Settings.locked(m, "real_hour"))
    assert(not Settings.locked(Settings.menu(false), "real_hour"))
end

return T
