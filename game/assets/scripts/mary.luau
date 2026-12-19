-- Mary Orris, nee Kostelnik, 67. Global aphasia after a left-hemisphere stroke (March 1998),
-- aspiration pneumonia since October. Dying at home under hospice care. Her only phrase is "Who's that?".
-- design/GAME_DESIGN.md section 5 (care verbs), story/STORY_BIBLE.md section 4.
--
-- She is not a monster and never becomes one. Every change in her is something that really
-- happens in the last hours of life (healthdirect, Hospice Foundation of America, Palliative
-- Care Network of Wisconsin Fast Fact 109). The horror is that the player has to watch it and
-- keep caring for her while something else is in the house.
--
-- Breathing by stage:
--   I  restless: shallow, 18-22/min, frequent sighs, picks at the sheet
--   II normal-shallow: 14-18/min; mottling starts at the feet (2:12)
--   III irregular: Cheyne-Stokes-like cycles, apnoea 10-25 s (2:28)
--   IV rattle: secretions in the throat ("death rattle"), median onset about 16 h before death
--   V  agonal: long gaps, jaw breathing; she dies at 3:10 unless the ENOUGH ending happens first
local Posture = require("scripts/posture")
local S = require("scripts/state")
local Voice = require("scripts/voice")
local Dropper = require("scripts/dropper")
local MaryEyes = require("scripts/mary_eyes")
local LO = require("scripts/last_offices")
local Grip = require("scripts/grip")
local Look = require("scripts/the_look")
local MaryFace = require("scripts/mary_face")
local MOUTH = require("scripts/data/mary_mouth")
local Regard = require("scripts/regard")

local Mary = {}
Mary.morphine_dose_ml = 0.25   -- 5 mg in 0.25 ml of 20 mg/ml concentrate, under the tongue
Mary.morphine_min_gap = 60 * 60

local BREATH = {
    restless  = { clip = "audio/amb/mary_breath_normal.wav", rate = 1.20, vol = 0.55 },
    normal    = { clip = "audio/amb/mary_breath_normal.wav", rate = 1.00, vol = 0.50 },
    irregular = { clip = "audio/amb/mary_breath_normal.wav", rate = 0.85, vol = 0.50 },
    rattle    = { clip = "audio/amb/mary_breath_rattle.wav", rate = 1.00, vol = 0.65 },
    agonal    = { clip = "audio/amb/mary_breath_agonal.wav", rate = 1.00, vol = 0.60 },
}

