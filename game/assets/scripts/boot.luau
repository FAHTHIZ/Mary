-- Before the night: the content warning (GAME_DESIGN.md section 16) and the choices that must be
-- made before it starts (subtitles, photosensitivity, pause-menu bleed, Vigil mode, section 27).
-- Shown at every launch, over black, with the house silent and the clock stopped (S.booting
-- holds S.paused; nothing in the house moves until Begin). A resumed night shows it too, so the
-- warning and the toggles are always one screen away, but its Vigil row cannot be changed.
--
-- Keyboard or pad: up and down choose, Interact changes or begins. Touch: tap a row to choose
-- it, tap it again to change it. The logic is in scripts/settings.luau (pure, tested).
--
-- First comes the title screen (scripts/menu.luau): Begin the night, Options, the toy
-- (scripts/toy.luau), Credits and Quit. Begin leads to the screen above.
local S = require("scripts/state")
local Settings = require("scripts/settings")
local Voice = require("scripts/voice")
local Listen = require("scripts/listen")
local Menu = require("scripts/menu")
local Toy = require("scripts/toy")

local Boot = {}
Boot.disabled = false     -- testing only (tools/play_night.py): skip straight to the night

-- Row centres, in reference pixels below the screen centre (UI +y is down). house.vscene has six
-- "Boot Row n" texts; rows past those are made at run time from the first one, and every row is
-- moved to its place here, so the scene does not have to be rebuilt when a row is added.
Boot.ROW_Y = { -112, -74, -36, 2, 40, 78, 126 }
Boot.TITLE_Y = { -40, 0, 40, 80, 120 }                     -- "Title Row n"
Boot.OPT_Y = { -220 }                                      -- the tab line, then "Opt Row n"
for i = 1, 8 do Boot.OPT_Y[i + 1] = -170 + 40 * (i - 1) end
Boot.TOY_XY = { { 0, -175 }, { 135, -40 }, { 0, 95 }, { -135, -40 } }   -- "Toy Light n" centres
Boot.TOY_HALF = 60
Boot.REF_H = 720
Boot.TAP_BAND = 18

local DIM = { 0.55, 0.53, 0.50, 1 }
local LIT = { 0.93, 0.91, 0.86, 1 }

local function find(name)
    local e = scene.find(name)
    if e and e.valid then return e end
    return nil
end

-- Apply the settings to the night. resumed: Vigil stays what the night began with.
function Boot.apply(s, resumed)
    Voice.subtitles = s.subtitles
    S.mic = Listen.open(s.mic == true)
    S.photosensitive = s.photosensitive
    S.pause_bleed = s.pause_bleed
    if not resumed then S.vigil = s.vigil end
end

-- VICTUS ADR-0400: skip the 3D world under a full-screen panel (older engines: always drawn).
function Boot.draw_world(on)
    if graphics and graphics.set_draw_world then graphics.set_draw_world(on) end
end

-- Which row a tap at normalised screen height ty (0 top, 1 bottom) lands on, or nil.
function Boot.row_at(ty, ys)
    for i, y in ys or Boot.ROW_Y do
        local cy = 0.5 + y / Boot.REF_H
        if math.abs(ty - cy) * Boot.REF_H <= Boot.TAP_BAND then return i end
    end
    return nil
end

function Boot:start()
    self.s = Settings.load()
    self.begun = false
    self.active = not Boot.disabled
    if self.active then
        S.booting = true
        S.paused = true
    end
end

local TITLE_UI = { "Boot Title", "Title Say", "Menu Hint" }
local OPT_UI = { "Opt Title", "Opt Tabs", "Opt Say", "Menu Hint" }
local TOY_UI = { "Toy Body", "Toy Caption", "Toy Tape", "Menu Hint", "Toy Light 1", "Toy Light 2", "Toy Light 3", "Toy Light 4" }
local CREDITS_UI = { "Boot Title", "Menu Credits", "Credits Resources", "Menu Hint" }

