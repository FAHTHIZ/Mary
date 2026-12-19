-- Her face (research/16 R16-6, PRODUCTION_BIBLE 7.1). Pure rules; mary.luau writes the weights
-- into the blend shapes tools/make_mary.py builds on "Mary Skin" (ARKit names).
--
-- Mary cannot move much and cannot say anything but her phrase, so the face carries what the
-- body cannot. Everything here comes from what a dying stroke patient's face actually does:
--
--   pain        the grimace observational pain scales score in people who cannot report pain
--               (PAINAD, the Abbey Pain Scale): brow lowering and the inner brow raised, the
--               eyes narrowed, the nose wrinkled, the mouth corner pulled. Her stroke is a
--               central (upper motor neuron) palsy: the forehead is spared on both sides, the
--               lower right face is weak, so the brows move together and only her left mouth
--               corner and her left eye narrow fully.
--   breathing   restless and normal breath barely part the lips; her weak right cheek puffs out
--               on each breath out (the paralysed cheek billows); the rattle is open-mouthed;
--               agonal breathing is mandibular: the jaw drops with each gasp.
--   speech      her phrase is lip-synced from its recording (data/mary_mouth.luau).
--   blinks      slow and seldom, a dying woman's blink; none while her eyes are on it.
--   the Look    lucid for twenty seconds: the face clears, the pain goes out of it.
--   after death the jaw loses its tone and falls open over about half a minute, unless it has
--               been supported (G-29, last offices).
local MaryFace = {}

MaryFace.SHAPES = {
    "eyeBlink_L", "eyeBlink_R", "eyeSquint_L", "eyeSquint_R", "eyeWide", "browInnerUp",
    "browDown_L", "browDown_R", "noseSneer", "jawOpen", "mouthFrown_L", "mouthStretch_L",
    "mouthPucker", "mouthPress", "cheekPuff_R",
}

MaryFace.PAIN_FROM = 0.25       -- below this her face is at rest
MaryFace.BLINK_SECONDS = 0.32   -- a slow blink, closing faster than it opens
MaryFace.JAW_FALL_SECONDS = 30  -- after death, unsupported
MaryFace.JAW_DEAD = 0.55
MaryFace.CHANGE = 0.004         -- smaller changes are not written (each write re-morphs the skin)

local OPEN = { restless = 0.04, normal = 0.03, irregular = 0.07, rattle = 0.22, agonal = 0.16, none = 0 }

-- How much of her pain shows: nothing below PAIN_FROM, all of it at 1.
function MaryFace.pain_show(pain)
    local p = math.clamp(((pain or 0) - MaryFace.PAIN_FROM) / (1 - MaryFace.PAIN_FROM), 0, 1)
    return p * p * (3 - 2 * p)
end

-- One breath as two halves for the face: inhale 0..0.4 of the breath, exhale after it.
function MaryFace.breath_halves(u)
    if u == nil or u < 0 or u >= 1 then return 0, 0 end
    if u < 0.4 then return math.sin(u / 0.4 * math.pi / 2), 0 end
    local e = (u - 0.4) / 0.6
    return 0.5 + 0.5 * math.cos(e * math.pi), math.sin(e * math.pi)
end

-- A blink t seconds after it began: 0 open, 1 shut (a third of the time closing).
function MaryFace.blink_curve(t)
    if t == nil or t < 0 or t >= MaryFace.BLINK_SECONDS then return 0 end
    local c = MaryFace.BLINK_SECONDS / 3
    if t < c then return t / c end
    return 1 - (t - c) / (MaryFace.BLINK_SECONDS - c)
end

-- Seconds to the next blink. A healthy adult blinks about every 3-4 s; drowsy, ill and old she
-- blinks every 5-12 s, and less still in pain (the eyes held narrowed). r: uniform 0..1.
function MaryFace.next_blink(r, pain)
    return (5 + 7 * (r or 0.5)) * (1 + 0.6 * MaryFace.pain_show(pain))
end

