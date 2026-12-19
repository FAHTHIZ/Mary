-- The reflection lags (JUMPSCARE_CATALOGUE X04; research/11 issue 10). Once in the night, in the
-- hall mirror, Paul's reflection turns a fraction late. The Sweetheart wears his body the way it
-- wears faces (STORY_BIBLE rule 2), and for the length of one turn of his head it is wearing it a
-- little badly. Nothing else happens: no sound, no caption, no figure. The body in the glass is
-- his own (Paul Body, reflection_only); for those seconds it is drawn where he was a moment ago.
--
-- Pure rules and the delay line. paul.luau keeps the history and turns the body.
local Lag = {}

Lag.STAGE = 3          -- from Stage III: by then the glass is a door he has been taught to fear
Lag.WATCHED = 1.5      -- seconds he must already have been looking into the hall mirror
Lag.TURN_SPEED = 45    -- deg/s of yaw that counts as turning his head
Lag.DELAY = 0.32       -- seconds the reflection runs behind him (a fraction: felt, not read)
Lag.LONGEST = 1.8      -- it never lasts longer than this, however long he keeps turning
Lag.HISTORY = 1.0      -- seconds of yaw history kept (more than DELAY)

-- May it begin now? s: { done, stage, state, mirror (the glass he is looking into, its tags as a
-- set), watched (seconds on that glass), turn_rate (deg/s), paralysis, cinematic, vigil, power }
function Lag.should(s)
    if s.done then return false end
    if (s.stage or 0) < Lag.STAGE then return false end
    if s.state ~= "BUILD" and s.state ~= "PEAK" then return false end   -- never in a breather
    if s.paralysis or s.cinematic or s.vigil then return false end
    if s.power == false then return false end                             -- the glass is shut after the fuse
    local m = s.mirror
    if not m or not m.hall_mirror or m.covered then return false end
    if (s.watched or 0) < Lag.WATCHED then return false end
    return math.abs(s.turn_rate or 0) >= Lag.TURN_SPEED
end

local function wrap(a)
    a = a % 360
    if a > 180 then a -= 360 end
    return a
end
Lag.wrap = wrap

function Lag.new() return { t = 0, yaws = {}, active = false, started = 0 } end

-- Record his yaw at time t (seconds, increasing). Keeps HISTORY seconds.
function Lag.record(h, t, yaw)
    h.t = t
    table.insert(h.yaws, { t = t, yaw = yaw })
    while #h.yaws > 2 and h.yaws[2].t < t - Lag.HISTORY do table.remove(h.yaws, 1) end
end

-- His yaw `delay` seconds ago, interpolated, unwrapped across 180. Before the history starts it
-- is the oldest sample.
function Lag.yaw_at(h, t)
    local ys = h.yaws
    if #ys == 0 then return 0 end
    if t <= ys[1].t then return ys[1].yaw end
    for i = 2, #ys do
        local b = ys[i]
        if b.t >= t then
            local a = ys[i - 1]
            local span = b.t - a.t
            local k = if span > 1e-6 then (t - a.t) / span else 1
            return a.yaw + wrap(b.yaw - a.yaw) * k
        end
    end
    return ys[#ys].yaw
end

-- Turn rate over the last `window` seconds (deg/s).
function Lag.turn_rate(h, window)
    local ys = h.yaws
    if #ys < 2 then return 0 end
    local now = ys[#ys]
    local past = Lag.yaw_at(h, now.t - window)
    return wrap(now.yaw - past) / window
end

-- The body's yaw offset from his real yaw (degrees, local to Paul). 0 when it is not running.
-- Ends by itself when the delayed yaw has caught up after the turn, or at LONGEST.
function Lag.offset(h, t, yaw)
    if not h.active then return 0 end
    local age = t - h.started
    local off = wrap(Lag.yaw_at(h, t - Lag.DELAY) - yaw)
    if age >= Lag.LONGEST then
        -- Snap would be a cut in the glass; it lets go over the last DELAY instead.
        local k = math.clamp(1 - (age - Lag.LONGEST) / Lag.DELAY, 0, 1)
        if k <= 0 then h.active = false end
        return off * k
    end
    if age > Lag.DELAY and math.abs(off) < 0.5 then h.active = false; return 0 end
    return off
end

function Lag.begin(h, t) h.active = true; h.started = t end

return Lag
