-- The cigarette on the back porch (design/GAME_DESIGN.md section 4.1, "What raises Nerve").
-- Pure rules, no engine calls; scripts/marlboros.luau drives them.
--
-- Paul's pack of Marlboro Reds and a Bic lie on the kitchen counter by the back door. He has
-- been sober 14 months; he still smokes, outside, because she can't have smoke near the oxygen.
-- Interact pockets the pack. Interact on the back stoop rail lights one. It burns for three
-- minutes of real (unpaused) time; staying on the stoop to the end gives +25 Nerve. It is the
-- one cigarette of the night: going back inside early stubs it out and pays only the share
-- smoked. Three minutes is the price: three minutes on the stoop are three minutes away from her.
local C = {}

C.LENGTH = 180        -- seconds of real time for one cigarette
C.BONUS = 25          -- Nerve, once
C.FIRST_DRAG = 6      -- the first draw, after the lighter
C.DRAG_EVERY = 18     -- roughly ten draws in three minutes
C.DRAG_GLOW = 1.6     -- seconds the ember stays bright after a draw
C.ROOM = "back_porch"

function C.new()
    return { state = "pack", t = 0, next_drag = C.FIRST_DRAG, last_drag = -100, paid = 0 }
end

-- Interact on the pack on the counter. Returns true when it goes into his pocket.
function C.take(st)
    if st.state ~= "pack" then return false end
    st.state = "pocket"
    return true
end

-- Interact on the stoop rail. Lights it only with the pack in his pocket, out on the stoop.
function C.light(st, room)
    if st.state ~= "pocket" or room ~= C.ROOM then return false end
    st.state = "lit"
    st.t = 0
    st.next_drag = C.FIRST_DRAG
    return true
end

-- One frame. room is where he is now. Returns an event table:
-- { drag = true } on each draw, { finished = true, bonus = n } at the end,
-- { stubbed = true, bonus = n } if he went in early. Paused frames pass dt = 0.
function C.step(st, dt, room)
    local ev = {}
    if st.state ~= "lit" then return ev end
    if room ~= C.ROOM then
        st.state = "done"
        local b = math.floor(C.BONUS * math.clamp(st.t / C.LENGTH, 0, 1))
        st.paid = b
        ev.stubbed = true
        ev.bonus = b
        return ev
    end
    st.t += dt
    if st.t >= st.next_drag and st.t < C.LENGTH - 4 then
        st.next_drag += C.DRAG_EVERY
        st.last_drag = st.t
        ev.drag = true
    end
    if st.t >= C.LENGTH then
        st.state = "done"
        st.paid = C.BONUS
        ev.finished = true
        ev.bonus = C.BONUS
    end
    return ev
end

-- The ember's brightness, 0..1: a dull glow while it burns, bright for a moment after a draw.
function C.ember(st)
    if st.state ~= "lit" then return 0 end
    local since = st.t - st.last_drag
    local draw = if since >= 0 and since < C.DRAG_GLOW then 1 - since / C.DRAG_GLOW else 0
    return 0.25 + 0.75 * draw
end

-- How much of it is left (1 just lit, 0 at the filter): the ash the light follows.
function C.left(st)
    if st.state ~= "lit" then return 0 end
    return 1 - math.clamp(st.t / C.LENGTH, 0, 1)
end

return C
