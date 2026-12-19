-- The cigarette on the back porch (design/GAME_DESIGN.md section 4.1): Nerve +25, once, over
-- three minutes of real time, and three minutes away from her. Paul keeps a pack of Marlboros
-- and Walter's old coffee can on the back-porch rail; he has been coming out here since October.
-- He has to stay on the porch to finish it: walk off and he flicks it into the ice, and the rest
-- of the relief is lost. The cold still takes its 0.04/s (nerve.luau, room "outside").
-- On the "Marlboro Pack" entity (tags interactable, cigarettes).
local S = require("scripts/state")
local Voice = require("scripts/voice")

local Cig = {}
Cig.NERVE = 25
Cig.SECONDS = 180
-- The back porch deck (tools/build_house.py), a little generous at the edges.
Cig.PORCH = { x0 = 2.3, x1 = 5.1, z0 = 10.0, z1 = 11.9, y0 = -0.3, y1 = 2.4 }

-- Pure: is this position on the back porch?
function Cig.on_porch(p)
    local b = Cig.PORCH
    return p ~= nil and p.x >= b.x0 and p.x <= b.x1 and p.z >= b.z0 and p.z <= b.z1 and p.y >= b.y0 and p.y <= b.y1
end

-- Pure: advance a smoke by dt. st = { t = seconds smoked }. Returns the Nerve gained this step
-- and "finished", "dropped" or nil.
function Cig.step(st, dt, on_porch)
    if not on_porch then return 0, "dropped" end
    local left = Cig.SECONDS - st.t
    local d = math.min(dt, left)
    st.t += d
    local gain = Cig.NERVE * d / Cig.SECONDS
    if st.t >= Cig.SECONDS then return gain, "finished" end
    return gain, nil
end

function Cig:start()
    S.keep(self)   -- crash recovery (state.luau)
    self.smoke = nil
    self.ember = scene.find("Cigarette Ember")
end

function Cig:set_ember(v)
    if self.ember and self.ember.valid then self.ember:set("Light", { intensity = v }) end
end

function Cig:on_event(name, p)
    if name ~= "interact" or not p or p.name ~= self.entity.name then return end
    if self.smoke then return end
    if S.cigarette_used then
        Voice.show("One. He told himself one, and he has had it.", 3)
        return
    end
    S.cigarette_used = true
    self.smoke = { t = 0 }
    audio.play("audio/sfx/torch_click.wav", { volume = 0.35, pitch = 1.7, bus = "Sfx", position = self.entity.world_position })
    Voice.show("He lights one of the Marlboros he keeps out here. Three minutes. She is upstairs.", 4)
end

function Cig:update(dt)
    local st = self.smoke
    if not st then return end
    local paul = S.paul
    local at = if paul and paul.valid then paul.position else nil
    local gain, done = Cig.step(st, dt, Cig.on_porch(at))
    if gain > 0 then S.add_nerve(gain) end
    if self.ember and self.ember.valid and at then
        self.ember.position = at + vector.create(0, 0.55, 0)
        -- a draw every 20 s or so brightens the coal; between draws it smoulders
        local draw = math.max(0, math.sin(st.t * 0.31)) ^ 6
        self:set_ember(0.04 + 0.12 * draw)
    end
    if done == "finished" then
        self.smoke = nil
        self:set_ember(0)
        Voice.show("He grinds it out in Walter's coffee can. His hands are his again.", 3.5)
    elseif done == "dropped" then
        self.smoke = nil
        self:set_ember(0)
        Voice.show("He flicks it into the ice and goes in.", 2.5)
    end
end

function Cig:save_state() return { smoke = self.smoke } end
function Cig:load_state(d)
    self.smoke = d.smoke
end

return Cig
