-- Paul Orris, 38. The player. design/GAME_DESIGN.md sections 3-4, design/PHYSICAL_REALISM.md.
--
-- Body rules (no "game" movement):
--   walk 1.1 m/s, hurry 1.6 m/s, crouch 0.5 m/s, backwards 70 %. No jump, no run.
--   He has mass: speed eases in and out over about 0.3 s instead of snapping.
--   The capsule is the body: radius 0.23 m, 1.80 m tall, steps up to 0.22 m (a 7 3/4 in riser
--   is 0.197 m). Crouching really shrinks the capsule to 1.20 m, and he will not stand up if
--   there is no room above him.
--   Head bob is 1.5 cm vertical, 0.8 cm sideways, one cycle every two steps (0.7 m stride); on top
--   of it camera_feel.luau adds the trauma shake, turn inertia and roll, footfall and breath.
--   Footsteps are played from the stride, not a timer, so speed and sound always agree.
--
-- Controls (game/victus.project): WASD / left stick move, mouse / right stick look,
-- E interact, right mouse hold (hand), V speak (hold to hum), F flashlight, Q look back,
-- C crouch, Shift hurry, H the controls (the pause screen, hud.luau).
local Controls = require("scripts/controls")
local S = require("scripts/state")
local Nerve = require("scripts/nerve")
local Voice = require("scripts/voice")
local Paralysis = require("scripts/paralysis")
local Silence = require("scripts/silence")
local Bedside = require("scripts/bedside")
local Breath = require("scripts/breath")
local Posture = require("scripts/posture")
local Interp = require("scripts/interp")
local Listen = require("scripts/listen")
local Lag = require("scripts/reflection_lag")
local Feel = require("scripts/camera_feel")
local Rig = require("scripts/paul_rig")

local Paul = {}
Paul.walk_speed = 1.1
Paul.hurry_speed = 1.6
Paul.crouch_speed = 0.5
Paul.mouse_sensitivity = 0.09   -- degrees per pixel
Paul.stick_look_speed = 110     -- degrees per second at full tilt
Paul.eye_height = 1.68          -- camera above the feet (the controller origin is at the feet)
Paul.crouch_eye_height = 1.08   -- crouched capsule 1.20 m, eyes 12 cm below its top
Paul.reach = 1.05               -- eye to hand reach for interaction (shoulder 0.75 m + lean)
Paul.stride = 0.7
Paul.bob_up = 0.015
Paul.bob_side = 0.008

local STEP_CLIPS = {
    wood  = { "audio/sfx/step_wood_1.wav", "audio/sfx/step_wood_2.wav", "audio/sfx/step_wood_3.wav", "audio/sfx/step_wood_4.wav" },
    stair = { "audio/sfx/step_creak_1.wav", "audio/sfx/step_creak_2.wav", "audio/sfx/step_creak_3.wav" },
    -- The hall carpet: the boards under the pad, heard through it (quieter and duller, below).
    carpet = { "audio/sfx/step_wood_1.wav", "audio/sfx/step_wood_2.wav", "audio/sfx/step_wood_3.wav", "audio/sfx/step_wood_4.wav" },
    stone = { "audio/sfx/step_stone_1.wav", "audio/sfx/step_stone_2.wav", "audio/sfx/step_stone_3.wav" },
}

local function deg_wrap(a)
    a = a % 360
    if a > 180 then a -= 360 end
    return a
end

