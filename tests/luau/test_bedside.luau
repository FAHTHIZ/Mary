-- Bedside speech by Stage (scripts/bedside.luau).
local B = require("scripts/bedside")
local D = require("scripts/data/dialogue")
local T = {}

function T.every_line_exists_with_three_nerve_variants()
    for _, id in B.all() do
        local l = D[id]
        assert(l, "missing line " .. id)
        assert(l.variants and l.variants.steady and l.variants.shaken and l.variants.breaking, id)
    end
end

function T.the_night_opens_with_its_me_and_ends_with_permission()
    assert(B.line(1, 1) == "paul_its_me")
    local found = false
    for i = 1, #B.BY_STAGE[5] do if B.line(5, i) == "paul_mem_go" then found = true end end
    assert(found, "Stage V lets her go")
    for i = 1, #B.BY_STAGE[1] do assert(B.line(1, i) ~= "paul_mem_go", "not in Stage I") end
end

function T.sorry_only_after_the_rattle_starts()
    for s = 1, 3 do
        for i = 1, #B.BY_STAGE[s] do assert(B.line(s, i) ~= "paul_sorry") end
    end
end

function T.wraps_and_clamps()
    local n = #B.BY_STAGE[2]
    assert(B.line(2, n + 1) == B.line(2, 1))
    assert(B.line(9, 1) == B.line(5, 1))
end

return T
