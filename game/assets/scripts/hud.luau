-- The only on-screen UI: the 4 px interaction dot (paul.luau), subtitles (voice.luau), and the
-- pause state. Pausing truly stops the clock. The pause-menu bleed (GAME_DESIGN.md section 12)
-- happens at most twice per night and can be turned off in accessibility.
local S = require("scripts/state")
local Voice = require("scripts/voice")
local Settings = require("scripts/settings")

local Hud = {}
Hud.pause_bleed = true

function Hud:start()
    self.sub = scene.find("Subtitle")
end

function Hud:update(dt)
    if Voice.hide_at and time.now() >= Voice.hide_at and self.sub then
        self.sub:set_visible(false)
        Voice.hide_at = nil
    end
    -- Before the night (boot.luau) the pause key does nothing: the clock is already stopped.
    if not S.booting and input.action_pressed("pause") then
        S.paused = not S.paused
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
