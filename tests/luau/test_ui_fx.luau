-- The grain that knows (scripts/ui_fx.luau, research/10 C22).
local Ui = require("scripts/ui_fx")
local T = {}

function T.base_when_backstage_or_far()
    assert(Ui.grain(false, 0.3) == Ui.GRAIN_BASE)
    assert(Ui.grain(true, 5) == Ui.GRAIN_BASE)
    assert(Ui.grain(true, nil) == Ui.GRAIN_BASE)
end

function T.thickens_close_behind_but_stays_subtle()
    local near, mid = Ui.grain(true, 0.6), Ui.grain(true, 2.2)
    assert(near > mid and mid > Ui.GRAIN_BASE)
    assert(near <= Ui.GRAIN_NEAR and Ui.GRAIN_NEAR <= 0.2, "a room looking worse, not a meter")
end

return T
