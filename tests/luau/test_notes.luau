-- Lorraine's notes: when each appears, the cap of three, the fuse-box note's kept place.
local Notes = require("scripts/notes")
local T = {}

local function ctx(t)
    t.stage = t.stage or 1
    return t
end

function T.door_note_is_always_there()
    assert(Notes.wants("door", ctx({ shown = 3 })))
end

function T.contradictions_follow_the_stages()
    assert(not Notes.wants("lamps", ctx({ stage = 1 })))
    assert(Notes.wants("lamps", ctx({ stage = 2 })))
    assert(not Notes.wants("mouth", ctx({ stage = 2 })))
    assert(Notes.wants("mouth", ctx({ stage = 3 })))
end

function T.the_last_place_is_kept_for_the_fuse_box()
    assert(not Notes.wants("mouth", ctx({ stage = 3, shown = 2 })), "two up: only the fuse note may come")
    assert(Notes.wants("fuse_box", ctx({ shown = 2, fuse_dead = true })))
    assert(Notes.wants("mouth", ctx({ stage = 3, shown = 1, fuse_shown = true })))
end

function T.never_more_than_three()
    assert(not Notes.wants("fuse_box", ctx({ shown = 3, fuse_dead = true })))
    assert(not Notes.wants("lamps", ctx({ stage = 4, shown = 3, fuse_shown = true })))
end

function T.every_note_has_text()
    for _, id in { "door", "fridge", "nightstand", "fuse_box", "lamps", "mouth" } do
        assert(type(Notes.TEXT[id]) == "string" and #Notes.TEXT[id] > 0, id)
    end
end

return T
