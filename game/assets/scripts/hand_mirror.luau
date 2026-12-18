-- Zuzana Kostelnik's hand mirror (design/GAME_DESIGN.md section 18). The one Mary held on the
-- cellar stairs in 1943. Found in the third hat box in the linen closet (hat_boxes.luau sets
-- S.has_hand_mirror). Hold (RMB / LT) away from Mary raises it to the left of his view, angled
-- back over his shoulder: a true reflection of what is behind him, and the only way to look back
-- without turning. It is glass: while raised it is always an open door (eyes.luau) and Gaze rises
-- 1 per second. Lowered, it is tagged "covered" (out of sight, nothing to look into).
--
-- This script is on the Mirror entity, a child of Paul's Eyes (tools/build_house.py).
local S = require("scripts/state")

local Hand = {}
Hand.raise_seconds = 0.3   -- lifting it into view
Hand.GAZE_PER_SECOND = 1

-- Where it is at raise r (0 lowered, out of view below; 1 raised), in the eyes' local space.
function Hand.local_position(r)
    local low = vector.create(-0.20, -0.48, -0.24)
    local up = vector.create(-0.21, -0.09, -0.44)
    local k = r * r * (3 - 2 * r)
    return low + (up - low) * k
end

-- Should it be up this frame? Only if he has it, wants it, and his hands are free.
function Hand.wanted(has, hold, holding_hand, at_mary, carrying, body)
    return has == true and hold and not holding_hand and not at_mary and carrying == nil and body ~= "none"
end

function Hand:start()
    self.r = 0
    self.up = false
    self.back = self.entity:find_child("Hand Mirror Back")
    self.entity:add_tag("covered")
    self:place()
end

function Hand:place()
    self.entity.position = Hand.local_position(self.r)
    local shown = self.r > 0.02
    self.entity:set("Mirror", { visible = shown and self.r > 0.9 })
    if self.back and self.back.valid then self.back:set_visible(shown) end
end

function Hand:update(dt)
    if S.paused then return end  -- pausing truly stops the clock (hud.luau)
    local want = S.hand_mirror_wanted == true
    local nr = math.clamp(self.r + (if want then dt else -dt) / Hand.raise_seconds, 0, 1)
    if nr ~= self.r then
        self.r = nr
        self:place()
    end
    local up = self.r >= 1
    if up ~= self.up then
        self.up = up
        if up then self.entity:remove_tag("covered") else self.entity:add_tag("covered") end
        events.emit("hand_mirror", { raised = up })
    end
    S.hand_mirror_raised = up
    S.hand_mirror = self.entity
    if up then S.add("gaze", Hand.GAZE_PER_SECOND * dt) end
end

return Hand
