-- Mary's 1950s hat boxes on the top shelf of the linen closet (story/STORY_BIBLE.md). Three
-- boxes, one per interact. The third holds her mother's hand mirror (hand_mirror.luau).
local S = require("scripts/state")
local Voice = require("scripts/voice")

local Boxes = {}
Boxes.LINES = {
    "A navy pillbox hat with a short veil. A pressed corsage, brown now.",
    "Gloves, a rosary, and a church bulletin from Saints Cyril and Methodius, 1953.",
    "Wrapped in a pillowcase: a small hand mirror with a tortoiseshell back. Her mother's.",
}

function Boxes:start()
    S.keep(self)   -- crash recovery (state.luau)
    self.opened = 0
end

function Boxes:on_event(name, p)
    if name ~= "interact" or not p or p.name ~= self.entity.name then return end
    if self.opened >= #Boxes.LINES then
        Voice.show("Empty hat boxes.", 2)
        return
    end
    self.opened += 1
    Voice.show(Boxes.LINES[self.opened], 4.5)
    audio.play("audio/sfx/cloth_take.wav", { volume = 0.25, pitch = 0.8, bus = "Sfx", position = self.entity.world_position })
    if self.opened == #Boxes.LINES then
        S.has_hand_mirror = true
        table.insert(S.events_log, { id = "hand_mirror_found", t = S.clock })
        events.emit("hand_mirror_found", {})
    end
end

function Boxes:save_state() return { opened = self.opened } end
function Boxes:load_state(d) self.opened = (d and d.opened) or 0 end

return Boxes
