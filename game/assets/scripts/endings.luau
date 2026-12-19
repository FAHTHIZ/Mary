-- Endings (story/STORY_BIBLE.md section 6, design/GAME_DESIGN.md section 14). Pure.
-- resolve() is the verdict; script() is how each ending is directed (scripts/epilogue.luau plays it).
--
-- Order matters and is part of the design:
--   1. ENOUGH       2.0 mL or more in total. Whatever else he did, this is what happened.
--   2. SWEETHEART   at 3:10 he is looking into glass and Gaze is high.
--   3. ALONE        six lost minutes and not holding her hand, or not in her room at all.
--   4. VIGIL        PALKO, plus the spoken name on the cellar stairs and 20 s of humming (mic).
--   5. PALKO        her hand in his, his eyes on her face, Tenderness 55+, Gaze under 60.
--   6. STRANGER     in her room but not with her: no hand, or he never earned her recognition.
--                   She dies asking who he is. (Added in the December 2026 overhaul: before it,
--                   any player standing in the room got the true ending by default.)
--   7. SWEETHEART   in the room, not with her, and Gaze 40+: he has been looking at it all night.
local Endings = {}

Endings.ALL = { "ENOUGH", "SWEETHEART", "ALONE", "VIGIL", "PALKO", "STRANGER" }

-- ctx: { enough, looking_at_mirror, gaze, lost_alone, holding_hand, looking_at_face, tenderness,
--        mic, answer, hummed, room }
function Endings.resolve(c)
    if c.enough then return "ENOUGH" end
    if c.looking_at_mirror and (c.gaze or 0) >= 40 then return "SWEETHEART" end
    if c.lost_alone then return "ALONE" end
    if c.room ~= "marys_room" then return "ALONE" end
    local with_her = c.holding_hand and c.looking_at_face
    if with_her and (c.tenderness or 0) >= 55 and (c.gaze or 0) < 60 then
        if c.mic and c.answer == "SPOKE_NAME" and (c.hummed or 0) >= 20 then return "VIGIL" end
        return "PALKO"
    end
    if (c.gaze or 0) >= 40 and not c.holding_hand then return "SWEETHEART" end
    return "STRANGER"
end

-- Each script is a list of steps played in order. Step kinds (epilogue.luau):
--   lock       { look = bool }           take the body away (look = eyes still move)
--   wait       { t }                     seconds
--   line       { id, at = "mary"|"paul"|"monitor"|nil, volume }   a dialogue line (voice.luau)
--   sound      { clip, volume, at }      a one-shot
--   fade       { to = 0..1, t }          the black (0 clear, 1 black)
--   card       { text, sub, t }          centred title card, held t seconds (fades in and out)
--   note       { text, t }               a note in someone's hand, shown as read text
--   mary_dies  {}                        her last breath; breathing stops
--   offices    {}                        last offices (last_offices.luau): the body back at her
--                                        bedside until he sits down or 3:25. Every ending but ALONE.
--   free       { t, until_room, after }  give the body back for t seconds, or until he enters
--                                        until_room, plus `after` seconds (ALONE: walk back to her)
--   credits    {}
local function lorraine(text) return { kind = "note", text = "Lorraine: " .. text, t = 7 } end

