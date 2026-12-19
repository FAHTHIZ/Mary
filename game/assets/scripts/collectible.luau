-- One Evil Banana tribute in the house (scripts/collection.luau; design/SECRET_CONTENT_AND_VOID_ENDING.md).
-- The entity is the yellow body, with its black marks as the child "<name> Marks". Interact takes
-- it: one look at it (the caption is what Paul sees in his hand, which is where the clues are),
-- a small dry sound, and it is in his pocket for good. No jingle, no counter, no banner.
-- Already taken on an earlier night: it is not there.
local S = require("scripts/state")
local Voice = require("scripts/voice")
local Collection = require("scripts/collection")

local Collectible = {}

-- One profile for the whole house, loaded once per launch (every tribute shares it).
local function profile()
    if not S.eb_profile then S.eb_profile = Collection.load() end
    return S.eb_profile
end

function Collectible:hide()
    self.entity:set_visible(false)
    if self.entity:has_tag("interactable") then self.entity:remove_tag("interactable") end
    local m = self.entity:find_child(self.entity.name .. " Marks")
    if m and m.valid then m:set_visible(false) end
end

function Collectible:start()
    self.id = self.id or ""
    if not Collection.is_item(self.id) then
        log.warn("collectible: unknown id " .. tostring(self.id) .. " on " .. self.entity.name)
        return
    end
    if Collection.has(profile(), self.id) then self:hide() end
end

function Collectible:on_event(name, p)
    if name ~= "interact" or not p or p.name ~= self.entity.name then return end
    local it = Collection.item(self.id)
    if not it then return end
    local prof = profile()
    if not Collection.add(prof, self.id) then return end   -- idempotent: never counted twice
    Collection.store(prof)
    Voice.show(it.text, math.max(4, #it.text / 14))
    audio.play("audio/sfx/cloth_take.wav", { volume = 0.12, pitch = 1.9, bus = "Sfx", position = self.entity.world_position })
    table.insert(S.events_log, { id = "evil_banana", t = S.clock, item = self.id, count = Collection.count(prof) })
    self:hide()
end

return Collectible
