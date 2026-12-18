-- Keyframed camera direction for in-engine sequences (the opening; design/PRODUCTION_BIBLE.md
-- section 4). Pure: no scene access. A shot list is a set of tracks, each a list of keys
-- { t, v } (v a number, or a vector for positions), sampled with an ease per key.
--
-- Mary has no cuts during play, so every sequence is one continuous camera, as if handheld by a
-- man who has just woken up: eases are slow in and slow out, and a breathing sway (about 0.25 Hz,
-- the rate of a tired adult at rest) rides on top. Nothing snaps.
local Cine = {}

Cine.EASE = {
    linear = function(u) return u end,
    smooth = function(u) return u * u * (3 - 2 * u) end,
    out = function(u) return 1 - (1 - u) * (1 - u) end,   -- starts at full speed: only after motion
    inout = function(u) if u < 0.5 then return 4 * u * u * u end return 1 - ((-2 * u + 2) ^ 3) / 2 end,
}
-- heavy: front-loaded effort and a long settle, a body that is heavy getting up. It still starts
-- from rest (zero velocity at u = 0, peak speed a third of the way in): a body cannot go from
-- still to full speed in one frame, and the camera must not either.
Cine.EASE.heavy = function(u) return 1 - (1 - u) ^ 3 * (1 + 3 * u) end

local function lerp(a, b, k) return a + (b - a) * k end

-- Angles: shortest way round, in degrees.
function Cine.lerp_angle(a, b, k)
    local d = ((b - a + 180) % 360) - 180
    return a + d * k
end

-- Sample a track at time t. Keys are sorted by t. Each key may name the ease used to arrive at it.
function Cine.sample(track, t, angle)
    local n = #track
    if n == 0 then return nil end
    if t <= track[1].t then return track[1].v end
    if t >= track[n].t then return track[n].v end
    for i = 2, n do
        local b = track[i]
        if t <= b.t then
            local a = track[i - 1]
            local u = (t - a.t) / math.max(1e-6, b.t - a.t)
            local k = (Cine.EASE[b.ease or "smooth"] or Cine.EASE.smooth)(math.clamp(u, 0, 1))
            if angle then return Cine.lerp_angle(a.v, b.v, k) end
            return lerp(a.v, b.v, k)
        end
    end
    return track[n].v
end

-- Breathing sway: small pitch/roll/height offsets, scaled by `amount` (0..1).
function Cine.breath(t, amount)
    local w = 2 * math.pi * 0.25
    return {
        pitch = math.sin(t * w) * 0.6 * amount,
        roll = math.sin(t * w * 0.5 + 1.1) * 0.35 * amount,
        y = math.sin(t * w) * 0.008 * amount,
    }
end

-- Validates a shot list (used by tests): every track sorted, non-empty; cues sorted.
function Cine.valid(shots)
    for name, tr in shots.tracks do
        if #tr == 0 then return false, name .. " empty" end
        for i = 2, #tr do
            if tr[i].t < tr[i - 1].t then return false, name .. " out of order at " .. i end
        end
    end
    for i = 2, #shots.cues do
        if shots.cues[i].t < shots.cues[i - 1].t then return false, "cue out of order at " .. i end
    end
    return true
end

-- Last key time across tracks and cues.
function Cine.length(shots)
    local m = 0
    for _, tr in shots.tracks do m = math.max(m, tr[#tr].t) end
    for _, c in shots.cues do m = math.max(m, c.t) end
    return m
end

-- World point -> the local offset of a child of a body at `origin` turned `yaw` degrees about Y.
-- (VICTUS: forward is local -Z; yaw 0 faces -Z, yaw 90 faces -X, yaw 180 faces +Z.)
function Cine.to_local(origin, yaw, world)
    local d = world - origin
    local r = math.rad(-yaw)
    local c, s = math.cos(r), math.sin(r)
    return vector.create(d.x * c + d.z * s, d.y, -d.x * s + d.z * c)
end

-- The yaw (degrees) that faces from a toward b on the ground plane.
function Cine.yaw_to(a, b)
    local d = b - a
    return math.deg(math.atan2(-d.x, -d.z))
end

return Cine