function Paul:start()
    S.keep(self)   -- crash recovery (state.luau)
    self.listen = Listen.new()
    self.eyes = self.entity:find_child("Paul's Eyes")
    self.mirror_body = self.entity:find_child("Paul Body")   -- his reflection (reflection_lag.luau)
    self.lag = Lag.new()
    -- His body (paul_rig.luau): the mirror copy under "Paul Body", the headless one his eyes see.
    self.fp_body = self.entity:find_child("Paul FP Body")
    -- The two rigs sit under their bodies (find_child looks at direct children only: before D-98 this
    -- found neither, so his body stood in Idle whatever he did).
    self.rigs = {}
    for _, pair in { { self.mirror_body, "Paul Rig" }, { self.fp_body, "Paul FP Rig" } } do
        local r = pair[1] and pair[1].valid and pair[1]:find_child(pair[2])
        if r and r.valid then table.insert(self.rigs, r) end
    end
    self.fp_shown = true
    self.feel = Feel.new()   -- trauma shake, turn inertia, footfall, breath (camera_feel.luau)
    self.hall_watched = 0
    local r = self.entity.rotation
    self.yaw = if typeof(r) == "vector" then r.y else 180
    self.pitch = 0
    self.vel = vector.create(0, 0, 0)
    self.crouched = false
    self.eye_y = self.eye_height
    self.smooth = Interp.new()   -- the eyes are drawn between physics steps (interp.luau)
    self.stride_t = 0
    self.side = 1
    self.echoes = {}
    self.bedside_n = {}
    self.lung = Breath.new()
    self.last_y = nil
    self.speak_held = 0
    self.breath = { held = 0, rest = 0 }
    self.look_back = 0
    self.unexplained = 0
    self.target = nil
    self.dot = scene.find("Dot")
    S.paul = self.entity
    S.paul_script = self
    -- He wakes on his bed at 1:58. The line plays once the night starts.
    self.woke = false
end

-- ---------------------------------------------------------------- looking
function Paul:look(dt)
    -- The Hag (scripts/paralysis.luau): asleep, nothing answers; paralysed, only the eyes.
    if S.body_control == "none" then return end
    local scale = if S.body_control == "look" then Paralysis.look_scale else 1
    scale *= S.look_scale or 1                            -- Options: look sensitivity
    local pscale = if S.invert_y then -scale else scale  -- Options: invert vertical look
    if S.holding_hand then
        -- Holding her hand pins the body. He can still turn his head a little.
        local m = Controls.mouse_delta()
        local tl = Controls.touch_look()
        local stick = input.vector("look_x", "look_y")   -- a gamepad nods too, not only a mouse
        self.pitch = math.clamp(self.pitch - (m.y * self.mouse_sensitivity - stick.y * self.stick_look_speed * dt) * 0.5 * pscale
            + tl.y * 0.5 * pscale, -40, 30)
        return
    end
    local m = Controls.mouse_delta()
    local stick = input.vector("look_x", "look_y")
    self.yaw -= (m.x * self.mouse_sensitivity + stick.x * self.stick_look_speed * dt) * scale
    self.pitch -= (m.y * self.mouse_sensitivity - stick.y * self.stick_look_speed * dt) * pscale
    local tl = Controls.touch_look()   -- a finger dragged on the right half of a phone screen
    self.yaw += tl.x * scale
    self.pitch += tl.y * pscale
    self.pitch = math.clamp(self.pitch, -80, 75)
    -- A care task (posture.luau): eyes on her for the seconds the work takes.
    local pz = S.posture
    if pz and time.now() < pz.until_t then
        local eye = self.entity.position + vector.create(0, self.eye_y or self.eye_height, 0)
        self.yaw, self.pitch = Posture.clamp(self.yaw, self.pitch, Posture.yaw_to(eye, pz.at), 1 - math.exp(-6 * dt))
    elseif pz then
        S.posture = nil
    end
    self.entity.rotation = vector.create(0, self.yaw, 0)
end

-- ---------------------------------------------------------------- moving
function Paul:try_crouch(want)
    if want == self.crouched then return end
    if not want then
        -- Only stand if the 0.6 m above the crouched capsule (1.2 to 1.8 m over the feet) is clear.
        local p = self.entity.position
        local hits = physics.overlap_box(p + vector.create(0, 1.5, 0), vector.create(0.2, 0.29, 0.2))
        for _, e in hits do
            if e ~= self.entity and not e:has_tag("room_zone") then return end
        end
    end
    self.crouched = want
    self.entity:set("CharacterController", { height = if want then 1.2 else 1.8 })
