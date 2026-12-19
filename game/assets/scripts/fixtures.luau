-- The house's ordinary things (design/GAME_DESIGN.md sections 4.1 and 5): the two sinks, the
-- Kelvinator, Walter's medicine cabinet, the recliner by her bed, the Zenith. Each was tagged
-- interactable (the dot comes up on it) but nothing answered. One behaviour on a "House
-- Fixtures" entity answers them all, by tag. Mirrors stay the towels' business when he holds one.
--
-- Cold water on his face at either sink: Nerve +15, once every 10 minutes of the clock (4.1).
local S = require("scripts/state")
local Voice = require("scripts/voice")

local Fixtures = {}
Fixtures.SINK_NERVE = 15
Fixtures.SINK_EVERY = 600     -- seconds of the clock

-- Pure: what an interact on something with these tags does. Returns kind or nil.
function Fixtures.kind(tags, carrying)
    local has = {}
    for _, t in tags or {} do has[t] = true end
    if carrying and has.coverable then return nil end   -- towel.luau: hanging it
    if has.sink then return "sink" end
    if has.fridge then return "fridge" end
    if has.medicine_cabinet then return "cabinet" end
    if has.pillow_spot then return "recliner" end
    if has.bedside_chair then return "chair" end
    if has.tv then return "tv" end
    if has.hall_mirror then return "hall_mirror" end
    if has.keepsake then return "keepsake" end
    return nil
end

-- Pure: may the sink steady him now? last: clock of the last time (nil: never).
function Fixtures.sink_ready(last, clock)
    return last == nil or clock - last >= Fixtures.SINK_EVERY
end

function Fixtures:start()
    S.keep(self)   -- crash recovery (state.luau)
    self.sink_t = nil
    self.n = {}
end

-- The i-th line for a fixture (wraps on the last).
local LINES = {
    fridge = {
        "Milk, butter, casseroles from the parish in foil. He is not hungry.",
        "The Kelvinator hums. It has hummed in this kitchen since 1979.",
    },
    cabinet = {
        "Walter's razor, rusted to its stand. Lorraine's gloves in their box.",
        "Iodine, cotton balls, a bottle of Walter's aftershave nobody has opened since 1984.",
    },
    recliner = {
        "He sits on the arm of the recliner, the way he did as a boy, and listens to her breathe.",
        "The cushion still holds the shape of whoever sat here last.",
    },
    chair = {
        "A dining chair. He carried it up on the first night. It has not gone back down.",
        "He sits a minute. From here he can see her face and the door.",
    },
    tv = {
        "The Zenith. Off, the screen is dark glass with the room in it.",
    },
    hall_mirror = {
        "His own face, grey with no sleep. The hall behind him.",
        "He does not look at the hall behind him in it. He looks at himself.",
    },
}

-- The family's things (PRODUCTION_BIBLE section 3.3, tools/build_house.py devotion_and_care):
-- what Paul knows about each, by entity name.
Fixtures.KEEPSAKES = {
    ["Crucifix"] = "The palm from Palm Sunday is still tucked behind it, gone the colour of straw. She folded it into a cross herself.",
    ["Infant of Prague"] = "The Infant of Prague in his green robe. She changed his robes with the Church year. Nobody has changed them since she took to the bed.",
    ["Chux Pads"] = "Chux pads, the big ones. Lorraine left the sleeve. Six gone since Sunday.",
    ["Get-well Card 2"] = "From the Altar and Rosary Society. 'Mary, we are praying for you at every Mass.' Eleven names, the same handwriting for four of them.",
    ["Commode"] = "The commode from the rental place. She used it until Thursday. Now it holds the clean sheets.",
    ["Sacred Heart"] = "The Sacred Heart, where Dad could see it from his recliner. The glass is dusty at the bottom edge where she couldn't reach.",
    ["Parish Calendar"] = "St. John the Baptist, Calder. November, in her hand: 'Lorraine 10' on the Mondays, and on Thanksgiving, the 26th, 'Tess?'",
    ["Pill Organiser"] = "Her weekly box, S M T W T F S in raised letters. Monday through Saturday open and empty. Sunday still shut on her pills. That was the day she stopped swallowing.",
    ["Walter's Lunch Pail"] = "Dad's lunch pail. CALDER WORKS on the lid in label tape. It has been by the back door since 1984. Nobody moves it.",
}

function Fixtures:say(kind)
    local pool = LINES[kind]
    if not pool then return end
    local i = math.min((self.n[kind] or 0) + 1, #pool)
    self.n[kind] = i
    Voice.show(pool[i], 4)
end

function Fixtures:on_event(name, p)
    if name ~= "interact" or not p then return end
    local kind = Fixtures.kind(p.tags, S.carrying)
    if not kind then return end
    if kind == "chair" and S.offices and not S.offices.done then return end   -- epilogue.luau: he sits
    local e = scene.find(p.name)
    local at = if e and e.valid then e.world_position else nil
    if kind == "sink" and p.name == "Sink" and S.tap_running then
        -- The anomaly (house_memory.luau): he did not leave it on.
        S.tap_running = false
        local water = scene.find("Bathroom Tap Water")
        if water then water:stop_audio() end
        audio.play("audio/sfx/tap_close.wav", { volume = 0.5, bus = "Sfx", position = at })
        Voice.show("The cold tap is running hard. He did not leave it on.", 3)
    elseif kind == "tv" and S.tv_turn then
        -- The anomaly (house_memory.luau turns it back on this event).
        S.tv_turn = nil
        events.emit("tv_restore", {})
        audio.play("audio/sfx/cloth_take.wav", { volume = 0.2, pitch = 0.6, bus = "Sfx", position = at })
        Voice.show("The Zenith has been turned on its stand. He sets it square to Walter's recliner again.", 3.5)
    elseif kind == "sink" then
        audio.play("audio/sfx/tap_close.wav", { volume = 0.4, pitch = 1.15, bus = "Sfx", position = at })
        events.emit("sound", { kind = "water", position = at, volume = 0.3, source = "paul" })
        if Fixtures.sink_ready(self.sink_t, S.clock) then
            self.sink_t = S.clock
            events.emit("relief", { nerve = Fixtures.SINK_NERVE, id = "cold_water" })   -- paul.luau applies it
            Voice.show("Cold water on his face. It aches. His hands are steadier.", 3)
        else
            Voice.show("He runs the cold tap over his wrists.", 2.5)
        end
    elseif kind == "keepsake" then
        local line = Fixtures.KEEPSAKES[p.name]
        if line then Voice.show(line, 5) end
    else
        self:say(kind)
    end
end

function Fixtures:save_state() return { sink_t = self.sink_t, n = self.n } end
function Fixtures:load_state(d)
    self.sink_t = d.sink_t
    self.n = d.n or {}
end

return Fixtures
