-- The shadow leak (research/08 C10, ROADMAP G-25). The Sweetheart is "only in glass", but a body
-- that exists has a shadow, and a lamp behind Paul throws it past him onto the floor or a wall.
-- Its reflection body stays reflection_only; a twin on VICTUS's shadow_only layer (ADR-0392)
-- casts into the shadow maps and is never drawn.
-- Rules: only frontstage (Director BUILD or PEAK, never RELAX), at most one frontstage step in
-- four, and only from a lit lamp that is behind Paul, further back than the Sweetheart, in range
-- and with nothing solid between it and the body. After the fuse there are no lamps upstairs, so
-- the dark has no shadows in it. Pure part: Leak.decide / Leak.casts / Leak.pick
-- (tests/luau/test_shadow_leak.luau).
local Leak = {}

Leak.EVERY = 4        -- at most one frontstage step in four
Leak.CHANCE = 0.5     -- of the steps allowed, about half leak
Leak.BEHIND = 0.2     -- the lamp is behind Paul: forward component below -this (metres)
Leak.REACH = 0.8      -- of the light's range: past that a shadow is too faint to read
Leak.CHEST = 1.4      -- height on the body the lamp must see

-- A frontstage step happened. `st` is {since = steps since the last leak}. Returns true when this
-- step should leak (if a lamp allows it).
function Leak.decide(st, director, roll)
    if not (director == nil or director == "BUILD" or director == "PEAK") then return false end
    st.since = (st.since or Leak.EVERY) + 1
    if st.since < Leak.EVERY then return false end
    if roll >= Leak.CHANCE then return false end
    st.since = 0
    return true
end

local function flat(v) return vector.create(v.x, 0, v.z) end

-- Would a light at `light` (range metres) throw the body at `body` ahead of or beside Paul at
-- `paul`, who faces `fwd`?
function Leak.casts(light, range, body, paul, fwd)
    local f = flat(fwd)
    local fl = vector.magnitude(f)
    if fl < 1e-4 then return false end
    f = f / fl
    if vector.dot(flat(light - paul), f) > -Leak.BEHIND then return false end   -- behind him
    if vector.dot(flat(body - light), f) <= 0 then return false end              -- it is between
    return vector.magnitude(body - light) <= range * Leak.REACH
end

-- The nearest light (of {pos, range, lit, clear}) that casts it, or nil. `clear(pos)` says the
-- lamp can see the body (a physics ray in the game; any function in tests).
function Leak.pick(lights, body, paul, fwd, clear)
    local best, bd = nil, math.huge
    for _, l in lights do
        if l.lit and Leak.casts(l.pos, l.range, body, paul, fwd) then
            local d = vector.magnitude(body - l.pos)
            if d < bd and (clear == nil or clear(l.pos)) then best, bd = l, d end
        end
    end
    return best
end

return Leak