-- 1978 plastic: dim when off, bright when lit (up, right, down, left).
Boot.TOY_OFF = { { 0.16, 0.05, 0.04, 1 }, { 0.04, 0.07, 0.17, 1 }, { 0.05, 0.13, 0.06, 1 }, { 0.17, 0.14, 0.04, 1 } }
Boot.TOY_ON = { { 0.95, 0.22, 0.16, 1 }, { 0.30, 0.48, 1.00, 1 }, { 0.35, 0.92, 0.40, 1 }, { 1.00, 0.86, 0.30, 1 } }
Boot.TOY_TONES = { "audio/sfx/toy_tone_1.wav", "audio/sfx/toy_tone_2.wav", "audio/sfx/toy_tone_3.wav", "audio/sfx/toy_tone_4.wav" }

Boot.CREDITS = "A game by Evil Banana, made with the VICTUS engine.\n\n"
    .. "Sound: field and studio recordings by Joseph Sardin, BigSoundBank.com (CC0).\n"
    .. "Surfaces: photoscanned materials from ambientCG and Poly Haven (CC0).\n"
    .. "Voices: synthesised with Kokoro-82M (Apache 2.0), then performed in post.\n"
    .. "Mary: built from MakeHuman's old-age targets (CC0).\n"
    .. "Every source is listed in CREDITS.md, shipped with the game.\n\n"
    .. "For everyone who did the nights."

local function show(names, on)
    for _, n in names do
        local e = find(n)
        if e then e:set_visible(on) end
    end
end

-- Picture, sound and controls, applied to the engine and the night. Only what changed is sent:
-- a new render scale resets dynamic resolution, a new tier rebuilds the renderer's settings.
function Boot:apply_effects()
    local e = Settings.effects(self.s)
    local last = self.applied or {}
    if graphics then
        if e.quality ~= last.quality and graphics.set_quality then graphics.set_quality(e.quality) end
        if e.render_scale ~= last.render_scale and graphics.set_render_scale then graphics.set_render_scale(e.render_scale) end
    end
    if e.exposure_compensation ~= last.exposure_compensation then
        local env = find("Environment")
        if env then env:set("Environment", { exposure_compensation = e.exposure_compensation }) end
    end
    if e.fov ~= last.fov then
        local eyes = find("Paul's Eyes")
        if eyes then eyes:set("Camera", { fov_y = e.fov }) end
    end
    S.grain_scale, S.bob_scale, S.look_scale, S.invert_y = e.grain_scale, e.bob_scale, e.look_scale, e.invert_y
    if audio and audio.set_volume then
        for bus, v in e.volumes do
            if not last.volumes or last.volumes[bus] ~= v then audio.set_volume(bus, v) end
        end
    end
    Voice.subtitles = self.s.subtitles
    S.photosensitive = self.s.photosensitive
    S.pause_bleed = self.s.pause_bleed
    self.applied = e
end

function Boot:open()
    self.begun = true
    local resumed = (S.clock or 0) > 5
    self.resumed = resumed
    self:apply_effects()
    if Boot.disabled then
        Boot.apply(self.s, resumed)
        return
    end
    Settings.mute_house(true)
    Boot.draw_world(false)   -- the panel is opaque: no GPU time on the house behind it
    self.menu = Menu.new(resumed)
    self.phase = "title"
    self.toy = Toy.new(math.floor((time.now() or 0) * 1000) + 1, self.s.toy_best)
    local p = find("Boot Panel")
    if p then p:set_visible(true) end
    self:draw_menu()
end

-- Options from the pause screen (hud.luau): the same page over the frozen house.
function Boot:on_event(name, p)
    if name ~= "options_open" or self.active then return end
    self.active = true
    self.from_pause = true
    self.menu = Menu.new(true)
    self.menu.screen, self.menu.osel, self.menu.tab = "options", 0, 1
    self.phase = "options"
    self.touch_down = false
    self:draw_menu()
end

function Boot:close_options()
    self:leave_menu()
    self.active = false
    self.from_pause = false
    self.phase = nil
    S.in_options = false
    S.options_closed_frame = time.frame()   -- the Pause that closed them does not also resume
    Settings.store(self.s)
    events.emit("options_closed", {})
end

