-- The VOID ritual (design/SECRET_CONTENT_AND_VOID_ENDING.md section 6). Pure rules: the salt
-- trail, the closed-ring test, the time window and the wait. scripts/salt.luau is the engine side.
--
-- The trail is a list of floor points (x, z) with stroke breaks. Salt falls from the canister
-- POUR_AHEAD in front of his feet, so turning on the spot while pouring lays a ring of that radius
-- round him; walking while pouring draws anything else. A ring is accepted when:
--   - the newest point comes back within CLOSE of an earlier one (the ends join and overlap),
--   - the stretch between them is one unbroken stroke with no step longer than MAX_GAP,
--   - that loop winds once round Paul, and no point of it is closer than CLEAR to him
--     (his collision capsule is 0.23 m; he must be standing inside it, not on it),
--   - and the loop is not so large that "round him" means "round the room" (MAX_RADIUS).
-- Points only exist where the salt landed on walkable floor (salt.luau checks that before adding).
local S = require("scripts/state")

local R = {}

R.POUR_AHEAD = 0.45   -- m in front of his feet: where the stream lands
R.STEP = 0.05         -- m between recorded points (and grains on the floor)
R.MAX_GAP = 0.20      -- m: a longer step is a gap, not a trail
R.CLOSE = 0.12        -- m: the ends must meet this close (a small overlap)
R.MIN_POINTS = 24     -- a loop shorter than ~1.2 m cannot go round a man
R.CLEAR = 0.30        -- m: every point at least this far from him (capsule 0.23 + salt)
R.MAX_RADIUS = 1.10   -- m: furthest point of the loop from him
R.CAPACITY = 400      -- points of salt in a canister (20 m of trail: a ring is about 2.8 m)

R.WAIT = 300          -- five full minutes of unpaused night
R.DARK = 10           -- the ten-second darkening
R.OPEN = S.at(3, 2)   -- Stage V
-- Latest moment a ring can be accepted: the wait and the darkening must both finish before the
-- 3:10 verdict, with one second to spare so the two can never land on the same frame.
R.LATEST = S.at(3, 10) - R.WAIT - R.DARK - 1   -- 3:04:49

function R.new_trail() return { pts = {}, poured = 0, stroke = 0 } end

-- A new stroke: the next point does not join the last one.
function R.lift(t) t.stroke += 1 end

local function dist(ax, az, bx, bz)
    local dx, dz = ax - bx, az - bz
    return math.sqrt(dx * dx + dz * dz)
end

-- Should a point at (x, z) be recorded? (Far enough from the last point of this stroke.)
function R.wants(t, x, z)
    if t.poured >= R.CAPACITY then return false end
    local last = t.pts[#t.pts]
    if not last or last.s ~= t.stroke then return true end
    return dist(last.x, last.z, x, z) >= R.STEP
end

-- Records a point. If he swung faster than STEP per frame, the line between is filled in so a
-- quick turn is still a trail (up to MAX_GAP; beyond that it is a gap).
function R.add(t, x, z)
    local last = t.pts[#t.pts]
    if last and last.s == t.stroke then
        local d = dist(last.x, last.z, x, z)
        if d > R.MAX_GAP then
            t.stroke += 1
        elseif d > R.STEP * 1.5 then
            local n = math.floor(d / R.STEP)
            for i = 1, n - 1 do
                local f = i / n
                table.insert(t.pts, { x = last.x + (x - last.x) * f, z = last.z + (z - last.z) * f, s = t.stroke })
                t.poured += 1
            end
        end
    end
    table.insert(t.pts, { x = x, z = z, s = t.stroke })
    t.poured += 1
end

-- Winding number of the loop pts[i..j] (closed j -> i) round (px, pz).
function R.winding(pts, i, j, px, pz)
    local total = 0
    local prev = math.atan2(pts[j].z - pz, pts[j].x - px)
    for k = i, j do
        local a = math.atan2(pts[k].z - pz, pts[k].x - px)
        local d = a - prev
        if d > math.pi then d -= 2 * math.pi elseif d < -math.pi then d += 2 * math.pi end
        total += d
        prev = a
    end
    return math.floor(total / (2 * math.pi) + 0.5)
end

-- Is there a closed ring round (px, pz) ending at the newest point? Returns i, j (the loop) or nil.
function R.closed(t, px, pz)
    local pts = t.pts
    local j = #pts
    if j < R.MIN_POINTS then return nil end
    local e = pts[j]
    for i = j - R.MIN_POINTS + 1, 1, -1 do
        local p = pts[i]
        if p.s ~= e.s then return nil end   -- a break before it: no unbroken loop further back
        if dist(p.x, p.z, e.x, e.z) <= R.CLOSE then
            if R.ring_ok(pts, i, j, px, pz) then return i, j end
        end
    end
    return nil
end

-- The loop pts[i..j] as a ring round him: winds once, clear of him, not too large, no gaps.
function R.ring_ok(pts, i, j, px, pz)
    for k = i, j do
        local p = pts[k]
        local d = dist(p.x, p.z, px, pz)
        if d < R.CLEAR or d > R.MAX_RADIUS then return false end
        if p.s ~= pts[j].s then return false end
        if k > i and dist(p.x, p.z, pts[k - 1].x, pts[k - 1].z) > R.MAX_GAP then return false end
    end
    return math.abs(R.winding(pts, i, j, px, pz)) == 1
end

-- Still inside the accepted ring (he may shift his feet, not step over it).
function R.inside(ring, px, pz)
    if not ring then return false end
    local n = #ring
    for k = 1, n do
        if dist(ring[k].x, ring[k].z, px, pz) < 0.08 then return false end   -- standing on the salt
    end
    local w = R.winding(ring, 1, n, px, pz)
    return math.abs(w) == 1
end

-- Copies the loop out of the trail.
function R.ring(t, i, j)
    local out = {}
    for k = i, j do table.insert(out, { x = t.pts[k].x, z = t.pts[k].z, s = 0 }) end
    return out
end

-- Can a ring be accepted now? The eight, the room, the window.
function R.eligible(complete, room, clock)
    return complete == true and room == "pauls_room" and clock >= R.OPEN and clock <= R.LATEST
end

-- The darkening: 0 at the start, 1 at the end of the ten seconds (smooth, no flash).
function R.dark(t)
    local f = math.clamp(t / R.DARK, 0, 1)
    return f * f * (3 - 2 * f)
end

return R
