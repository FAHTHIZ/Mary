-- The title and options screens (scripts/menu.luau) and the options model (scripts/settings.luau).
local Menu = require("scripts/menu")
local Settings = require("scripts/settings")
local T = {}

local function press(m, s, inp)
    local r = Menu.step(m, s, inp, 0.016)
    Menu.step(m, s, {}, 0.016)   -- release
    return r
end

function T.begin_is_first_and_starts_the_night()
    local m = Menu.new(false)
    assert(Menu.title_text(m, 1) == "Begin the night")
    assert(press(m, Settings.merge(nil), { activate = true }) == "begin")
    assert(Menu.title_text(Menu.new(true), 1) == Menu.CONTINUE_LABEL)
end

function T.quit_works_on_the_first_press()
    local m = Menu.new(false)
    local s = Settings.merge(nil)
    for _ = 1, #Menu.TITLE_ROWS do press(m, s, { y = -1 }) end
    assert(Menu.TITLE_ROWS[m.sel].key == "quit")
    assert(press(m, s, { activate = true }) == "quit")
end

function T.every_title_row_says_what_it_does()
    for _, r in Menu.TITLE_ROWS do assert(#Menu.TITLE_SAY[r.key] > 10, r.key) end
end

function T.options_tabs_and_values()
    local m = Menu.new(false)
    local s = Settings.merge(nil)
    m.sel = 2
    assert(press(m, s, { activate = true }) == "changed" and m.screen == "options")
    assert(m.osel == 0 and Settings.TABS[m.tab] == "Picture")
    press(m, s, { x = 1 })
    assert(Settings.TABS[m.tab] == "Sound")
    press(m, s, { y = -1 })            -- down to the first row: master volume
    assert(Menu.tab_rows(m)[m.osel].key == "vol_master")
    assert(press(m, s, { x = -1 }) == "setting")
    assert(math.abs(s.vol_master - 0.95) < 1e-6)
    for _ = 1, 30 do press(m, s, { x = 1 }) end
    assert(s.vol_master == 1, "a number stops at its maximum")
    assert(press(m, s, { back = true }) == "back" and m.screen == "title")
end

function T.interact_alone_can_change_every_kind_of_row()
    local m = Menu.new(false)
    local s = Settings.merge(nil)
    m.screen = "options"
    m.tab, m.osel = 1, 1                 -- Quality
    assert(s.quality == "auto")
    press(m, s, { activate = true })
    assert(s.quality == "low")
    m.osel = 2                           -- Resolution, at its maximum: wraps to the minimum
    press(m, s, { activate = true })
    assert(s.render_scale == 0.5)
    m.osel = 5                           -- Film grain
    press(m, s, { activate = true })
    assert(s.film_grain == false)
end

function T.tab_line_and_say()
    local m = Menu.new(false)
    m.screen = "options"
    assert(string.find(Menu.tab_line(m), "[Picture]", 1, true))
    m.osel = 1
    assert(string.find(Menu.options_say(m), "Automatic", 1, true))
    m.osel = #Menu.tab_rows(m) + 1
    assert(Menu.options_say(m) == "Back to the title.")
    m.tab, m.osel = 4, 1
    assert(Menu.tab_rows(m)[1].key == "subtitles")
    assert(#Menu.options_say(m) > 20, "accessibility rows share the pre-night lines")
end

function T.tap_selects_then_changes()
    local m = Menu.new(false)
    local s = Settings.merge(nil)
    m.screen = "options"
    m.tab = 3
    assert(press(m, s, { tap = 2 }) == "changed" and m.osel == 2)
    assert(press(m, s, { tap = 2 }) == "setting" and s.invert_y == true)
end

function T.saved_options_are_validated()
    local s = Settings.merge({ quality = "ultra", render_scale = 0.73, fov = 500, vol_voice = 0 / 0,
                               brightness = "max", look_sensitivity = 2.04 })
    assert(s.quality == "ultra")
    assert(math.abs(s.render_scale - 0.75) < 1e-6, "snapped to the grid")
    assert(s.fov == 80, "clamped")
    assert(s.vol_voice == 1, "NaN falls back to the default")
    assert(s.brightness == 0, "a wrong type falls back")
    assert(math.abs(s.look_sensitivity - 2.0) < 1e-6)
    assert(Settings.merge({ quality = "potato" }).quality == "auto")
end

function T.every_option_has_a_line_and_a_default()
    for _, o in Settings.OPTIONS do
        assert(Settings.DEFAULTS[o.key] ~= nil, o.key)
        assert(#Settings.option_say(o) > 10, o.key)
        assert(string.find(Settings.option_text(o, Settings.merge(nil)), o.label, 1, true))
    end
end

function T.effects_follow_the_settings()
    local s = Settings.merge(nil)
    local e = Settings.effects(s)
    assert(e.exposure_compensation == Settings.BASE_EXPOSURE_COMP)
    assert(e.grain_scale == 1 and e.bob_scale == 1 and e.look_scale == 1 and e.invert_y == false)
    s.brightness, s.film_grain, s.head_bob = 0.5, false, false
    e = Settings.effects(s)
    assert(math.abs(e.exposure_compensation - (Settings.BASE_EXPOSURE_COMP + 0.5)) < 1e-6)
    assert(e.grain_scale == 0 and e.bob_scale == 0)
    assert(e.volumes.Master == 1 and e.volumes.Voice == 1)
end

return T
