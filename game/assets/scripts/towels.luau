-- The five dish towels (design/GAME_DESIGN.md sections 10 and 20; story/STORY_BIBLE.md the rules).
-- Mary embroidered one of the Sweetheart's rules on each in 1968, in Slovak, with a picture. Every
-- night from 1968 to 1984 they covered the mirrors. Tonight two still do: the hall mirror (rule 1)
-- and the bathroom medicine cabinet (rule 5, the one a player must uncover to read). The other
-- three are folded in the linen closet.
--
-- A towel is evidence and a tool. Taken down, its rule is read (S.knows, telemetry only; the
-- game never shows a checklist) and the glass behind it becomes a door again (glass.luau).
-- Hanging one back means standing in front of the glass for 3 s, looking into it: the first
-- forced gaze. And the house remembers what moved: while nobody is looking, a towel can slip
-- off its glass to the floor.
--
-- Pure logic only; scripts/towel.luau is the behaviour on each towel entity.
local Towels = {}

Towels.COVER_SECONDS = 3.0      -- standing in front of the glass to hang it
Towels.COVER_REACH = 1.4        -- metres from the eyes to the glass while hanging it
Towels.COVER_FACING = 0.9       -- cos of the largest angle between his gaze and the glass
Towels.SLIP_PER_SECOND = 1 / 150   -- chance per unseen second while the Director builds
Towels.SLIP_UNSEEN = 12         -- seconds the glass must have gone unwatched
Towels.SLIP_DISTANCE = 3.0      -- and he is at least this far away
Towels.SLIP_STAGE = 2           -- never in Stage I

-- The rules as stitched (Slovak; the picture is what is sewn above the words). `rule` is the
-- index in STORY_BIBLE.md.
Towels.RULES = {
    [1] = { sk = "Stojí len za tebou.", picture = "a back", en = "It only stands behind you." },
    [2] = { sk = "Má tvár toho, kto bude stáť za tebou na konci.", picture = "a face",
            en = "It wears the face of the one who will stand behind you at the end." },
    [3] = { sk = "Prichádza cez sklo, keď sa pozeráš.", picture = "a window", en = "It comes in through the glass when you look." },
    [4] = { sk = "Spýta sa: Kto je to? Neodpovedaj menom.", picture = "a mouth", en = "It asks: Who's that? Do not answer with a name." },
    [5] = { sk = "Keď zomrie ten, za kým stojí, hľadá si nový chrbát.", picture = "a cellar stair",
            en = "When the one it stands behind dies, it looks for a new back." },
}

-- What Paul sees when he unfolds one: the picture and the words, untranslated.
function Towels.reading(rule)
    local r = Towels.RULES[rule]
    if not r then return nil end
    return "Red thread, under " .. r.picture .. ": \"" .. r.sk .. "\""
end

-- Can he hang it now? eye/fwd: his eyes and gaze, glass: the glass centre.
function Towels.can_cover(eye, fwd, glass)
    local to = glass - eye
    local d = vector.magnitude(to)
    if d < 0.05 or d > Towels.COVER_REACH then return false end
    return vector.dot(to / d, fwd) >= Towels.COVER_FACING
end

-- Advance hanging by dt: returns the new progress (0..COVER_SECONDS) and whether it is done.
-- Looking away or stepping back loses it: he has to start again.
function Towels.cover_step(progress, dt, ok)
    if not ok then return 0, false end
    progress += dt
    return math.min(progress, Towels.COVER_SECONDS), progress >= Towels.COVER_SECONDS
end

-- Chance this frame that a hung towel slips off. unseen: seconds since the glass was last seen
-- (nil: never), dist: Paul to the glass, st: Director state, forced: a scripted beat (the hall
-- towel in Stage II) that only waits for nobody to be looking.
function Towels.slip_chance(dt, stage, st, unseen, dist, forced)
    if stage < Towels.SLIP_STAGE then return 0 end
    if (unseen or math.huge) < Towels.SLIP_UNSEEN or dist < Towels.SLIP_DISTANCE then return 0 end
    if forced then return 1 end
    if st ~= "BUILD" and st ~= "PEAK" then return 0 end
    return math.clamp(Towels.SLIP_PER_SECOND * dt, 0, 1)
end

-- Where a towel comes to rest under a glass of centre c facing normal n: a step out from the
-- wall, on the floor at floor_y.
function Towels.fall_point(c, n, floor_y)
    return vector.create(c.x + n.x * 0.25, floor_y + 0.015, c.z + n.z * 0.25)
end

return Towels