end

function Paul:move(dt)
    local free = S.body_control == nil or S.body_control == "free"
    if free and Controls.pressed("crouch") then self:try_crouch(not self.crouched) end
    local stick = Controls.move()
    if S.holding_hand or not free then stick = vector.create(0, 0, 0) end
    local speed = if self.crouched then self.crouch_speed
        elseif Controls.action("hurry") then self.hurry_speed else self.walk_speed
    speed *= Nerve.speed_scale()
    if stick.y < 0 then speed *= 0.7 end
    local fwd = self.entity.forward
    local right = self.entity.right
    local wish = (vector.create(fwd.x, 0, fwd.z) * stick.y + vector.create(right.x, 0, right.z) * stick.x)
    local len = vector.magnitude(wish)
    if len > 1 then wish /= len end
    -- Mass: ease toward the wished velocity (about 0.3 s to full speed, 0.2 s to stop).
    local rate = if len > 0.05 then 7 else 10
    local k = 1 - math.exp(-rate * dt)
    self.vel = self.vel + (wish * speed - self.vel) * k
    -- Places he refuses to go (the arcing line): remove the inward part of his motion.
    for _, z in S.no_go or {} do
        local to = vector.create(z.pos.x - self.entity.position.x, 0, z.pos.z - self.entity.position.z)
        local d = vector.magnitude(to)
        if d < z.r and d > 0.01 then
            local n = to / d
            local inward = vector.dot(self.vel, n)
            if inward > 0 then self.vel -= n * inward end
            if not self.refused then
                self.refused = true
                S.add_nerve(-5)
                Voice.say("paul_dark")
            end
        end
    end
    self.entity:move_character(self.vel)
end

-- ---------------------------------------------------------------- body: bob, steps, echo
function Paul:surface()
    -- From just above the feet (the controller origin), down past the floor surface.
    local hit = physics.raycast(self.entity.position + vector.create(0, 0.3, 0), vector.create(0, -1, 0), 0.6, nil, self.entity)
    if hit and hit.entity and hit.entity:has_tag("stair") then return "stair" end
    if hit and hit.entity and hit.entity:has_tag("carpet") then return "carpet" end
    if S.room == "cellar" then return "stone" end
    return "wood"
end

