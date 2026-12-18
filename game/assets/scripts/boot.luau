-- Before the night: the content warning (GAME_DESIGN.md section 16) and the choices that must be
-- made before it starts (subtitles, photosensitivity, pause-menu bleed, Vigil mode, section 27).
-- Shown at every launch, over black, with the house silent and the clock stopped (S.booting
-- holds S.paused; nothing in the house moves until Begin). A resumed night shows it too, so the
-- warning and the toggles are always one screen away, but its Vigil row cannot be changed.
--
-- Keyboard or pad: up and down choose, Interact changes or begins. Touch: tap a row to choose
-- it, tap it again to change it. The logic is in scripts/settings.luau (pure, tested).
local S = require("scripts/state")
local Settings = require("scripts/settings")
local Voice = require("scripts/voice")
local Listen = require("scripts/listen")

local Boot = {}
Boot.disabled = false     -- testing only (tools/play_night.py): skip straight to the night

-- Row centres, in reference pixels below the screen centre (UI +y is down). house.vscene has six
-- "Boot Row n" texts; rows past those are made at run time from the first one, and every row is
-- moved to its place here, so the scene does not have to be rebuilt when a row is added.
Boot.ROW_Y = { -112, -74, -36, 2, 40, 78, 126 }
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

-- Which row a tap at normalised screen height ty (0 top, 1 bottom) lands on, or nil.
function Boot.row_at(ty)
    for i, y in Boot.ROW_Y do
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

function Boot:open()
    self.begun = true
    local resumed = (S.clock or 0) > 5
    self.resumed = resumed
    if Boot.disabled then
        Boot.apply(self.s, resumed)
        return
    end
    Settings.mute_house(true)
    self.m = Settings.menu(resumed)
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
    return Boot.row_at(self.p1.y)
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

function Boot:update(dt)
    if not self.begun then self:open() end
    if not self.active then return end
    S.paused = true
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
