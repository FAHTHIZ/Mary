-- 1943 (story/STORY_BIBLE.md section 5, Stage IV): the reveal.
--
-- On the cellar stairs after the fuse has gone, going down or coming up, Paul's torch dies and
-- candlelight comes from above. Mary at twelve walks backwards down the stairs towards him with a
-- church candle low in one hand and her mother's hand mirror raised beside her face in the other,
-- angled to look behind her. Paul is behind her. In the mirror's small circle: Paul's own face
-- (models/paul.glb, drawn only in reflections), over her shoulder. She stops. For the first time in
-- her life she asks it: "Who's that?" He can answer (Speak: whatever he says comes out as his
-- name), stay silent, or climb away. Whatever he does, she gasps, the candle drops, and the
-- cellar is dark. When the torch comes back the cellar is 1998 again and the fuse is in his hand.
-- If he answered with his name, she says it back first: "Palko." It is the name she will give
-- her son. S.answer records it (NONE | SPOKE_NAME | SILENT | FLED) for the endings.
--
-- Fallback (2:58): if he never went down, the hand mirror is lying face-up on Mary's bed (the hat
-- box mirror, wherever he left it). Interact: in it, the cellar stairs and the girl, and the
-- question, and the same answer window. There is no fuse in his hand after that.
local S = require("scripts/state")
local Voice = require("scripts/voice")

local Scene = {}
Scene.STAIR_X0, Scene.STAIR_X1 = 6.25, 7.15
Scene.STAIR_Z0, Scene.STAIR_Z1 = 6.05, 8.4
Scene.TREAD, Scene.RISER = 0.23, 0.216
Scene.WINDOW = 8          -- seconds to answer
Scene.FLEE = 1.0          -- metres of movement that count as climbing away

-- Pure helpers (tests/luau/test_cellar_1943.luau).
function Scene.on_stairs(p, cellar_y)
    return p.x > Scene.STAIR_X0 and p.x < Scene.STAIR_X1 and p.z > Scene.STAIR_Z0 and p.z < Scene.STAIR_Z1
        and p.y < 0.1 and p.y > cellar_y - 0.1
end

-- Feet height of the stair tread at z (tread i spans z 6.0 + 0.23 i, top at -0.216 (i + 1)).
function Scene.tread_y(z)
    local i = math.clamp(math.floor((z - 6.0) / Scene.TREAD), 0, 8)
    return -Scene.RISER * (i + 1), i
end

function Scene.resolve(spoke, moved)
    if spoke then return "SPOKE_NAME" end
    if moved >= Scene.FLEE then return "FLED" end
    return "SILENT"
end

function Scene:start()
    S.keep(self)   -- crash recovery (state.luau)
    self.girl = scene.find("Young Mary")
    self.candle = scene.find("Candle 1943")
    self.bed_mirror = scene.find("Hand Mirror On Bed")
    if self.girl then self.girl:set_visible(false) end
    if self.candle then self.candle:set("Light", { intensity = 0 }) end
    if self.bed_mirror then
        self.bed_mirror:set_visible(false)
        self.bed_mirror:remove_tag("interactable")
    end
    self.t = nil
end

function Scene:ambient(v)
    if self.saved_ambient == nil then self.saved_ambient = audio.volume("Ambient") end
    audio.set_volume("Ambient", (self.saved_ambient or 1) * v)
end

function Scene:begin(mode)
    if not S.fire("1943") then return end
    self.mode = mode
    self.t = 0
    self.spoke = false
    self.answered = false
    S.scene_1943 = true
    local p = S.paul
    self.from = if p then p.world_position else vector.create(6.7, -1, 7)
    if mode == "stairs" then
        S.torch_dead_until = math.huge   -- until finish(): a long pause must not bring it back mid-scene
        audio.play("audio/sfx/torch_click.wav", { volume = 0.3, pitch = 0.8, bus = "Sfx", position = self.from })
        -- She comes down from three treads above him (south, up the stairs), facing up, backwards.
        local _, i = Scene.tread_y(self.from.z)
        self.top_i = math.max(0, i - 4)
        self.stop_i = math.max(0, i - 2)
    end
    self:ambient(0.25)
end

function Scene:girl_at(i)
    local z = 6.0 + (i + 0.5) * Scene.TREAD
    return vector.create(6.7, -Scene.RISER * (math.floor(i) + 1), z)
end

function Scene:update(dt)
    if S.paused then return end
    if not self.t then
        local p = S.paul
        if p and S.stage >= 4 and S.fuse_dead and not S.fired["1943"]
            and Scene.on_stairs(p.world_position, -2.16) then
            self:begin("stairs")
        end
        return
    end
    self.t += dt
    if self.mode == "stairs" then self:stairs(dt) else self:bed(dt) end
end

function Scene:flicker()
    if not self.candle then return end
    local f = 0.85 + 0.1 * math.sin(time.now() * 13.1) + 0.05 * math.sin(time.now() * 31.7 + 2)
    self.candle:set("Light", { intensity = 0.55 * f })
end

