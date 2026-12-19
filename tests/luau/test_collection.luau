-- The Evil Banana collection (scripts/collection.luau, ROADMAP G-45).
local C = require("scripts/collection")
local T = {}

function T.exactly_eight_unique_items()
    assert(C.COUNT == 8, "eight, always")
    local ids, stitches = {}, {}
    for _, it in C.ITEMS do
        assert(not ids[it.id], "duplicate id " .. it.id)
        assert(not stitches[it.stitches], "duplicate stitch count " .. it.stitches)
        ids[it.id] = true
        stitches[it.stitches] = true
        assert(it.stitches >= 1 and it.stitches <= 8)
        assert(type(it.text) == "string" and #it.text > 20)
    end
end

function T.the_stitches_spell_upstairs()
    assert(C.solution() == "UPSTAIRS", C.solution())
end

function T.the_clues_for_the_ring_and_the_wait_are_in_the_set()
    local ring, wait = false, false
    for _, it in C.ITEMS do
        if string.find(it.text, "ring of white grains", 1, true) then ring = true end
        if string.find(it.text, "five minutes apart", 1, true) then wait = true end
    end
    assert(ring and wait)
end

function T.taking_one_twice_counts_once()
    local p = C.new()
    assert(C.add(p, "eb_furnace"))
    assert(not C.add(p, "eb_furnace"), "second take is refused")
    assert(C.count(p) == 1)
    assert(not C.add(p, "not_an_item"), "unknown ids are not taken")
    assert(C.count(p) == 1)
end

function T.complete_only_with_all_eight()
    local p = C.new()
    for k, it in C.ITEMS do
        assert(not C.complete(p), "not complete at " .. (k - 1))
        C.add(p, it.id)
    end
    assert(C.complete(p))
end

function T.normalize_fails_safe()
    assert(C.count(C.normalize(nil)) == 0)
    assert(C.count(C.normalize("garbage")) == 0)
    assert(C.count(C.normalize({ found = 7 })) == 0)
    local p = C.normalize({ found = { eb_furnace = true, bogus = true, eb_tess_shelf = 123.5 } })
    assert(C.count(p) == 2 and C.has(p, "eb_furnace") and C.has(p, "eb_tess_shelf"))
    local l = C.normalize({ found = { "eb_furnace", "eb_furnace", "eb_pauls_box" } })
    assert(C.count(l) == 2, "a list of ids is read too, without duplicates")
end

-- A fake save slot store, like VICTUS `save`.
local function fake(slots, broken)
    return {
        available = function() return true end,
        exists = function(k) return slots[k] ~= nil end,
        read = function(k) if broken then error("corrupt") end return slots[k] end,
        write = function(k, v) slots[k] = v end,
    }
end

function T.its_own_slot_survives_the_night_save_being_deleted()
    local slots = { night = { clock = 100 } }
    local io = fake(slots)
    local p = C.load(io)
    C.add(p, "eb_pauls_box")
    assert(C.store(p, io))
    slots.night = nil                       -- the night ends (night.luau deletes its save)
    local again = C.load(io)
    assert(C.has(again, "eb_pauls_box"), "kept across nights")
    assert(slots.telemetry == nil, "never written to telemetry")
    assert(C.SLOT ~= "night" and C.SLOT ~= "telemetry" and C.SLOT ~= "settings")
end

function T.a_corrupt_or_missing_profile_is_a_clean_one()
    local p = C.load(fake({ profile = { found = { eb_furnace = true } } }, true))
    assert(C.count(p) == 0, "read error")
    assert(C.count(C.load(fake({}))) == 0, "no slot")
    local none = { available = function() return false end }
    assert(C.count(C.load(none)) == 0 and not C.store(C.new(), none), "no save system")
end

return T
