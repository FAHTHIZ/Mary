-- Lorraine's notes, in her hand (story/STORY_BIBLE.md sections 4-6). One script per note
-- entity; property `id` picks the text. The door note is there from 1:58 (the tutorial). The
-- others are not there until they are: each appears where no note was before, in answer to
-- something Paul did or did not do, never while he is looking at the place (a note that
-- appears in view is a jumpscare; one that was simply there when he looks back is the house).
-- At most three appear in a night (design/GAME_DESIGN.md: contradictory notes, cap 3).
local S = require("scripts/state")
local Voice = require("scripts/voice")

local Notes = {}
Notes.CAP = 3
Notes.TEXT = {
    door = "Paul: 0.25 mL under the tongue if she's hurting. Turn her every 2 hrs, left-back-right, "
        .. "pillow behind her. I turned her at 11:50. Swab her mouth, she can't swallow now. Kit is in "
        .. "the fridge door, top shelf, if she gets agitated or rattly. You're doing good. -L",
    fridge = "Paul. Not more than the chart. Not tonight. I mean it. -L",
    nightstand = "Good turn. Pillow behind her back, not under. She likes the window side. -L",
    fuse_box = "Baby, it's not behind you. It's behind HER. Look where she looks.",
    -- research/08 C13: each sensible alone; together he cannot obey both (care needs light,
    -- and light makes doors).
    lamps = "Keep the lamps low at night, it upsets her eyes. -L",
    mouth = "Don't do her mouth in the dark, you'll hurt her gums. -L",
}

-- Pure: should note `id` appear now?
-- ctx = { shown (count, door excluded), stage, overdosed, turns, fuse_dead, fuse_shown }
function Notes.wants(id, ctx)
    if id == "door" then return true end
    if (ctx.shown or 0) >= Notes.CAP then return false end
    if id == "fuse_box" then return ctx.fuse_dead == true end
    -- The last place is kept for the fuse-box note, which the night needs.
    if not ctx.fuse_shown and (ctx.shown or 0) >= Notes.CAP - 1 then return false end
    if id == "lamps" then return ctx.stage >= 2 end
    if id == "mouth" then return ctx.stage >= 3 end
    if id == "fridge" then return ctx.overdosed == true and ctx.stage >= 2 end
    if id == "nightstand" then return (ctx.turns or 0) >= 1 and ctx.stage >= 2 end
    return false
end

Notes.id = "door"     -- property: door | fridge | nightstand | fuse_box | lamps | mouth

function Notes:start()
    S.keep(self)   -- crash recovery (state.luau)
    self.id = self.id or "door"
    self.up = self.up or (self.id == "door")
    self.entity:set_visible(self.up)
    if self.up then self.entity:add_tag("interactable") else self.entity:remove_tag("interactable") end
    self.read = false
end

function Notes:in_view()
    local p = S.paul_script
    if not (p and p.eyes and p.eyes.valid) then return false end
    local to = self.entity.world_position - p.eyes.world_position
    local d = vector.magnitude(to)
    return d < 12 and vector.dot(to / math.max(d, 0.01), p.eyes.world_forward) > 0.55
end

function Notes:update(dt)
    if self.up or S.paused then return end
    local ctx = { shown = S.notes_shown or 0, stage = S.stage, overdosed = S.mary.overdosed,
        turns = S.turns or 0, fuse_dead = S.fuse_dead, fuse_shown = S.fuse_note_shown == true }
    if Notes.wants(self.id, ctx) and not self:in_view() then
        self.up = true
        S.notes_shown = (S.notes_shown or 0) + 1
        if self.id == "fuse_box" then S.fuse_note_shown = true end
        self.entity:set_visible(true)
        self.entity:add_tag("interactable")
        table.insert(S.events_log, { id = "note_" .. self.id, t = S.clock })
    end
end

function Notes:on_event(name, p)
    if name ~= "interact" or not p or p.name ~= self.entity.name or not self.up then return end
    audio.play("audio/sfx/paper.wav", { volume = 0.35, bus = "Sfx", position = self.entity.world_position })
    Voice.show(Notes.TEXT[self.id] or "", nil)
    if not self.read then
        self.read = true
        if self.id == "fuse_box" then S.add_nerve(-8) end
    end
end

function Notes:save_state() return { up = self.up, read = self.read } end
function Notes:load_state(d)
    if not d then return end
    local was = self.up
    self.up, self.read = d.up == true, d.read == true
    -- The count of notes shown is not saved; rebuild it (an update may already have counted this one).
    if self.id ~= "door" and self.up ~= was then
        S.notes_shown = math.max(0, (S.notes_shown or 0) + (if self.up then 1 else -1))
    end
    if self.id == "fuse_box" then S.fuse_note_shown = self.up end
    self.entity:set_visible(self.up == true)
    -- start() ran before the restore: a note that was up must be readable again.
    if self.up then self.entity:add_tag("interactable") else self.entity:remove_tag("interactable") end
end

return Notes
