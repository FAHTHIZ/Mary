-- The ice storm (design/AUDIO_DESIGN.md section 12, design/PRODUCTION_BIBLE.md section 6).
-- Pure rules; scripts/atmosphere.luau applies them to the house (loops, one-shots, the lightning light).
--
-- November 20-21, 1998: freezing rain over Lake County. Freezing rain falls as liquid and glazes
-- on contact, so it sounds like rain (a hiss on the roof, a tick on glass), not like snow.
-- Thunder in freezing rain is rare but real (an elevated convective cell above the cold layer);
-- we allow one cell to pass over the house between about 2:10 and 2:55, so the storm has a shape:
-- far, nearer, overhead, receding. Thunder delay is distance / 343 m/s, exactly.
--
-- Rules that keep it from becoming wallpaper:
--   1. Nothing repeats back to back: every pool is drawn without the last two picks.
--   2. The rain breathes: slow bands (40-140 s) between 0.55 and 1.0, and rare lulls where it
--      thins to 0.2 for 15-35 s. A lull is a silence the player did not ask for.
--   3. Thunder never lands in the Director's PEAK or within 25 s of a scare: the storm does not
--      compete with the house. It may land in BUILD (cover for a sound behind you) or RELAX.
--   4. Lightning changes the rules of glass: for the 0.2 s of a flash the outside is brighter
--      than the room, so no window is a mirror (glass.luau L_out). It is the only time the player
--      sees the real yard through the pane he has been afraid of.
--   5. After the fuse the storm does not stop, but the house does: the mix (atmosphere.luau) drops
--      the interior beds, so rain is all there is.
local Storm = {}

Storm.SPEED_OF_SOUND = 343
Storm.CELL_FROM = 12 * 60      -- seconds after 1:58 (2:10)
Storm.CELL_TO = 57 * 60        -- 2:55
Storm.CELL_NEAR = 900          -- closest strike distance, metres (overhead-ish)
Storm.CELL_FAR = 9000          -- first and last thunder, metres
Storm.SCARE_QUIET = 25

-- Simple LCG so the night is reproducible from a seed (and testable).
local function rng(s)
    s.seed = (s.seed * 1103515245 + 12345) % 2147483648
    return s.seed / 2147483648
end
Storm.rng = rng

function Storm.new(seed)
    local s = {
        seed = seed or 1418, t = 0,
        band = 0.8, band_to = 0.8, band_t = 0, band_len = 60,
        lull = 0, next_lull = 300,
        next_strike = 0, flash = 0,
        next_gust = 15, gust = 0,
        next_tick = 4, last = {}, scare_at = -1e9,
    }
    rng(s)
    s.next_strike = Storm.CELL_FROM + 20 + rng(s) * 40
    return s
end

-- Distance of the cell at clock t (seconds after 1:58): a smooth pass, nearest at the middle.
function Storm.cell_distance(t)
    if t < Storm.CELL_FROM or t > Storm.CELL_TO then return nil end
    local u = (t - Storm.CELL_FROM) / (Storm.CELL_TO - Storm.CELL_FROM)   -- 0..1
    local k = math.abs(u - 0.55) / 0.55                                  -- 1 far .. 0 near
    k = math.clamp(k, 0, 1)
    return Storm.CELL_NEAR + (Storm.CELL_FAR - Storm.CELL_NEAR) * (k * k)
end

function Storm.thunder_delay(distance) return distance / Storm.SPEED_OF_SOUND end

