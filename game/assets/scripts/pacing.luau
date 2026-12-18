-- Director pacing state machine (design/GAME_DESIGN.md section 23). Pure: no scene access, so
-- tools/test_luau.py can drive it with made-up inputs.
--
--   BUILD --(tension >= PEAK_AT)--> PEAK --(3-5 s)--> FADE --(tension < 0.55 and a natural
--   break)--> RELAX --(45 s in Stages I-II, 30 s after)--> BUILD
--
-- tension jumps on witnessed events (+0.1 to +0.4 by size) and on look-backs (+0.05). It
-- drifts up toward the ambient drive only in BUILD, and decays at 0.02/s only while nothing
-- engages Paul. Only BUILD may start ambient events or send the Sweetheart frontstage; scripted
-- S beats ignore the machine.
local Pacing = {}

Pacing.PEAK_AT = 0.85
Pacing.FADE_TO = 0.55
Pacing.DECAY = 0.02          -- per second, while nothing engages Paul
Pacing.BREAK_AFTER = 6       -- seconds without a bump count as a natural break
Pacing.QUIET_LOW = 0.3       -- section 3.3 rule 2: a long quiet ends in a fake-out
Pacing.QUIET_FOR = 90

local SIZES = { small = 0.1, medium = 0.2, large = 0.3, huge = 0.4 }

function Pacing.new(seed)
    return {
        state = "BUILD",
        time_in_state = 0,
        tension = 0,
        since_bump = 1e9,
        quiet = 0,            -- seconds tension has stayed below QUIET_LOW in BUILD
        peak_length = 4,
        rng = seed or 1,
        history = {},         -- states entered, oldest first (capped)
    }
end

-- Deterministic 0..1 (a small LCG, so tests and replays see the same peaks).
local function rand(p)
    p.rng = (p.rng * 1103515245 + 12345) % 2147483648
    return p.rng / 2147483648
end

local function enter(p, state)
    p.state = state
    p.time_in_state = 0
    if state == "PEAK" then p.peak_length = 3 + 2 * rand(p) end
    if state ~= "BUILD" then p.quiet = 0 end
    table.insert(p.history, state)
    if #p.history > 32 then table.remove(p.history, 1) end
end

-- Playtest telemetry (research 08 C17, GAME_DESIGN section 15): every RELAX window with its
-- clock time and the tension it began and ended at, so a tester's heart rate can be lined up
-- with it and checked for recovery (at least halfway back toward resting). Pure; capped at 64.
function Pacing.log_relax(log, from, to, clock, tension)
    if to == "RELAX" then
        table.insert(log, { t0 = clock, tension0 = tension })
        if #log > 64 then table.remove(log, 1) end
    elseif from == "RELAX" and #log > 0 and log[#log].t1 == nil then
        log[#log].t1 = clock
        log[#log].tension1 = tension
    end
    return log
end

function Pacing.relax_length(stage)
    return if (stage or 1) <= 2 then 45 else 30
end

-- Ambient drive in BUILD: what the house pushes tension toward (stage, dark, low Nerve, time
-- since relief). Values 0..1.
function Pacing.drive(stage, lux, nerve, since_relief, with_mary_in_light)
    local dark = if lux < 1 then 0.25 elseif lux < 5 then 0.1 else 0
    local d = 0.08 * stage + dark + 0.3 * (1 - nerve / 100) + math.min(0.25, since_relief / 600)
    if with_mary_in_light then d -= 0.15 end
    return math.clamp(d, 0, 1)
end

-- A witnessed event: size is "small" | "medium" | "large" | "huge" or a number.
function Pacing.bump(p, size)
    local amount = if type(size) == "number" then size else (SIZES[size] or 0.1)
    p.tension = math.clamp(p.tension + amount, 0, 1)
    p.since_bump = 0
    if p.state == "BUILD" and p.tension >= Pacing.PEAK_AT then enter(p, "PEAK") end
end

function Pacing.look_back(p) Pacing.bump(p, 0.05) end

-- ctx: { stage, drive (0..1), engaged (bool) }. Returns the state after the step.
function Pacing.step(p, dt, ctx)
    p.time_in_state += dt
    p.since_bump += dt
    local engaged = ctx.engaged == true
    if p.state == "BUILD" then
        local drive = ctx.drive or 0
        if drive > p.tension then
            -- About 40 s to close most of the gap: dread accumulates, it does not jump.
            p.tension += (drive - p.tension) * (1 - math.exp(-dt / 40))
        elseif not engaged then
            p.tension = math.max(drive, p.tension - Pacing.DECAY * dt)
        end
        p.quiet = if p.tension < Pacing.QUIET_LOW then p.quiet + dt else 0
        if p.tension >= Pacing.PEAK_AT then enter(p, "PEAK") end
    elseif p.state == "PEAK" then
        if p.time_in_state >= p.peak_length then enter(p, "FADE") end
    elseif p.state == "FADE" then
        if not engaged then p.tension = math.max(0, p.tension - Pacing.DECAY * dt) end
        if p.tension < Pacing.FADE_TO and p.since_bump >= Pacing.BREAK_AFTER and not engaged then
            enter(p, "RELAX")
        end
    elseif p.state == "RELAX" then
        if not engaged then p.tension = math.max(0, p.tension - Pacing.DECAY * dt) end
        if p.time_in_state >= Pacing.relax_length(ctx.stage) then enter(p, "BUILD") end
    end
    return p.state
end

-- Only BUILD may start ambient events or frontstage behaviour.
function Pacing.may_start(p) return p.state == "BUILD" end

-- Section 3.3 rule 2: true once when a long low-tension quiet should end in a fake-out.
function Pacing.take_quiet_fakeout(p)
    if p.state == "BUILD" and p.quiet >= Pacing.QUIET_FOR then
        p.quiet = 0
        return true
    end
    return false
end

function Pacing.save(p)
    return { state = p.state, time_in_state = p.time_in_state, tension = p.tension, rng = p.rng, peak_length = p.peak_length }
end

function Pacing.load(d)
    local p = Pacing.new(d and d.rng or 1)
    if d then
        p.state = d.state or "BUILD"
        p.time_in_state = d.time_in_state or 0
        p.tension = d.tension or 0
        p.peak_length = d.peak_length or 4
    end
    return p
end

return Pacing