function Scene:stairs(dt)
    local t = self.t
    if t < 1.2 then return end
    -- 1.2 - 9.0: the candle and the girl, one tread every 1.3 s, backwards.
    local walk = math.clamp((t - 1.2) / 7.8, 0, 1)
    local fi = self.top_i + (self.stop_i - self.top_i) * walk
    if t < 11 + Scene.WINDOW + 0.1 and not self.dark then
        local at = self:girl_at(fi)
        if self.girl then
            self.girl:set_visible(true)
            self.girl.position = at
            self.girl.rotation = vector.create(0, 180, 0)   -- her front faces south, up the stairs
        end
        if self.candle then self.candle.position = at + vector.create(-0.16, 0.85, 0.12) end
        self:flicker()
        local step = math.floor(fi)
        if step ~= self.last_step then
            self.last_step = step
            audio.play("audio/sfx/step_wood_" .. math.random(1, 4) .. ".wav",
                { volume = 0.22, pitch = 1.25, bus = "Sfx", position = at })
        end
    end
    if t >= 10 and not self.asked then
        self.asked = true
        local at = self:girl_at(fi) + vector.create(0, 1.3, 0)
        Voice.say("young_mary_q", { position = at, volume = 0.75 })
        S.answer_window = true
        self.window_end = t + Scene.WINDOW
    end
    if self.asked and not self.answered then self:listen(t) end
    if self.say_palko_at and t >= self.say_palko_at and not self.palko_said then
        self.palko_said = true
        Voice.say("young_mary_palko", { position = self.gasp_pos, volume = 0.6 })
    end
    if self.answered and not self.dark and t >= self.dark_at then self:go_dark() end
    if self.dark and t >= self.light_at then self:finish(true) end
end

function Scene:listen(t)
    local moved = if S.paul then vector.magnitude(S.paul.world_position - self.from) else 0
    if self.spoke or moved >= Scene.FLEE or t >= self.window_end then
        self.answered = true
        S.answer_window = false
        S.answer = Scene.resolve(self.spoke, moved)
        table.insert(S.events_log, { id = "answer_" .. S.answer, t = S.clock })
        local at = if self.girl and self.girl.valid then self.girl.world_position + vector.create(0, 1.3, 0) else nil
        if S.answer == "SPOKE_NAME" then
            self.say_palko_at = t + 2.4
            self.dark_at = t + 5.2
        else
            self.dark_at = t + 0.8
        end
        self.gasp_pos = at
    end
end

function Scene:go_dark()
    self.dark = true
    audio.play("audio/sfx/girl_gasp.wav", { volume = 0.7, bus = "Voice", position = self.gasp_pos })
    audio.play("audio/sfx/candle_drop.wav", { volume = 0.5, bus = "Sfx", position = self.gasp_pos })
    if self.girl then self.girl:set_visible(false) end
    if self.candle then self.candle:set("Light", { intensity = 0 }) end
    self:ambient(0)
    events.emit("scare", { nerve = 18, id = "1943" })   -- paul.luau takes the Nerve off (once)
    self.light_at = self.t + 3.2
end

function Scene:on_event(name, p)
    if name == "paul_spoke" and S.answer_window then
        self.spoke = true
    elseif name == "mirror_fallback" and not S.fired["1943"] and S.mary.alive and self.bed_mirror then
        self.bed_mirror:set_visible(true)
        self.bed_mirror:add_tag("interactable")
        if S.has_hand_mirror then S.has_hand_mirror = false end   -- it is on the bed now, not in his pocket
    elseif name == "interact" and p and p.name == "Hand Mirror On Bed" and not self.t then
        self:begin("bed")
        Voice.show("In the little mirror: the cellar stairs, and a candle, and a girl on them.", 3.5)
    end
end

-- The fallback: the reflection in the hand mirror on the bed. Same question, same answers.
function Scene:bed(dt)
    local t = self.t
    if t >= 3.6 and not self.asked then
        self.asked = true
        local at = self.bed_mirror and self.bed_mirror.world_position or nil
        Voice.say("young_mary_q", { position = at, volume = 0.45 })
        S.answer_window = true
        self.window_end = t + Scene.WINDOW
    end
    if self.asked and not self.answered then self:listen(t) end
    if self.say_palko_at and t >= self.say_palko_at and not self.palko_said then
        self.palko_said = true
        Voice.say("young_mary_palko", { position = self.bed_mirror and self.bed_mirror.world_position or nil, volume = 0.4 })
    end
    if self.answered and t >= self.dark_at and not self.dark then
        self.dark = true
        audio.play("audio/sfx/girl_gasp.wav", { volume = 0.35, bus = "Voice", position = self.gasp_pos })
        if self.bed_mirror then self.bed_mirror:set_color(vector.create(0.02, 0.02, 0.02), 1) end
        self.light_at = t + 1.5
    end
    if self.dark and t >= self.light_at then self:finish(false) end
end

function Scene:finish(gave_fuse)
    self.t = nil
    S.scene_1943 = false
    S.answer_window = false
    S.torch_dead_until = 0
    if S.torch then S.torch.on = true end
    if self.saved_ambient then audio.set_volume("Ambient", self.saved_ambient) end
    self.saved_ambient = nil
    if gave_fuse and S.fuse_dead then
        S.has_fuse = true
        Voice.show("There is a fuse in his hand. 15 amps. It is warm.", 3.5)
    end
    events.emit("revealed", { answer = S.answer, mode = self.mode })
end

-- A crash in the middle of the scene must not leave it fired with no answer and no fuse (the
-- upstairs would stay dark all night): a restored night lets it happen again.
function Scene:save_state() return { mid = self.t ~= nil } end
function Scene:load_state(d)
    if d and d.mid and S.fired["1943"] then
        S.fired["1943"] = nil
        S.answer_window = false
        S.scene_1943 = false
        S.torch_dead_until = 0
    end
end

return Scene
