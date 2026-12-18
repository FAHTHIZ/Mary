-- The only on-screen UI: the 4 px interaction dot (paul.luau), subtitles (voice.luau), and the
-- pause state. Pausing truly stops the clock. The pause-menu bleed (GAME_DESIGN.md section 12)
-- happens at most twice per night and can be turned off in accessibility.
local S = require("scripts/state")
local Voice = require("scripts/voice")
local Settings = require("scripts/settings")
local Controls = require("scripts/controls")

local Hud = {}
Hud.pause_bleed = true

function Hud:start()
    self.sub = scene.find("Subtitle")
    self.pause_ui = {}
    for _, n in { "Pause Panel", "Pause Title", "Pause Hint" } do
        local e = scene.find(n)
        if e and e.valid then table.insert(self.pause_ui, e) end
    end
    self.pause_hint = scene.find("Pause Hint")
end

-- Windowed, a second Escape leaves the game (the engine quits once the cursor is free); full
-- screen, it returns. Either is fine, so the hint names only the ways back.
Hud.HINT_KEYS = "Click, or press E or Start, to return.  If you leave now, the night is kept."
Hud.HINT_TOUCH = "Tap, or three fingers, to return.  If you leave now, the night is kept."

-- The pause screen: the frozen house under a veil, the word, and how to go back.
function Hud:show_pause(on)
    for _, e in self.pause_ui do e:set_visible(on) end
    if on and self.pause_hint and self.pause_hint.valid then
        self.pause_hint:set_text(if Controls.used_touch then Hud.HINT_TOUCH else Hud.HINT_KEYS)
    end
end

function Hud:update(dt)
    if Voice.hide_at and time.now() >= Voice.hide_at and self.sub then
        self.sub:set_visible(false)
        Voice.hide_at = nil
    end
    -- Before the night (boot.luau) the pause key does nothing: the clock is already stopped.
    -- Mouse look needs the cursor locked to the window while he is in the house; Escape frees it
    -- (the engine), and the cursor stays free before the night and on the pause screen.
    local want = not S.booting and not S.paused
    if want ~= self.captured and input.capture_mouse then
        input.capture_mouse(want)
        self.captured = want
    end
    if S.booting then return end
    local resume = S.paused and (Controls.pressed("interact") or (input.mouse_pressed and input.mouse_pressed(0)))
    if resume or Controls.pressed("pause") then
        S.paused = not S.paused
        self:show_pause(S.paused)
        -- The press that brings him back is not also an Interact in the house (paul.luau).
        if not S.paused then S.resume_frame = time.frame() end
        -- Leaving from here keeps the night (GAME_DESIGN section 12: Quit always works at once).
        if S.paused then events.emit("paused", {}) end
        -- The house goes silent; only the Ui bus (the bleed) can still be heard.
        Settings.mute_house(S.paused)
        -- Never in Vigil mode (section 27), never with the bleed turned off (section 12).
        if S.paused and self.pause_bleed and S.pause_bleed ~= false and not S.vigil and S.fourth_wall < 2 then
            if S.stage == 3 and S.fire("fw1") then
                S.fourth_wall += 1
                events.emit("pause_bleed", { id = "fw1" })
            elseif S.stage >= 4 and S.fire("fw2") then
                S.fourth_wall += 1
                audio.play("audio/sfx/breath_left_ear.wav", { volume = 0.03, bus = "Ui" })
            end
        end
    end
end

return Hud
