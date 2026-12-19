-- The house's ordinary things (scripts/fixtures.luau).
local F = require("scripts/fixtures")
local T = {}

function T.every_dead_interactable_has_an_answer()
    assert(F.kind({ "sink", "interactable" }) == "sink")
    assert(F.kind({ "fridge", "interactable" }) == "fridge")
    assert(F.kind({ "interactable", "medicine_cabinet" }) == "cabinet")
    assert(F.kind({ "interactable", "seat", "pillow_spot" }) == "recliner")
    assert(F.kind({ "interactable", "bedside_chair" }) == "chair")
    assert(F.kind({ "tv", "interactable", "coverable", "mirror" }) == "tv")
    assert(F.kind({ "interactable", "hall_mirror", "coverable", "mirror" }) == "hall_mirror")
    assert(F.kind({ "interactable", "hall_mirror" }) == "hall_mirror")
    assert(F.kind({ "interactable", "hat_boxes" }) == nil)
end

function T.a_towel_in_hand_leaves_glass_to_the_towel()
    assert(F.kind({ "medicine_cabinet", "interactable", "coverable", "mirror" }, "Towel 5") == nil)
    assert(F.kind({ "sink", "interactable" }, "Towel 5") == "sink")
end

function T.cold_water_once_every_ten_minutes()
    assert(F.sink_ready(nil, 0))
    assert(not F.sink_ready(100, 100 + 599))
    assert(F.sink_ready(100, 100 + 600))
end

function T.every_keepsake_in_the_house_has_a_line()
    assert(F.kind({ "keepsake", "interactable" }, nil) == "keepsake")
    for _, n in { "Crucifix", "Infant of Prague", "Chux Pads", "Sacred Heart", "Parish Calendar", "Walter's Lunch Pail",
        "Get-well Card 2", "Commode", "Pill Organiser" } do
        assert(type(F.KEEPSAKES[n]) == "string", n)
    end
end

return T