function Paul:footstep()
    local surface = self:surface()
    local set = STEP_CLIPS[surface]
    local clip = set[math.random(1, #set)]
    local p = self.entity.position
    local soft = if surface == "carpet" then 0.45 else 1
    local vol = (if self.crouched then 0.35 else 0.8) * (0.9 + math.random() * 0.2) * soft
    audio.play(clip, { volume = vol, pitch = (0.95 + math.random() * 0.1) * (if soft < 1 then 0.82 else 1), bus = "Sfx", position = p })
    local hurrying = not self.crouched and Controls.action("hurry")
    Feel.step(self.feel, if self.crouched then 0.4 elseif hurrying then 1.4 else 1)
    events.emit("sound", { kind = if hurrying then "hurry_step" else "step", position = p,
        volume = if hurrying then 1.0 else vol * 0.6, source = "paul" })
    -- The Blanke echo (AUDIO_DESIGN.md 4.1): every step is played again 1.2 m behind him,
    -- 450-600 ms later, from -26 dB in Stage I rising to -14 dB by Stage IV, +4 dB when Nerve
    -- is below 40. Same surface, same clip.
    local db = ({ -26, -22, -18, -14, -14 })[S.stage] or -26
    if S.nerve < 40 then db += 4 end
    local back = self.entity.forward * -1.2
    table.insert(self.echoes, { t = 0.45 + math.random() * 0.15, clip = clip, pos = p + back,
        vol = vol * 10 ^ (db / 20), yaw = self.yaw })
end

function Paul:body(dt)
    local v = self.vel
    local speed = vector.magnitude(vector.create(v.x, 0, v.z))
    local vx, vz = Rig.planar(v, self.entity.forward, self.entity.right, self.crouched)
    Rig.drive(self.rigs, speed, self.crouched, vx, vz)
    if speed > 0.15 and self.entity.grounded then
        local before = self.stride_t
        self.stride_t += speed * dt / self.stride
        if math.floor(self.stride_t) > math.floor(before) then
            self.side = -self.side
            self:footstep()
        end
    end
    for i = #self.echoes, 1, -1 do
        local e = self.echoes[i]
        e.t -= dt
        -- Turning more than 120 degrees kills the echo, every time. Once in Stage IV, it does not.
        local turned = math.abs(((self.yaw - e.yaw + 180) % 360) - 180) > 120 or S.looking_back
        if turned and not e.immune and S.stage == 4 and S.fire("echo_ignores_turn") then
            e.immune = true
            events.emit("unexplained", { what = "echo_after_turn" })
        end
        if turned and not e.immune then
            table.remove(self.echoes, i)
        elseif e.t <= 0 then
            audio.play(e.clip, { volume = e.vol, pitch = 0.98, bus = "Sfx", position = e.pos })
            table.remove(self.echoes, i)
        end
    end
    -- Camera: eye height, bob, and the slow sway of a frightened, exhausted man.
    local target_y = if self.crouched then self.crouch_eye_height else self.eye_height
    self.eye_y += (target_y - self.eye_y) * (1 - math.exp(-8 * dt))
    local phase = self.stride_t * math.pi
    local amp = math.clamp(speed / self.walk_speed, 0, 1.3) * (S.bob_scale or 1)   -- Options: head bob
    local bob_y = math.abs(math.sin(phase)) * self.bob_up * amp
    local bob_x = math.sin(phase) * self.bob_side * amp
    -- Trauma shake, head inertia and roll on turns, footfall, standing breath, noise sway.
    local fp, fy, fr, fdy = Feel.update(self.feel, dt, { yaw = self.yaw, stress = Nerve.stress(),
        breath = if speed < 0.15 then self.lung.phase else nil, bob = S.bob_scale or 1,
        shake = S.shake_scale or S.bob_scale or 1 })
    local back = 0
    local free = S.body_control == nil or S.body_control == "free"
    if Controls.action("look_back") and not S.holding_hand and free then
        self.look_back = math.min(1, self.look_back + dt * 3.5)
    else
        self.look_back = math.max(0, self.look_back - dt * 4)
    end
    back = 150 * (self.look_back * self.look_back * (3 - 2 * self.look_back))
    S.looking_back = self.look_back > 0.6
    if self.eyes then
        -- Between physics steps (interp.luau), in the body's frame (it faces self.yaw).
        local o = Interp.frame(self.smooth, self.entity.position, dt, time.fixed_delta())
        local r = math.rad(self.yaw)
        local c, sn = math.cos(r), math.sin(r)
        local lx, lz = o.x * c - o.z * sn, o.x * sn + o.z * c
        self.eyes.position = vector.create(bob_x + lx, self.eye_y + bob_y - 0.015 + o.y + fdy, lz)
        self.eyes.rotation = vector.create(self.pitch + fp, back + fy, fr)
        -- For the torch in his hand (flashlight.luau, paul_rig.luau).
        S.view_pitch, S.eye_y = self.pitch, self.eye_y
        -- Crouched and looking down, his body slides back off the near plane (paul_rig.luau).
        if self.fp_body and self.fp_body.valid then
            self.fp_back0 = self.fp_back0 or self.fp_body.position.z
            local crouch = math.clamp((self.eye_height - self.eye_y) / (self.eye_height - self.crouch_eye_height), 0, 1)
            local p = self.fp_body.position
            self.fp_body.position = vector.create(p.x, p.y, self.fp_back0 + Rig.fp_back(self.pitch + fp, crouch))
        end
    end
end

-- ---------------------------------------------------------------- the reflection lags (X04)
-- Once in the night, looking into the hall mirror, he turns his head and his reflection turns a
-- fraction late. Only the reflection_only body moves; the view and the controller never do.
function Paul:reflection(dt)
    local body = self.mirror_body
    if not body or not body.valid then return end
    local t = time.now()
    Lag.record(self.lag, t, self.yaw)
    local m = S.mirror_seen
    local hall = m and m.valid and m:has_tag("hall_mirror")
    if hall then
        self.hall_watched += dt
        self.hall_grace = 0.5          -- the eyes sample at an interval; a turn leaves the cone first
    elseif (self.hall_grace or 0) > 0 then
        self.hall_grace -= dt
    else
        self.hall_watched = 0
    end
    if not self.lag.active and Lag.should({
        done = S.fired.reflection_lag ~= nil, stage = S.stage, state = S.director_state,
        mirror = { hall_mirror = self.hall_watched > 0, covered = m and m.valid and m:has_tag("covered") },
        watched = self.hall_watched, turn_rate = Lag.turn_rate(self.lag, 0.1),
        paralysis = S.paralysis == true, cinematic = S.cinematic ~= nil, vigil = S.vigil == true,
        power = S.power.upstairs ~= false,
    }) and S.fire("reflection_lag") then
        Lag.begin(self.lag, t)
        S.events_log[#S.events_log].stage = S.stage
        events.emit("unexplained", { kind = "reflection_lag", name = "Hall Mirror" })
    end
    local off = Lag.offset(self.lag, t, self.yaw)
    if off ~= self.lag_off then
        self.lag_off = off
        body.rotation = vector.create(0, off, 0)
    end
end

-- ---------------------------------------------------------------- interaction
-- Picks the interactable nearest the centre of view within reach, with nothing solid in the
-- way. No glow, no outline, no prompt text: a 4 px dot appears, nothing more.
function Paul:find_target()
    if not self.eyes then return nil end
    local eye = self.eyes.world_position
    local fwd = self.eyes.world_forward
    local best, best_score = nil, 0
    for _, e in scene.tagged("interactable") do
        local to = e.world_position - eye
        local d = vector.magnitude(to)
        if d < self.reach + 0.6 and d > 0.01 then
            local dir = to / d
            local facing = vector.dot(dir, fwd)
            local reach_ok = d <= self.reach or (e:has_tag("mary") and d <= self.reach + 0.6)
            if facing > 0.9 and reach_ok then
                local hit = physics.raycast(eye, dir, d, nil, self.entity)
                local clear = (not hit) or hit.entity == e or hit.distance > d - 0.35
                    or hit.entity:has_tag("bed") or hit.entity:has_tag("door")
                local score = facing - d * 0.1
                if clear and score > best_score then best, best_score = e, score end
            end
        end
    end
    return best
end

function Paul:interact(dt)
    self.target = self:find_target()
    if self.dot then self.dot:set_visible(self.target ~= nil) end
    local press = Controls.pressed("interact") and S.resume_frame ~= time.frame()
    if self.target and press then
        events.emit("interact", { name = self.target.name, tags = self.target:tags(), clock = S.clock })
        -- Doors and Mary also get it directly (their scripts check the name either way).
    elseif press and S.carrying then
        events.emit("drop_carried", { name = S.carrying })   -- towel.luau: set it down
    end
    -- The comfort kit (section 5.1): holding Interact with nothing in reach draws the dropper.
    S.drawing = S.has_kit and not S.carrying and self.target == nil and Controls.action("interact")
        and (S.body_control == nil or S.body_control == "free")
    -- Hold Mary's hand: right mouse / LT, only at her bedside.
    local at_mary = self.target and self.target:has_tag("mary")
    local hold = Controls.action("hold")
    if hold and (at_mary or S.holding_hand) and S.room == "marys_room" then
        if not S.holding_hand then
            S.holding_hand = true
            events.emit("hand", { held = true })
        end
    elseif S.holding_hand then
        S.holding_hand = false
        events.emit("hand", { held = false })
    end
    -- The hand mirror (section 18): Hold away from her raises it over his shoulder.
    S.hand_mirror_wanted = require("scripts/hand_mirror").wanted(S.has_hand_mirror, hold, S.holding_hand,
        at_mary, S.carrying, S.body_control)
    -- After the fuse (section 26): Hold with nothing in hand is holding his breath (with the
    -- mirror raised too: he can hold his breath and look).
    local active = Silence.active(S.power.upstairs)
    -- With the salt in his hand, Hold is pouring it (salt.luau), not holding his breath.
    local salt = S.salt_script and S.carrying ~= nil and S.carrying == S.salt_script.entity.name
    local holding, gasped, give = Silence.breath(self.breath, dt, hold and not S.holding_hand and not at_mary and not salt, active)
    S.holding_breath = holding
    if holding then
        S.add_nerve(Silence.BREATH_NERVE * dt)
        if S.sweetheart then S.sweetheart.close = Silence.apply(S.sweetheart.close, -give) end
    elseif gasped then
        audio.play("audio/sfx/breath_left_ear.wav", { volume = 0.5, pitch = 0.8, bus = "Sfx", position = self.entity.position })
        events.emit("sound", { kind = "gasp", position = self.entity.position, volume = 0.7, source = "paul" })
    end
    if S.holding_hand then
        local got = S.hand_bonus[S.stage] or 0
        if got < 12 then
            S.hand_bonus[S.stage] = got + dt / 5
            S.add("tenderness", dt / 5)
        end
    end
end

-- ---------------------------------------------------------------- speech
function Paul:speak(dt)
    if Controls.action("speak") then self.speak_held += dt else self.speak_held = 0 end
    if S.mic then self:hear(dt) end
    -- Holding Speak for more than a second while holding her hand is humming (PALKO ending).
    if S.holding_hand and self.speak_held > 1 then
        if S.stage == 5 then S.hummed_stage5 += dt end
        if not self.humming then
            self.humming = true
            self.hummed = true   -- this press was a hum: letting go is not also a spoken line
            events.emit("hum", { on = true })
        end
        return
    elseif self.humming then
        self.humming = false
        events.emit("hum", { on = false })
    end
    if self.hummed then
        if not Controls.action("speak") then self.hummed = false end
        return
    end
    if not Controls.released("speak") or (self.speak_cooldown or 0) > time.now() then return end
    self:say_line(true)
end

-- The optional microphone (listen.luau): the player's voice is Paul's.
function Paul:hear(dt)
    self.listen = self.listen or Listen.new()
    local h = Listen.step(self.listen, Listen.read(), { holding_hand = S.holding_hand, stage = S.stage }, dt)
    if h.hum_on and not self.humming then events.emit("hum", { on = true, voice = true }) end
    if h.hum_off and not self.humming then events.emit("hum", { on = false, voice = true }) end
    if h.hum_dt and S.stage == 5 and not self.humming then S.hummed_stage5 += h.hum_dt end
    if h.spoke and (self.speak_cooldown or 0) <= time.now() then self:say_line(false) end
    if h.loud then
        -- Section 13: a loud noise frightens her next words and brings it a step closer.
        S.mary_fear_next = true
        table.insert(S.events_log, { id = "mic_loud", t = S.clock })
        events.emit("loud_voice", { position = self.entity.position })
        events.emit("sound", { kind = "shout", position = self.entity.position, volume = 1, source = "paul" })
    end
end

-- What Paul says, and what saying it does. voiced: his recorded line plays (Speak); false when
-- the player said it aloud into the microphone.
function Paul:say_line(voiced)
    local id
    if S.answer_window then
        -- 1943 (cellar_1943.luau): the girl has asked who he is. Whatever he says is his name.
        id = "paul_palko"
    elseif S.room == "marys_room" then
        -- What he says changes with her body (bedside.luau): reassurance, then memories.
        self.bedside_n = self.bedside_n or {}
        local k = (self.bedside_n[S.stage] or 0) + 1
        self.bedside_n[S.stage] = k
        id = Bedside.line(S.stage, k)
        local n_spoke = S.speak_bonus[S.stage] or 0
        if n_spoke < 3 then
            S.speak_bonus[S.stage] = n_spoke + 1
            S.add("tenderness", 2)
        end
    elseif S.nerve < 40 and S.sober_spoken_stage < S.stage then
        S.sober_spoken_stage = S.stage
        S.add_nerve(Nerve.SOBER_COUNT)
        id = "paul_sober"
    elseif S.lux < 1 then
        id = "paul_dark"
    else
        id = "paul_who_there"
    end
    local hold = if voiced then Voice.say(id, { position = self.entity.position }) else 1.5
    self.speak_cooldown = time.now() + hold
    events.emit("paul_spoke", { id = id, voice = not voiced })
    events.emit("sound", { kind = "spoke", position = self.entity.position, volume = 0.8, source = "paul" })
end

-- ---------------------------------------------------------------- Nerve
function Paul:nerve(dt)
    local moving = vector.magnitude(self.vel) > 0.1
    local distress = S.mary.alive and S.mary.pain > 0.7 and S.room ~= "marys_room"
    local d = Nerve.drift(S.lux, S.room, S.holding_hand, self.unexplained, moving, distress)
    self.unexplained = 0
    S.add_nerve(d * dt)
    if moving then S.sitting = 0 else S.sitting += dt end
end

-- ---------------------------------------------------------------- his breath (breath.luau)
function Paul:breathe(dt)
    local b = self.lung
    local p = self.entity.position
    local climbing = self.last_y ~= nil and (p.y - self.last_y) / math.max(dt, 1e-4) > 0.2
    self.last_y = p.y
    local hurrying = not self.crouched and Controls.action("hurry") and vector.magnitude(self.vel) > 0.8
    local exert = Breath.exert(b, dt, hurrying, climbing)
    if b.catch > 0 then b.catch -= dt end
    local muted = S.holding_breath or b.catch > 0 or (self.speak_cooldown or 0) > time.now()
        or self.humming
    -- The heart, under everything. It stops with his breath when it catches with hers.
    local near = 0
    local sw = S.sweetheart
    if sw and sw.entity and sw.entity.valid and sw:frontstage() then
        near = math.clamp(1 - vector.magnitude(sw.entity.position - p) / 3, 0, 1)
    end
    if b.catch <= 0 then
        b.heart_t -= dt
        if b.heart_t <= 0 then
            b.heart_t = 60 / Breath.heart_bpm(S.nerve, exert, near)
            local hv = Breath.heart_volume(S.nerve, near)
            if hv > 0.02 then
                b.heart_last = (b.heart_last % #Breath.HEART_CLIPS) + 1
                audio.play(Breath.HEART_CLIPS[b.heart_last], { volume = hv, pitch = 0.97 + math.random() * 0.06, bus = "Sfx" })
            end
        end
    end
    local walking = vector.magnitude(self.vel) > 0.15
    local phase = Breath.step(b, dt, Breath.bpm(exert, walking, S.nerve), muted)
    if not phase then return end
    local kind = if phase == "out" then "exhale" else Breath.kind(S.nerve, exert, math.random())
    local clip = Breath.pick(b, kind, math.random())
    -- From inside his head: no position, so it is never panned or attenuated by the house.
    audio.play(clip, { volume = Breath.volume(exert, kind), pitch = 0.96 + math.random() * 0.08, bus = "Sfx" })
    if phase == "in" and Breath.audible(exert) then
        events.emit("sound", { kind = "hard_breath", position = p, volume = 0.35, source = "paul" })
    end
end

function Paul:on_event(name, payload)
    if name == "mary_apnoea" and S.room == "marys_room" then
        if (payload and payload.seconds or 0) > Nerve.APNOEA_LONG then S.add_nerve(-Nerve.APNOEA_SILENCE) end
        local her = scene.find("Mary")
        local d = if her then vector.magnitude(her.world_position - self.entity.position) else 99
        self.lung.catch = Breath.catch(payload and payload.seconds or 0, d)
    end
    if name == "scare" then
        local n = payload and payload.nerve or 8
        S.add_nerve(-n)
        Feel.add_trauma(self.feel, math.clamp(n / 30, 0.2, 0.75))   -- a flinch, scaled by the fright
    elseif name == "camera_trauma" then
        Feel.add_trauma(self.feel, payload and payload.amount or 0.3)   -- a slam, a fall, a bang
    elseif name == "relief" then
        S.add_nerve(payload and payload.nerve or 4)
    elseif name == "unexplained" then
        self.unexplained += 1
    end
end

function Paul:update(dt)
    if S.paused then return end
    if not self.woke and S.clock > 3 then
        self.woke = true
        Voice.say("paul_wake")
    end
    -- Directed sequences (opening.luau, epilogue.luau): "camera" hands the eyes to the shot list,
    -- "look" leaves only the eyes, "none" leaves nothing.
    local cine = S.cinematic
    -- In a directed sequence he may be lying down or the eyes elsewhere: no standing body below them.
    local fp = cine == nil
    if fp ~= self.fp_shown and self.fp_body and self.fp_body.valid then
        self.fp_shown = fp
        Rig.set_visible(self.fp_body, fp)
        if S.torch and S.torch.entity and S.torch.entity.valid then Rig.set_visible(S.torch.entity, fp) end
    end
    if cine == "camera" or cine == "none" then
        if self.dot then self.dot:set_visible(false) end
        return
    elseif cine == "look" then
        self:look(dt)
        self:body(dt)
        if self.dot then self.dot:set_visible(false) end
        return
    end
    self:look(dt)
    self:move(dt)
    self:body(dt)
    self:reflection(dt)
    if S.body_control == nil or S.body_control == "free" then
        self:interact(dt)
        self:speak(dt)   -- paralysed, he tries to shout and nothing comes out
        self:breathe(dt)
    else
        self.target = nil
        self.speak_held = 0
        if self.dot then self.dot:set_visible(false) end
    end
    self:nerve(dt)
end

function Paul:save_state()
    local p = self.entity.position
    return { yaw = self.yaw, pitch = self.pitch, crouched = self.crouched, bedside_n = self.bedside_n,
             pos = { p.x, p.y, p.z } }
end

function Paul:load_state(d)
    -- Where he was standing (a restored night does not wake him back on his bed).
    if type(d.pos) == "table" and #d.pos == 3 then
        self.entity.position = vector.create(d.pos[1], d.pos[2] + 0.02, d.pos[3])
        self.vel = vector.create(0, 0, 0)
    end
    self.yaw = d.yaw or self.yaw
    self.pitch = d.pitch or 0
    self.bedside_n = d.bedside_n or {}
    if d.crouched then self:try_crouch(true) end
end

-- A hard cut (lost minutes): stand at `pos` (feet) facing `yaw` degrees, at rest, upright.
function Paul:fixed_update(dt)
    Interp.step(self.smooth, self.entity.position, dt)
end

function Paul:teleport(pos, yaw)
    self.yaw = yaw
    self.lag = Lag.new()   -- a cut is not a turn: the reflection never spins after it
    self.pitch = 0
    self.vel = vector.create(0, 0, 0)
    self.entity.position = pos
    if self.crouched then
        -- A hard cut lands him upright in the open: no headroom check where he was.
        self.crouched = false
        self.entity:set("CharacterController", { height = 1.8 })
    end
    self.entity.rotation = vector.create(0, yaw, 0)
end

return Paul
