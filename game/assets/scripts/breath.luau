-- Paul's breath (research/10 C20; Outlast, Alien: Isolation, Amnesia: The Bunker).
-- His body is a sound source he cannot switch off. It is quiet (a breath heard from inside the
-- head, under the rain), and most players never consciously notice it:
--   rate     about 14 a minute at rest, 18 walking; hurrying and stairs build exertion, which
--            takes 20-40 s to come back down; low Nerve makes it faster and shallower.
--   kind     normal, or shaky inhales (catches) as Nerve falls.
--   noise    after the fuse a hard breath after hurrying is a sound the Sweetheart hears
--            (Silence.NOISE.hard_breath), so hurrying in the dark costs you after you stop.
--   with her in Stage III, when her breathing stops (an apnoea) and he is by the bed, his
--            catches too: he holds it, for as long as she does, up to CATCH_MAX seconds.
-- Pure rules; paul.luau plays the clips.
local Breath = {}

Breath.REST_BPM = 14
Breath.WALK_BPM = 4          -- added while walking
Breath.EXERT_BPM = 16        -- added at full exertion
Breath.FEAR_BPM = 7          -- added at Nerve 0
Breath.EXERT_HURRY = 0.07    -- exertion per second hurrying
Breath.EXERT_STAIRS = 0.05   -- per second climbing
Breath.EXERT_TAU = 28        -- seconds for exertion to fall to 37 %
Breath.HARD = 0.55           -- exertion above which a breath is audible to it
Breath.CATCH_MAX = 8
Breath.CATCH_REACH = 2.5     -- metres from her head

Breath.CLIPS = {
    breath = { "audio/sfx/paul/breath_in_1.wav", "audio/sfx/paul/breath_in_2.wav",
               "audio/sfx/paul/breath_in_3.wav", "audio/sfx/paul/breath_in_4.wav" },
    shaky  = { "audio/sfx/paul/breath_shaky_1.wav", "audio/sfx/paul/breath_shaky_2.wav",
               "audio/sfx/paul/breath_shaky_3.wav", "audio/sfx/paul/breath_shaky_4.wav" },
    exhale = { "audio/sfx/paul/breath_out_1.wav", "audio/sfx/paul/breath_out_2.wav",
               "audio/sfx/paul/breath_out_3.wav" },
}

function Breath.new()
    return { exert = 0, phase = 0, last = {}, catch = 0, heart_t = 0, heart_last = 0 }
end

-- Exertion after dt: hurrying, climbing (vertical speed > 0.2 m/s) and its decay.
function Breath.exert(b, dt, hurrying, climbing)
    local gain = (if hurrying then Breath.EXERT_HURRY else 0) + (if climbing then Breath.EXERT_STAIRS else 0)
    b.exert = math.clamp(b.exert * math.exp(-dt / Breath.EXERT_TAU) + gain * dt, 0, 1)
    return b.exert
end

-- Breaths per minute for exertion, walking and Nerve (0-100).
function Breath.bpm(exert, walking, nerve)
    local fear = math.clamp((60 - nerve) / 60, 0, 1)
    return Breath.REST_BPM + (if walking then Breath.WALK_BPM else 0) + Breath.EXERT_BPM * exert
        + Breath.FEAR_BPM * fear
end

-- Which inhale: shaky as Nerve falls below 45 (r is a 0-1 random number).
function Breath.kind(nerve, exert, r)
    local p = math.clamp((45 - nerve) / 45, 0, 1) * 0.7 + exert * 0.1
    return if r < p then "shaky" else "breath"
end

-- Loudness 0-1 of a breath (mixed under the rain; louder when he is out of breath).
function Breath.volume(exert, kind)
    return math.clamp(0.10 + 0.28 * exert + (if kind == "shaky" then 0.06 else 0), 0, 0.45)
end

-- Pick a clip of `kind` that is not the last one played of that kind (no audible loop).
function Breath.pick(b, kind, r)
    local list = Breath.CLIPS[kind]
    local i = math.floor(r * #list) + 1
    if #list > 1 and i == b.last[kind] then i = (i % #list) + 1 end
    b.last[kind] = i
    return list[i]
end

-- Advance the cycle. Returns "in", "out" or nil for this step. The inhale takes 40 % of the
-- cycle, the exhale starts there. muted: he is holding his breath, speaking, or in a shot.
function Breath.step(b, dt, bpm, muted)
    if muted then
        b.phase = 0
        return nil
    end
    local before = b.phase
    b.phase += dt * bpm / 60
    if b.phase >= 1 then
        b.phase -= 1
        return "in"
    end
    if before < 0.4 and b.phase >= 0.4 then return "out" end
    return nil
end

-- Her apnoea: he catches his breath with her if he is close to her. Returns seconds to hold.
function Breath.catch(apnoea_seconds, dist_to_her)
    if dist_to_her > Breath.CATCH_REACH then return 0 end
    return math.min(apnoea_seconds, Breath.CATCH_MAX)
end

-- His heartbeat (AUDIO_DESIGN §2.2, PRODUCTION_BIBLE §6.2). 62 BPM calm, up to 118 with fear,
-- effort and the Sweetheart close behind. Felt more than heard: silent above Nerve 70 with it
-- far away, at most HEART_MAX loud. It stops when his breath catches with hers.
Breath.HEART_CLIPS = { "audio/sfx/paul/heart_1.wav", "audio/sfx/paul/heart_2.wav", "audio/sfx/paul/heart_3.wav" }
Breath.HEART_MAX = 0.35

-- near: 0 (it is not near) .. 1 (frontstage, right behind him).
function Breath.heart_bpm(nerve, exert, near)
    local fear = math.clamp((70 - nerve) / 70, 0, 1)
    return math.clamp(62 + 30 * fear + 18 * exert + 16 * near, 62, 118)
end

function Breath.heart_volume(nerve, near)
    local fear = math.clamp((70 - nerve) / 70, 0, 1)
    return math.clamp(Breath.HEART_MAX * math.max(fear, near), 0, Breath.HEART_MAX)
end

-- Is this breath a sound in the world for the Sweetheart?
function Breath.audible(exert)
    return exert >= Breath.HARD
end

return Breath
