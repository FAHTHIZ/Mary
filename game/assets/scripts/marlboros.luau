-- Paul's Marlboros and the cigarette on the back porch (GAME_DESIGN 4.1; rules in
-- scripts/cigarette.luau). On "Marlboro Pack", the soft pack and Bic on the kitchen counter by
-- the back door.
--
-- Interact on the pack pockets it. Interact on the back stoop rail, out in the cold, lights one:
-- the Bic, an ember at his mouth that brightens on each draw, his breath out. Three minutes of
-- unpaused time on the stoop pay +25 Nerve (through the "relief" event, like the cold water at
-- the sink). Stepping back inside stubs it out and pays the share smoked. One a night: she
-- can't have smoke anywhere near the oxygen, and he knows what three minutes cost.
local S = require("scripts/state")
local C = require("scripts/cigarette")
local Voice = require("scripts/voice")

local Pack = {}
Pack.RAIL = "Back Stoop Rail"
Pack.EMBER = "Cigarette Ember"
Pack.EMBER_INTENSITY = 0.05     -- engine units: a few lux on his hand and face at 25 cm

function Pack:start()
    S.keep(self)
    self.cig = C.new()
    self.parts = {}
    for _, c in self.entity:children() do table.insert(self.parts, c) end
    self.ember = scene.find(Pack.EMBER)
    self.said_rail = false
    self:glow(0)
    S.cigarette = self.cig
end

function Pack:show(on)
    self.entity:set_visible(on)
    for _, c in self.parts do if c.valid then c:set_visible(on) end end
end

function Pack:glow(k)
    if not (self.ember and self.ember.valid) then return end
    self.ember:set("Light", { intensity = Pack.EMBER_INTENSITY * k })
    if k <= 0 then return end
    -- At his mouth: 22 cm in front of and 9 cm under his eyes, a little to the right (his hand).
    local paul = S.paul
    local eyes = paul and paul.valid and paul:find_child("Paul's Eyes")
    if not (eyes and eyes.valid) then return end
    local f = eyes.world_forward
    local right = vector.normalize(vector.cross(f, vector.create(0, 1, 0)))
    self.ember.position = eyes.world_position + f * 0.22 + right * 0.06 + vector.create(0, -0.09, 0)
end

function Pack:play(clip, vol)
    local at = if S.paul and S.paul.valid then S.paul.position + vector.create(0, 1.5, 0) else self.entity.world_position
    audio.play("audio/sfx/" .. clip, { volume = vol, bus = "Sfx", position = at, priority = 120 })
end

function Pack:take()
    if not C.take(self.cig) then return end
    self:show(false)
    self.entity:remove_tag("interactable")
    S.has_cigarettes = true
    audio.play("audio/sfx/cloth_take.wav", { volume = 0.2, pitch = 1.7, bus = "Sfx", position = self.entity.world_position })
    Voice.show("Marlboros. Fourteen months off the bottle, not off these. Outside, never near her oxygen.", 4.0)
end

function Pack:light()
    if not C.light(self.cig, S.room) then
        if self.cig.state == "pack" and not self.said_rail then
            self.said_rail = true
            Voice.show("Iced over. The pack's still on the counter.", 2.5)
        end
        return
    end
    S.fire("cigarette")
    S.smoking = true
    self:play("lighter.wav", 0.55)
    Voice.show("Three minutes. She's asleep. Three minutes.", 3.0)
end

function Pack:finish(ev)
    S.smoking = false
    S.has_cigarettes = false
    self:glow(0)
    if (ev.bonus or 0) > 0 then events.emit("relief", { nerve = ev.bonus, id = "cigarette" }) end
    if ev.finished then
        S.fire("cigarette_finished")
        self:play("cig_exhale.wav", 0.35)
        Voice.show("He grinds it out on the rail and drops it in the Folgers can.", 3.0)
    else
        S.fire("cigarette_stubbed")
        Voice.show("He pinches it out at the door. Half of it, wasted.", 3.0)
    end
end

function Pack:update(dt)
    if self.cig.state ~= "lit" then return end
    local ev = C.step(self.cig, if S.paused then 0 else dt, S.room)
    if ev.drag then
        self:play("cig_draw.wav", 0.3)
        self.exhale_at = self.cig.t + 2.2
    end
    if self.exhale_at and self.cig.t >= self.exhale_at then
        self.exhale_at = nil
        self:play("cig_exhale.wav", 0.25)
    end
    if ev.finished or ev.stubbed then return self:finish(ev) end
    self:glow(C.ember(self.cig))
end

function Pack:on_event(name, p)
    if name ~= "interact" or not p then return end
    if p.name == self.entity.name then self:take()
    elseif p.name == Pack.RAIL then self:light() end
end

-- Crash recovery: a cigarette in progress resumes as the pack in his pocket (it went out).
function Pack:save_state()
    local st = if self.cig.state == "lit" then "pocket" else self.cig.state
    return { state = st, paid = self.cig.paid }
end

function Pack:load_state(d)
    if not d then return end
    self.cig.state = d.state or "pack"
    self.cig.paid = d.paid or 0
    if self.cig.state ~= "pack" then
        self:show(false)
        self.entity:remove_tag("interactable")
        S.has_cigarettes = self.cig.state == "pocket"
    end
end

return Pack
