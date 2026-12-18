-- The hospice comfort kit in the fridge door (design/GAME_DESIGN.md section 5.1): the morphine
-- concentrate and its dropper. Interact takes it (S.has_kit). Then, anywhere, holding Interact
-- with nothing in reach draws (dropper.luau; paul.luau sets S.drawing). Giving it is at her
-- bedside: interact on Mary with a filled dropper (mary.luau).
local S = require("scripts/state")
local Dropper = require("scripts/dropper")
local Voice = require("scripts/voice")

local Kit = {}

function Kit:start()
    self.d = { ml = S.dropper_ml or 0, t = 0 }
end

function Kit:on_event(name, p)
    if name == "interact" and p and p.name == self.entity.name and not S.has_kit then
        S.has_kit = true
        Voice.show("Morphine concentrate, 20 mg/mL, and the dropper. Lorraine's label: 0.25 mL under the tongue, every hour as needed.", 6)
        audio.play("audio/sfx/cloth_take.wav", { volume = 0.2, pitch = 1.8, bus = "Sfx", position = self.entity.world_position })
    elseif name == "dose_given" then
        self.d.ml = 0
        self.d.t = 0
    end
end

function Kit:update(dt)
    if S.paused then return end  -- pausing truly stops the clock (hud.luau)
    if not S.has_kit then return end
    self.d.ml = S.dropper_ml or self.d.ml
    local before = self.d.ml
    local after = Dropper.draw(self.d, dt, S.drawing == true)
    S.dropper_ml = after
    if after ~= before then
        local text = Dropper.seen(before, after)
        if text then Voice.show(text, 1.6) end
    end
end

return Kit
