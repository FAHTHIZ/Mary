-- The optional microphone (scripts/listen.luau, GAME_DESIGN section 13, ROADMAP G-13).
local Listen = require("scripts/listen")
local Settings = require("scripts/settings")
local T = {}

local function mic(t)
    local m = { active = true, speaking = false, level_db = -60, floor_db = -60, speech_seconds = 0,
        last_utterance_seconds = 0, utterances = 0 }
    for k, v in t or {} do m[k] = v end
    return m
end
local HAND = { holding_hand = true, stage = 5 }
local AWAY = { holding_hand = false, stage = 2 }

function T.off_by_default_and_the_row_says_what_it_does()
    assert(Settings.DEFAULTS.mic == false, "the microphone is off unless the player turns it on")
    local row
    for _, r in Settings.ROWS do if r.key == "mic" then row = r end end
    assert(row, "a row on the pre-night screen")
    assert(string.find(row.say, "never records or sends audio", 1, true), "the consent words of section 13")
    assert(Settings.ROWS[#Settings.ROWS].key == "begin" and Settings.ROWS[#Settings.ROWS - 1].key == "real_hour",
        "Begin, and the real hour above it, stay where they were")
    assert(Settings.merge({ mic = true }).mic == true)
end

function T.no_microphone_is_the_same_as_off()
    local st = Listen.new()
    local h = Listen.step(st, nil, HAND, 0.1)
    assert(next(h) == nil)
    h = Listen.step(st, mic({ active = false, speaking = true, speech_seconds = 3, level_db = -5 }), HAND, 0.5)
    assert(next(h) == nil, "an inactive microphone does nothing")
end

function T.an_utterance_is_paul_speaking_and_a_cough_is_not()
    local st = Listen.new()
    assert(not Listen.step(st, mic({ speaking = true, speech_seconds = 0.6 }), AWAY, 0.1).spoke, "not while still talking")
    assert(Listen.step(st, mic({ utterances = 1, last_utterance_seconds = 0.6 }), AWAY, 0.1).spoke, "when it ends")
    assert(not Listen.step(st, mic({ utterances = 1, last_utterance_seconds = 0.6 }), AWAY, 0.1).spoke, "once")
    assert(not Listen.step(st, mic({ utterances = 2, last_utterance_seconds = 0.1 }), AWAY, 0.1).spoke, "a cough")
    -- A restarted microphone counts from zero again.
    assert(not Listen.step(st, mic({ utterances = 0 }), AWAY, 0.1).spoke)
    assert(Listen.step(st, mic({ utterances = 1, last_utterance_seconds = 1 }), AWAY, 0.1).spoke)
end

function T.a_held_voice_at_her_hand_is_humming_not_speech()
    local st = Listen.new()
    local h = Listen.step(st, mic({ speaking = true, speech_seconds = 0.5 }), HAND, 0.1)
    assert(not h.hum_on, "not before a second")
    h = Listen.step(st, mic({ speaking = true, speech_seconds = 1.1 }), HAND, 0.1)
    assert(h.hum_on and h.hum_dt == 0.1)
    local total = 0
    for i = 1, 200 do
        h = Listen.step(st, mic({ speaking = true, speech_seconds = 1.1 + i * 0.1 }), HAND, 0.1)
        total += h.hum_dt or 0
    end
    assert(math.abs(total - 20) < 1e-6, "twenty seconds of humming for VIGIL")
    h = Listen.step(st, mic({ utterances = 1, last_utterance_seconds = 21 }), HAND, 0.1)
    assert(h.hum_off and not h.spoke, "the end of a hum is not also a spoken line")
    -- Away from her hand the same voice is speech.
    h = Listen.step(st, mic({ utterances = 1, speaking = true, speech_seconds = 3 }), AWAY, 0.1)
    assert(not h.hum_on)
    assert(Listen.step(st, mic({ utterances = 2, last_utterance_seconds = 3 }), AWAY, 0.1).spoke)
end

function T.a_loud_noise_counts_once_per_stage()
    local st = Listen.new()
    local ctx = { holding_hand = false, stage = 3 }
    assert(not Listen.step(st, mic({ level_db = -10 }), ctx, 0.2).loud, "not before 300 ms")
    assert(Listen.step(st, mic({ level_db = -10 }), ctx, 0.2).loud)
    for _ = 1, 20 do assert(not Listen.step(st, mic({ level_db = -5 }), ctx, 0.2).loud, "once per Stage") end
    Listen.step(st, mic({ level_db = -60 }), ctx, 0.2)
    assert(not Listen.step(st, mic({ level_db = -25 }), { stage = 4 }, 1).loud, "quieter than -20 dBFS")
    assert(not Listen.step(st, mic({ level_db = -10 }), { stage = 4 }, 0.1).loud)
    assert(Listen.step(st, mic({ level_db = -10 }), { stage = 4 }, 0.25).loud, "a new Stage")
end

function T.open_without_an_engine_microphone_is_false()
    assert(Listen.open(false) == false)
    -- The test VM has no microphone (or no audio at all): the night carries on without one.
    assert(Listen.open(true) == false)
end

return T