-- The mouth track of a line at t seconds (data/mary_mouth.luau): jaw, pucker in 0..1.
function MaryFace.mouth(tracks, id, t)
    local tr = tracks and id and tracks[id]
    if not tr or t == nil or t < 0 then return 0, 0 end
    local fps = tracks.FPS or 30
    local f = t * fps
    local i = math.floor(f)
    local n = #tr.jaw
    if i + 1 > n then return 0, 0 end
    local k = f - i
    local function at(arr, j) return (arr[math.clamp(j, 1, n)] or 0) / 100 end
    local jaw = at(tr.jaw, i + 1) * (1 - k) + at(tr.jaw, i + 2) * k
    local puck = at(tr.pucker, i + 1) * (1 - k) + at(tr.pucker, i + 2) * k
    return jaw, puck
end

-- The weights. s: {
--   alive, breathing, pain, breath_u (0..1 through the current breath, or nil),
--   blink (seconds since a blink began, or nil), closed (her eyes shut),
--   speak = { id, t } or nil, tracks (data/mary_mouth.luau), lucid (the Look is open),
--   dead_t (seconds since she died), jaw_supported (last offices), dead_lids (last offices: how closed, default 1),
--   fear (her whisper) }
-- -> { [shape] = weight } with every shape in MaryFace.SHAPES present.
function MaryFace.weights(s)
    local w = {}
    for _, n in MaryFace.SHAPES do w[n] = 0 end
    if not s.alive then
        -- Last offices (last_offices.luau): until he closes them they rest half open.
        local shut = s.dead_lids or 1
        w.eyeBlink_L, w.eyeBlink_R = shut, shut
        if not s.jaw_supported then
            local u = math.clamp((s.dead_t or 0) / MaryFace.JAW_FALL_SECONDS, 0, 1)
            w.jawOpen = MaryFace.JAW_DEAD * (1 - (1 - u) * (1 - u))
        end
        return w
    end
    local mode = s.breathing or "normal"
    local inhale, exhale = MaryFace.breath_halves(s.breath_u)
    -- Pain (none through the Look: lucid, it leaves her face).
    local p = if s.lucid then 0 else MaryFace.pain_show(s.pain)
    -- It tightens on the breath in.
    local pp = p * (0.85 + 0.15 * inhale)
    w.browInnerUp = 0.8 * pp
    w.browDown_L, w.browDown_R = 0.35 * pp, 0.35 * pp         -- forehead spared: both sides
    w.noseSneer = 0.5 * pp
    w.eyeSquint_L, w.eyeSquint_R = 0.75 * pp, 0.45 * pp       -- the right lower lid is weak
    w.mouthStretch_L = 0.55 * pp
    w.mouthFrown_L = 0.4 * pp
    -- Breathing.
    local jaw = OPEN[mode] or 0.03
    if mode == "agonal" then
        jaw = math.max(jaw, 0.8 * inhale)                         -- mandibular breathing
    elseif mode == "rattle" then
        jaw += 0.08 * inhale
    else
        jaw += 0.03 * inhale
        w.cheekPuff_R = 0.6 * exhale                              -- the paralysed cheek billows
    end
    -- Her phrase.
    if s.speak then
        local mj, mp = MaryFace.mouth(s.tracks, s.speak.id, s.speak.t)
        jaw = math.max(jaw, 0.5 * mj)
        w.mouthPucker = 0.85 * mp
        if mj > 0 or mp > 0 then
            w.cheekPuff_R = 0
            w.browInnerUp = math.max(w.browInnerUp, 0.35)          -- asked, not said
            if s.fear then w.eyeWide = 0.5 end
        end
    end
    -- The Look: the eyes open a little wider, the brow lifts; nothing else moves.
    if s.lucid then
        w.eyeWide = math.max(w.eyeWide, 0.3)
        w.browInnerUp = math.max(w.browInnerUp, 0.25)
    end
    w.jawOpen = math.clamp(jaw, 0, 1)
    -- Lids.
    local b = if s.closed then 1 else MaryFace.blink_curve(s.blink)
    w.eyeBlink_L, w.eyeBlink_R = b, b
    if b > 0 then w.eyeWide = w.eyeWide * (1 - b) end
    return w
end

-- Which weights changed enough to be written: names in SHAPES order.
function MaryFace.changed(old, new)
    local out = {}
    for _, n in MaryFace.SHAPES do
        local a, b = (old and old[n]) or -1, new[n] or 0
        if math.abs(a - b) >= MaryFace.CHANGE or (b == 0 and a ~= 0) then table.insert(out, n) end
    end
    return out
end

return MaryFace
