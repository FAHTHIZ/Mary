-- Oxygen, Lorraine's notes and the 1943 scene: the pure parts.
local Oxygen = require("scripts/oxygen")
local Notes = require("scripts/notes")
local Scene = require("scripts/cellar_1943")
local T = {}

function T.oxygen_needs_power_or_the_valve()
    assert(Oxygen.supplied(true, false) and Oxygen.supplied(false, true) and not Oxygen.supplied(false, false))
    local p, n = Oxygen.distress(10)
    assert(p == 0 and n == 0, "a grace period")
    p, n = Oxygen.distress(120)
    assert(p > 0 and n > 0)
end

function T.notes_appear_for_reasons_and_at_most_three()
    assert(Notes.wants("door", {}))
    assert(not Notes.wants("fridge", { stage = 3, overdosed = false }))
    assert(Notes.wants("fridge", { stage = 3, overdosed = true, shown = 0 }))
    assert(Notes.wants("fuse_box", { fuse_dead = true, shown = 2 }))
    assert(not Notes.wants("fuse_box", { fuse_dead = true, shown = 3 }))
    assert(Notes.wants("nightstand", { stage = 2, turns = 1 }))
    assert(not Notes.wants("nightstand", { stage = 1, turns = 1 }))
end

function T.the_stairs_are_where_the_house_says()
    assert(Scene.on_stairs(vector.create(6.7, -1.0, 7.0), -2.16))
    assert(not Scene.on_stairs(vector.create(3.0, -1.0, 7.0), -2.16))
    assert(not Scene.on_stairs(vector.create(6.7, 0.5, 7.0), -2.16), "the kitchen floor is not the stairs")
    local y0 = Scene.tread_y(6.05)
    local y8 = Scene.tread_y(8.2)
    assert(y0 > y8 and math.abs(y0 + 0.216) < 1e-6)
end

function T.answers()
    assert(Scene.resolve(true, 3) == "SPOKE_NAME", "speaking counts even while backing away")
    assert(Scene.resolve(false, 1.5) == "FLED")
    assert(Scene.resolve(false, 0.2) == "SILENT")
end

return T
