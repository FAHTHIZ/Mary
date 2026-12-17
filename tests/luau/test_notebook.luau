-- Walter's notebook (scripts/notebook.luau).
local N = require("scripts/notebook")
local W = require("scripts/towels")
local T = {}

function T.translates_exactly_three_rules_and_never_the_last_two()
    local seen = {}
    for i = 1, #N.PAGES do
        local text, rule = N.page(i)
        assert(#text > 10)
        if rule then
            assert(not seen[rule], "each rule once")
            seen[rule] = true
            assert(W.RULES[rule], "a real rule")
        end
    end
    assert(seen[1] and seen[2] and seen[3] and not seen[4] and not seen[5])
end

function T.pages_wrap_around()
    local a = N.page(1)
    assert(N.page(#N.PAGES + 1) == a)
end

return T
