-- Render interpolation for a body moved by physics (Gaffer On Games, "Fix Your Timestep!").
-- VICTUS steps physics at a fixed 60 Hz and draws each frame wherever the last step left the
-- body, so on a 90, 120 or 144 Hz screen, or on any frame that gets no step or two, the eyes move
-- in uneven jumps while the view turns smoothly: walking judders. Each frame this draws the body
-- between the positions before and after the last step, by how far the clock has run past it.
-- It is one step behind (at most 16.7 ms), which is the cost of every interpolated game.
--
-- Use: Interp.step(st, entity.position, dt) in fixed_update (scripts run before the physics
-- step), and Interp.frame(st, entity.position, dt, time.fixed_delta()) in update, which returns
-- the world offset to add to the drawn position. Pure: no scene access.
local Interp = {}

Interp.TELEPORT = 0.5   -- metres in one step: a cut, not motion

function Interp.new()
    return { acc = 0, pre = nil, prev = nil, stepped = false }
end

function Interp.step(st, pos, fixed)
    st.acc -= fixed
    st.pre = pos
    st.stepped = true
end

function Interp.frame(st, pos, dt, fixed)
    -- Mirrors the engine's accumulator: dt in, one fixed step out per step, never past a step.
    st.acc = math.clamp(st.acc + dt, 0, fixed)
    if st.stepped then
        st.prev = st.pre      -- where the body was before this frame's last step
        st.stepped = false
    end
    local zero = vector.create(0, 0, 0)
    if not st.prev or fixed <= 0 then
        st.prev = pos
        return zero
    end
    local back = st.prev - pos
    if vector.magnitude(back) > Interp.TELEPORT then
        st.prev = pos
        return zero
    end
    return back * (1 - st.acc / fixed)
end

return Interp
