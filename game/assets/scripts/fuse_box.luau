-- The fuse box in the cellar (story/STORY_BIBLE.md section 5, Stage IV) and Walter's coffee can
-- of spares on the canning shelves. At 2:47:20 the upstairs 15 A fuse goes (lamp.luau puts the
-- upstairs out; the concentrator stops; silence.luau's rules begin). Paul can bring the power
-- back, but only by going down into the cellar in the dark with a fuse in his hand. If the 1943
-- scene played on the stairs (cellar_1943.luau) the fuse is already in his hand when the light
-- comes back: nobody gave it to him.
local S = require("scripts/state")
local Voice = require("scripts/voice")

local Fuse = {}
Fuse.SWAP = 2.6       -- seconds: unscrew the dead one by feel, screw the new one in

Fuse.LABELS = "Six screw-in fuses. Masking tape in Walter's capitals: UPSTAIRS. KITCHEN. FURNACE. CELLAR."

function Fuse:start()
    S.keep(self)   -- crash recovery (state.luau)
    self.swap_t = nil
    self.can = scene.find("Folgers Can")
end

function Fuse:on_event(name, p)
    if name == "fuse_blown" then
        S.fuse_dead = true
        return
    end
    if name ~= "interact" or not p then return end
    if p.name == "Folgers Can" then
        if S.has_fuse then
            Voice.show("The rest of the fuses in the can are blown. He kept them anyway.", 3)
        elseif not S.fuse_dead then
            Voice.show("A Folgers can of fuses, most of them blown. Walter never threw anything out.", 3.5)
        else
            S.has_fuse = true
            Voice.show("One 15 amp fuse with a clear window. Good.", 3)
            audio.play("audio/sfx/fuse_can.wav", { volume = 0.5, bus = "Sfx", position = p and self.can and self.can.world_position or nil })
        end
        return
    end
    if p.name ~= self.entity.name or self.swap_t then return end
    if not S.fuse_dead then
        Voice.show(Fuse.LABELS, 4)
    elseif not S.has_fuse then
        Voice.show("UPSTAIRS: the little window is black. It needs a 15.", 3)
        audio.play("audio/sfx/fuse_unscrew.wav", { volume = 0.4, bus = "Sfx", position = self.entity.world_position })
    else
        self.swap_t = 0
        audio.play("audio/sfx/fuse_unscrew.wav", { volume = 0.5, bus = "Sfx", position = self.entity.world_position })
    end
end

function Fuse:update(dt)
    if S.paused then return end  -- pausing truly stops the clock (hud.luau)
    if not self.swap_t then return end
    self.swap_t += dt
    if self.swap_t >= Fuse.SWAP then
        self.swap_t = nil
        S.has_fuse = false
        S.fuse_dead = false
        S.fire("fuse_replaced")
        audio.play("audio/sfx/fuse_thunk.wav", { volume = 0.7, bus = "Sfx", position = self.entity.world_position })
        events.emit("fuse_replaced", { circuit = "upstairs", clock = S.clock })
        events.emit("sound", { kind = "fuse", position = self.entity.world_position, volume = 0.6, source = "paul" })
    end
end

function Fuse:save_state() return { has = S.has_fuse, dead = S.fuse_dead } end
function Fuse:load_state(d) if d then S.has_fuse = d.has; S.fuse_dead = d.dead end end

return Fuse
