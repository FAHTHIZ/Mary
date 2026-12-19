-- The Director (design/GAME_DESIGN.md sections 10 and 23). Controls pacing, not monsters.
-- A four-state machine (scripts/pacing.luau): BUILD -> PEAK -> FADE -> RELAX -> BUILD.
-- tension jumps on witnessed events and look-backs; in BUILD it drifts toward the ambient
-- drive (stage, darkness, low Nerve, time since relief, less with Mary in the light). Only
-- BUILD starts ambient sounds or lets the Sweetheart come frontstage (S.director_state). Ambient "house" sounds are drawn
-- from a pool: most are real (ice, the furnace, the house settling, the train), and the
-- fake-out ratio is 3 explainable sounds for every 1 that has no explanation.
local S = require("scripts/state")
local Settings = require("scripts/settings")
local Pacing = require("scripts/pacing")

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
    S.keep(self)   -- crash recovery (state.luau)
    self.since_relief = 0
    self.next_sound = 20
    self.count = 0
    self.pacing = self.pacing or Pacing.new(7)
    self.turn = 0               -- degrees Paul's view turned in the last half second
    self.last_fwd = nil
    self.turn_cooldown = 0
    S.tension = self.pacing.tension
    S.director_state = self.pacing.state
end

-- Something holds Paul's attention: the Sweetheart in the glass he is looking into, or Mary
-- in distress. Tension does not decay while this is true.
function Director.engaged()
    if S.looking_at_mirror and S.sweetheart and S.sweetheart.shown then return true end
    return (S.distress_until or 0) > (S.clock or 0)
end

-- A look-back: Paul's view swings more than 120 degrees within half a second.
function Director:watch_turns(dt)
    local paul = S.paul
    if not paul or not paul.valid then return end
    local f = paul.world_forward
    if self.last_fwd then
        local c = math.clamp(vector.dot(f, self.last_fwd), -1, 1)
        self.turn = self.turn * math.exp(-dt / 0.5) + math.deg(math.acos(c))
    end
    self.last_fwd = f
    self.turn_cooldown = math.max(0, self.turn_cooldown - dt)
    if self.turn > 120 and self.turn_cooldown <= 0 then
        Pacing.look_back(self.pacing)
        self.turn = 0
        self.turn_cooldown = 2
        events.emit("look_back", {})
    end
end

function Director:play_wrong()
    local paul = S.paul
    if not paul then return end
    local clip = WRONG[math.random(1, #WRONG)]
    local behind = paul.position + paul.world_forward * -(2 + math.random() * 2)
    audio.play(clip, { volume = Settings.sting(0.35, S.vigil), bus = "Sfx", position = behind })
    events.emit("unexplained", { clip = clip })
end

function Director:update(dt)
    if S.paused then return end
    self.since_relief += dt
    self:watch_turns(dt)
    local p = self.pacing
    local drive = Pacing.drive(S.stage, S.lux, S.nerve, self.since_relief, S.room == "marys_room" and S.lux > 5)
    local before = p.state
    Pacing.step(p, dt, { stage = S.stage, drive = drive, engaged = Director.engaged() })
    if p.state ~= before then
        if p.state == "RELAX" then self.since_relief = 0 end
        events.emit("pacing", { state = p.state, from = before })
        Pacing.log_relax(S.relax_log, before, p.state, S.clock, p.tension)
    end
    S.tension = p.tension
    S.director_state = p.state
    -- The VOID ritual's wait (salt.luau): the room stays quiet. No scares are started for it.
    if S.ritual then
        S.director_state = "RELAX"
        return
    end

    if not Pacing.may_start(p) then return end
    -- Section 3.3 rule 2: a long quiet ends in something that turns out to be nothing.
    if S.stage >= 2 and Pacing.take_quiet_fakeout(p) then
        self:play_wrong()
        self.next_sound = math.max(self.next_sound, 20)
        return
    end
    self.next_sound -= dt
    if self.next_sound <= 0 then
        self.count += 1
        local paul = S.paul
        if self.count % 4 == 0 and S.stage >= 2 and paul then
            self:play_wrong()
        else
            local r = REAL[math.random(1, #REAL)]
            local where = r.where or (if paul then paul.position + vector.create(math.random() * 6 - 3, 2.5, math.random() * 6 - 3) else nil)
            audio.play(r.clip, { volume = 0.4, bus = "Sfx", position = where })
        end
        -- Gaps shrink with tension: 60-90 s calm, 20-35 s at full tension.
        self.next_sound = (60 - 40 * S.tension) + math.random() * (30 - 15 * S.tension)
    end
end

function Director:on_event(name, payload)
    local p = self.pacing
    if not p then return end
    if name == "scare" then
        -- Witnessed: +0.1 for a small event up to +0.4 for a large one (Nerve cost as the size).
        local nerve = (payload and payload.nerve) or 5
        Pacing.bump(p, math.clamp(0.1 + 0.015 * nerve, 0.1, 0.4))
    elseif name == "unexplained" then
        Pacing.bump(p, "small")
    elseif name == "mary_apnoea" then
        S.distress_until = (S.clock or 0) + 20
    elseif name == "hand" then
        self.since_relief = 0
    end
end

function Director:save_state() return { pacing = Pacing.save(self.pacing), since_relief = self.since_relief } end
function Director:load_state(d)
    if not d then return end
    self.pacing = Pacing.load(d.pacing)
    self.since_relief = d.since_relief or 0
    S.tension = self.pacing.tension
    S.director_state = self.pacing.state
end

return Director