-- Picks from pool without either of the last two picks of the same pool.
function Storm.pick(s, key, pool)
    local recent = s.last[key] or {}
    local choices = {}
    for _, c in pool do
        if c ~= recent[1] and c ~= recent[2] then table.insert(choices, c) end
    end
    if #choices == 0 then choices = pool end
    local c = choices[math.floor(rng(s) * #choices) + 1]
    s.last[key] = { c, recent[1] }
    return c
end

-- Rain intensity 0..1 over the night: heavier from Stage II, heaviest under the cell.
function Storm.rain_target(t)
    local base = 0.6
    if t > 14 * 60 then base = 0.75 end
    local d = Storm.cell_distance(t)
    if d then base += 0.2 * (1 - (d - Storm.CELL_NEAR) / (Storm.CELL_FAR - Storm.CELL_NEAR)) end
    if t > 64 * 60 then base = 0.5 end    -- Stage V: the storm is leaving with her
    return math.clamp(base, 0, 1)
end

function Storm.scare(s) s.scare_at = s.t end

-- May thunder land now? ctx = { state = Director state }
function Storm.thunder_allowed(s, ctx)
    if ctx and ctx.state == "PEAK" then return false end
    return s.t - s.scare_at >= Storm.SCARE_QUIET
end

-- Advance dt seconds. ctx = { clock, state }. Returns a list of things to play:
--   { kind = "flash", strength = 0..1, distance = m }   (atmosphere.luau strobes the light)
--   { kind = "thunder", delay = s, distance = m, size = "near"|"mid"|"far" }
--   { kind = "gust", strength = 0..1 }
--   { kind = "tick" }   (a single heavier drop or ice pellet on the nearest pane)
-- and updates s.rain (0..1), s.wind (0..1) and s.flash (0..1, decays).
function Storm.step(s, dt, ctx)
    ctx = ctx or {}
    local clock = ctx.clock or s.t
    s.t += dt
    local out = {}
    -- Rain bands.
    s.band_t += dt
    if s.band_t >= s.band_len then
        s.band_t = 0
        s.band_len = 40 + rng(s) * 100
        s.band_to = 0.55 + rng(s) * 0.45
    end
    s.band += (s.band_to - s.band) * (1 - math.exp(-dt / 12))
    -- Lulls.
    if s.lull > 0 then
        s.lull -= dt
    else
        s.next_lull -= dt
        if s.next_lull <= 0 then
            s.lull = 15 + rng(s) * 20
            s.next_lull = 240 + rng(s) * 300
        end
    end
    local lull_k = if s.lull > 0 then 0.2 else 1
    local target = Storm.rain_target(clock) * s.band * lull_k
    s.rain = (s.rain or target) + (target - (s.rain or target)) * (1 - math.exp(-dt / 4))
    -- Wind: a slow base plus gusts.
    s.gust = math.max(0, s.gust - dt * 0.35)
    s.next_gust -= dt
    if s.next_gust <= 0 then
        local g = 0.35 + rng(s) * 0.65
        s.gust = math.max(s.gust, g)
        table.insert(out, { kind = "gust", strength = g })
        s.next_gust = 18 + rng(s) * 50
    end
    s.wind = math.clamp(0.25 + 0.2 * s.band + 0.55 * s.gust, 0, 1)
    -- Ticks on the glass, with the rain.
    s.next_tick -= dt
    if s.next_tick <= 0 then
        if s.rain > 0.3 then table.insert(out, { kind = "tick" }) end
        s.next_tick = 1.5 + rng(s) * 6 / math.max(0.3, s.rain)
    end
    -- The cell.
    s.flash = math.max(0, s.flash - dt * 5)
    local d = Storm.cell_distance(clock)
    if d and clock >= s.next_strike then
        if Storm.thunder_allowed(s, ctx) then
            local jitter = d * (0.8 + rng(s) * 0.4)
            local strength = math.clamp(1.2 - jitter / Storm.CELL_FAR, 0.15, 1)
            s.flash = math.max(s.flash, strength)
            table.insert(out, { kind = "flash", strength = strength, distance = jitter })
            local size = if jitter < 2000 then "near" elseif jitter < 5000 then "mid" else "far"
            table.insert(out, { kind = "thunder", delay = Storm.thunder_delay(jitter), distance = jitter, size = size })
            -- Strikes come closer together under the cell: 45-110 s far, 25-60 s near.
            local near = 1 - (d - Storm.CELL_NEAR) / (Storm.CELL_FAR - Storm.CELL_NEAR)
            s.next_strike = clock + (45 + rng(s) * 65) * (1 - 0.45 * near)
        else
            s.next_strike = clock + 6 + rng(s) * 10   -- held back; try again shortly
        end
    end
    return out
end

-- Extra lux outside the glass during a flash (glass.luau: no window reflects while it lasts).
function Storm.outside_lux(s) return 400 * (s.flash or 0) end

function Storm.save(s)
    return { seed = s.seed, t = s.t, next_strike = s.next_strike, next_lull = s.next_lull, last = s.last }
end

function Storm.load(d)
    local s = Storm.new(d and d.seed)
    if d then
        s.seed = d.seed or s.seed   -- the generator's state itself, so the night continues, not restarts
        s.t = d.t or 0
        s.next_strike = d.next_strike or s.next_strike
        s.next_lull = d.next_lull or s.next_lull
        s.last = d.last or {}
    end
    return s
end

return Storm
