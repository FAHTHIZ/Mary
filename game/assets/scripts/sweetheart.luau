-- The Sweetheart (design/GAME_DESIGN.md section 7). Not a chaser: a positional rule.
-- It stands behind whoever is looking. Anchor: 15 degrees toward Paul's left shoulder, on the
-- floor, at d = lerp(3.0, 1.2, t / 72 min) - 0.4 * tension - 0.3 * (1 - nerve / 100), never
-- closer than 0.9 m. It is only placed on real floor with nothing solid between it and Paul.
-- It never moves while it is seen (in a mirror he is looking at). When it moves it takes a
-- step, with the same footstep library Paul uses.
--
-- Rendering: the main camera never shows it directly. Its body (child entities tagged
-- sweetheart_body) is on the render layer "reflection_only" (VICTUS ADR-0282), so it appears
-- only in the planar reflection of the mirror or night window nearest the camera. The
-- SWEETHEART ending switches the layer to "all": the one time it is seen with your own eyes.
local S = require("scripts/state")

local Sweet = {}
Sweet.min_distance = 0.9
Sweet.step_clip = "audio/sfx/step_wood_2.wav"

function Sweet:start()
    self.pos = nil
    self.whispered = {}
    self.parts = {}
    for _, name in { "Sweetheart Body", "Sweetheart Head" } do
        local part = self.entity:find_descendant(name)
        if part then
            part:set_render_layer("reflection_only")
            part:set_visible(false)
            table.insert(self.parts, part)
        end
    end
    self.shown = false
    S.sweetheart = self
end

-- Body on or off (off while it has no place to stand, so it never lingers in a stale spot).
function Sweet:show(on)
    if self.shown == on then return end
    self.shown = on
    for _, part in self.parts do
        if part.valid then part:set_visible(on) end
    end
end

function Sweet.distance(t, tension, nerve)
    local f = math.clamp(t / (72 * 60), 0, 1)
    local d = 3.0 + (1.2 - 3.0) * f - 0.4 * (tension or 0) - 0.3 * (1 - (nerve or 100) / 100)
    return math.max(Sweet.min_distance, d)
end

function Sweet:anchor()
    local paul = S.paul
    if not paul or not paul.valid then return nil end
    local yaw = math.rad((paul.rotation.y or 0) + 180 + 15)
    local d = Sweet.distance(S.clock, S.tension or 0, S.nerve)
    local base = paul.position
    local dir = vector.create(-math.sin(yaw), 0, -math.cos(yaw))
    -- Walls: stop short of anything solid between Paul and the anchor.
    -- (from waist height: the controller origin is at the feet, on the floor)
    local hit = physics.raycast(base + vector.create(0, 0.9, 0), dir, d, nil, paul)
    if hit then
        d = hit.distance - 0.3
        if d < self.min_distance then return nil end
    end
    local p = base + dir * d
    -- Floor: there must be floor under it within 1.5 m (no standing in the stairwell void).
    local floor = physics.raycast(p + vector.create(0, 0.5, 0), vector.create(0, -1, 0), 2.0, nil, paul)
    if not floor then return nil end
    return floor.point
end

function Sweet:seen()
    -- Seen = Paul is looking into a mirror (its reflection would contain the space behind him).
    return S.looking_at_mirror and S.lux < 30
end

function Sweet:update(dt)
    if not S.mary.alive and S.ending ~= "SWEETHEART" then return end
    local a = self:anchor()
    if not a then
        self.pos = nil
        self:show(false)
        return
    end
    if self:seen() then
        if self.pos then S.add("gaze", 10 * dt / 5) end   -- +10 per 5 s it is held in view
        self:whisper()
        return
    end
    if not self.pos or vector.magnitude(a - self.pos) > 0.45 then
        if self.pos and S.stage >= 2 then
            audio.play(self.step_clip, { volume = 0.12 + 0.05 * S.stage, pitch = 0.9, bus = "Sfx", position = a })
        end
        self.pos = a
        self.entity.position = a
    end
    self:show(true)
    -- Bulbs within 3 m dim 10 % (AUDIO_DESIGN.md section 8).
    S.sweetheart_pos = self.pos
end

function Sweet:whisper()
    local id
    if S.stage == 3 and (S.mirror_time or 0) > 90 then id = "sweetheart_1"
    elseif S.stage == 4 and S.holding_hand then id = "sweetheart_2" end
    if id and not self.whispered[id] then
        self.whispered[id] = true
        local Voice = require("scripts/voice")
        Voice.say(id, { position = self.pos, volume = 0.5 })
        events.emit("scare", { nerve = 10, id = id })
    end
end

function Sweet:on_event(name, p)
    if name == "ending" and p and p.ending == "SWEETHEART" then
        -- The one time the main camera is allowed to see it.
        for _, part in self.parts do
            if part.valid then
                part:set_render_layer("all")
                part:set_visible(true)
            end
        end
        self.shown = true
        local Voice = require("scripts/voice")
        Voice.say("sweetheart_3", { position = self.pos, volume = 0.6 })
    end
end

function Sweet:save_state() return { whispered = self.whispered } end
function Sweet:load_state(d) self.whispered = d.whispered or {} end

return Sweet
