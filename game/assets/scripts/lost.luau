-- Lost minutes (design/GAME_DESIGN.md section 22). Pure helpers; sweetheart.luau runs the cut.
--
-- When the Sweetheart closes to 0.4 m while frontstage it takes time: a hard cut to Paul
-- standing in front of the glass he looked at longest in the last five minutes, 90-240 s later.
-- At most once per Stage, never in an S beat (sleep paralysis), never in Vigil mode.
local Lost = {}

Lost.TRIGGER_DISTANCE = 0.4
Lost.STEP_CLOSE = 0.2        -- metres it gains per step taken while frontstage
Lost.MEMORY = 300            -- seconds: mirror gaze older than this fades out
Lost.STAND_OFF = 0.9         -- metres in front of the glass he is found standing
Lost.ALONE_AFTER = 360       -- lost seconds that make the ending ALONE (unless holding her hand)

function Lost.duration(r01)
    return 90 + 150 * math.clamp(r01, 0, 1)
end

function Lost.allowed(stage, used, paralysis, vigil)
    if paralysis or vigil then return false end
    return not (used and used[stage])
end

-- looks: id -> seconds of gaze, decayed. Exponential memory with a 300 s time constant.
function Lost.remember(looks, id, dt)
    local k = math.exp(-dt / Lost.MEMORY)
    for key, v in looks do looks[key] = v * k end
    if id then looks[id] = (looks[id] or 0) + dt end
end

function Lost.pick(looks)
    local best, best_t = nil, 0
    for id, t in looks do
        if t > best_t or (t == best_t and best and id < best) then best, best_t = id, t end
    end
    return best
end

-- Where Paul stands: STAND_OFF in front of a glass at `pos` whose reflecting side faces
-- `normal`, and the yaw (degrees, VICTUS convention: forward = (-sin, 0, -cos)) that faces it.
function Lost.stand(pos, normal)
    local n = vector.create(normal.x, 0, normal.z)
    local m = vector.magnitude(n)
    if m < 1e-4 then return nil end
    n /= m
    local p = pos + n * Lost.STAND_OFF
    -- He faces the glass: forward = -n, so -sin(yaw) = -n.x and -cos(yaw) = -n.z.
    local yaw = math.deg(math.atan2(n.x, n.z))
    return p, yaw
end

-- The ending rule addition: ALONE if he lost six minutes or more and is not holding her hand.
function Lost.alone(lost_seconds, holding_hand)
    return (lost_seconds or 0) >= Lost.ALONE_AFTER and not holding_hand
end

return Lost
