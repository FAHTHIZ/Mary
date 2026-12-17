-- Light makes doors (design/GAME_DESIGN.md section 17). Every glass surface in the house is a
-- door the Sweetheart can come through. Pure rules; eyes.luau samples the house every 0.2 s and
-- applies them (S.doors, S.doors_open, and the Mirror component's reflectance).
--
-- Window glass reflects about 4 % per surface; at night the reflection of a lit room outshines
-- the dark outside, so a window becomes a mirror when the room side is brighter.
--   mirror:        reflectance 1
--   window, tv:    clamp((L_in - L_out) / (L_in + 0.1), 0, 1), L_out about 2 lux (sodium lights)
-- A door is open when its reflectance is above 0.35, it is not covered (a towel), and Paul has
-- looked at it (within 35 deg of the centre of view) in the last 20 s. From the fuse blowout
-- until the upstairs circuit is back, no glass opens (C5: there is no light to make doors).
local Glass = {}

Glass.L_OUT = 2.0             -- lux outside the windows (the Pruitts' floodlights through ice)
Glass.OPEN_AT = 0.35
Glass.SEEN_COS = math.cos(math.rad(35))
Glass.SEEN_MEMORY = 20        -- seconds a glance keeps a door open
Glass.SEEN_RANGE = 12         -- metres

function Glass.kind(tags)
    tags = tags or {}
    for _, t in tags do
        if t == "window" then return "window" end
        if t == "tv" then return "tv" end
    end
    return "mirror"
end

function Glass.reflectance(kind, l_in, l_out)
    if kind == "mirror" then return 1 end
    l_in = math.max(0, l_in or 0)
    return math.clamp((l_in - (l_out or Glass.L_OUT)) / (l_in + 0.1), 0, 1)
end

-- seen_at: clock time of the last glance (nil = never). powered: the upstairs circuit is live.
function Glass.is_open(refl, covered, seen_at, now, powered)
    if powered == false or covered then return false end
    if refl <= Glass.OPEN_AT then return false end
    return seen_at ~= nil and now - seen_at <= Glass.SEEN_MEMORY
end

-- Is a point in the cone Paul is looking down? (eye, forward unit vector, point)
function Glass.in_view(eye, fwd, p)
    local to = p - eye
    local d = vector.magnitude(to)
    if d < 0.05 or d > Glass.SEEN_RANGE then return false, d end
    return vector.dot(to / d, fwd) >= Glass.SEEN_COS, d
end

-- Weight applied to the Mirror component's authored reflectance: mirrors keep theirs; a window
-- reflects as strongly as the room outshines the night (and not at all when covered).
function Glass.render_weight(kind, refl, covered)
    if covered then return 0 end
    if kind == "mirror" then return 1 end
    return math.max(0.08, refl)   -- even a dark pane keeps a faint sheen
end

-- Illuminance in lux at a distance from a bulb of `lumens` at dimmer `level`; `direct` is false
-- when a wall is in the way (light reaching round a doorway: a little bounce).
function Glass.lux_from(lumens, level, d, direct)
    if direct then return lumens * level / (4 * math.pi * math.max(d * d, 0.25)) end
    return 0.03 * lumens * level / (4 * math.pi * math.max(d * d, 1))
end

return Glass
