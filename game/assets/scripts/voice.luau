-- Plays dialogue lines from data/dialogue.luau (generated from game/data/dialogue.json) and
-- shows the subtitle if subtitles are on. Lines with NERVE variants pick steady/shaken/breaking
-- from Paul's current Nerve. Positional lines play at the speaker's position.
local D = require("scripts/data/dialogue")
local Nerve = require("scripts/nerve")

local Voice = {}
Voice.subtitles = true
Voice.queue = {}

local function pick(line, variant)
    if line.variants then
        local v = line.variants[variant or Nerve.variant()] or line.variants.steady
        if not v then for _, any in line.variants do v = any break end end
        return v.text, v.clip
    end
    return line.text, line.clip
end

-- Performance tags for the voice pipeline ([pause 300], [breath], [shaky], [whisper], ...)
-- are not shown: the subtitle keeps only the words, with the spaces around a tag collapsed.
function Voice.subtitle_text(text)
    local t = string.gsub(text, "%s*%[[^%]]*%]%s*", " ")
    t = string.gsub(t, "%s+", " ")
    t = string.gsub(t, "^%s+", "")
    t = string.gsub(t, "%s+$", "")
    t = string.gsub(t, " ([%.,!%?])", "%1")
    return t
end

-- A positional line far from Paul is not captioned: a subtitle must not tell him what he could
-- not hear (Mary from the cellar, a whisper two floors away). The sound itself still plays.
Voice.CAPTION_RANGE = 14
function Voice.audible(position, listener)
    if position == nil then return true end
    if listener == nil then
        local S = require("scripts/state")
        listener = S.paul and S.paul.valid and S.paul.world_position or nil
    end
    if listener == nil then return true end
    return vector.magnitude(position - listener) <= Voice.CAPTION_RANGE
end

-- say(id, {position=vector, volume=, variant=, bus=}) -> seconds the subtitle stays up
function Voice.say(id, opts)
    opts = opts or {}
    local line = D[id]
    if not line then
        log.warn("voice: no line '" .. tostring(id) .. "'")
        return 0
    end
    local text, clip = pick(line, opts.variant)
    text = Voice.subtitle_text(text)
    audio.play(clip, { volume = opts.volume or 1, bus = opts.bus or "Voice", position = opts.position })
    local hold = math.max(1.5, #text / 14)   -- reading speed about 14 characters a second
    if Voice.subtitles and Voice.audible(opts.position) then
        local sub = scene.find("Subtitle")
        if sub then
            local who = if line.speaker == "paul" then "" else (string.upper(string.sub(line.speaker, 1, 1)) .. string.sub(line.speaker, 2) .. ": ")
            sub:set_text(who .. text)
            sub:set_visible(true)
            Voice.hide_at = time.now() + hold
        end
    end
    return hold
end

-- Text with no voice (what Paul reads: a towel's stitching, a note). Shown even with
-- subtitles off, because it is the thing in front of him, not a caption.
function Voice.show(text, hold)
    hold = hold or math.max(2.5, #text / 14)
    local sub = scene.find("Subtitle")
    if sub then
        sub:set_text(text)
        sub:set_visible(true)
        Voice.hide_at = time.now() + hold
    end
    return hold
end

return Voice
