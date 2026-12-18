-- After the fuse: silence (design/GAME_DESIGN.md section 26, C5). From the blowout (about 2:47)
-- until the upstairs circuit is back, no glass opens (glass.luau), and the Sweetheart closes in
-- on sound instead of on steps taken in the dark:
--   a footstep at hurry speed  0.15 m      a dropped object  0.40 m      a spoken line  0.20 m
-- Holding his breath (Hold with nothing in hand, up to 20 s, Nerve -0.5/s) gives back 0.05 m/s.
-- At 20 s he gasps, which is a sound. The rule is never announced. The baby monitor's LEDs,
-- which respond to sound picked up at Mary's bedside, become the radar.
-- Pure rules; sweetheart.luau, paul.luau and baby_monitor.luau apply them.
local Silence = {}

Silence.NOISE = { hurry_step = 0.15, drop = 0.40, spoke = 0.20, gasp = 0.20, hard_breath = 0.10 }
Silence.BREATH_GAIN = 0.05        -- metres per second of held breath
Silence.BREATH_MAX = 20           -- seconds he can hold it
Silence.BREATH_NERVE = -0.5       -- Nerve per second while holding
Silence.BREATH_REST = 4           -- seconds after a gasp before he can hold it again
Silence.MAX_BACK = 1.0            -- held breath can push it back at most this far past where it was
Silence.LEDS = 5

function Silence.active(power_upstairs)
    return power_upstairs == false
end

-- Metres the Sweetheart gains for a noise (0 outside silence or for unknown sounds).
function Silence.gain(kind, active)
    if not active then return 0 end
    return Silence.NOISE[kind] or 0
end

-- Breath state machine. b = { held = seconds, rest = seconds }. want: Hold is down with nothing
-- in hand. Returns (holding, gasped, metres given back this step).
function Silence.breath(b, dt, want, active)
    if b.rest > 0 then b.rest = math.max(0, b.rest - dt) end
    if not active or not want or b.rest > 0 then
        b.held = 0   -- letting go on purpose is a quiet exhale, not a gasp
        return false, false, 0
    end
    b.held += dt
    if b.held >= Silence.BREATH_MAX then
        b.held = 0
        b.rest = Silence.BREATH_REST
        return false, true, 0
    end
    return true, false, Silence.BREATH_GAIN * dt
end

-- Apply a change to the Sweetheart's gained distance (close, metres). Breath can take it below 0
-- (it backs off), but never more than MAX_BACK.
function Silence.apply(close, delta)
    return math.max(-Silence.MAX_BACK, close + delta)
end

-- How many of the five LEDs a sound lights: loudness 0-1 heard at the transmitter. The first LED
-- lights at 0.1; all five at 0.9.
function Silence.leds(level)
    if level < 0.1 then return 0 end
    return math.clamp(math.floor((level - 0.1) / 0.2) + 1, 1, Silence.LEDS)
end

-- Loudness heard at the transmitter from a sound of volume v (0-1) at distance d metres
-- (inverse distance from 0.5 m, inaudible beyond 8 m or through the floor).
function Silence.heard(v, d)
    if d > 8 then return 0 end
    return math.clamp(v * 0.5 / math.max(d, 0.5), 0, 1)
end

return Silence