-- The pre-night screen (the content warning and the night's choices), after Begin.
function Boot:open_setup()
    self.phase = "setup"
    self.tap_ys = nil
    self.m = Settings.menu(self.resumed)
    self.panel = find("Boot Panel")
    self.rows = {}
    for i = 1, #Settings.ROWS do self.rows[i] = find("Boot Row " .. i) end
    self:lay_out_rows()
    self.say = find("Boot Say")
    local w = find("Boot Warning")
    if w then w:set_text(Settings.WARNING) end
    for _, n in { "Boot Panel", "Boot Title", "Boot Warning", "Boot Hint", "Boot Say" } do
        local e = find(n)
        if e then e:set_visible(true) end
    end
    for _, e in self.rows do e:set_visible(true) end
    self.touch_down = false
    self:draw()
end

-- Makes any row the scene lacks (a copy of row 1) and puts each row at Boot.ROW_Y.
function Boot:lay_out_rows()
    local first = self.rows[1]
    if not first then return end
    local rect = first:get("UiRect")
    local text = first:get("UiText")
    for i = 1, #Settings.ROWS do
        if not self.rows[i] and rect and text then
            local e = scene.spawn("Boot Row " .. i, first.parent)
            e:set("UiText", text)
            self.rows[i] = e
        end
        local e = self.rows[i]
        if e and rect then
            local r = table.clone(rect)
            r.position = { 0, Boot.ROW_Y[i] or 0 }
            e:set("UiRect", r)
        end
    end
end

function Boot:draw()
    for i, row in Settings.ROWS do
        local e = self.rows[i]
        if e then
            local text = Settings.row_text(row, self.s, self.resumed, Settings.locked(self.m, row.key))
            local sel = i == self.m.sel
            e:set_text(if sel then ">  " .. text .. "  <" else text)
            e:set("UiText", { color = if sel then LIT else DIM })
        end
    end
    if self.say then self.say:set_text(Settings.ROWS[self.m.sel].say or "") end
end

function Boot:close()
    self.active = false
    Settings.store(self.s)
    Boot.apply(self.s, self.resumed)
    for _, n in { "Boot Panel", "Boot Title", "Boot Warning", "Boot Hint", "Boot Say" } do
        local e = find(n)
        if e then e:set_visible(false) end
    end
    for _, e in self.rows do e:set_visible(false) end
    S.booting = false
    S.paused = false
    Boot.draw_world(true)
    Settings.mute_house(false)
    events.emit("night_begins", { resumed = self.resumed, vigil = S.vigil == true })
end

-- A tap: one finger down and up again without travelling far. Returns the row or nil.
function Boot:touch()
    local n = if input.touch_count then input.touch_count() else 0
    if n > 0 then
        local v = input.touch(1)
        if v then
            if not self.touch_down then self.touch_down, self.t0, self.p0 = true, time.now(), v end
            self.p1 = v
        end
        return nil
    end
    if not self.touch_down then return nil end
    self.touch_down = false
    if time.now() - self.t0 > 0.5 or vector.magnitude(self.p1 - self.p0) > 0.03 then return nil end
    self.tap_any = true
    self.tap_point = self.p1
    return Boot.row_at(self.p1.y, self.tap_ys)
end

-- Local time of day in seconds (the player's clock).
local function local_now()
    local t = os.date("*t")
    return t.hour * 3600 + t.min * 60 + t.sec
end

-- Begin at the real hour: the rows go, one line says when the night begins, and it begins then.
function Boot:wait()
    self.waiting = true
    self.wait_shown = -1
    for _, e in self.rows do e:set_visible(false) end
    local h = find("Boot Hint")
    if h then h:set_visible(false) end
end

function Boot:update_wait()
    local now = local_now()
    self.tap_any = false
    self:touch()
    local back = input.action_pressed("interact") or self.tap_any
    if back then
        self.waiting = false
        for _, e in self.rows do e:set_visible(true) end
        local h = find("Boot Hint")
        if h then h:set_visible(true) end
        self:draw()
        return
    end
    if Settings.wait_seconds(now) == 0 then
        self.waiting = false
        self:close()
        return
    end
    local m = math.floor(now / 60)
    if m ~= self.wait_shown and self.say then
        self.wait_shown = m
        self.say:set_text(Settings.waiting_text(now))
    end
end

-- The title and options screens (scripts/menu.luau), the toy and the credits.
function Boot:draw_menu()
    local m = self.menu
    local ph = self.phase
    -- Hide every screen's parts, then show this one's (some, like the hint, are shared).
    show(TITLE_UI, false)
    show(OPT_UI, false)
    show(TOY_UI, false)
    show(CREDITS_UI, false)
    show(({ title = TITLE_UI, options = OPT_UI, toy = TOY_UI, credits = CREDITS_UI })[ph] or {}, true)
    for i = 1, #Menu.TITLE_ROWS do
        local e = find("Title Row " .. i)
        if e then
            e:set_visible(ph == "title")
            local sel = i == m.sel
            local t = Menu.title_text(m, i)
            e:set_text(if sel then ">  " .. t .. "  <" else t)
            e:set("UiText", { color = if sel then LIT else DIM })
        end
    end
    local rows = Menu.tab_rows(m)
    for i = 1, 8 do
        local e = find("Opt Row " .. i)
        if e then
            local text = nil
            if i <= #rows then text = Settings.option_text(rows[i], self.s)
            elseif i == #rows + 1 then text = "Back" end
            e:set_visible(ph == "options" and text ~= nil)
            if text then
                local sel = i == m.osel
                e:set_text(if sel then ">  " .. text .. "  <" else text)
                e:set("UiText", { color = if sel then LIT else DIM })
            end
        end
    end
    local hint = find("Menu Hint")
    if ph == "title" then
        self.tap_ys = Boot.TITLE_Y
        local say = find("Title Say")
        if say then say:set_text(Menu.TITLE_SAY[Menu.TITLE_ROWS[m.sel].key] or "") end
        if hint then hint:set_text("Up and down to choose.  Interact (E, or the left face button) to choose.  On a phone, tap a row, then tap it again.") end
    elseif ph == "options" then
        self.tap_ys = Boot.OPT_Y
        local tabs = find("Opt Tabs")
        if tabs then
            tabs:set_text(Menu.tab_line(m))
            tabs:set("UiText", { color = if m.osel == 0 then LIT else DIM })
        end
        local say = find("Opt Say")
        if say then say:set_text(Menu.options_say(m)) end
        if hint then hint:set_text("Up and down to choose.  Left and right, or Interact, to change.  Pause (Escape, Start) to go back.") end
    elseif ph == "toy" then
        self.tap_ys = nil
        if hint then hint:set_text("Arrow keys, WASD, the stick or the D-pad press a light; on a phone, tap it.  Pause (Escape, Start) to put it back.") end
        self:draw_toy()
    elseif ph == "credits" then
        self.tap_ys = nil
        local c = find("Menu Credits")
        if c then c:set_text(Boot.CREDITS) end
        if hint then hint:set_text("Interact, Pause or a tap to go back.") end
    end
end

function Boot:draw_toy()
    local g = self.toy
    for i = 1, 4 do
        local e = find("Toy Light " .. i)
        if e then e:set("UiPanel", { color = if g.lit == i then Boot.TOY_ON[i] else Boot.TOY_OFF[i] }) end
    end
    local c = find("Toy Caption")
    if c then c:set_text(Toy.caption(g)) end
    local t = find("Toy Tape")
    if t then t:set_text("On a strip of tape on the back, in your father's capitals:  " .. Toy.tape(g)) end
end

-- Which toy light a tap at normalised screen position p lands on, or nil.
function Boot.toy_light_at(p, aspect)
    local x = (p.x - 0.5) * Boot.REF_H * aspect
    local y = (p.y - 0.5) * Boot.REF_H
    for i, c in Boot.TOY_XY do
        if math.abs(x - c[1]) <= Boot.TOY_HALF and math.abs(y - c[2]) <= Boot.TOY_HALF then return i end
    end
    return nil
end

-- Up, right, down, left from a direction (edge-triggered: one press per push).
function Boot:toy_press(v)
    local dir = nil
    if v.y > 0.5 then dir = 1 elseif v.x > 0.5 then dir = 2 elseif v.y < -0.5 then dir = 3 elseif v.x < -0.5 then dir = 4 end
    local press = nil
    if dir and dir ~= self.toy_held then press = dir end
    self.toy_held = dir
    return press
end

function Boot:update_toy(dt, back)
    if back then
        self.phase = "title"
        if self.toy.best > (self.s.toy_best or 0) then
            self.s.toy_best = self.toy.best
            Settings.store(self.s)
        end
        self:draw_menu()
        return
    end
    local press = self:toy_press(input.vector("move_x", "move_y"))
    self.tap_any = false
    self:touch()
    if self.tap_any and self.tap_point then
        local aspect = 16 / 9
        if ui and ui.screen_size then
            local w, h = ui.screen_size()
            if w and h and h > 0 then aspect = w / h end
        end
        press = Boot.toy_light_at(self.tap_point, aspect) or press
    end
    for _, ev in Toy.step(self.toy, dt, press) do
        local k = ev[1]
        if k == "tone" then
            audio.play(Boot.TOY_TONES[ev[2]], { volume = 0.5, bus = "Ui" })
        elseif k == "voice" then
            -- The record: the last light of the fourteenth is not the toy's tone.
            audio.play("audio/sfx/monitor_squelch.wav", { volume = 0.25, bus = "Ui" })
            audio.play("audio/vo/mary_question.wav", Voice.through_monitor({ volume = 0.55, bus = "Ui" }))
        elseif k == "buzz" then
            audio.play("audio/sfx/toy_buzz.wav", { volume = 0.5, bus = "Ui" })
        elseif k == "best" then
            self.s.toy_best = ev[2]
            Settings.store(self.s)
        end
    end
    self:draw_toy()
end

function Boot:leave_menu()
    show(TITLE_UI, false)
    show(OPT_UI, false)
    show(TOY_UI, false)
    show(CREDITS_UI, false)
    for i = 1, #Menu.TITLE_ROWS do
        local e = find("Title Row " .. i)
        if e then e:set_visible(false) end
    end
    for i = 1, 8 do
        local e = find("Opt Row " .. i)
        if e then e:set_visible(false) end
    end
end

function Boot:update_menu(dt)
    local back = input.action_pressed("pause")
    if self.phase == "toy" then self:update_toy(dt, back) return end
    if self.phase == "credits" then
        self.tap_any = false
        self:touch()
        if back or input.action_pressed("interact") or self.tap_any then
            self.phase = "title"
            self:draw_menu()
        end
        return
    end
    local v = input.vector("move_x", "move_y")
    local tap = self:touch()
    if self.phase == "options" and tap then tap -= 1 end     -- OPT_Y[1] is the tab line (osel 0)
    local r = Menu.step(self.menu, self.s, { x = v.x, y = v.y, activate = input.action_pressed("interact"),
                                             back = back, tap = tap }, dt)
    self.phase = self.menu.screen
    if r == "begin" then
        Settings.store(self.s)
        self:leave_menu()
        self:open_setup()
    elseif r == "quit" then
        Settings.store(self.s)
        if game and game.quit then game.quit() end
    elseif r == "toy" then
        self.phase = "toy"
        self.toy_held = nil
        self:draw_menu()
    elseif r == "credits" then
        self.phase = "credits"
        self:draw_menu()
    elseif r == "setting" then
        self:apply_effects()
        self:draw_menu()
    elseif r == "back" then
        if self.from_pause then self:close_options() return end
        Settings.store(self.s)
        self:draw_menu()
    elseif r == "changed" then
        self:draw_menu()
    end
end

function Boot:update(dt)
    if not self.begun then self:open() end
    if not self.active then return end
    S.paused = true
    if self.phase ~= "setup" then self:update_menu(dt) return end   -- title, options, toy, credits
    if self.waiting then self:update_wait() return end
    local inp = {
        y = input.vector("move_x", "move_y").y,
        activate = input.action_pressed("interact"),
        tap_row = self:touch(),
    }
    local r = Settings.step(self.m, self.s, inp, dt)
    if r == "begin" then
        if self.s.real_hour and not self.resumed then self:wait() else self:close() end
    elseif r == "changed" then
        self:draw()
    end
end

return Boot
