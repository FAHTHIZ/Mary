-- Screen-level effects shared by the opening (opening.luau) and the endings (epilogue.luau):
-- the black (a full-screen panel, separate from the Hag's eyelids) and a centred title card.
-- Module state; update() runs once per frame however many scripts call it.
local Ui = {}
Ui.black = 0
Ui.black_to = 0
Ui.black_rate = 0
Ui.card_t = 0
Ui.card_hold = 0
Ui.frame = -1

local function find(name)
    local e = scene.find(name)
    if e and e.valid then return e end
    return nil
end

-- Film grain (research/10 C22, after the Fatal Frame II remake's "subtle visual noise on the
-- screen, which intensifies when wraiths are nearby"). The house always has a faint grain
-- (house.vscene Environment.film_grain = BASE). When the Sweetheart is frontstage and close
-- behind him it thickens a little, never enough to read as a meter: the room just looks worse.
Ui.GRAIN_BASE = 0.06
Ui.GRAIN_NEAR = 0.16
Ui.GRAIN_REACH = 1.5   -- metres

-- Target grain for whether it is frontstage and how far it is from his eyes.
function Ui.grain(frontstage, dist)
    if not frontstage or not dist or dist >= Ui.GRAIN_REACH * 2 then return Ui.GRAIN_BASE end
    local k = math.clamp((Ui.GRAIN_REACH * 2 - dist) / Ui.GRAIN_REACH, 0, 1)
    return Ui.GRAIN_BASE + (Ui.GRAIN_NEAR - Ui.GRAIN_BASE) * k
end

function Ui.init()
    Ui.fade_e = Ui.fade_e or find("Fade")
    Ui.title_e = Ui.title_e or find("Card Title")
    Ui.sub_e = Ui.sub_e or find("Card Sub")
end

-- Fade the black to `to` (0 clear .. 1 black) over t seconds (0 = at once).
function Ui.fade(to, t)
    Ui.init()
    Ui.black_to = to
    if not t or t <= 0 then
        Ui.black = to
        Ui.black_rate = 0
    else
        Ui.black_rate = math.abs(to - Ui.black) / t
    end
    Ui.apply_black()
end

function Ui.apply_black()
    local e = Ui.fade_e
    if not e then return end
    e:set_visible(Ui.black > 0.001)
    e:set("UiRect", { opacity = Ui.black })
end

-- A title card: text and an optional smaller line under it, faded in over 1 s, held, faded out.
function Ui.card(text, sub, hold)
    Ui.init()
    Ui.card_t = 0
    Ui.card_hold = hold or 4
    Ui.card_cap = nil
    if Ui.title_e then Ui.title_e:set_text(text or "") end
    if Ui.sub_e then Ui.sub_e:set_text(sub or "") end
    Ui.apply_card(0)
end

-- Fade a showing card out from wherever it is, over t seconds (a skipped sequence).
function Ui.card_out(t)
    if Ui.card_hold <= 0 then return end
    Ui.card_cap = Ui.card_alpha(Ui.card_t, Ui.card_hold)
    Ui.card_cap_rate = Ui.card_cap / math.max(t, 1e-3)
end

function Ui.apply_card(a)
    for _, e in { Ui.title_e, Ui.sub_e } do
        if e then
            e:set_visible(a > 0.001)
            e:set("UiRect", { opacity = a })
        end
    end
end

-- Alpha of a card at time t into a hold of `hold` seconds (1 s in, 1 s out). Pure.
function Ui.card_alpha(t, hold)
    if hold <= 0 then return 0 end
    if t < 1 then return t end
    if t < hold then return 1 end
    return math.max(0, 1 - (t - hold))
end

function Ui.update(dt)
    local f = time.frame()
    if f == Ui.frame then return end
    Ui.frame = f
    if Ui.black ~= Ui.black_to and Ui.black_rate > 0 then
        local step = Ui.black_rate * dt
        if Ui.black < Ui.black_to then Ui.black = math.min(Ui.black_to, Ui.black + step)
        else Ui.black = math.max(Ui.black_to, Ui.black - step) end
        Ui.apply_black()
    end
    if Ui.card_hold > 0 then
        Ui.card_t += dt
        local a = Ui.card_alpha(Ui.card_t, Ui.card_hold)
        if Ui.card_cap then
            Ui.card_cap = math.max(0, Ui.card_cap - Ui.card_cap_rate * dt)
            a = math.min(a, Ui.card_cap)
        end
        Ui.apply_card(a)
        if Ui.card_t > Ui.card_hold + 1 or Ui.card_cap == 0 then
            Ui.card_hold = 0
            Ui.card_cap = nil
            Ui.apply_card(0)
        end
    end
end

return Ui