function Mary:start()
    S.keep(self)   -- crash recovery (state.luau)
    self.breath_t = 0
    self.apnoea = 0
    self.cycle = 0
    self.last_vocal = 0
    S.mary.breathing = "restless"
    S.mary_entity = self.entity
    S.mary_face = scene.find("Mary Head")
    self.eyes = {}
    for _, side in { "L", "R" } do
        local white, iris = scene.find("Mary Eye " .. side), scene.find("Mary Iris " .. side)
        if white and iris then
            -- The iris rides the front of the white: centre + gaze * (white radius - a little).
            local r = white.scale.x * 0.5
            table.insert(self.eyes, { white = white, iris = iris, centre = white.world_position, reach = r * 0.80, dir = vector.create(0, 1, 0) })
        end
    end
    self.lids = scene.find("Mary Lids")
    if self.lids then self.lids:set_visible(false) end
    -- What rises and falls with each breath (tools/make_mary.py's parts, all at one origin).
    self.chest = {}
    for _, n in { "Mary Quilt", "Mary Gown", "Mary Sheet" } do
        local e = scene.find(n)
        if e then table.insert(self.chest, { e = e, y = e.position.y, z = e.position.z, cover = n ~= "Mary Gown" }) end
    end
    self.rise, self.rise_t = 0, 0
    self.look_t = 0
    self.closed = false
    self.lucid = Look.new()   -- the Look (the_look.luau)
    self.face_t = 0
    self.pull = 0             -- metres the covers are drawn towards her chin
    -- Her face (mary_face.luau): blend shapes on the skin.
    self.skin = scene.find("Mary Skin")
    self.face_w = nil
    self.blink_at, self.blink_next = nil, time.now() + MaryFace.next_blink(math.random(), S.mary.pain)
end

function Mary:face(dt)
    if not (self.skin and self.skin.valid) then return end
    local now = time.now()
    if not S.mary.alive and not self.dead_at then self.dead_at = now end
    -- Blinks, but not while her eyes are on it: she does not look away from it.
    if S.mary.alive and not self.closed and now >= self.blink_next and S.mary_looking_at ~= "sweetheart" then
        self.blink_at = now
        self.blink_next = now + MaryFace.next_blink(math.random(), S.mary.pain)
    end
    local spoke = Voice.mary_spoke
    local speak = if spoke then { id = spoke.id, t = now - spoke.t0 } else nil
    local w = MaryFace.weights({
        alive = S.mary.alive, breathing = S.mary.breathing, pain = S.mary.pain,
        breath_u = if self.rise_len and self.rise_len > 0 then self.rise_t / self.rise_len else nil,
        blink = if self.blink_at then now - self.blink_at else nil, closed = self.closed,
        speak = speak, tracks = MOUTH, fear = spoke and spoke.fear,
        lucid = Look.eyes_on_him(self.lucid.phase),
        dead_t = if self.dead_at then now - self.dead_at else 0, jaw_supported = S.mary.jaw_supported,
        dead_lids = if S.offices then (LO.view(S.offices, S.looking_at_mirror)) else nil,
    })
    -- Only what moved is written; face_w keeps what the skin really shows, so slow drifts still land.
    self.face_w = self.face_w or {}
    -- The model resolves a few frames after start; until then writes fail and are retried.
    for _, n in MaryFace.changed(self.face_w, w) do
        if self.skin:set_morph_weight(n, w[n]) then self.face_w[n] = w[n] end
    end
end

-- The Look (research/08 C12): once, late, her eyes clear for twenty seconds.
function Mary:lucid_step(dt)
    local l = self.lucid
    local in_room = S.room == "marys_room"
    if in_room and S.looking_at_face then self.face_t += dt else self.face_t = 0 end
    if l.phase == "NONE" then
        if not Look.can_begin({ stage = S.stage, fired = S.fired, alive = S.mary.alive, enough = S.mary.enough,
            paul_in_room = in_room, face_t = self.face_t, paralysis = S.paralysis == true, paused = S.paused }) then return end
        if not S.fire("the_look") then return end
        Look.begin(l, Look.verdict(S.gaze, S.tenderness, Regard.dominant(S.regard or Regard.new())))
        S.the_look = { verdict = l.verdict, t = S.clock, held = false, broken = false }
        events.emit("the_look", { phase = "OPEN", verdict = l.verdict })
    end
    for _, what in Look.step(l, dt, in_room) do
        if what == "act" then
            Voice.show(Look.CAPTION[l.verdict], 5)
            if l.verdict == "away" then
                audio.play("audio/sfx/cloth_take.wav", { volume = 0.25, bus = "Sfx", position = self.entity.world_position })
            end
            events.emit("the_look", { phase = "ACT", verdict = l.verdict })
        elseif what == "broken" then
            if S.the_look then S.the_look.broken = true end
            events.emit("the_look", { phase = "BROKEN", verdict = l.verdict })
        elseif what == "done" then
            events.emit("the_look", { phase = "DONE", verdict = l.verdict })
        end
    end
    -- She does not let the sheet go again.
    if l.verdict == "away" or (S.the_look and S.the_look.verdict == "away" and l.phase == "NONE") then
        local u = if l.phase == "NONE" then 1 else Look.sheet_u(l)
        self.pull = Look.SHEET_PULL * u
    end
end

-- Her eyes (mary_eyes.luau): where they point is where it is.
function Mary:look(dt)
    if #self.eyes == 0 then return end
    self.look_t += dt
    local what = MaryEyes.target({
        alive = S.mary.alive, breathing = S.mary.breathing, where = S.sweetheart_where,
        paul_in_room = S.room == "marys_room", paralysis = S.paralysis == true, t = self.look_t,
        watching_door = S.watch_door_until ~= nil and S.clock < S.watch_door_until,
    })
    -- Once he is back in her room she has seen him come in; the wait is over.
    if S.watch_door_until and S.room == "marys_room" then S.watch_door_until = nil end
    -- The Look: lucid, her eyes are open and on his face, whatever her breathing says.
    if Look.eyes_on_him(self.lucid.phase) and S.mary.alive then what = "paul" end
    -- Her hand closes (grip.luau): for those seconds she looks past him.
    if self.grip_until and time.now() < self.grip_until and S.mary.alive then what = "past" end
    -- Last offices: after death her eyes are half open, past his shoulder, until he closes them.
    if not S.mary.alive and S.offices then
        local _, look = LO.view(S.offices, S.looking_at_mirror)
        what = look
    end
    S.mary_looking_at = what
    local closed = what == "closed"
    if closed ~= self.closed then
        self.closed = closed
        for _, e in self.eyes do
            -- Lids down: the white and the iris go behind the closed-lid part.
            e.white:set_visible(not closed)
            e.iris:set_visible(not closed)
        end
        if self.lids then self.lids:set_visible(closed) end
    end
    if closed then return end
    local up = vector.create(0, 1, 0)
    for i, e in self.eyes do
        local point
        if what == "sweetheart" and S.sweetheart_pos then
            point = S.sweetheart_pos + vector.create(0, 1.72, 0)
        elseif what == "paul" and S.paul and S.paul.valid then
            local pe = S.paul:find_child("Paul's Eyes")
            point = if pe then pe.world_position else S.paul.position + vector.create(0, 1.68, 0)
        end
        if what == "past" and S.paul and S.paul.valid then
            local pe = S.paul:find_child("Paul's Eyes")
            point = Grip.past(e.centre, if pe then pe.world_position else S.paul.position + vector.create(0, 1.68, 0))
        end
        if what == "door" then
            self.door = self.door or scene.find("Mary's Door")
            if self.door and self.door.valid then point = self.door.world_position + vector.create(0, 1.6, 0) end
        end
        if not point then
            -- The ceiling, drifting a little (she is not looking at anything).
            point = e.centre + vector.create(0.3 * math.sin(self.look_t * 0.13), 2, 0.4 * math.sin(self.look_t * 0.09 + 1))
        end
        e.dir = MaryEyes.ease(e.dir, MaryEyes.aim(e.centre, up, point), dt)
        e.iris.position = e.centre + e.dir * e.reach
    end
end

-- What interact at the bed does (pure; tests/luau/test_mary_care.luau). A filled dropper goes
-- under her tongue. With a fresh pad from the linen closet (Stage II on), the dressing is changed
-- once she is on her side: turned, the sacrum is reachable. Otherwise turn her if she has been on
-- one side (or her back) for 2 h, else wet her mouth.
function Mary.care_choice(c)
    if (c.dropper_ml or 0) > 0 then return "morphine" end
    local m = c.mary
    if c.has_dressing and c.stage >= 2 and not m.dressing_changed and m.side ~= "back" then return "dressing" end
    if c.clock - m.last_turn_t > 2 * 3600 then return "turn" end
    return "swab"
end

-- How often she says it (research/08 C9, rule 1: morphine never silences her). Every Stage has a
-- baseline that does not depend on pain, so a dose can change how she says it but never how
-- often: quiet is never the reward for dosing. Pain above 0.7 only makes it more often. She
-- weakens across the night; in Stage V the only words left are the scripted ones (the Hag's
-- question, the ending). Returns seconds between utterances, or nil.
Mary.UTTERANCE_GAP = { 80, 110, 150, 220 }
Mary.PAIN_GAP = 90
function Mary.utterance_gap(stage, pain)
    local base = Mary.UTTERANCE_GAP[stage or 1]
    if not base then return nil end
    if (pain or 0) > 0.7 and stage <= 3 then return math.min(base, Mary.PAIN_GAP) end
    return base
end

-- Which intonation (STORY_BIBLE section 4: the player learns to read it). Pain: flat and
-- repeated. Something is behind him (the Director building or at its peak, he is in her room):
-- the whisper, eyes past his shoulder. He has cared for her (Tenderness 30+) and he is there:
-- recognition. Otherwise the flat perseveration of the stroke, softer. Returns id, volume.
function Mary.utterance(pain, near, director_state, tenderness, r)
    if (pain or 0) > 0.7 then
        if near and r < 0.4 and (director_state == "BUILD" or director_state == "PEAK") then return "mary_fear", 1 end
        return "mary_pain", 1
    end
    if near and (director_state == "BUILD" or director_state == "PEAK") then return "mary_fear", 0.9 end
    if near and (tenderness or 0) >= 30 then return "mary_recognition", 0.7 end
    return "mary_pain", 0.6
end

function Mary:breathing_for_stage()
    if not S.mary.alive then return "none" end
    if S.mary.enough then return "agonal" end   -- 2.0 mL: respiratory depression, whatever the hour
    if S.stage == 1 then return "restless" end
    if S.stage == 2 then return "normal" end
    if S.stage == 3 then return "irregular" end
    if S.stage == 4 then return "rattle" end
    return "agonal"
end

-- One breath every (60 / rate) seconds. Irregular and agonal breathing have pauses.
function Mary:breathe(dt)
    local mode = self:breathing_for_stage()
    S.mary.breathing = mode
    if mode == "none" then return end
    if self.apnoea > 0 then
        self.apnoea -= dt
        return
    end
    self.breath_t -= dt
    if self.breath_t > 0 then return end
    local b = BREATH[mode]
    local per_min = ({ restless = 20, normal = 16, irregular = 14, rattle = 12, agonal = 5 })[mode]
    -- Turned onto her side, secretions drain: the rattle is quieter (a real comfort measure).
    local vol = b.vol * (if mode == "rattle" and S.mary.side ~= "back" then 0.55 else 1)
    audio.play(b.clip, { volume = vol, pitch = b.rate * (0.97 + math.random() * 0.06), bus = "Sfx", position = self.entity.world_position })
    self.breath_t = 60 / per_min * (0.85 + math.random() * 0.3)
    -- The chest under the quilt: a rise over the inhale, a slower fall (shallower as she goes).
    self.rise_t, self.rise_len = 0, math.min(self.breath_t, 3.2)
    -- Metres over her lower ribs: shallow and quick when restless, deep heaving gasps when agonal.
    self.rise_depth = ({ restless = 0.008, normal = 0.009, irregular = 0.007, rattle = 0.006, agonal = 0.013 })[mode]
    self.cycle += 1
    if mode == "irregular" and self.cycle % 9 == 0 then
        self.apnoea = 10 + math.random() * 15
        events.emit("mary_apnoea", { seconds = self.apnoea })
    elseif mode == "agonal" and math.random() < 0.3 then
        self.apnoea = 15 + math.random() * 20
    end
end

-- Pain rises without morphine. Unrelieved pain makes her vocalise (moans, a word).
function Mary:pain(dt)
    local since = math.huge
    for _, d in S.mary.morphine_ml do since = math.min(since, S.clock - d.t) end
    local covered = since < 4 * 3600
    S.mary.pain = math.clamp(S.mary.pain + dt * (if covered then -1 / 600 else 1 / 900), 0, 1)
    -- Pressure: on her back since 11:50 PM. Turning every 2 hours is standard care.
    local on_back = S.clock - S.mary.last_turn_t
    if on_back > 2 * 3600 then S.mary.pain = math.clamp(S.mary.pain + dt / 3000, 0, 1) end
    S.mary.mouth_dry = math.clamp(S.mary.mouth_dry + dt / 1800, 0, 1)
    local gap = Mary.utterance_gap(S.stage, S.mary.pain)
    -- No words through the Look: she says nothing, not even her phrase.
    if Look.active(self.lucid.phase) then gap = nil end
    if S.mary.alive and gap and S.clock - self.last_vocal > gap then
        self.last_vocal = S.clock
        local near = S.room == "marys_room"
        local id, vol = Mary.utterance(S.mary.pain, near, S.director_state, S.tenderness, math.random())
        if S.mary_fear_next then
            -- A loud noise in the house (listen.luau, section 13): her next words are the whisper.
            S.mary_fear_next = false
            id, vol = "mary_fear", 1
        end
        Voice.say(id, { position = self.entity.world_position, volume = vol })
        if S.mary.pain > 0.7 then self.pain_ignored_since = self.pain_ignored_since or S.clock end
    end
    if S.mary.pain < 0.5 then self.pain_ignored_since = nil end
    if self.pain_ignored_since and S.clock - self.pain_ignored_since > 60 then
        self.pain_ignored_since = S.clock
        S.add("tenderness", -4)
    end
    -- The sacral dressing (Stage II): unchanged, it strikes through by 2:40 and soaks by 3:00.
    if not S.mary.dressing_changed then
        if S.mary.dressing == "clean" and S.clock >= S.at(2, 40) then S.mary.dressing = "strike_through"
        elseif S.mary.dressing == "strike_through" and S.clock >= S.at(3, 0) then
            S.mary.dressing = "soaked"
            S.add("neglect", 6)
        end
    end
    -- Neglect never decreases (GAME_DESIGN.md 4.2).
    if not S.mary.turn_overdue and S.clock - S.mary.last_turn_t > 2.5 * 3600 then
        S.mary.turn_overdue = true
        S.add("neglect", 15)
    end
    if S.mary.mouth_dry >= 1 then
        self.dry_t = (self.dry_t or 0) + dt
        if self.dry_t > 1800 and not S.mary.dry_flag then S.mary.dry_flag = true S.add("neglect", 5) end
    else
        self.dry_t = 0
    end
end

-- Care verbs. Each one has a real reason and a real cost (time away from the rest of the house).
function Mary:care(what)
    if not S.mary.alive then return end
    -- The work is done looking down at her (posture.luau): the house uses those seconds.
    local secs = Posture.SECONDS[what]
    if secs then S.posture = { until_t = time.now() + secs, at = self.entity.world_position } end
    if what == "morphine" then
        -- The chart says every hour as needed. He can give it sooner; the game lets him.
        -- ml is what he drew (dropper.luau), less any drop his hand spilled.
        local drawn = S.dropper_ml or 0
        local ml, spilled = Dropper.given(drawn, S.nerve, math.random())
        S.dropper_ml = 0
        events.emit("dose_given", { ml = ml, drawn = drawn, spilled = spilled })
        if spilled then Voice.show("A drop runs down her chin.", 2.5) end
        if ml <= 0 then return end
        table.insert(S.mary.morphine_ml, { t = S.clock, ml = ml })
        -- 0.25 mL (5 mg) relieves 0.4 of her pain; more relieves more, up to all of it.
        S.mary.pain = math.max(0, S.mary.pain - 0.4 * math.min(ml / self.morphine_dose_ml, 2.5))
        -- Overdose check: 0.75 ml or more within 60 minutes (GAME_DESIGN.md 5.1).
        local recent = 0
        for _, d in S.mary.morphine_ml do if S.clock - d.t < 3600 then recent += d.ml end end
        if recent >= 0.75 then S.add("neglect", 10) S.mary.overdosed = true end
        -- ENOUGH (STORY_BIBLE.md section 6). Nothing is offered or named; the dropper simply keeps
        -- working. At 2.0 ml in total her breathing slows over about four minutes and stops.
        local total = 0
        for _, d in S.mary.morphine_ml do total += d.ml end
        if total >= 2.0 and not S.mary.enough then
            S.mary.enough = true
            S.mary.enough_t = S.clock
            S.mary.breathing = "agonal"
        end
        if S.mary.pain > 0.5 then S.add("tenderness", 6) end
        events.emit("care_done", { what = what })   -- night.luau saves now: a dose cannot be reloaded away
        Voice.say("paul_morphine")
    elseif what == "turn" then
        S.mary.side = if S.mary.side == "left" then "right" else "left"
        S.mary.last_turn_t = S.clock
        S.turns = (S.turns or 0) + 1
        S.add("tenderness", 5)
        -- What the blanket shows when it is lifted (STORY_BIBLE.md section 5, Stage II).
        local seen = {}
        if S.fired["mottling_feet"] then table.insert(seen, "Her knees are mottled, a purple lace under the skin.") end
        if S.mary.dressing == "strike_through" then table.insert(seen, "The dressing has soaked through at the edge.")
        elseif S.mary.dressing == "soaked" then table.insert(seen, "The dressing is soaked. It smells.") end
        if #seen > 0 then Voice.show(table.concat(seen, " "), 4) end
        events.emit("care_done", { what = what })
        Voice.say("paul_turn")
    elseif what == "dressing" then
        -- Gauze, saline, a new foam pad (linen closet). Only once she is on her side (care_choice).
        S.has_dressing = false
        S.mary.dressing_changed = true
        S.mary.dressing = "clean"
        S.add("tenderness", 8)
        events.emit("care_done", { what = what })
        audio.play("audio/sfx/cloth_take.wav", { volume = 0.3, bus = "Sfx", position = self.entity.world_position })
        Voice.show("Under the old pad: an open crater, yellow at the bottom. Saline. Gauze. The new pad.", 4.5)
        -- She knows him (Stage II): the recognition whisper, into his neck.
        Voice.say("mary_recognition", { position = self.entity.world_position, volume = 0.45 })
    elseif what == "swab" then
        S.mary.mouth_dry = 0
        S.add("tenderness", 3)
    end
end

function Mary:on_event(name, p)
    if name == "lost_minutes" and p and S.mary.alive then
        -- Section 22: what happened while he was gone happened without him. Pain kept rising
        -- (unless morphine still covered her) and her mouth dried; nobody held her hand.
        local since = math.huge
        for _, d in S.mary.morphine_ml do since = math.min(since, S.clock - d.t) end
        if since >= 4 * 3600 then S.mary.pain = math.clamp(S.mary.pain + p.seconds / 900, 0, 1) end
        S.mary.mouth_dry = math.clamp(S.mary.mouth_dry + p.seconds / 1800, 0, 1)
        if S.stage >= 3 then S.add("neglect", p.seconds / 60) end
        return
    end
    if name == "interact" and p then
        if p.name == "Mary" then
            self:care(Mary.care_choice({ dropper_ml = S.dropper_ml, has_dressing = S.has_dressing,
                stage = S.stage, mary = S.mary, clock = S.clock }))
        end
    elseif name == "hand" and p and p.held and S.mary.alive and Look.can_take_hand(self.lucid) and S.the_look and not S.the_look.held then
        -- Her hand was out for his, and he took it.
        S.the_look.held = true
        S.add("tenderness", 6)
        Voice.show("Her fingers close on yours. She is still looking at you.", 4)
    elseif name == "hand" and p and p.held and S.mary.alive and S.stage <= 2 and math.random() < 0.35 then
        Voice.say("mary_recognition", { position = self.entity.world_position })
    elseif name == "hum" and p and p.on and S.mary.alive then
        -- Humming the lullaby to her settles her a little. She does not say his name: "Palko" is
        -- spoken once in the game, at 3:10, in the PALKO ending (epilogue.luau). Before the overhaul
        -- humming in Stage IV made her say it early, which spent the ending's one word.
        S.mary.pain = math.max(0, S.mary.pain - 0.05)
        if S.stage <= 3 and math.random() < 0.5 then
            Voice.say("mary_recognition", { position = self.entity.world_position, volume = 0.6 })
        end
    elseif name == "mary_died" then
        S.mary.alive = false
        S.mary.breathing = "none"
    end
end

-- One breath's lift as a share of its depth: up over the first 40 % (the inhale), a slower fall.
function Mary.breath_lift(u)
    if u < 0 or u >= 1 then return 0 end
    if u < 0.4 then return math.sin(u / 0.4 * math.pi / 2) end
    return 0.5 + 0.5 * math.cos((u - 0.4) / 0.6 * math.pi)
end

-- The "Breath" blend shape (tools/make_mary.py breath_field, D-97): her ribs and belly rise
-- under the gown, sheet and quilt together; the bedspread's hem and sides stay where they lie.
Mary.BREATH_DEPTH = 0.012   -- the target's lift at weight 1 (make_mary.py BREATH_DEPTH)
Mary.BREATH_PARTS = { "Mary Skin", "Mary Gown", "Mary Quilt", "Mary Sheet" }

function Mary:chest_motion(dt)
    if #self.chest == 0 then return end
    local h = 0
    if S.mary.alive and self.rise_len then
        self.rise_t += dt
        h = (self.rise_depth or 0.008) * Mary.breath_lift(self.rise_t / self.rise_len)
    end
    local pull = self.pull or 0
    if math.abs(h - self.rise) < 1e-5 and math.abs(pull - (self.pulled or 0)) < 1e-5 then return end
    self.rise, self.pulled = h, pull
    if not self.breath_parts then
        self.breath_parts = {}
        for _, n in Mary.BREATH_PARTS do
            local e = scene.find(n)
            if e and e.valid then table.insert(self.breath_parts, e) end
        end
    end
    local w = h / Mary.BREATH_DEPTH
    local morphed = #self.breath_parts > 0
    for _, e in self.breath_parts do
        if not e:set_morph_weight("Breath", w) then morphed = false end
    end
    for _, c in self.chest do
        -- Her head lies towards -Z: the covers drawn up travel that way, and lift a little over her chest.
        local dz = if c.cover then -pull else 0
        local dy = if c.cover then pull * 0.2 else 0
        local lift = if morphed then 0 else h     -- an old mary.glb without the target: the whole part
        c.e.position = vector.create(c.e.position.x, c.y + lift + dy, c.z + dz)
    end
end

function Mary:update(dt)
    if S.paused then return end  -- pausing truly stops the clock (hud.luau)
    self:lucid_step(dt)
    self:look(dt)
    self:chest_motion(dt)
    self:face(dt)
    if not S.mary.alive then return end
    if S.mary.enough and S.clock - S.mary.enough_t >= 240 then
        -- Respiratory depression. The room goes quiet. The concentrator keeps sighing.
        S.mary.alive = false
        S.mary.breathing = "none"
        events.emit("mary_died", { how = "enough", clock = S.clock })
        return
    end
    self:breathe(dt)
    self:pain(dt)
    self:grip_step(dt)
end

-- Her hand closes, once, in Stage IV (grip.luau, JUMPSCARE_CATALOGUE X03).
function Mary:grip_step(dt)
    self.held_for = if S.holding_hand then (self.held_for or 0) + dt else 0
    if self.grip_until then
        if time.now() >= self.grip_until then
            self.grip_until = nil
        elseif not S.holding_hand and not self.grip_let_go then
            self.grip_let_go = true
            Voice.show(Grip.LET_GO, 3)
        end
        return
    end
    if Grip.should({ stage = S.stage, held_for = self.held_for, done = S.grip_done, alive = S.mary.alive,
                     lucid = self.lucid.phase ~= "NONE" and self.lucid.phase ~= "DONE",
                     paralysis = S.paralysis == true }) then
        S.grip_done = true
        self.grip_until = time.now() + Grip.SECONDS
        Voice.show(Grip.CAPTION, 4)
        audio.play("audio/sfx/cloth_take.wav", { volume = 0.35, pitch = 0.6, bus = "Sfx", position = self.entity.world_position })
        table.insert(S.events_log, { id = "grip", t = S.clock, stage = S.stage })
        events.emit("unexplained", { kind = "grip", name = "Mary" })
    end
end

function Mary:save_state() return { breath_t = self.breath_t, apnoea = self.apnoea } end
function Mary:load_state(d) self.breath_t = d.breath_t or 0; self.apnoea = d.apnoea or 0 end

return Mary
