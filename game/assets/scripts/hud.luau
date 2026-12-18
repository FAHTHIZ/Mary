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
    for _, n in { "Pause Panel", "Pause Title", "Pause Hint", "Pause Controls" } do
        local e = scene.find(n)
        if e and e.valid then table.insert(self.pause_ui, e) end
    end
    self.pause_hint = scene.find("Pause Hint")
    self.pause_controls = scene.find("Pause Controls")
end

-- Every control, on the pause screen (game/victus.project; touch: controls.luau). Help (H, Back)
-- opens the same screen.
Hud.CONTROLS_KEYS = table.concat({
    "Keyboard and mouse",
    "Move  W A S D     Look  mouse     Hurry  Shift     Crouch  C",
    "Interact  E     Hold her hand, or your breath  right mouse     Speak  V (keep holding to hum)",
    "Flashlight  F     Look back  Q     Pause  Escape     These controls  H",
    "",
    "Gamepad",
    "Move  left stick (click to hurry)     Look  right stick     Crouch  B     Interact  X",
    "Hold  left trigger     Speak  right bumper     Flashlight  Y     Look back  left bumper     Pause  Start",
    "",
    "With the comfort kit and nothing in reach, keep holding Interact to draw the dropper.  On a later night, hold it to skip the opening.",
}, "\n")
Hud.CONTROLS_TOUCH = table.concat({
    "Left side: move where your thumb lands, push past the edge to hurry.  Double tap: crouch.  Two fingers: flashlight.",
    "Right side: drag to look.  Tap: interact.  Long press: hold her hand, or your breath.",
    "Two fingers: speak (keep holding at her side to hum).  A quick flick down: look back.",
    "Three fingers anywhere: pause.",
    "",
    "With the comfort kit and nothing in reach, tap and then keep holding on the right to draw the dropper.",
}, "\n")

-- Escape only pauses and returns (VICTUS ADR-0400: a bound Escape is the game's). Leaving is Q or
-- the left bumper here, at once (GAME_DESIGN section 12); options open over the frozen house.
Hud.HINT_KEYS = "Click, or press E or Start, to return.   H or Back: options.   Q or the left bumper: quit (the night is kept)."
Hud.HINT_TOUCH = "Tap, or three fingers, to return.   Double tap on the left: options.   If you leave now, the night is kept."

-- The pause screen: the frozen house under a veil, the word, and how to go back.
function Hud:show_pause(on)
    for _, e in self.pause_ui do e:set_visible(on) end
    if on and self.pause_hint and self.pause_hint.valid then
        self.pause_hint:set_text(if Controls.used_touch then Hud.HINT_TOUCH else Hud.HINT_KEYS)
    end
    if on and self.pause_controls and self.pause_controls.valid then
        self.pause_controls:set_text(if Controls.used_touch then Hud.CONTROLS_TOUCH else Hud.CONTROLS_KEYS)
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
    if S.booting or S.in_options or S.options_closed_frame == time.frame() then return end
    if S.paused then
        if Controls.pressed("help") or (Controls.used_touch and Controls.pressed("crouch")) then
            S.in_options = true
            self:show_pause(false)
            local veil = scene.find("Pause Panel")
            if veil and veil.valid then veil:set_visible(true) end
            events.emit("options_open", {})
            return
        end
        if Controls.pressed("look_back") and game and game.quit then
            events.emit("quitting", {})
            game.quit()
            return
        end
    end
    local resume = S.paused and (Controls.pressed("interact") or (input.mouse_pressed and input.mouse_pressed(0)))
    local help = not S.paused and Controls.pressed("help")
    if resume or help or Controls.pressed("pause") then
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

-- Back from the options (boot.luau) to the pause screen.
function Hud:on_event(name, p)
    if name == "options_closed" and S.paused then self:show_pause(true) end
end

return Hud
