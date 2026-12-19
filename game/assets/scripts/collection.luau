-- The Evil Banana collection (design/SECRET_CONTENT_AND_VOID_ENDING.md, ROADMAP G-45).
-- Eight unique, hidden physical tributes to the studio. Taking one is quiet: a small sound, the
-- object leaves the world, nothing on screen says "3 of 8". The set persists across nights,
-- crashes and new runs in its own "profile" save slot, never in the night save (deleted when the
-- night ends) or the telemetry slot (not progression).
--
-- The clue chain: each object has its studio stitches (the logo has three) counted out from one
-- to eight, and one scratched letter. Read in stitch order the letters spell UPSTAIRS. Two of them
-- carry the rest: a ring of white grains (salt, a closed ring) and a clock face whose hands are
-- five minutes apart (the wait). None of this is ever written down for the player.
--
-- Pure rules; collectible.luau is the object in the house, ritual.luau the use of the set.
local Collection = {}

Collection.SLOT = "profile"
Collection.VERSION = 1

-- id, stitches (the reading order), letter, what Paul sees when he takes it.
Collection.ITEMS = {
    { id = "eb_cellar_shelf",  stitches = 1, letter = "U",
      text = "A little yellow banana, carved and painted, standing on the canning shelf. An angry eye. One black stitch across its back, and a U scratched under it." },
    { id = "eb_furnace",       stitches = 2, letter = "P",
      text = "A banana no longer than his thumb, standing at the furnace's foot as if it came down to get warm. Two stitches. A P cut into its base." },
    { id = "eb_kitchen_counter", stitches = 3, letter = "S",
      text = "A sticker on the end of the counter, down by the kick: a yellow banana with an angry eye. Three stitches, like a scar. Someone has inked an S beside it." },
    { id = "eb_front_clock",   stitches = 4, letter = "T",
      text = "Behind the mantel clock, a tiny figure with a scowl. Four stitches. On its belly a clock face, the hands five minutes apart. A T on its foot." },
    { id = "eb_dining_tea",    stitches = 5, letter = "A",
      text = "Beside the good tea set, a china banana that was never part of it. Five stitches painted on. An A under the glaze." },
    { id = "eb_tess_shelf",    stitches = 6, letter = "I",
      text = "A felt patch on Tess's shelf, hand sewn, a yellow banana glaring out of it. Six stitches in black thread. An I embroidered in the corner." },
    { id = "eb_linen_closet",  stitches = 7, letter = "R",
      text = "A paper banana cut out and glued to the shelf's edge. Seven stitches drawn in pencil, and a ring of white grains drawn round its feet. An R." },
    { id = "eb_pauls_box",     stitches = 8, letter = "S",
      text = "On the box of his old things, a yellow banana figurine he does not remember owning. Eight stitches. An S." },
}

Collection.COUNT = #Collection.ITEMS   -- 8, always; no duplicates, no random count

local BY_ID = {}
for _, it in Collection.ITEMS do BY_ID[it.id] = it end

function Collection.item(id) return BY_ID[id] end
function Collection.is_item(id) return BY_ID[id] ~= nil end

-- The word the stitches spell (developer check; the game never shows it).
function Collection.solution()
    local ordered = table.clone(Collection.ITEMS)
    table.sort(ordered, function(a, b) return a.stitches < b.stitches end)
    local s = ""
    for _, it in ordered do s ..= it.letter end
    return s
end

-- A clean profile.
function Collection.new() return { version = Collection.VERSION, found = {} } end

-- Whatever came out of the slot (missing, corrupt, older, hand-edited) becomes a valid profile.
-- Unknown ids are dropped; the night save is never touched.
function Collection.normalize(d)
    local p = Collection.new()
    if type(d) ~= "table" or type(d.found) ~= "table" then return p end
    for k, v in d.found do
        -- Stored as id -> true (or the clock it was found at); tolerate a list of ids too.
        local id = if type(k) == "string" then k elseif type(v) == "string" then v else nil
        if id and BY_ID[id] then p.found[id] = true end
    end
    return p
end

-- Take one. Returns true only the first time; taking it again never changes the count.
function Collection.add(p, id)
    if not BY_ID[id] or p.found[id] then return false end
    p.found[id] = true
    return true
end

function Collection.has(p, id) return p.found[id] == true end

function Collection.count(p)
    local n = 0
    for id in p.found do if BY_ID[id] then n += 1 end end
    return n
end

function Collection.complete(p) return Collection.count(p) == Collection.COUNT end

-- Slot I/O through VICTUS `save`, failing safe: a missing or unreadable profile is a clean one.
function Collection.load(io)
    io = io or save
    if not io or not io.available() or not io.exists(Collection.SLOT) then return Collection.new() end
    local ok, d = pcall(io.read, Collection.SLOT)
    if not ok then return Collection.new() end
    return Collection.normalize(d)
end

function Collection.store(p, io)
    io = io or save
    if not io or not io.available() then return false end
    local ok = pcall(io.write, Collection.SLOT, { version = Collection.VERSION, found = p.found }, "Mary - profile")
    return ok
end

return Collection
