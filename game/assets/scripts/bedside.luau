-- What Paul says at her bedside (Speak in Mary's room), by Stage (research/10 C32).
-- Early in the night he says the things you say to a sick parent. As her body changes, he runs
-- out of reassurances and starts telling her things: small memories of this house, never
-- exposition. By Stage V he has only a few words left, and they are the ones that matter.
-- The order inside a Stage is fixed (a performance arc), and wraps only after every line has
-- been said once. Pure logic; paul.luau plays the line.
local Bedside = {}

Bedside.BY_STAGE = {
    [1] = { "paul_its_me", "paul_palko", "paul_here", "paul_mem_radio", "paul_okay",
            "paul_mem_kolache", "paul_tess_coming", "paul_mem_rain" },
    [2] = { "paul_its_me", "paul_mem_feet", "paul_here", "paul_mem_kayla", "paul_okay",
            "paul_mem_plate", "paul_tess_coming" },
    [3] = { "paul_palko", "paul_mem_breathe", "paul_here", "paul_mem_song", "paul_okay",
            "paul_mem_cans" },
    [4] = { "paul_here", "paul_mem_lights", "paul_sorry", "paul_palko", "paul_mem_breathe" },
    [5] = { "paul_palko", "paul_mem_go", "paul_here", "paul_mem_thanks", "paul_sorry" },
}

-- The line for the i-th time (1-based) he speaks at the bed in this stage.
function Bedside.line(stage, i)
    local pool = Bedside.BY_STAGE[math.clamp(stage or 1, 1, 5)]
    return pool[((i - 1) % #pool) + 1]
end

-- Every id used, for the data check in tests.
function Bedside.all()
    local seen, out = {}, {}
    for s = 1, 5 do
        for _, id in Bedside.BY_STAGE[s] do
            if not seen[id] then seen[id] = true table.insert(out, id) end
        end
    end
    return out
end

return Bedside
