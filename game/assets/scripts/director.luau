-- The Director (design/GAME_DESIGN.md section 10). Controls pacing, not monsters.
-- tension (0-1) rises with time since relief, darkness, low Nerve and the stage; it falls
-- after a scare and while Paul is with Mary in the light. Ambient "house" sounds are drawn
-- from a pool: most are real (ice, the furnace, the house settling, the train), and the
-- fake-out ratio is 3 explainable sounds for every 1 that has no explanation.
local S = require("scripts/state")

local Director = {}

-- Sounds with a real source in the world (the player can find it if they look).
local REAL = {
    { clip = "audio/sfx/ice_branch.wav",   where = vector.create(9, 4, -6) },
    { clip = "audio/sfx/house_settle.wav", where = nil },
    { clip = "audio/sfx/furnace_tick.wav", where = vector.create(5, -1.6, 7) },
    { clip = "audio/sfx/train_creak.wav",  where = vector.create(-30, 0, 5) },
}
-- Sounds with no source. Positioned behind Paul, never in front.
local WRONG = {
    "audio/sfx/knock_once.wav",
    "audio/sfx/house_settle.wav",
    "audio/sfx/step_wood_3.wav",
}

function Director:start()
    self.since_relief = 0
    self.next_sound = 20
    self.count = 0
    S.tension = 0
end

function Director:update(dt)
    if S.paused then return end
    self.since_relief += dt
    local dark = if S.lux < 1 then 0.25 elseif S.lux < 5 then 0.1 else 0
    local base = 0.08 * S.stage + dark + 0.3 * (1 - S.nerve / 100) + math.min(0.25, self.since_relief / 600)
    if S.room == "marys_room" and S.lux > 5 then base -= 0.15 end
    S.tension += (math.clamp(base, 0, 1) - S.tension) * (1 - math.exp(-dt / 8))

    self.next_sound -= dt
    if self.next_sound <= 0 then
        self.count += 1
        local paul = S.paul
        if self.count % 4 == 0 and S.stage >= 2 and paul then
            local clip = WRONG[math.random(1, #WRONG)]
            local behind = paul.position + paul.forward * -(2 + math.random() * 2)
            audio.play(clip, { volume = 0.35, bus = "Sfx", position = behind })
            events.emit("unexplained", { clip = clip })
        else
            local r = REAL[math.random(1, #REAL)]
            local where = r.where or (if paul then paul.position + vector.create(math.random() * 6 - 3, 2.5, math.random() * 6 - 3) else nil)
            audio.play(r.clip, { volume = 0.4, bus = "Sfx", position = where })
        end
        -- Gaps shrink with tension: 60-90 s calm, 20-35 s at full tension.
        self.next_sound = (60 - 40 * S.tension) + math.random() * (30 - 15 * S.tension)
    end
end

function Director:on_event(name)
    if name == "scare" then
        self.since_relief = 0
        S.tension = math.max(0, S.tension - 0.3)
    elseif name == "hand" then
        self.since_relief = 0
    end
end

return Director
