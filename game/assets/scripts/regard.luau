-- The regard profile (design/GAME_DESIGN.md section 24, research/07 C3). Seconds of gaze, in
-- four channels: her (Mary's face, her photographs), him (Walter's things), glass (mirrors,
-- windows, the TV), away (the doors out, the phone, the car). Only patterns count: no channel
-- leads until enough has been gathered, and then only by 30 %. It changes what he sees, never
-- what he can do, and it is never shown. Pure rules; eyes.luau gathers, the presentation reads.
local Regard = {}

Regard.CHANNELS = { "her", "him", "glass", "away" }
Regard.LEAD = 1.3          -- the leader must have 30 % more than the next
Regard.MIN_TOTAL = 60      -- seconds of regard before any pattern counts
Regard.VIEW_COS = math.cos(math.rad(12))
Regard.RANGE = 4.0
Regard.ANCHOR_GLASS = 0.3  -- metres closer the Sweetheart stands for a player who watches glass
Regard.EARL_AWAY = 1.35    -- the monitor carries more of Earl for one who watches the way out

-- The things of each channel, by entity name (her face and the glass come from eyes.luau).
Regard.NAMES = {
    her = { "Hall Photo Wedding", "Hall Photo Mother", "Infant of Prague", "Crucifix" },
    him = { "Walter's Recliner", "Walter's Notebook", "Walter's Lunch Pail", "Hall Photo Crane" },
    away = { "Front Door", "Back Door", "Wall Phone", "Buick LeSabre (iced)" },
}

function Regard.new()
    return { her = 0, him = 0, glass = 0, away = 0 }
end

function Regard.add(p, channel, seconds)
    if p[channel] ~= nil then p[channel] += seconds end
end

-- The leading channel, or nil when there is no pattern yet.
function Regard.dominant(p)
    local best, second, name, total = 0, 0, nil, 0
    for _, c in Regard.CHANNELS do
        local v = p[c] or 0
        total += v
        if v > best then best, second, name = v, best, c
        elseif v > second then second = v end
    end
    if total < Regard.MIN_TOTAL or best <= 0 then return nil end
    if best < second * Regard.LEAD then return nil end
    return name
end

-- Is point p regarded from eye along fwd (within 12 degrees, under 4 m)? Occlusion is the
-- caller's (a raycast).
function Regard.in_view(eye, fwd, p)
    local to = p - eye
    local d = vector.magnitude(to)
    if d < 0.1 or d > Regard.RANGE then return false end
    return vector.dot(to / d, fwd) >= Regard.VIEW_COS
end

return Regard
