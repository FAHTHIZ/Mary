-- The morphine dropper (design/GAME_DESIGN.md section 5.1). Pure rules; comfort_kit.luau and
-- mary.luau apply them. Oral morphine concentrate, 20 mg/mL; a 1 mL dropper marked at 0.25 and
-- 0.5 mL. Holding Interact draws in real time, 0.05 mL per 0.4 s, so 0.25 mL takes 2 s and the
-- 2.0 mL of ENOUGH takes at least two full droppers and 16 s of holding: the same verb as care.
local Dropper = {}

Dropper.STEP_ML = 0.05
Dropper.STEP_S = 0.4
Dropper.CAPACITY = 1.0
Dropper.MARKS = { 0.25, 0.5 }
Dropper.SPILL_NERVE = 40      -- below this (Breaking), a drop can spill on giving
Dropper.SPILL_CHANCE = 0.3

-- Advance the draw. d = { ml, t } (t: time towards the next 0.05 mL). Returns the new ml.
function Dropper.draw(d, dt, held)
    if not held then
        d.t = 0
        return d.ml
    end
    d.t += dt
    while d.t >= Dropper.STEP_S and d.ml < Dropper.CAPACITY - 1e-9 do
        d.t -= Dropper.STEP_S
        d.ml = math.min(Dropper.CAPACITY, math.floor((d.ml + Dropper.STEP_ML) / Dropper.STEP_ML + 0.5) * Dropper.STEP_ML)
    end
    if d.ml >= Dropper.CAPACITY - 1e-9 then d.t = 0 end
    return d.ml
end

-- What he sees as the fill line moves from a to b (nil if nothing worth saying).
function Dropper.seen(a, b)
    if b >= Dropper.CAPACITY - 1e-9 and a < Dropper.CAPACITY - 1e-9 then return "The dropper is full." end
    for i = #Dropper.MARKS, 1, -1 do
        local m = Dropper.MARKS[i]
        if a < m - 1e-9 and b >= m - 1e-9 then
            if b > m + 1e-9 then return "Past the " .. tostring(m) .. " mark." end
            return "The fill line touches the " .. tostring(m) .. " mark."
        end
    end
    return nil
end

-- What reaches her: a shaking hand loses a drop (0.05 mL) 30 % of the time. r: random 0..1.
function Dropper.given(ml, nerve, r)
    if ml <= 0 then return 0, false end
    if nerve < Dropper.SPILL_NERVE and r < Dropper.SPILL_CHANCE then
        return math.max(0, ml - Dropper.STEP_ML), true
    end
    return ml, false
end

return Dropper
