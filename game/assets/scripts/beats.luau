-- Small fixed beats of the night that belong to no single object (story/STORY_BIBLE.md
-- section 5). One instance, on the "Beats" entity.
--   2:52  the shotgun, heard for real if Paul is outside or near a window on the east side
--   car   the Buick under two centimetres of glaze: the door is frozen shut, and later the
--         starter only clicks (the way out of the night is not a way out)
--   linen the dressing supplies on the linen shelf (mary.luau changes the dressing)
local S = require("scripts/state")
local Settings = require("scripts/settings")
local Voice = require("scripts/voice")

local Beats = {}
Beats.PRUITT = vector.create(15.2, 1.2, 5.0)

function Beats:start()
    S.keep(self)   -- crash recovery (state.luau)
    self.car_tries = 0
end

function Beats:on_event(name, p)
    if name == "shotgun" then
        local inside = S.room ~= "outside" and S.room ~= "porch" and S.room ~= "back_porch"
        audio.play("audio/sfx/shotgun_real.wav", {
            volume = Settings.sting(if inside then 0.35 else 0.9, S.vigil), bus = "Sfx", position = Beats.PRUITT, priority = 220,
        })
        events.emit("sound", { kind = "shot", position = Beats.PRUITT, volume = 1, source = "world" })
        return
    end
    if name ~= "interact" or not p then return end
    if p.name == "Buick LeSabre (iced)" then
        self.car_tries += 1
        local pos = vector.create(-3.5, 0.4, -10)
        if self.car_tries == 1 then
            audio.play("audio/sfx/ice_crack.wav", { volume = 0.6, bus = "Sfx", position = pos })
            Voice.show("Walter's Buick, under two centimetres of ice. The door handle will not lift.", 3.5)
        elseif self.car_tries == 2 then
            audio.play("audio/sfx/car_door_ice.wav", { volume = 0.7, bus = "Sfx", position = pos })
            Voice.show("He breaks the door free with his shoulder. The cold seat. The key from the visor.", 3.5)
        else
            audio.play("audio/sfx/starter_click.wav", { volume = 0.6, bus = "Sfx", position = pos })
            Voice.show(if self.car_tries == 3 then "Click. Click. The battery is dead in the cold."
                else "Click.", 2.5)
            if self.car_tries == 3 then S.fire("car_dead") end
        end
    elseif p.name == "Dressing Supplies" then
        if S.has_dressing then
            Voice.show("Foam pads, gauze, saline. He already has what he needs.", 2.5)
        elseif S.mary.dressing_changed then
            -- One change a night: the pad he put on is clean until Lorraine comes at ten.
            Voice.show("Foam pads, gauze, saline. He changed it tonight; the new pad is clean.", 2.5)
        else
            S.has_dressing = true
            audio.play("audio/sfx/cloth_take.wav", { volume = 0.3, bus = "Sfx", position = nil })
            Voice.show("A foam pad, gauze, a bottle of saline. Lorraine's handwriting on the box: SACRUM.", 3.5)
        end
    end
end

function Beats:save_state() return { car = self.car_tries, dressing = S.has_dressing } end
function Beats:load_state(d)
    if not d then return end
    self.car_tries = d.car or 0
    S.has_dressing = d.dressing
end

return Beats
