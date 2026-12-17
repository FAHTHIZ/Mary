-- A trigger volume covering one room. When Paul's capsule enters, the room becomes current.
-- Property room: "marys_room", "pauls_room", "upstairs_hall", "bathroom", "cellar", ...
local S = require("scripts/state")

local Zone = {}
Zone.room = "unknown"

function Zone:on_trigger_enter(other)
    if other and other:has_tag("player") and S.room ~= self.room then
        S.previous_room = S.room
        S.room = self.room
        events.emit("room", { room = self.room, from = S.previous_room })
    end
end

return Zone
