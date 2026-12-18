-- The tub (story/STORY_BIBLE.md section 5, Stage II). From 2:14, the next time Paul comes into
-- the bathroom, the cold tap is running into the claw-foot tub. Nobody ran it. Under the water
-- something knocks on the porcelain from below, in a child's rhythm: shave-and-a-haircut without
-- the last two beats, waiting to be answered. The tap is real and closes. If he reaches in for
-- the plug instead, a small hand closes on his wrist for 0.4 s and lets go, and the water is
-- pink. On the bath mat, where nothing was: a 1966 hospital bracelet, ORRIS, PAVOL, 6Y.
-- (Tess, message 3: "You don't remember the tub." Walter, notebook: "He has its ears.")
local Controls = require("scripts/controls")
local S = require("scripts/state")
local Settings = require("scripts/settings")
local Voice = require("scripts/voice")

local Tub = {}
Tub.KNOCK_EVERY = 9

function Tub:start()
    S.keep(self)   -- crash recovery (state.luau)
    self.phase = self.phase or "dry"       -- dry | running | gripped | closed | closed_after_grip
    self.knock_t = 4
    self.water = scene.find("Tub Water")
    self.bracelet = scene.find("Hospital Bracelet")
    self:apply()
end

-- Show the tub as its phase says (at start and again after a restored night).
function Tub:apply()
    local gripped = self.phase == "gripped" or self.phase == "closed_after_grip"
    if self.water then
        self.water:set_visible(self.phase ~= "dry")
        if self.phase == "running" then self.water:play_audio() else self.water:stop_audio() end
        if gripped then self.water:set_color(vector.create(0.62, 0.36, 0.38), 0.85) end
    end
    if self.bracelet then
        self.bracelet:set_visible(gripped)
        if gripped then self.bracelet:add_tag("interactable") else self.bracelet:remove_tag("interactable") end
    end
end

function Tub:run()
    self.phase = "running"
    if self.water then
        self.water:set_visible(true)
        self.water:play_audio()
    end
    events.emit("sound", { kind = "water", position = self.entity.world_position, volume = 0.6, source = "house" })
end

function Tub:on_event(name, p)
    if name == "room" and p and p.room == "bathroom" and self.phase == "dry"
        and S.stage >= 2 and S.clock >= S.at(2, 14) and S.fire("tub_running") then
        self:run()
        return
    end
    if name ~= "interact" or not p then return end
    if p.name == "Hospital Bracelet" and self.bracelet and self.bracelet:visible() then
        Voice.show("A child's hospital bracelet. Saint Margaret Mercy, 1966. ORRIS, PAVOL, 6Y.", 4.5)
        S.fire("bracelet_read")
        return
    end
    if p.name ~= self.entity.name then return end
    if self.phase == "dry" then
        Voice.show("Walter's tub. Rust under the cold tap.", 2.5)
    elseif self.phase == "running" then
        -- Close the tap, or reach in? Holding Hold while interacting reaches for the plug.
        if Controls.action("hold") then self:grip() else self:close() end
    elseif self.phase == "gripped" then
        self:close()
    end
end

function Tub:grip()
    self.phase = "gripped"
    audio.play("audio/sfx/water_reach.wav", { volume = 0.6, bus = "Sfx", position = self.entity.world_position })
    Voice.show("Something small closes on his wrist. Then it lets go.", 3)
    events.emit("scare", { nerve = 22, id = "tub_grip" })   -- paul.luau takes the Nerve off (once)
    self.pink_at = time.now() + 1.6
end

function Tub:close()
    if self.water then self.water:stop_audio() end
    audio.play("audio/sfx/tap_close.wav", { volume = 0.5, bus = "Sfx", position = self.entity.world_position })
    self.phase = if self.phase == "gripped" then "closed_after_grip" else "closed"
    if self.phase == "closed" then Voice.show("The tap squeals shut. The knocking stops with it.", 3) end
end

function Tub:update(dt)
    if self.pink_at and time.now() >= self.pink_at then
        self.pink_at = nil
        if self.water then self.water:set_color(vector.create(0.62, 0.36, 0.38), 0.85) end
        if self.bracelet then
            self.bracelet:set_visible(true)
            self.bracelet:add_tag("interactable")
        end
    end
    if self.phase ~= "running" or S.paused then return end
    self.knock_t -= dt
    if self.knock_t <= 0 then
        self.knock_t = Tub.KNOCK_EVERY + math.random() * 4
        audio.play("audio/sfx/tub_knock.wav", { volume = Settings.sting(0.5, S.vigil), bus = "Sfx", position = self.entity.world_position - vector.create(0, 0.25, 0) })
        events.emit("sound", { kind = "knock", position = self.entity.world_position, volume = 0.5, source = "house" })
    end
end

function Tub:save_state() return { phase = self.phase } end
function Tub:load_state(d)
    self.phase = (d and d.phase) or "dry"
    self:apply()
end

return Tub
