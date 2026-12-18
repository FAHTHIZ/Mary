-- Walter's notebook, October 1984 (design/GAME_DESIGN.md section 20; story/STORY_BIBLE.md).
-- A crane operator's pocket notebook, mostly overtime and bets, left on the side table by his
-- recliner. Three pages translate three of Mary's towels, each with a joke, a few weeks before
-- he uncovered every mirror on Halloween "to show her". Interact reads the next page; reading a
-- translation sets S.knows[rule] (telemetry only, never shown).
--
-- The jokes are the point: the player reads the rules in the voice of the man who broke them,
-- and knows how that ended (the hallway photo).
local S = require("scripts/state")

local Notebook = {}

Notebook.PAGES = {
    { text = "Overtime Sat. Slab yard, 6 to 2. Owe Stan $5 (Steelers)." },
    { rule = 1, text = "Oct 3. Asked M. what the rags say. The one with the back on it: \"It only stands behind you.\" So I walk backwards. Problem solved, Mary." },
    { rule = 2, text = "The face one: \"It wears the face of whoever's standing behind you at the end.\" Your deathbed, she means. She says it wore Paulie's. Grown. In 1943. I said then he's the one who'll bury you, Mary, congratulations. She didn't laugh." },
    { rule = 3, text = "The window: \"It comes in through glass when you look at it.\" Sixteen years of towels on every mirror. I shave by feel. I'm done." },
    { text = "The other two she keeps in the bathroom. Halloween's a Wednesday. I'll take them all down and show her nothing happens." },
}

-- Page i (1-based, wraps). Returns text, rule (or nil).
function Notebook.page(i)
    local n = #Notebook.PAGES
    local p = Notebook.PAGES[((i - 1) % n) + 1]
    return p.text, p.rule
end

function Notebook:start()
    S.keep(self)   -- crash recovery (state.luau)
    S.knows = S.knows or {}
    self.next = 1
end

function Notebook:on_event(name, p)
    if name ~= "interact" or not p or p.name ~= self.entity.name then return end
    local text, rule = Notebook.page(self.next)
    self.next += 1
    require("scripts/voice").show(text, math.max(4, #text / 14))
    audio.play("audio/sfx/cloth_take.wav", { volume = 0.15, pitch = 1.6, bus = "Sfx", position = self.entity.world_position })
    if rule and not S.knows[rule] then
        S.knows[rule] = S.clock
        table.insert(S.events_log, { id = "knows_rule_" .. rule, t = S.clock, source = "notebook" })
    end
end

function Notebook:save_state() return { next = self.next } end
function Notebook:load_state(d) self.next = (d and d.next) or 1 end

return Notebook
