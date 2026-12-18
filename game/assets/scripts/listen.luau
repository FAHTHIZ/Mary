-- The optional microphone (GAME_DESIGN section 13, ROADMAP G-13). Off by default; the player
-- turns it on in the pre-night screen, where the row says exactly what it does. It uses VICTUS's
-- voice activity detection (ADR-0393): the engine measures the sound and throws it away, so
-- nothing is recorded, stored or sent. On an engine without a microphone, or with none plugged in,
-- or with permission refused, the night is the same as with it off.
--
-- What the player's own voice does:
--   1. Speaking (an utterance of a quarter second or more) is Paul speaking: the same effect as
--      Speak, without his recorded line, because the player's voice is his. In 1943 it is the
--      spoken name (SPOKE_NAME), which VIGIL needs.
--   2. A voice held for a second while holding her hand is humming, as holding Speak is.
--   3. A loud noise (above -20 dBFS for 300 ms) makes her next words the frightened whisper and
--      brings the Sweetheart a step closer. At most once per Stage.
local Listen = {}

Listen.SAY = 0.25        -- seconds: a shorter sound (a cough, a click) is not speech
Listen.HUM = 1.0         -- seconds of voice at her hand before it is humming
Listen.LOUD_DB = -20     -- dBFS
Listen.LOUD_FOR = 0.3    -- seconds

Listen.CONSENT = "The game can listen for your voice. It never records or sends audio. Nothing is stored. "
    .. "Speaking is Paul speaking; at her side, hum to her. Loud noises are heard too."

function Listen.new()
    return { utter = 0, loud_t = 0, loud_stage = 0, humming = false, hum_press = false }
end

-- Opens or closes the microphone for the night. Returns true only when it is listening.
function Listen.open(enabled)
    if not audio then return false end
    if not enabled then
        if audio.microphone_stop then audio.microphone_stop() end
        return false
    end
    if not audio.microphone_start then return false end
    local ok, err = audio.microphone_start({ hangover = 0.35 })
    if not ok then
        print("[listen] microphone unavailable: " .. tostring(err))
        return false
    end
    return true
end

function Listen.read()
    if audio and audio.microphone then return audio.microphone() end
    return nil
end

-- One frame. m = audio.microphone() (or nil), ctx = { holding_hand, stage }. Pure. Returns a
-- table with any of: spoke, hum_on, hum_off, hum_dt (seconds hummed this frame), loud.
function Listen.step(st, m, ctx, dt)
    local out = {}
    if not (m and m.active) then
        if st.humming then
            st.humming = false
            out.hum_off = true
        end
        st.loud_t = 0
        return out
    end
    local speech = m.speech_seconds or 0
    local hum = ctx.holding_hand == true and m.speaking == true and speech >= Listen.HUM
    if hum and not st.humming then
        st.humming = true
        st.hum_press = true      -- this utterance is a hum: when it ends it is not also speech
        out.hum_on = true
    elseif not hum and st.humming then
        st.humming = false
        out.hum_off = true
    end
    if st.humming then out.hum_dt = dt end
    local n = m.utterances or 0
    if n < st.utter then st.utter = n end    -- the microphone was restarted
    if n > st.utter then
        st.utter = n
        if st.hum_press then
            st.hum_press = false
        elseif (m.last_utterance_seconds or 0) >= Listen.SAY then
            out.spoke = true
        end
    end
    if (m.level_db or -100) >= Listen.LOUD_DB then st.loud_t += dt else st.loud_t = 0 end
    if st.loud_t >= Listen.LOUD_FOR and st.loud_stage ~= ctx.stage then
        st.loud_stage = ctx.stage
        out.loud = true
    end
    return out
end

return Listen