local SCRIPTS = {
    PALKO = {
        { kind = "lock", look = true },
        { kind = "wait", t = 2.5 },
        { kind = "line", id = "mary_palko", at = "mary", volume = 0.7 },
        { kind = "wait", t = 4.0 },
        { kind = "mary_dies" },
        { kind = "wait", t = 9.0 },     -- the length of a held breath that does not come back
        { kind = "offices" },
        { kind = "lock", look = true },
        { kind = "fade", to = 1, t = 6 },
        { kind = "card", text = "9:04 AM", sub = "Lorraine's car in the ice. The door, unlocked.", t = 5 },
        lorraine("She waited for you. They do that."),
        { kind = "sound", clip = "audio/music/lullaby_reel.wav", volume = 0.7 },
        { kind = "wait", t = 3 },
        { kind = "credits" },
    },
    VIGIL = {
        { kind = "lock", look = true },
        { kind = "wait", t = 2.5 },
        { kind = "line", id = "mary_palko", at = "mary", volume = 0.7 },
        { kind = "wait", t = 4.0 },
        { kind = "mary_dies" },
        { kind = "wait", t = 9.0 },
        { kind = "offices" },
        { kind = "lock", look = true },
        { kind = "fade", to = 1, t = 6 },
        { kind = "card", text = "October 31, 1943", sub = "The cellar stairs. A candle. Her mother's mirror.", t = 5 },
        { kind = "line", id = "young_mary_palko", volume = 0.8 },
        { kind = "wait", t = 4 },
        lorraine("She waited for you. They do that."),
        { kind = "sound", clip = "audio/music/lullaby_reel.wav", volume = 0.7 },
        { kind = "wait", t = 3 },
        { kind = "credits" },
    },
    STRANGER = {
        { kind = "lock", look = true },
        { kind = "wait", t = 2.0 },
        { kind = "line", id = "mary_question", at = "mary", volume = 0.8 },
        { kind = "wait", t = 5.0 },
        { kind = "mary_dies" },
        { kind = "wait", t = 8.0 },
        { kind = "offices" },
        { kind = "lock", look = true },
        { kind = "fade", to = 1, t = 6 },
        { kind = "card", text = "9:04 AM", sub = "", t = 4 },
        lorraine("Hearing is the last thing to go. Whatever you said, she heard it."),
        { kind = "wait", t = 2 },
        { kind = "credits" },
    },
    ALONE = {
        -- He is somewhere else. Over the monitor, or not at all, the breathing stops.
        { kind = "mary_dies" },
        { kind = "wait", t = 1 },
        -- the house is his, and it is silent, for as long as it takes to walk back. It ends when he
        -- steps into her room and sees the bed (four seconds later), or after 75 s wherever he is.
        { kind = "free", t = 75, until_room = "marys_room", after = 4 },
        { kind = "lock", look = true },
        { kind = "fade", to = 1, t = 5 },
        lorraine("They do that too, sometimes. They wait till you step out."),
        { kind = "wait", t = 2 },
        { kind = "credits" },
    },
    ENOUGH = {
        -- She has been dead for minutes; the monitor still plays her breathing, the concentrator sighs.
        { kind = "lock", look = true },
        { kind = "wait", t = 4 },
        { kind = "offices" },
        { kind = "lock", look = true },
        { kind = "fade", to = 1, t = 4 },
        { kind = "card", text = "2006", sub = "Chicago. A bathroom light left on.", t = 5 },
        { kind = "sound", clip = "audio/sfx/tap_running.wav", volume = 0.5 },
        { kind = "note", text = "Kayla, fifteen, brushing her teeth. In the mirror, over her shoulder: her father in the hall, and something taller behind him.", t = 8 },
        { kind = "line", id = "kayla_dad_2006", volume = 0.9 },
        { kind = "wait", t = 3 },
        { kind = "credits" },
    },
    SWEETHEART = {
        { kind = "lock", look = true },
        { kind = "wait", t = 3 },
        { kind = "mary_dies" },
        { kind = "wait", t = 7 },       -- it leans in; the glass is all face
        { kind = "offices" },
        { kind = "lock", look = true },
        { kind = "fade", to = 1, t = 3 },
        { kind = "card", text = "October 31, 2019", sub = "Another town. Another cellar. A phone torch and a hand mirror, for a dare.", t = 6 },
        { kind = "line", id = "young_mary_q", volume = 0.8 },
        { kind = "wait", t = 3 },
        { kind = "credits" },
    },
}

-- VOID (design/SECRET_CONTENT_AND_VOID_ENDING.md section 7) is not one of the six and resolve()
-- never returns it: it is written only by night.luau when salt.luau has completed the ritual,
-- every precondition held and the ten-second darkening finished. It is not in Endings.ALL.
local SECRET = {
    VOID = {
        { kind = "void" },                  -- he is in the void room; the black is still up
        { kind = "lock", look = true },
        { kind = "dev", pose = "typing" },
        { kind = "fade", to = 0, t = 3 },
        { kind = "wait", t = 3 },
        { kind = "line", id = "void_dev_monitor", at = "developer" },
        { kind = "dev", pose = "rubbing" },
        { kind = "wait", t = 2.5 },
        { kind = "dev", pose = "slumped" },
        { kind = "wait", t = 3 },
        { kind = "dev", pose = "noticing" },
        { kind = "wait", t = 1.5 },
        { kind = "line", id = "void_dev_notice", at = "developer" },
        { kind = "wait", t = 0.6 },
        { kind = "line", id = "paul_void_who", at = "paul" },
        { kind = "wait", t = 0.4 },
        { kind = "line", id = "void_dev_same", at = "developer" },
        { kind = "wait", t = 1.2 },
        { kind = "dev", pose = "looking" },
        { kind = "line", id = "void_dev_eight", at = "developer" },
        { kind = "wait", t = 1.0 },
        { kind = "dev", pose = "typing" },
        { kind = "line", id = "void_dev_thanks", at = "developer" },
        { kind = "wait", t = 2.0 },
        { kind = "fade", to = 1, t = 3 },
        { kind = "card", text = "AN EVIL BANANA PRODUCTION", sub = "Thanks for finding us.", t = 5 },
        { kind = "credits" },
    },
}
Endings.SECRET = { "VOID" }

function Endings.script(ending) return SCRIPTS[ending] or SECRET[ending] end

-- Total length of a script in seconds (for tests and the telemetry file).
function Endings.length(steps)
    local t = 0
    for _, s in steps do
        if s.kind == "wait" or s.kind == "fade" or s.kind == "card" or s.kind == "note" or s.kind == "free" then
            t += s.t or 0
        end
    end
    return t
end

return Endings
